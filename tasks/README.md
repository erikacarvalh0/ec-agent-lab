# EC Agent Lab v1 tasks

The runner is target-agnostic: each `task.yaml` declares the target `repo`, `base_commit`, setup commands, scope and regression command. EC Finance is only the first target.

Each folder has `prompt.md` (what the agent receives), `task.yaml` (metadata for the runner) and `grading/` (files copied over the workspace after the agent runs, before the tests). Paths inside `grading/` mirror the EC Finance repository root.

Validated on Dec 8, 2026 at commit 2b7a982: the acceptance tests fail at the base commit and pass on a throwaway reference solution; the regression suite (`npx vitest run src/lib src/modules`) passes 115 files and 584 tests at the base commit, after `npx prisma generate`.
