.PHONY: install lint format test tasks api up down

install:
	uv sync --locked

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest

tasks:
	uv run agent-lab tasks

api:
	uv run uvicorn agent_lab.api:app --reload --port 8000

up:
	docker compose up --build

down:
	docker compose down
