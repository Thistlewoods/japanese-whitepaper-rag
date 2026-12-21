FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/models

WORKDIR /app

# CPU-only torch: ~2 GB smaller than the CUDA build
COPY constraints.txt ./
RUN pip install --index-url https://download.pytorch.org/whl/cpu \
    "torch==$(grep '^torch==' constraints.txt | cut -d= -f3)"

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --root-user-action=ignore -c constraints.txt .

RUN useradd --create-home app && mkdir -p /app/data /models && chown -R app /app /models
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "jprag.api:app", "--host", "0.0.0.0", "--port", "8000"]
