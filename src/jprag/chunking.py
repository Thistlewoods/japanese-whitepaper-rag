"""Sentence-aware chunking that keeps track of the pages each chunk spans."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable

from pydantic import BaseModel

from .pdf import Page
from .text import split_sentences


class Chunk(BaseModel):
    id: str
    source: str
    page_start: int
    page_end: int
    text: str

    def overlaps(self, source: str, pages: Iterable[int]) -> bool:
        return self.source == source and any(self.page_start <= p <= self.page_end for p in pages)


def _chunk_id(source: str, index: int, text: str) -> str:
    digest = hashlib.sha1(f"{source}:{index}:{text}".encode()).hexdigest()[:12]
    return f"{source}#{index}-{digest}"


def _hard_split(sentence: str, size: int) -> list[str]:
    return [sentence[i : i + size] for i in range(0, len(sentence), size)]


def chunk_pages(pages: list[Page], chunk_size: int = 400, overlap: int = 80) -> list[Chunk]:
    """Pack sentences into ~chunk_size-character chunks, carrying ~overlap characters forward.

    Chunks may cross pages; page_start/page_end record the span.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    by_source: dict[str, list[tuple[str, int]]] = {}
    for page in pages:
        units = by_source.setdefault(page.source, [])
        for sent in split_sentences(page.text):
            for piece in _hard_split(sent, chunk_size) if len(sent) > chunk_size else [sent]:
                units.append((piece, page.page))

    chunks: list[Chunk] = []
    for source, units in by_source.items():
        window: list[tuple[str, int]] = []
        length = 0
        for sent, page_no in units:
            if window and length + len(sent) > chunk_size:
                chunks.append(_make_chunk(source, len(chunks), window))
                # keep trailing sentences as overlap
                carried: list[tuple[str, int]] = []
                carried_len = 0
                for s, p in reversed(window):
                    if carried_len + len(s) > overlap:
                        break
                    carried.insert(0, (s, p))
                    carried_len += len(s)
                window, length = carried, carried_len
            window.append((sent, page_no))
            length += len(sent)
        if window:
            chunks.append(_make_chunk(source, len(chunks), window))
    return chunks


def _make_chunk(source: str, index: int, window: list[tuple[str, int]]) -> Chunk:
    text = "".join(s for s, _ in window)
    return Chunk(
        id=_chunk_id(source, index, text),
        source=source,
        page_start=min(p for _, p in window),
        page_end=max(p for _, p in window),
        text=text,
    )
