"""Task specs.

The runner knows a target repository only through ``tasks/<id>/task.yaml``.
Nothing in this package may name a specific target: adding a task for another
repository needs only a new ``tasks/<id>/`` folder.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path, PurePosixPath

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

DEFAULT_TASKS_DIR = Path(
    os.environ.get("AGENT_LAB_TASKS_DIR", Path(__file__).resolve().parents[2] / "tasks")
)


class TaskSpecError(ValueError):
    """A task folder or its task.yaml does not follow the spec."""


def _relative_posix(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not value.strip():
        raise ValueError(f"must be a relative path inside the target repository: {value!r}")
    return value


class Expected(BaseModel):
    model_config = ConfigDict(extra="forbid")

    acceptance_total: int = Field(ge=1)
    regression_total: int = Field(ge=0)


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    title: str = Field(min_length=1)
    repo: str = Field(pattern=r"^https://\S+$")
    base_commit: str = Field(pattern=r"^[0-9a-f]{40}$")
    setup: list[str] = Field(default_factory=list)
    scope: list[str] = Field(min_length=1)
    grading_files: list[str] = Field(min_length=1)
    acceptance_tests: list[str] = Field(min_length=1)
    regression_command: str = Field(min_length=1)
    expected: Expected
    timeout_minutes: int = Field(ge=1, le=120)

    # Set by the loader, not read from task.yaml.
    folder: Path = Field(exclude=True)
    prompt: str = Field(exclude=True, min_length=1)

    @field_validator("scope", "grading_files", "acceptance_tests")
    @classmethod
    def _paths_are_relative(cls, values: list[str]) -> list[str]:
        return [_relative_posix(v) for v in values]

    @model_validator(mode="after")
    def _acceptance_tests_are_grading_files(self) -> Task:
        missing = sorted(set(self.acceptance_tests) - set(self.grading_files))
        if missing:
            raise ValueError(f"acceptance_tests not listed in grading_files: {missing}")
        return self

    @property
    def grading_dir(self) -> Path:
        """Files in here mirror the target repository root."""
        return self.folder / "grading"

    @property
    def prompt_sha256(self) -> str:
        return hashlib.sha256(self.prompt.encode("utf-8")).hexdigest()


def load_task(task_id: str, tasks_dir: Path = DEFAULT_TASKS_DIR) -> Task:
    folder = tasks_dir / task_id
    spec_path = folder / "task.yaml"
    prompt_path = folder / "prompt.md"
    for required in (spec_path, prompt_path):
        if not required.is_file():
            raise TaskSpecError(f"{task_id}: missing {required.name}")

    raw = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise TaskSpecError(f"{task_id}: task.yaml must be a mapping")
    try:
        task = Task(**raw, folder=folder, prompt=prompt_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise TaskSpecError(f"{task_id}: {exc}") from exc

    if task.id != folder.name:
        raise TaskSpecError(f"{task_id}: id {task.id!r} does not match folder name")
    absent = [f for f in task.grading_files if not (task.grading_dir / f).is_file()]
    if absent:
        raise TaskSpecError(f"{task_id}: grading files not found under grading/: {absent}")
    return task


def list_tasks(tasks_dir: Path = DEFAULT_TASKS_DIR) -> list[Task]:
    return [
        load_task(child.name, tasks_dir)
        for child in sorted(tasks_dir.iterdir())
        if (child / "task.yaml").is_file()
    ]
