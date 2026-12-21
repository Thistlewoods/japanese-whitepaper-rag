"""PDF extraction with page numbers and header/footer removal."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .text import join_broken_lines, normalize

_PAGE_NUMBER = re.compile(r"^[\s\-−–—・]*\d{1,4}[\s\-−–—・]*$")
_DIGITS = re.compile(r"\d+")


@dataclass
class Page:
    source: str
    page: int  # 1-based
    text: str


def _line_key(line: str) -> str:
    # Running headers often contain the page or chapter number; ignore digits when comparing.
    return _DIGITS.sub("#", line.strip())


def _edge_indices(n: int, edge: int) -> set[int]:
    return set(range(min(edge, n))) | set(range(max(0, n - edge), n))


def remove_repeated_lines(
    pages: list[list[str]], min_ratio: float = 0.5, min_pages: int = 4, edge: int = 2
) -> list[list[str]]:
    """Drop running headers/footers and bare page numbers.

    Only the first/last `edge` lines are candidates, so body lines that match once digits are
    masked (table rows like "12.3%") are kept.
    """
    pages = [[ln for ln in lines if ln.strip()] for lines in pages]
    repeated: set[str] = set()
    if len(pages) >= min_pages:
        counts = Counter(
            key
            for lines in pages
            for key in {_line_key(lines[i]) for i in _edge_indices(len(lines), edge)}
        )
        threshold = max(2, int(len(pages) * min_ratio))
        repeated = {k for k, c in counts.items() if c >= threshold}
    cleaned = []
    for lines in pages:
        edges = _edge_indices(len(lines), edge)
        cleaned.append(
            [
                ln
                for i, ln in enumerate(lines)
                if not _PAGE_NUMBER.match(ln) and not (i in edges and _line_key(ln) in repeated)
            ]
        )
    return cleaned


@dataclass(frozen=True)
class TextLine:
    """One line of a PDF page, with the layout facts the filters need."""

    text: str
    size: float  # font size of the line's largest span, in pt
    bbox: tuple[float, float, float, float]
    horizontal: bool = True


def lines_from_page_dict(page_dict: dict) -> list[TextLine]:
    """Flatten PyMuPDF's get_text("dict") output into TextLines, in reading order."""
    lines = []
    for block in page_dict.get("blocks", []):
        for line in block.get("lines", []):
            spans = [s for s in line.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            dx, dy = line.get("dir", (1.0, 0.0))
            lines.append(
                TextLine(
                    text="".join(s["text"] for s in spans),
                    size=max(s["size"] for s in spans),
                    bbox=tuple(line["bbox"]),
                    horizontal=abs(dy) < 1e-3 and dx > 0,
                )
            )
    return lines


def body_font_size(pages: list[list[TextLine]], min_chars: int = 25) -> float | None:
    """Most common size among long lines, by characters (short chart labels skew a count)."""
    counts: Counter[float] = Counter()
    for lines in pages:
        for ln in lines:
            if ln.horizontal and len(ln.text.strip()) >= min_chars:
                counts[round(ln.size, 1)] += len(ln.text)
    return counts.most_common(1)[0][0] if counts else None


def filter_layout_noise(
    lines: list[TextLine], body_size: float | None, min_size_ratio: float = 0.65
) -> list[TextLine]:
    """Drop layout text seen in 白書 PDFs.

    - Vertical text: margin chapter tabs got spliced into sentences.
    - Text below 0.65x body size: chart labels (~0.6x). Footnotes (~0.69x) hold facts and stay.
    - Text drawn twice at the same position: outlined headings.
    """
    kept, seen = [], set()
    for ln in lines:
        if not ln.horizontal:
            continue
        if body_size and ln.size < body_size * min_size_ratio:
            continue
        key = (ln.text.strip(), tuple(round(v) for v in ln.bbox))
        if key in seen:
            continue
        seen.add(key)
        kept.append(ln)
    return kept


def extract_pages(path: Path) -> list[Page]:
    import pymupdf

    with pymupdf.open(path) as doc:
        layout = [lines_from_page_dict(page.get_text("dict", sort=True)) for page in doc]
    body = body_font_size(layout)
    raw = [
        normalize("\n".join(ln.text for ln in filter_layout_noise(lines, body))).split("\n")
        for lines in layout
    ]
    cleaned = remove_repeated_lines(raw)
    return [
        Page(source=path.name, page=i + 1, text=join_broken_lines("\n".join(lines)))
        for i, lines in enumerate(cleaned)
    ]
