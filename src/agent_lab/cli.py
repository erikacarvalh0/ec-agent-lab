"""Command line entry point. `run` and `matrix` arrive in AL-09 and AL-13."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from agent_lab.tasks import DEFAULT_TASKS_DIR, TaskSpecError, list_tasks


def _cmd_tasks(args: argparse.Namespace) -> int:
    try:
        tasks = list_tasks(Path(args.tasks_dir))
    except TaskSpecError as exc:
        print(f"invalid task: {exc}", file=sys.stderr)
        return 1
    for task in tasks:
        print(f"{task.id}\t{task.repo}@{task.base_commit[:7]}\t{task.title}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-lab")
    sub = parser.add_subparsers(dest="command", required=True)
    tasks = sub.add_parser("tasks", help="validate and list the task specs")
    tasks.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR))
    tasks.set_defaults(func=_cmd_tasks)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
