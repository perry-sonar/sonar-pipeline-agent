FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

WORKDIR /app
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
RUN uv pip install --system -e ".[dev]"
COPY src/ ./src/

ENTRYPOINT ["python", "-m", "src.main"]
