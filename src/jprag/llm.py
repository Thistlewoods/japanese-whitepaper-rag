"""LLM providers behind one interface; every call reports token usage and latency."""

from __future__ import annotations

import logging
import time
from typing import Literal, Protocol

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class LLMResult(BaseModel):
    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0


class LLM(Protocol):
    model: str

    def generate(self, system: str, user: str) -> LLMResult: ...


class AnthropicLLM:
    def __init__(self, model: str, max_tokens: int = 1024) -> None:
        import anthropic

        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> LLMResult:
        t0 = time.perf_counter()
        resp = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = "".join(block.text for block in resp.content if block.type == "text")
        return LLMResult(
            text=text,
            model=self.model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
            latency_ms=(time.perf_counter() - t0) * 1000,
        )


class OpenAILLM:
    def __init__(self, model: str, max_tokens: int = 1024) -> None:
        import openai

        self.client = openai.OpenAI()
        self.model = model
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> LLMResult:
        t0 = time.perf_counter()
        resp = self.client.chat.completions.create(
            model=self.model,
            max_completion_tokens=self.max_tokens,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        usage = resp.usage
        return LLMResult(
            text=resp.choices[0].message.content or "",
            model=self.model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            latency_ms=(time.perf_counter() - t0) * 1000,
        )


class OllamaLLM:
    """A model served by Ollama's native /api/chat, which takes num_ctx per request."""

    def __init__(
        self,
        model: str,
        max_tokens: int = 1024,
        base_url: str = "http://localhost:11434",
        num_ctx: int = 8192,
        temperature: float = 0.0,
        timeout_s: float = 600.0,
    ) -> None:
        import httpx

        self.client = httpx.Client(base_url=base_url, timeout=timeout_s)
        self.model = model
        self.max_tokens = max_tokens
        self.num_ctx = num_ctx
        self.temperature = temperature

    def generate(self, system: str, user: str) -> LLMResult:
        t0 = time.perf_counter()
        resp = self.client.post(
            "/api/chat",
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "stream": False,
                "options": {
                    "num_ctx": self.num_ctx,
                    "num_predict": self.max_tokens,
                    "temperature": self.temperature,
                },
            },
        )
        resp.raise_for_status()
        return self.parse(resp.json(), (time.perf_counter() - t0) * 1000)

    def parse(self, data: dict, latency_ms: float) -> LLMResult:
        input_tokens = data.get("prompt_eval_count", 0)
        if input_tokens >= self.num_ctx - self.max_tokens:
            logger.warning(
                "%s: prompt of %d tokens is near num_ctx=%d; Ollama may have truncated it",
                self.model,
                input_tokens,
                self.num_ctx,
            )
        return LLMResult(
            text=data.get("message", {}).get("content", ""),
            model=self.model,
            input_tokens=input_tokens,
            output_tokens=data.get("eval_count", 0),
            latency_ms=latency_ms,
        )


class EchoLLM:
    """Offline stand-in: returns the first context passage. For tests and wiring checks."""

    model = "echo"

    def generate(self, system: str, user: str) -> LLMResult:
        marker = "[1]"
        start = user.find(marker)
        if start < 0:
            return LLMResult(text="資料内に該当する情報が見つかりませんでした。", model=self.model)
        body = user[start:].split("</context>")[0].split("\n\n")[0].strip()
        return LLMResult(text=body, model=self.model)


Role = Literal["answer", "judge"]


def provider_and_model(settings, role: Role = "answer") -> tuple[str, str]:
    if role == "judge":
        return settings.judge_provider, settings.judge_model
    return settings.llm_provider, settings.llm_model


def build_llm(settings, role: Role = "answer") -> LLM:
    """The answering model (JPRAG_LLM_*) or the judge (JPRAG_JUDGE_*)."""
    provider, model = provider_and_model(settings, role)
    if provider == "anthropic":
        return AnthropicLLM(model, settings.max_output_tokens)
    if provider == "openai":
        return OpenAILLM(model, settings.max_output_tokens)
    if provider == "ollama":
        return OllamaLLM(
            model,
            settings.max_output_tokens,
            base_url=settings.ollama_url,
            num_ctx=settings.ollama_num_ctx,
            temperature=settings.ollama_temperature,
        )
    return EchoLLM()
