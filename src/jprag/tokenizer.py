"""BM25 tokens via SudachiPy: normalised forms (附属→付属), minus particles and punctuation."""

from __future__ import annotations

from functools import lru_cache

_DROP_POS = {"助詞", "助動詞", "補助記号", "空白", "記号"}


class JapaneseTokenizer:
    def __init__(self, mode: str = "C") -> None:
        from sudachipy import Dictionary, SplitMode

        self._mode = {"A": SplitMode.A, "B": SplitMode.B, "C": SplitMode.C}[mode]
        dictionary = Dictionary(dict="core")
        # SudachiPy >=0.7 prefers .tokenizer(); older versions only have .create()
        factory = getattr(dictionary, "tokenizer", None) or dictionary.create
        self._tokenizer = factory(mode=self._mode)

    def tokenize(self, text: str) -> list[str]:
        tokens = []
        for m in self._tokenizer.tokenize(text):
            if m.part_of_speech()[0] in _DROP_POS:
                continue
            form = m.normalized_form().lower()
            if form.strip():
                tokens.append(form)
        return tokens


@lru_cache(maxsize=4)
def get_tokenizer(mode: str = "C") -> JapaneseTokenizer:
    return JapaneseTokenizer(mode)
