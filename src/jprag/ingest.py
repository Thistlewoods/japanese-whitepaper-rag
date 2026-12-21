"""Build all indexes from PDFs in the raw data directory."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from .chunking import Chunk, chunk_pages
from .config import Settings
from .embeddings import Embedder, build_embedder
from .index import META_FILE, BM25Index, VectorIndex, save_chunks
from .pdf import Page, extract_pages

log = logging.getLogger(__name__)


def load_documents(raw_dir: Path) -> list[Page]:
    pdfs = sorted(raw_dir.glob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(f"No PDFs found in {raw_dir}. See README: 'Get the data'.")
    pages: list[Page] = []
    for pdf in pdfs:
        doc_pages = extract_pages(pdf)
        log.info("extracted %s: %d pages", pdf.name, len(doc_pages))
        pages.extend(doc_pages)
    return pages


def build_index(
    settings: Settings, pages: list[Page] | None = None, embedder: Embedder | None = None
) -> list[Chunk]:
    t0 = time.perf_counter()
    pages = pages if pages is not None else load_documents(settings.raw_dir)
    chunks = chunk_pages(pages, settings.chunk_size, settings.chunk_overlap)
    log.info("%d chunks from %d pages", len(chunks), len(pages))

    settings.index_dir.mkdir(parents=True, exist_ok=True)
    save_chunks(chunks, settings.index_dir)

    BM25Index.build(chunks, settings.sudachi_mode).save(settings.index_dir)
    log.info("BM25 index built")

    embedder = embedder or build_embedder(settings)
    vectors = embedder.embed_documents([c.text for c in chunks])
    store = VectorIndex(settings.collection, settings.index_dir, settings.qdrant_url)
    try:
        store.recreate(embedder.dim)
        store.upsert(chunks, vectors)
    finally:
        store.close()
    log.info("vector index built with %s (dim=%d)", embedder.name, embedder.dim)

    meta = {
        "embedding_model": embedder.name,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "sudachi_mode": settings.sudachi_mode,
        "n_pages": len(pages),
        "n_chunks": len(chunks),
        "build_seconds": round(time.perf_counter() - t0, 1),
    }
    (settings.index_dir / META_FILE).write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return chunks
