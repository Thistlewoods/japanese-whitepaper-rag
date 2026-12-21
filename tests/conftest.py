import pytest

from jprag.config import Settings
from jprag.embeddings import HashingEmbedder
from jprag.ingest import build_index
from jprag.llm import EchoLLM
from jprag.pdf import Page
from jprag.pipeline import RAGPipeline

PAGES = [
    Page(
        source="ict_2025.pdf",
        page=1,
        text="我が国のインターネット利用率は2024年に87.0%となった。スマートフォンの保有率は世帯で90%を超えている。",
    ),
    Page(
        source="ict_2025.pdf",
        page=2,
        text="生成AIを業務で利用している企業の割合は増加している。特に大企業での導入が進んでいる。",
    ),
    Page(
        source="ict_2025.pdf",
        page=3,
        text="5G基地局の整備が全国で進められており、人口カバー率は98%に達した。",
    ),
    Page(
        source="energy_2025.pdf",
        page=1,
        text="再生可能エネルギーの導入量は太陽光発電を中心に拡大している。",
    ),
]


@pytest.fixture
def settings(tmp_path):
    return Settings(
        raw_dir=tmp_path / "raw",
        index_dir=tmp_path / "index",
        log_dir=tmp_path / "logs",
        chunk_size=60,
        chunk_overlap=10,
        embedding_model="hashing",
        llm_provider="echo",
        judge_provider="echo",
        top_k=3,
        _env_file=None,
    )


@pytest.fixture
def pipeline(settings):
    embedder = HashingEmbedder()
    build_index(settings, pages=PAGES, embedder=embedder)
    p = RAGPipeline.from_settings(settings, embedder=embedder, llm=EchoLLM())
    yield p
    p.retriever.vectors.close()
