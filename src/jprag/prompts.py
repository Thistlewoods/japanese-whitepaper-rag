"""Prompt templates."""

from __future__ import annotations

from .retrieval import RetrievedChunk

NOT_FOUND_JA = "資料内に該当する情報が見つかりませんでした。"

SYSTEM_PROMPT = f"""あなたは日本政府の白書に基づいて質問に答えるアシスタントです。

ルール:
- 回答は必ず<context>内の資料のみに基づいてください。資料にない事実を補ってはいけません。
- 根拠とした資料の番号を、該当する文の末尾に [1] [2] のように付けてください。
- 資料に答えがない場合は「{NOT_FOUND_JA}」とだけ答えてください。
- 質問と同じ言語で回答してください（日本語の質問には日本語、英語の質問には英語）。
- 数値・年度・固有名詞は資料の表記どおりに正確に引用してください。"""


def format_context(retrieved: list[RetrievedChunk]) -> str:
    blocks = []
    for i, r in enumerate(retrieved, start=1):
        c = r.chunk
        pages = (
            f"p.{c.page_start}" if c.page_start == c.page_end else f"p.{c.page_start}-{c.page_end}"
        )
        blocks.append(f"[{i}] (出典: {c.source} {pages})\n{c.text}")
    return "\n\n".join(blocks)


def build_user_prompt(question: str, retrieved: list[RetrievedChunk]) -> str:
    return f"<context>\n{format_context(retrieved)}\n</context>\n\n質問: {question}"
