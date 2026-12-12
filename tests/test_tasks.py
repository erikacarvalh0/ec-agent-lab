import re
import shutil
from pathlib import Path

import pytest

from agent_lab.cli import main
from agent_lab.tasks import DEFAULT_TASKS_DIR, TaskSpecError, list_tasks, load_task

SRC_DIR = Path(__file__).resolve().parents[1] / "src"


@pytest.fixture
def tasks_copy(tmp_path: Path) -> Path:
    target = tmp_path / "tasks"
    shutil.copytree(DEFAULT_TASKS_DIR, target)
    return target


def test_repository_ships_both_v1_tasks() -> None:
    assert [t.id for t in list_tasks()] == ["t1", "t2"]


@pytest.mark.parametrize("task_id", ["t1", "t2"])
def test_task_declares_its_whole_target(task_id: str) -> None:
    task = load_task(task_id)
    assert task.repo.startswith("https://")
    assert re.fullmatch(r"[0-9a-f]{40}", task.base_commit)
    assert task.setup
    assert task.regression_command
    assert set(task.acceptance_tests) <= set(task.grading_files)
    for path in task.grading_files:
        assert (task.grading_dir / path).is_file()
    assert len(task.prompt_sha256) == 64


def test_grading_paths_mirror_target_root() -> None:
    t1 = load_task("t1")
    assert t1.grading_files == ["src/modules/goals/projection-return.acceptance.test.ts"]
    t2 = load_task("t2")
    assert "src/lib/money.test.ts" in t2.grading_files


def test_runner_code_never_names_a_target() -> None:
    targets = {load_task(t.id).repo.rstrip("/").rsplit("/", 1)[-1].lower() for t in list_tasks()}
    targets |= {name.replace("-", " ") for name in targets}
    for source in SRC_DIR.rglob("*.py"):
        text = source.read_text(encoding="utf-8").lower()
        for name in targets:
            assert name not in text, f"{source} names target {name!r}"


def test_new_task_needs_only_a_folder(tasks_copy: Path) -> None:
    new = tasks_copy / "t3"
    shutil.copytree(tasks_copy / "t1", new)
    spec = (new / "task.yaml").read_text()
    spec = spec.replace("id: t1", "id: t3").replace(
        "https://github.com/erikacarvalh0/ec-finance", "https://example.com/other/repo.git"
    )
    (new / "task.yaml").write_text(spec)
    task = load_task("t3", tasks_copy)
    assert task.repo == "https://example.com/other/repo.git"
    assert [t.id for t in list_tasks(tasks_copy)] == ["t1", "t2", "t3"]


def test_rejects_id_that_differs_from_folder(tasks_copy: Path) -> None:
    shutil.move(tasks_copy / "t1", tasks_copy / "renamed")
    with pytest.raises(TaskSpecError, match="does not match folder"):
        load_task("renamed", tasks_copy)


def test_rejects_missing_grading_file(tasks_copy: Path) -> None:
    (tasks_copy / "t2" / "grading" / "src" / "lib" / "money.test.ts").unlink()
    with pytest.raises(TaskSpecError, match="grading files not found"):
        load_task("t2", tasks_copy)


def test_rejects_acceptance_test_outside_grading_files(tasks_copy: Path) -> None:
    spec = tasks_copy / "t1" / "task.yaml"
    spec.write_text(
        spec.read_text().replace(
            "acceptance_tests:\n  - src/modules/goals/projection-return.acceptance.test.ts",
            "acceptance_tests:\n  - src/other.acceptance.test.ts",
        )
    )
    with pytest.raises(TaskSpecError, match="not listed in grading_files"):
        load_task("t1", tasks_copy)


@pytest.mark.parametrize("bad", ["/etc/passwd", "../outside.ts"])
def test_rejects_paths_outside_target(tasks_copy: Path, bad: str) -> None:
    spec = tasks_copy / "t1" / "task.yaml"
    spec.write_text(spec.read_text().replace("  - src/modules/goals/projection.ts", f"  - {bad}"))
    with pytest.raises(TaskSpecError, match="relative path"):
        load_task("t1", tasks_copy)


def test_rejects_unknown_fields(tasks_copy: Path) -> None:
    spec = tasks_copy / "t1" / "task.yaml"
    spec.write_text(spec.read_text() + "surprise: true\n")
    with pytest.raises(TaskSpecError):
        load_task("t1", tasks_copy)


def test_cli_lists_tasks(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["tasks"]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("t1\t")
