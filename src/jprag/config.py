"""Settings, read from environment variables (prefix JPRAG_) or a .env file."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

RetrievalMode = Literal["bm25", "dense", "hybrid", "hybrid-lang"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="JPRAG_", extra="ignore")

    raw_dir: Path = Path("data/raw")
    index_dir: Path = Path("data/index")
    log_dir: Path = Path("data/logs")

    # in characters
    chunk_size: int = 400
    chunk_overlap: int = 80

    sudachi_mode: Literal["A", "B", "C"] = "C"

    embedding_model: str = "cl-nagoya/ruri-v3-130m"
    query_prefix: str = "検索クエリ: "
    document_prefix: str = "検索文書: "
    embedding_device: str | None = None  # None = auto

    # None = embedded on-disk Qdrant
    qdrant_url: str | None = None
    collection: str = "whitepapers"

    retrieval_mode: RetrievalMode = "hybrid-lang"
    top_k: int = 5
    candidate_k: int = 30
    rrf_k: int = 60
    # hybrid-lang (see HybridRetriever.bm25_weight)
    lang_fusion_min_bm25_weight: float = 0.0
    lang_fusion_full_at: float = 0.5

    llm_provider: Literal["anthropic", "openai", "ollama", "echo"] = "anthropic"
    llm_model: str = "claude-haiku-5-5"
    max_output_tokens: int = 1024
    # $/MTok for a model not in pricing.PRICES (set both)
    llm_price_input: float | None = None
    llm_price_output: float | None = None

    # Keep the judge fixed and different from llm_model
    judge_provider: Literal["anthropic", "openai", "ollama", "echo"] = "anthropic"
    judge_model: str = "claude-sonnet-5-5"

    # Ollama truncates silently past num_ctx (8192 = ELYZA-JP-8B's max)
    ollama_url: str = "http://localhost:11434"
    ollama_num_ctx: int = 8192
    ollama_temperature: float = 0.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
