FROM python:3.13-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY src ./src
COPY migrations ./migrations
COPY scripts ./scripts

ENV MIGRATIONS_DIR=/app/migrations
ENV DATABASE_PATH=/data/local.db

EXPOSE 8001
CMD ["uv", "run", "--no-dev", "uvicorn", "main:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8001"]
