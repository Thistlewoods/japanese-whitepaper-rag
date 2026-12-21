import json

import pytest

from jprag.evaluation import summarize_answers
from jprag.llm import EchoLLM, LLMResult
from jprag.pricing import MeteredLLM, Price, cost_usd, price_table


def test_cost_known_model():
    # 3,500 in + 500 out on Sonnet 5.5 ($2 / $10 per MTok) = 0.007 + 0.005
    assert cost_usd("claude-sonnet-5-5", 3_500, 500) == pytest.approx(0.012)


def test_unknown_model_is_none_not_free():
    assert cost_usd("some-unpriced-model", 1_000, 1_000) is None


def test_long_prompt_reprices_whole_request():
    prices = {"m": Price(1.0, 2.0, long_threshold=100, long_input_per_mtok=3.0)}
    assert cost_usd("m", 100, 0, prices) == pytest.approx(100 / 1e6)
    assert cost_usd("m", 101, 10, prices) == pytest.approx((101 * 3.0 + 10 * 2.0) / 1e6)


def test_price_override_for_local_model(settings):
    s = settings.model_copy(
        update={"llm_model": "qwen2.5:14b", "llm_price_input": 0.0, "llm_price_output": 0.0}
    )
    assert cost_usd("qwen2.5:14b", 5_000, 500, price_table(s)) == 0.0
    # Only one half of the override set: ignored, so the model stays unpriced
    half = settings.model_copy(update={"llm_model": "x", "llm_price_input": 1.0})
    assert "x" not in price_table(half)


class _FakeLLM:
    model = "claude-haiku-5-5"

    def generate(self, system: str, user: str) -> LLMResult:
        return LLMResult(text="ok", model=self.model, input_tokens=1_000, output_tokens=200)


def test_metered_llm_accumulates():
    meter = MeteredLLM(_FakeLLM())
    meter.generate("s", "u")
    meter.generate("s", "u")
    s = meter.summary()
    assert (s["calls"], s["input_tokens"], s["output_tokens"]) == (2, 2_000, 400)
    assert s["cost_usd"] == pytest.approx(2 * (1_000 * 0.10 + 200 * 0.50) / 1e6)


def test_metered_llm_unknown_price_stays_unknown():
    class Unpriced(_FakeLLM):
        model = "mystery"

    meter = MeteredLLM(Unpriced())
    meter.generate("s", "u")
    assert meter.summary()["cost_usd"] is None


def test_summarize_answers_cost_per_correct():
    scores = [
        {"correct": 2, "faithful": True},
        {"correct": 1, "faithful": True},
        {"correct": 2, "faithful": False},
        {"correct": 0, "faithful": True},
    ]
    s = summarize_answers(scores, [0.01] * 4, [100, 200, 300, 400], "m")
    assert s["accuracy"] == 0.625
    assert s["faithfulness"] == 0.75
    assert s["n_fully_correct"] == 2
    assert s["generation_cost_usd"] == pytest.approx(0.04)
    assert s["cost_per_1k_questions_usd"] == pytest.approx(10.0)
    assert s["cost_per_correct_answer_usd"] == pytest.approx(0.02)
    assert s["p50_generation_ms"] == 250.0


def test_summarize_answers_unknown_cost_propagates():
    s = summarize_answers([{"correct": 2, "faithful": True}], [None], [10.0], "m")
    assert s["generation_cost_usd"] is None
    assert s["cost_per_correct_answer_usd"] is None


def test_ask_logs_cost(pipeline, settings):
    answer = pipeline.ask("5G基地局の人口カバー率は?")
    assert answer.model == EchoLLM.model and answer.cost_usd == 0.0
    record = json.loads(
        (settings.log_dir / "queries.jsonl").read_text(encoding="utf-8").strip().splitlines()[-1]
    )
    assert record["cost_usd"] == 0.0


def test_draft_questions_mixes_languages():
    from jprag.chunking import Chunk
    from jprag.evaluation import DRAFT_SYSTEM_EN, draft_questions

    class Drafter:
        model = "echo"
        systems: list[str] = []

        def generate(self, system, user):
            self.systems.append(system)
            return LLMResult(text='{"question": "q", "answer": "a"}', model=self.model)

    chunks = [
        Chunk(id=f"c{i}", source="s.pdf", page_start=i, page_end=i + 1, text="あ" * 300)
        for i in range(10)
    ]
    llm = Drafter()
    items = draft_questions(llm, chunks, 10, english_ratio=0.2)
    assert sum(i.lang == "en" for i in items) == 2
    assert llm.systems.count(DRAFT_SYSTEM_EN) == 2
    assert all(not i.reviewed and i.pages == [i.pages[0], i.pages[0] + 1] for i in items)


def test_judge_sees_context_and_summary_counts_citations():
    from jprag.evaluation import judge_answer

    class Judge:
        model = "echo"
        user = ""

        def generate(self, system, user):
            Judge.user = user
            return LLMResult(text='{"correct": 2, "faithful": true}', model="echo")

    assert judge_answer(Judge(), "q", "gold", "ans", "[1] 根拠の一節")["correct"] == 2
    assert "根拠の一節" in Judge.user
    s = summarize_answers(
        [{"correct": 2, "n_citations": 1, "cites_gold": True}, {"correct": 0, "n_citations": 0}],
        [0.0, 0.0],
        [1.0, 1.0],
        "m",
    )
    assert (s["citation_rate"], s["cites_gold_rate"]) == (0.5, 0.5)


def test_answer_carries_context_but_log_does_not(pipeline, settings):
    answer = pipeline.ask("5G基地局の人口カバー率は?")
    assert answer.context.startswith("[1] (出典:")
    record = json.loads(
        (settings.log_dir / "queries.jsonl").read_text(encoding="utf-8").strip().splitlines()[-1]
    )
    assert "context" not in record


def test_draft_paraphrase_rule_and_uncovered_chunks():
    from jprag.chunking import Chunk
    from jprag.evaluation import QAItem, draft_questions, uncovered_chunks

    chunks = [
        Chunk(id=f"c{i}", source="s.pdf", page_start=i, page_end=i, text="あ" * 300)
        for i in range(1, 5)
    ]
    covered = [QAItem(id="q", question="?", source="s.pdf", pages=[2, 3])]
    assert [c.id for c in uncovered_chunks(chunks, covered)] == ["c1", "c4"]

    class Drafter:
        model = "echo"
        systems: list[str] = []

        def generate(self, system, user):
            self.systems.append(system)
            return LLMResult(text='{"question": "q", "answer": "a"}', model="echo")

    llm = Drafter()
    draft_questions(llm, chunks, 2, paraphrase=True)
    assert all("言い換える" in s for s in llm.systems)
