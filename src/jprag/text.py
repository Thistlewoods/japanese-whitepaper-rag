"""Japanese text normalisation and sentence segmentation."""

from __future__ import annotations

import re
import unicodedata

SENTENCE_END = "。!?"  # after NFKC, ！？ become !?
CLOSING = "」』)]〉》】"
_SPACES = re.compile(r"[ \t　]+")


def normalize(text: str) -> str:
    """NFKC-normalise and collapse whitespace, keeping newlines."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_SPACES.sub(" ", line).strip() for line in text.split("\n")]
    return "\n".join(lines)


def _is_latin_or_digit(ch: str) -> bool:
    return ch.isascii() and ch.isalnum()


def join_broken_lines(text: str) -> str:
    """Join lines that were wrapped mid-sentence by the PDF layout.

    A blank line or a line ending in sentence-final punctuation is treated as a real break.
    """
    paragraphs: list[str] = []
    buf = ""
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            if buf:
                paragraphs.append(buf)
                buf = ""
            continue
        if not buf:
            buf = line
        elif buf[-1] in SENTENCE_END or (
            buf[-1] in CLOSING and len(buf) > 1 and buf[-2] in SENTENCE_END
        ):
            paragraphs.append(buf)
            buf = line
        else:
            sep = " " if _is_latin_or_digit(buf[-1]) and _is_latin_or_digit(line[0]) else ""
            buf += sep + line
    if buf:
        paragraphs.append(buf)
    return "\n".join(paragraphs)


def split_sentences(text: str) -> list[str]:
    """Split Japanese text into sentences.

    Splits after 。!? and after newlines, but keeps a closing bracket that directly follows the
    terminator with its sentence (「…です。」 stays one sentence).
    """
    sentences: list[str] = []
    buf: list[str] = []
    n = len(text)
    for i, ch in enumerate(text):
        if ch == "\n":
            if buf:
                sentences.append("".join(buf).strip())
                buf = []
            continue
        buf.append(ch)
        nxt = text[i + 1] if i + 1 < n else ""
        if ch in SENTENCE_END and nxt not in CLOSING and nxt not in SENTENCE_END:
            sentences.append("".join(buf).strip())
            buf = []
        elif ch in CLOSING and len(buf) > 1 and buf[-2] in SENTENCE_END:
            sentences.append("".join(buf).strip())
            buf = []
    if buf:
        sentences.append("".join(buf).strip())
    return [s for s in sentences if s]
