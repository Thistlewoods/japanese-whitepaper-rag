import json

import pytest
from fastapi.testclient import TestClient

from jprag.evaluation import QAItem, evaluate_retrieval, retrieval_metrics
from jprag.retrieval import reciprocal_rank_fusion


def test_rrf_rewards_agreement():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "d"]], k=60)
    ids = [i for i, _ in fused]
    assert set(ids[:2]) == {"a", "b"}
    assert ids.index("c") > 1 and ids.index("d") > 1


def test_bm25_finds_keyword(pipeline):
    results = pipeline.retriever.retrieve("5G基地局の人口カバー率", top_k=3, mode="bm25")
    assert results and results[0].chunk.page_start == 3


def test_all_modes_return_results(pipeline):
    for mode in ("bm25", "dense", "hybrid"):
        results = pipeline.retriever.retrieve("生成AIの企業での利用", top_k=2, mode=mode)
        assert 1 <= len(results) <= 2
        assert [r.rank for r in results] == list(range(1, len(results) + 1))


def test_ask_returns_citations_and_logs(pipeline, settings):
    answer = pipeline.ask("インターネット利用率は?")
    assert answer.citations and answer.citations[0].number == 1
    log = (settings.log_dir / "queries.jsonl").read_text(encoding="utf-8").strip().splitlines()
    record = json.loads(log[-1])
    assert record["query_id"] == answer.query_id
    assert record["retrieved_ids"]


def test_metrics():
    m = retrieval_metrics([1, 3, None, 2], ks=(1, 3))
    assert m == {"hit@1": 0.25, "hit@3": 0.75, "mrr": round((1 + 1 / 3 + 1 / 2) / 4, 4)}


def test_evaluate_uses_page_overlap(pipeline):
    items = [QAItem(id="q1", question="5G基地局の人口カバー率", source="ict_2025.pdf", pages=[3])]
    results = evaluate_retrieval(pipeline.retriever, items, ["bm25", "hybrid"], k=3)
    assert results["bm25"]["hit@1"] == 1.0


def test_api(pipeline):
    from jprag.api import app

    app.state.pipeline = pipeline
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        resp = client.post("/ask", json={"question": "再生可能エネルギーは?", "mode": "hybrid"})
        assert resp.status_code == 200
        assert resp.json()["retrieval_mode"] == "hybrid"
        assert "context" not in resp.json()
        assert client.post("/ask", json={"question": ""}).status_code == 422


def test_evaluate_retrieval_splits_by_language(pipeline):
    from jprag.evaluation import QAItem, evaluate_retrieval

    items = [
        QAItem(id="a", question="5G基地局の人口カバー率は?", source="x.pdf", pages=[1]),
        QAItem(id="b", question="5G coverage?", source="x.pdf", pages=[1], lang="en"),
    ]
    res = evaluate_retrieval(pipeline.retriever, items, ["bm25"], k=3)
    assert set(res) == {"bm25", "bm25 (en, n=1)", "bm25 (ja, n=1)"}


def test_japanese_ratio():
    from jprag.retrieval import japanese_ratio

    assert japanese_ratio("What share of companies use AI?") == 0.0
    assert japanese_ratio("生成AIの利用率は?") == pytest.approx(7 / 9)
    assert japanese_ratio("2025年") == 1.0
    assert japanese_ratio("123?") == 1.0  # no letters = Japanese


def test_weighted_rrf_zero_weight_ignores_list():
    from jprag.retrieval import reciprocal_rank_fusion

    fused = reciprocal_rank_fusion([["noise", "a"], ["a", "b"]], k=60, weights=[0.0, 1.0])
    assert [d for d, _ in fused] == ["a", "b"]
    # Standard RRF: the doc in both lists wins
    assert reciprocal_rank_fusion([["noise", "a"], ["a", "b"]])[0][0] == "a"


def test_hybrid_lang_english_query_matches_dense(pipeline):
    r = pipeline.retriever
    q = "What is the 5G population coverage?"
    dense = [x.chunk.id for x in r.retrieve(q, top_k=3, mode="dense")]
    assert [x.chunk.id for x in r.retrieve(q, top_k=3, mode="hybrid-lang")] == dense


def test_bm25_weight_full_for_japanese_with_latin_terms(pipeline):
    r = pipeline.retriever
    assert r.bm25_weight("生成AIの利用率は?") == 1.0
    assert r.bm25_weight("What share use AI?") == 0.0
    assert r.bm25_weight("AI DX 企業") == pytest.approx((2 / 6) / 0.5)
