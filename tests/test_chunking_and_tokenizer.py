import pytest

from jprag.chunking import chunk_pages
from jprag.pdf import Page
from jprag.tokenizer import get_tokenizer


def test_chunks_respect_size_and_track_pages():
    pages = [Page("a.pdf", 1, "一文目です。" * 5), Page("a.pdf", 2, "二ページ目の文です。" * 5)]
    chunks = chunk_pages(pages, chunk_size=40, overlap=10)
    assert all(len(c.text) <= 40 for c in chunks)
    assert chunks[0].page_start == 1
    assert chunks[-1].page_end == 2
    assert any(c.page_start == 1 and c.page_end == 2 for c in chunks), (
        "a chunk should span the page break"
    )


def test_overlap_carries_sentences():
    pages = [Page("a.pdf", 1, "あいうえお。かきくけこ。さしすせそ。たちつてと。")]
    chunks = chunk_pages(pages, chunk_size=12, overlap=6)
    assert chunks[1].text.startswith("かきくけこ。")


def test_long_sentence_is_hard_split():
    chunks = chunk_pages([Page("a.pdf", 1, "長" * 100)], chunk_size=30, overlap=5)
    assert all(len(c.text) <= 30 for c in chunks)
    assert "".join(c.text for c in chunks).count("長") >= 100


def test_documents_are_chunked_separately():
    chunks = chunk_pages(
        [Page("a.pdf", 1, "文A。"), Page("b.pdf", 1, "文B。")], chunk_size=100, overlap=10
    )
    assert {c.source for c in chunks} == {"a.pdf", "b.pdf"}
    assert len(chunks) == 2


def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_pages([], chunk_size=10, overlap=10)


def test_sudachi_drops_particles_and_normalises():
    tokens = get_tokenizer("C").tokenize("生成AIを業務で利用している企業")
    assert "を" not in tokens and "で" not in tokens
    assert "企業" in tokens
    assert any("利用" in t for t in tokens)
