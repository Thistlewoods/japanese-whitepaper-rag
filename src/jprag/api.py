"""HTTP API. Run with: uvicorn jprag.api:app --reload"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from .config import RetrievalMode, get_settings
from .pipeline import Answer, RAGPipeline


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)
    mode: RetrievalMode | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tests can pre-set app.state.pipeline; otherwise load indexes once at startup.
    if getattr(app.state, "pipeline", None) is None:
        app.state.pipeline = RAGPipeline.from_settings(get_settings())
    yield


app = FastAPI(
    title="jprag", description="RAG over Japanese government white papers", lifespan=lifespan
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=Answer)
def ask(body: AskRequest, request: Request) -> Answer:
    pipeline: RAGPipeline = request.app.state.pipeline
    try:
        return pipeline.ask(body.question, top_k=body.top_k, mode=body.mode)
    except Exception as exc:  # provider errors -> 502
        raise HTTPException(status_code=502, detail=f"{type(exc).__name__}: {exc}") from exc
