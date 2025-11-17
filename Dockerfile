FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY tests/ ./tests/

RUN uv pip install --system -e ".[dev]"

ENTRYPOINT ["python", "-m", "src.main"]
