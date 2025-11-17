FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

WORKDIR /app

COPY pyproject.toml README.md ./
RUN uv pip install --system -e ".[dev]"
COPY src/ ./src/

ENTRYPOINT ["python", "-m", "src.main"]
