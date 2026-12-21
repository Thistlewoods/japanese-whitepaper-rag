"""Persistent indexes: chunk store (JSONL), BM25 keyword index, and Qdrant vector index."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import numpy as np

from .chunking import Chunk
from .tokenizer import get_tokenizer

CHUNKS_FILE = "chunks.jsonl"
BM25_FILE = "bm25_tokens.json"
META_FILE = "index_meta.json"


def save_chunks(chunks: list[Chunk], index_dir: Path) -> None:
    index_dir.mkdir(parents=True, exist_ok=True)
    with open(index_dir / CHUNKS_FILE, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(c.model_dump_json() + "\n")


def load_chunks(index_dir: Path) -> list[Chunk]:
    path = index_dir / CHUNKS_FILE
    if not path.exists():
        raise FileNotFoundError(f"No index at {index_dir}. Run `jprag ingest` first.")
    with open(path, encoding="utf-8") as f:
        return [Chunk.model_validate_json(line) for line in f if line.strip()]


class BM25Index:
    def __init__(
        self, chunk_ids: list[str], tokens: list[list[str]], sudachi_mode: str = "C"
    ) -> None:
        from rank_bm25 import BM25Okapi

        self.chunk_ids = chunk_ids
        self.tokens = tokens
        self.sudachi_mode = sudachi_mode
        # BM25Okapi divides by corpus size, so guard the empty case
        self._bm25 = BM25Okapi(tokens) if tokens else None

    @classmethod
    def build(cls, chunks: list[Chunk], sudachi_mode: str = "C") -> BM25Index:
        tok = get_tokenizer(sudachi_mode)
        return cls([c.id for c in chunks], [tok.tokenize(c.text) for c in chunks], sudachi_mode)

    def search(self, query: str, limit: int) -> list[tuple[str, float]]:
        if self._bm25 is None:
            return []
        q = get_tokenizer(self.sudachi_mode).tokenize(query)
        if not q:
            return []
        scores = self._bm25.get_scores(q)
        order = np.argsort(scores)[::-1][:limit]
        return [(self.chunk_ids[i], float(scores[i])) for i in order if scores[i] > 0]

    def save(self, index_dir: Path) -> None:
        payload = {"sudachi_mode": self.sudachi_mode, "ids": self.chunk_ids, "tokens": self.tokens}
        (index_dir / BM25_FILE).write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls, index_dir: Path) -> BM25Index:
        payload = json.loads((index_dir / BM25_FILE).read_text(encoding="utf-8"))
        return cls(payload["ids"], payload["tokens"], payload["sudachi_mode"])


def _point_id(chunk_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id))


class VectorIndex:
    def __init__(self, collection: str, index_dir: Path, url: str | None = None) -> None:
        from qdrant_client import QdrantClient

        self.collection = collection
        self.client = QdrantClient(url=url) if url else QdrantClient(path=str(index_dir / "qdrant"))

    def recreate(self, dim: int) -> None:
        from qdrant_client import models

        if self.client.collection_exists(self.collection):
            self.client.delete_collection(self.collection)
        self.client.create_collection(
            self.collection,
            vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE),
        )

    def upsert(self, chunks: list[Chunk], vectors: np.ndarray, batch: int = 256) -> None:
        from qdrant_client import models

        for start in range(0, len(chunks), batch):
            part = chunks[start : start + batch]
            self.client.upsert(
                self.collection,
                points=[
                    models.PointStruct(
                        id=_point_id(c.id),
                        vector=vectors[start + i].tolist(),
                        payload={"chunk_id": c.id, "source": c.source, "page_start": c.page_start},
                    )
                    for i, c in enumerate(part)
                ],
            )

    def search(self, vector: np.ndarray, limit: int) -> list[tuple[str, float]]:
        res = self.client.query_points(self.collection, query=vector.tolist(), limit=limit)
        return [(p.payload["chunk_id"], float(p.score)) for p in res.points]

    def close(self) -> None:
        self.client.close()
