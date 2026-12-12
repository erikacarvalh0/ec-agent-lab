# EC Agent Lab

Reproducible comparison of CLI coding agents (Claude Code and Codex CLI) on real tasks: same commit,
same prompt, hidden acceptance tests, regression suite and a scope check on the diff.

> Work in progress: v1 backlog in the repository issues.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```sh
make install   # Python 3.12 environment from uv.lock
make test      # runner tests
make lint      # ruff check + format check
make tasks     # validate and list the task specs
make up        # docker compose: API on http://localhost:8000/health
```

## Tasks

Each task lives in `tasks/<id>/` and is the only place that knows about its target repository:

- `task.yaml`: `repo`, `base_commit`, `setup` commands, `scope` globs, `grading_files`,
  `acceptance_tests`, `regression_command`, expected totals and timeout.
- `prompt.md`: exactly what the agent receives.
- `grading/`: files copied over the workspace after the agent runs and before the tests.
  Paths mirror the target repository root.

The runner code never names a target. Adding a task for another repository needs only a new
`tasks/<id>/` folder; `make tasks` validates it.

## License

MIT
