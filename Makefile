.PHONY: install dev test lint

install:
	uv sync

dev:
	uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8081

test:
	uv run pytest

lint:
	uv run ruff check .
