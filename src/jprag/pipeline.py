"""End-to-end question answering: retrieve -> prompt -> generate -> log."""

from __future__ import annotations

import json
import re
import time
import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, Field

from .config import RetrievalMode, Settings
from .embeddings import Embedder, build_embedder
from .index import BM25Index, VectorIndex, load_chunks
from .llm import LLM, build_llm
from .pricing import cost_usd, price_table
from .prompts import SYSTEM_PROMPT, build_user_prompt, format_context
from .retrieval import HybridRetriever

_CITATION = re.compile(r"\[(\d+)\]")


class Citation(BaseModel):
    number: int
    source: str
    page_start: int
    page_end: int
    excerpt: str


class Answer(BaseModel):
    query_id: str
    question: str
    answer: str
    citations: list[Citation]
    retrieval_mode: RetrievalMode
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float | None  # None = unknown price
    retrieval_ms: float
    generation_ms: float
    # Passages given to the model; for the judge only, not logged or returned
    context: str = Field(default="", exclude=True)


class RAGPipeline:
    def __init__(self, settings: Settings, retriever: HybridRetriever, llm: LLM) -> None:
        self.settings = settings
        self.retriever = retriever
        self.llm = llm
        self.prices = price_table(settings)

    @classmethod
    def from_settings(
        cls, settings: Settings, embedder: Embedder | None = None, llm: LLM | None = None
    ) -> RAGPipeline:
        chunks = load_chunks(settings.index_dir)
        retriever = HybridRetriever(
            chunks=chunks,
            bm25=BM25Index.load(settings.index_dir),
            vectors=VectorIndex(settings.collection, settings.index_dir, settings.qdrant_url),
            embedder=embedder or build_embedder(settings),
            candidate_k=settings.candidate_k,
            rrf_k=settings.rrf_k,
            min_bm25_weight=settings.lang_fusion_min_bm25_weight,
            full_weight_at=settings.lang_fusion_full_at,
        )
        return cls(settings, retriever, llm or build_llm(settings))

    def ask(
        self, question: str, top_k: int | None = None, mode: RetrievalMode | None = None
    ) -> Answer:
        top_k = top_k or self.settings.top_k
        mode = mode or self.settings.retrieval_mode

        t0 = time.perf_counter()
        retrieved = self.retriever.retrieve(question, top_k=top_k, mode=mode)
        retrieval_ms = (time.perf_counter() - t0) * 1000

        result = self.llm.generate(SYSTEM_PROMPT, build_user_prompt(question, retrieved))

        cited = sorted({int(n) for n in _CITATION.findall(result.text)})
        citations = [
            Citation(
                number=n,
                source=retrieved[n - 1].chunk.source,
                page_start=retrieved[n - 1].chunk.page_start,
                page_end=retrieved[n - 1].chunk.page_end,
                excerpt=retrieved[n - 1].chunk.text[:200],
            )
            for n in cited
            if 1 <= n <= len(retrieved)
        ]
        answer = Answer(
            query_id=uuid.uuid4().hex,
            question=question,
            answer=result.text,
            citations=citations,
            retrieval_mode=mode,
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cost_usd=cost_usd(result.model, result.input_tokens, result.output_tokens, self.prices),
            retrieval_ms=round(retrieval_ms, 1),
            generation_ms=round(result.latency_ms, 1),
            context=format_context(retrieved),
        )
        self._log(answer, [r.chunk.id for r in retrieved])
        return answer

    def _log(self, answer: Answer, retrieved_ids: list[str]) -> None:
        """Append one JSON line per query: the raw material for monitoring and cost tracking."""
        self.settings.log_dir.mkdir(parents=True, exist_ok=True)
        record = {
            "ts": datetime.now(UTC).isoformat(),
            **answer.model_dump(exclude={"citations", "answer", "context"}),
            "retrieved_ids": retrieved_ids,
            "n_citations": len(answer.citations),
        }
        with open(self.settings.log_dir / "queries.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
