"""Hybrid retrieval: BM25 (Sudachi tokens) + dense vectors, fused with Reciprocal Rank Fusion."""

from __future__ import annotations

import re

from pydantic import BaseModel

from .chunking import Chunk
from .config import RetrievalMode
from .embeddings import Embedder
from .index import BM25Index, VectorIndex


class RetrievedChunk(BaseModel):
    chunk: Chunk
    score: float
    rank: int


_JA_CHAR = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
_LATIN_CHAR = re.compile(r"[A-Za-z\u00c0-\u024f]")


def japanese_ratio(text: str) -> float:
    """Share of the query's letters that are kana or kanji (digits and punctuation ignored).

    "生成AIの利用率は?" -> 7/9 ≈ 0.78; "What share of companies use AI?" -> 0.0.
    """
    ja = len(_JA_CHAR.findall(text))
    latin = len(_LATIN_CHAR.findall(text))
    return ja / (ja + latin) if ja + latin else 1.0


def reciprocal_rank_fusion(
    rankings: list[list[str]], k: int = 60, weights: list[float] | None = None
) -> list[tuple[str, float]]:
    """Weighted RRF: score(d) = sum of w / (k + rank_d).

    Needs no score calibration (BM25 and cosine scales differ). Weights default to 1.
    """
    weights = weights or [1.0] * len(rankings)
    scores: dict[str, float] = {}
    for ranking, w in zip(rankings, weights, strict=True):
        if w <= 0:
            continue
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + w / (k + rank)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


class HybridRetriever:
    def __init__(
        self,
        chunks: list[Chunk],
        bm25: BM25Index,
        vectors: VectorIndex,
        embedder: Embedder,
        candidate_k: int = 30,
        rrf_k: int = 60,
        min_bm25_weight: float = 0.0,
        full_weight_at: float = 0.5,
    ) -> None:
        self.chunks = {c.id: c for c in chunks}
        self.bm25 = bm25
        self.vectors = vectors
        self.embedder = embedder
        self.candidate_k = candidate_k
        self.rrf_k = rrf_k
        self.min_bm25_weight = min_bm25_weight
        self.full_weight_at = full_weight_at

    def bm25_weight(self, query: str) -> float:
        """hybrid-lang's BM25 weight: 1 once the query is at least `full_weight_at` Japanese,
        falling linearly to `min_bm25_weight` for a query with no Japanese at all."""
        floor = self.min_bm25_weight
        scale = (
            min(1.0, japanese_ratio(query) / self.full_weight_at) if self.full_weight_at else 1.0
        )
        return floor + (1.0 - floor) * scale

    def retrieve(
        self, query: str, top_k: int = 5, mode: RetrievalMode = "hybrid"
    ) -> list[RetrievedChunk]:
        if mode == "bm25":
            ranked = self.bm25.search(query, top_k)
        elif mode == "dense":
            ranked = self.vectors.search(self.embedder.embed_query(query), top_k)
        elif mode in ("hybrid", "hybrid-lang"):
            lexical = [cid for cid, _ in self.bm25.search(query, self.candidate_k)]
            dense = [
                cid
                for cid, _ in self.vectors.search(
                    self.embedder.embed_query(query), self.candidate_k
                )
            ]
            weights = [self.bm25_weight(query), 1.0] if mode == "hybrid-lang" else None
            ranked = reciprocal_rank_fusion([lexical, dense], k=self.rrf_k, weights=weights)[:top_k]
        else:
            raise ValueError(f"unknown retrieval mode: {mode}")
        return [
            RetrievedChunk(chunk=self.chunks[cid], score=score, rank=i + 1)
            for i, (cid, score) in enumerate(ranked)
            if cid in self.chunks
        ]
