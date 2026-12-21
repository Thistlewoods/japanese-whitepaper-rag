.PHONY: install test lint ingest serve eval up down docker-ingest lock ollama-models

install:
	python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check . && ruff format --check .

ingest:
	jprag ingest

serve:
	uvicorn jprag.api:app --reload

eval:
	jprag eval --modes bm25,dense,hybrid,hybrid-lang

up:
	docker compose up -d --build qdrant api

docker-ingest:
	docker compose run --rm --build ingest

lock:
	{ head -2 constraints.txt; pip freeze --exclude-editable | grep -viE '^(jprag|pytest|ruff|iniconfig|pluggy)[=@ ]'; } > constraints.tmp && mv constraints.tmp constraints.txt

down:
	docker compose down

# Two Japanese 8B models, both Q4_K_M (~4.9 GB each)
ollama-models:
	ollama pull hf.co/elyza/Llama-3-ELYZA-JP-8B-GGUF:Q4_K_M
	ollama create elyza-jp-8b -f ollama/elyza-jp-8b.Modelfile
	ollama pull hf.co/mmnga/Llama-3.1-Swallow-8B-Instruct-v0.5-gguf:Q4_K_M
	ollama cp hf.co/mmnga/Llama-3.1-Swallow-8B-Instruct-v0.5-gguf:Q4_K_M swallow-8b
