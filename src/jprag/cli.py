"""Command-line interface: `jprag ingest | ask | eval | draft-questions`."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import typer

from .config import get_settings

app = typer.Typer(add_completion=False, help="RAG over Japanese government white papers.")


@app.callback()
def main(verbose: bool = typer.Option(False, "--verbose", "-v")) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO, format="%(levelname)s %(message)s"
    )
    for noisy in ("httpx", "httpx2", "huggingface_hub"):
        logging.getLogger(noisy).setLevel(logging.DEBUG if verbose else logging.WARNING)


@app.command()
def ingest() -> None:
    """Extract PDFs in data/raw, chunk them, and build BM25 + vector indexes."""
    from .ingest import build_index

    chunks = build_index(get_settings())
    typer.echo(f"Indexed {len(chunks)} chunks.")


@app.command()
def ask(
    question: str,
    mode: str = typer.Option(None, help="bm25 | dense | hybrid"),
    top_k: int = typer.Option(None),
) -> None:
    """Ask a question and print the answer with citations."""
    from .pipeline import RAGPipeline

    answer = RAGPipeline.from_settings(get_settings()).ask(question, top_k=top_k, mode=mode)
    typer.echo(answer.answer)
    typer.echo("")
    for c in answer.citations:
        typer.echo(f"[{c.number}] {c.source} p.{c.page_start}-{c.page_end}")
    cost = f"${answer.cost_usd:.5f}" if answer.cost_usd is not None else "cost unknown"
    typer.echo(
        f"\n({answer.model}, {answer.input_tokens}+{answer.output_tokens} tokens, {cost}, "
        f"retrieval {answer.retrieval_ms:.0f} ms, generation {answer.generation_ms:.0f} ms)"
    )


@app.command("eval")
def evaluate(
    qa: Path = typer.Option(Path("data/eval/qa.jsonl")),
    modes: str = typer.Option("bm25,dense,hybrid,hybrid-lang"),
    k: int = typer.Option(10),
    judge: bool = typer.Option(
        False, help="Also generate answers and score them with an LLM judge"
    ),
    include_unreviewed: bool = typer.Option(False),
    out: Path = typer.Option(Path("data/eval/results.json")),
) -> None:
    """Compare retrieval modes on a QA set (hit@k, MRR); optionally judge answers."""
    from .evaluation import (
        evaluate_retrieval,
        format_table,
        judge_answer,
        load_qa,
        summarize_answers,
    )
    from .llm import build_llm, provider_and_model
    from .pipeline import RAGPipeline
    from .pricing import MeteredLLM, price_table

    settings = get_settings()
    items = [i for i in load_qa(qa) if i.reviewed or include_unreviewed]
    if not items:
        raise typer.BadParameter(
            "No reviewed QA items. Review drafts or pass --include-unreviewed."
        )
    pipeline = RAGPipeline.from_settings(settings)

    mode_list = [m.strip() for m in modes.split(",") if m.strip()]
    results: dict = {
        "n_questions": len(items),
        "retrieval": evaluate_retrieval(pipeline.retriever, items, mode_list, k),
    }
    typer.echo(f"Retrieval on {len(items)} questions:\n")
    typer.echo(format_table(results["retrieval"]))

    if judge:
        if provider_and_model(settings, "judge") == provider_and_model(settings, "answer"):
            typer.echo(
                "\nWARNING: the judge is the answering model, so it is grading its own answers. "
                "Set JPRAG_JUDGE_MODEL to a different, fixed model for results you publish."
            )
        judge_llm = MeteredLLM(build_llm(settings, "judge"), price_table(settings))
        scores, costs, latencies = [], [], []
        for item in items:
            ans = pipeline.ask(item.question)
            costs.append(ans.cost_usd)
            latencies.append(ans.generation_ms)
            scores.append(
                {
                    "id": item.id,
                    "lang": item.lang,
                    "answer": ans.answer,
                    "n_citations": len(ans.citations),
                    "cites_gold": any(
                        c.source == item.source
                        and set(range(c.page_start, c.page_end + 1)) & set(item.pages)
                        for c in ans.citations
                    ),
                    "cost_usd": ans.cost_usd,
                    "generation_ms": ans.generation_ms,
                    **judge_answer(judge_llm, item.question, item.answer, ans.answer, ans.context),
                }
            )
        summary = summarize_answers(
            scores, costs, latencies, pipeline.llm.model, judge_llm.summary()
        )
        results["answers"] = {**summary, "per_item": scores}

        def usd(v: float | None) -> str:
            return f"${v:.5f}" if v is not None else "unknown"

        typer.echo(
            f"\nAnswer accuracy {summary['accuracy']:.3f}, "
            f"faithfulness {summary['faithfulness']:.3f}, "
            f"citation rate {summary['citation_rate']:.3f} "
            f"(cites a gold page {summary['cites_gold_rate']:.3f})\n"
            f"Generation cost {usd(summary['generation_cost_usd'])} "
            f"({usd(summary['cost_per_1k_questions_usd'])} per 1k questions, "
            f"{usd(summary['cost_per_correct_answer_usd'])} per correct answer), "
            f"p50 latency {summary['p50_generation_ms']} ms\n"
            f"Judge cost {usd(summary['judge']['cost_usd'])}"
        )

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    typer.echo(f"\nSaved to {out}")


@app.command("draft-questions")
def draft(
    n: int = typer.Option(50),
    out: Path = typer.Option(Path("data/eval/qa_drafts.jsonl")),
    seed: int = typer.Option(0),
    english: float = typer.Option(0.17, help="Share of questions drafted in English"),
    paraphrase: bool = typer.Option(False, help="Questions must not reuse the passage's wording"),
    skip_covered: Path = typer.Option(
        None, help="QA file whose gold pages to avoid, so new drafts test new pages"
    ),
) -> None:
    """Use the judge model to draft QA pairs from random chunks, for HUMAN REVIEW."""
    from .evaluation import draft_questions, load_qa, uncovered_chunks
    from .index import load_chunks
    from .llm import build_llm
    from .pricing import MeteredLLM, price_table

    settings = get_settings()
    llm = MeteredLLM(build_llm(settings, "judge"), price_table(settings))
    chunks = load_chunks(settings.index_dir)
    if skip_covered:
        chunks = uncovered_chunks(chunks, load_qa(skip_covered))
    items = draft_questions(llm, chunks, n, seed, english_ratio=english, paraphrase=paraphrase)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for item in items:
            f.write(item.model_dump_json() + "\n")
    n_en = sum(i.lang == "en" for i in items)
    typer.echo(
        f"Wrote {len(items)} drafts ({n_en} English) to {out}. Review them, set reviewed=true, save as qa.jsonl."
    )
    usage = llm.summary()
    cost = f"${usage['cost_usd']:.4f}" if usage["cost_usd"] is not None else "unknown"
    typer.echo(f"({usage['calls']} LLM calls, {cost})")


if __name__ == "__main__":
    app()
