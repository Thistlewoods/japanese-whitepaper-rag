"""Token counts to USD (list prices per million tokens; see PRICES_AS_OF).

Unknown models cost None, not 0, so a missing entry never looks free.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

PRICES_AS_OF = "2026-11-03"


@dataclass(frozen=True)
class Price:
    input_per_mtok: float
    output_per_mtok: float
    # Long-prompt surcharge: the whole request is repriced past the threshold
    long_threshold: int | None = None
    long_input_per_mtok: float | None = None
    long_output_per_mtok: float | None = None


PRICES: dict[str, Price] = {
    # Anthropic first-party API
    "claude-haiku-5-5": Price(0.10, 0.50, 100_000, 0.50, 2.50),
    "claude-sonnet-5-5": Price(2.00, 10.00),
    "claude-opus-5-5": Price(4.00, 20.00),
    "claude-fable-5-2": Price(8.00, 40.00),
    # Offline stub used in tests and wiring checks
    "echo": Price(0.0, 0.0),
}


def cost_usd(
    model: str,
    input_tokens: int,
    output_tokens: int,
    prices: Mapping[str, Price] | None = None,
) -> float | None:
    """Cost of one call in USD, or None if the model has no known price."""
    price = (prices if prices is not None else PRICES).get(model)
    if price is None:
        return None
    in_rate, out_rate = price.input_per_mtok, price.output_per_mtok
    if price.long_threshold is not None and input_tokens > price.long_threshold:
        in_rate = price.long_input_per_mtok if price.long_input_per_mtok is not None else in_rate
        out_rate = (
            price.long_output_per_mtok if price.long_output_per_mtok is not None else out_rate
        )
    return (input_tokens * in_rate + output_tokens * out_rate) / 1_000_000


def price_table(settings) -> dict[str, Price]:
    """PRICES plus $0 for Ollama models and the JPRAG_LLM_PRICE_* override, if set."""
    table = dict(PRICES)
    if settings.llm_provider == "ollama":
        table[settings.llm_model] = Price(0.0, 0.0)
    if settings.judge_provider == "ollama":
        table[settings.judge_model] = Price(0.0, 0.0)
    if settings.llm_price_input is not None and settings.llm_price_output is not None:
        table[settings.llm_model] = Price(settings.llm_price_input, settings.llm_price_output)
    return table


class MeteredLLM:
    """Wraps an LLM and adds up tokens, latency and cost across calls (judge, drafting)."""

    def __init__(self, llm, prices: Mapping[str, Price] | None = None) -> None:
        self.llm = llm
        self.model = llm.model
        self.prices = prices
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.latency_ms = 0.0
        self.cost: float | None = 0.0

    def generate(self, system: str, user: str):
        result = self.llm.generate(system, user)
        self.calls += 1
        self.input_tokens += result.input_tokens
        self.output_tokens += result.output_tokens
        self.latency_ms += result.latency_ms
        c = cost_usd(result.model, result.input_tokens, result.output_tokens, self.prices)
        self.cost = None if c is None or self.cost is None else self.cost + c
        return result

    def summary(self) -> dict:
        return {
            "model": self.model,
            "calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cost_usd": round(self.cost, 6) if self.cost is not None else None,
        }
