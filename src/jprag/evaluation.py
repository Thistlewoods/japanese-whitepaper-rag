"""Retrieval and answer evaluation.

Gold labels are (source, pages), not chunk ids, so the eval set survives re-chunking.
"""

from __future__ import annotations

import json
import random
import re
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from .chunking import Chunk
from .config import RetrievalMode
from .llm import LLM
from .retrieval import HybridRetriever, RetrievedChunk


class QAItem(BaseModel):
    id: str
    question: str
    answer: str = ""
    source: str
    pages: list[int]
    reviewed: bool = True
    lang: Literal["ja", "en"] = "ja"


def load_qa(path: Path) -> list[QAItem]:
    with open(path, encoding="utf-8") as f:
        return [QAItem.model_validate_json(line) for line in f if line.strip()]


def first_relevant_rank(item: QAItem, retrieved: list[RetrievedChunk]) -> int | None:
    for r in retrieved:
        if r.chunk.overlaps(item.source, item.pages):
            return r.rank
    return None


def retrieval_metrics(
    ranks: list[int | None], ks: tuple[int, ...] = (1, 3, 5, 10)
) -> dict[str, float]:
    n = len(ranks)
    if n == 0:
        return {}
    metrics = {f"hit@{k}": sum(1 for r in ranks if r is not None and r <= k) / n for k in ks}
    metrics["mrr"] = sum(1.0 / r for r in ranks if r is not None) / n
    return {k: round(v, 4) for k, v in metrics.items()}


def evaluate_retrieval(
    retriever: HybridRetriever,
    items: list[QAItem],
    modes: list[RetrievalMode],
    k: int = 10,
) -> dict[str, dict[str, float]]:
    """Metrics per mode, plus per (mode, language) rows when the set mixes languages."""
    ks = tuple(x for x in (1, 3, 5, 10) if x <= k)
    langs = sorted({item.lang for item in items})
    results: dict[str, dict[str, float]] = {}
    for mode in modes:
        ranks = [
            first_relevant_rank(item, retriever.retrieve(item.question, top_k=k, mode=mode))
            for item in items
        ]
        results[mode] = retrieval_metrics(ranks, ks=ks)
        if len(langs) > 1:
            for lang in langs:
                sub = [r for r, item in zip(ranks, items, strict=True) if item.lang == lang]
                results[f"{mode} ({lang}, n={len(sub)})"] = retrieval_metrics(sub, ks=ks)
    return results


def format_table(results: dict[str, dict[str, float]]) -> str:
    """Markdown table, ready to paste into the README."""
    if not results:
        return ""
    cols = list(next(iter(results.values())).keys())
    lines = ["| mode | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for mode, m in results.items():
        lines.append(f"| {mode} | " + " | ".join(f"{m[c]:.3f}" for c in cols) + " |")
    return "\n".join(lines)


JUDGE_SYSTEM = """あなたは厳格な採点者です。質問・正解・システムが参照した資料・システムの回答を比較し、
次のJSONのみを出力してください:
{"correct": 0から2の整数, "faithful": true/false, "reason": "短い理由"}
correct: 2=正解と同じ内容, 1=部分的に正しい, 0=誤り・回答なし
  (回答の言語は問わない。英語の質問に英語で答えていても、内容が正解と同じなら2)
faithful: 回答に含まれる事実がすべて「参照資料」に書かれていれば true。資料にない事実を
  一つでも述べていれば false(正解と合っていても、資料に根拠がなければ false)。
  「資料内に該当する情報が見つかりませんでした」と答えた場合は true"""


def judge_answer(llm: LLM, question: str, gold: str, predicted: str, context: str = "") -> dict:
    """Score one answer; with `context`, faithfulness is checked against the passages."""
    user = (
        f"質問: {question}\n正解: {gold}\n"
        f"<参照資料>\n{context or '(なし)'}\n</参照資料>\n"
        f"システムの回答: {predicted}"
    )
    text = llm.generate(JUDGE_SYSTEM, user).text
    match = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        return (
            json.loads(match.group(0))
            if match
            else {"correct": 0, "faithful": False, "reason": "unparseable"}
        )
    except json.JSONDecodeError:
        return {"correct": 0, "faithful": False, "reason": "unparseable"}


def summarize_answers(
    scores: list[dict],
    costs: Sequence[float | None],
    latencies_ms: Sequence[float],
    model: str,
    judge_usage: dict | None = None,
) -> dict:
    """Quality, cost and latency for one generation config.

    cost_per_correct_answer = generation cost / fully correct answers. Judge cost is separate.
    """
    n = len(scores)
    n_correct = sum(1 for s in scores if s.get("correct") == 2)
    total = None if any(c is None for c in costs) else sum(costs)
    return {
        "model": model,
        "accuracy": round(sum(s.get("correct", 0) for s in scores) / (2 * n), 4) if n else 0.0,
        "faithfulness": round(sum(1 for s in scores if s.get("faithful")) / n, 4) if n else 0.0,
        "n_fully_correct": n_correct,
        "citation_rate": (
            round(sum(1 for s in scores if s.get("n_citations", 0) > 0) / n, 4) if n else 0.0
        ),
        "cites_gold_rate": (
            round(sum(1 for s in scores if s.get("cites_gold")) / n, 4) if n else 0.0
        ),
        "p50_generation_ms": round(statistics.median(latencies_ms), 1) if latencies_ms else None,
        "generation_cost_usd": round(total, 6) if total is not None else None,
        "cost_per_1k_questions_usd": (
            round(total / n * 1000, 4) if total is not None and n else None
        ),
        "cost_per_correct_answer_usd": (
            round(total / n_correct, 6) if total is not None and n_correct else None
        ),
        "judge": judge_usage,
    }


_DRAFT_RULES = """- 質問だけを読んで意味が通ること。「この文章」「本資料」「上記」などの指示語は使わない
  (検索は白書全体に対して行うため)。調査名・年度・対象など、特定に必要な情報を質問に含める
- 答えが一つに定まる事実(数値・割合・年度・制度名・具体的な項目)を問う
- 答えは一節の記述どおりに、短く書く(数値は単位まで正確に)
- 図表のタイトルだけ、または出典表記だけから作った質問にはしない"""

_PARAPHRASE_RULE = """
- 質問では一節の言い回しをそのまま使わず、利用者が自分の言葉で尋ねるように言い換える
  (固有名詞・調査名・年度・数値の条件は保つ。キーワード一致だけで見つからないようにするため)"""

DRAFT_SYSTEM = f"""以下の白書の一節だけを読めば答えられる、具体的な質問を日本語で1つ作ってください。
{_DRAFT_RULES}
次のJSONのみを出力してください: {{"question": "...", "answer": "..."}}"""

DRAFT_SYSTEM_EN = f"""以下の白書の一節だけを読めば答えられる、具体的な質問を1つ作ってください。
ただし質問と答えは**英語**で書いてください(日本語の資料を英語で検索する評価に使います)。
{_DRAFT_RULES}
次のJSONのみを出力してください: {{"question": "...", "answer": "..."}}"""


def uncovered_chunks(chunks: list[Chunk], covered: list[QAItem]) -> list[Chunk]:
    """Chunks that share no page with any existing QA item, so new drafts test new pages."""
    return [c for c in chunks if not any(c.overlaps(q.source, q.pages) for q in covered)]


def draft_questions(
    llm: LLM,
    chunks: list[Chunk],
    n: int,
    seed: int = 0,
    min_chars: int = 200,
    english_ratio: float = 0.0,
    paraphrase: bool = False,
) -> list[QAItem]:
    """Draft QA pairs from random chunks, marked reviewed=false for human review.

    `english_ratio`: share of English questions. `paraphrase`: avoid the passage's wording.
    """
    rng = random.Random(seed)
    pool = [c for c in chunks if len(c.text) >= min_chars]
    sample = rng.sample(pool, min(n, len(pool)))
    english = set(rng.sample(range(len(sample)), round(len(sample) * english_ratio)))
    items = []
    for i, chunk in enumerate(sample):
        lang = "en" if i in english else "ja"
        system = DRAFT_SYSTEM_EN if lang == "en" else DRAFT_SYSTEM
        if paraphrase:
            system = system.replace(_DRAFT_RULES, _DRAFT_RULES + _PARAPHRASE_RULE)
        text = llm.generate(system, chunk.text).text
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            continue
        try:
            qa = json.loads(match.group(0))
        except json.JSONDecodeError:
            continue
        items.append(
            QAItem(
                id=f"draft-{i:03d}",
                question=qa.get("question", ""),
                answer=qa.get("answer", ""),
                source=chunk.source,
                pages=list(range(chunk.page_start, chunk.page_end + 1)),
                reviewed=False,
                lang=lang,
            )
        )
    return items
