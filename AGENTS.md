## Agent skills

### Issue tracker

Issues live in GitHub Issues (buildwithAniket/RepoRadar), via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Issue workflow

When asked to implement a GitHub issue:

1. Read it with `gh issue view <N> --comments`, plus its parent issue if it has one. If it is itself a parent spec, list its open child tickets and work on the first unblocked one. If a blocker is still open, stop and say so.
2. Work test-first where the logic can be tested in isolation. For pure moves of DOM or WebGL code, the Playwright suite is the test.
3. Run the full checks below.
4. Do a full code review before committing and fix the real findings. Never skip it silently.
5. Commit, then comment on the issue with the results, tick the acceptance criteria that are verifiably met, and close it. Leave it open and say why if anything failed or was skipped. Run each `gh` command separately, not chained.
6. Report the commit hash, test results, anything not run, and whether the work has been pushed.

### Checks

`ruff`, `black` and `pytest` are installed in `.venv/bin`.

- Python: `ruff check .`, `black --check .`, `pytest`
- UI unit: `node --test 'ui/tests/*.test.mjs'`
- UI e2e: `(cd e2e && npx playwright test)`

## Subagents

- Name the required skills in each subagent's prompt and tell it to invoke them before starting. Each subagent must report which skills it used.
- Before starting the next ticket, the coordinator checks that report and confirms the current ticket is closed.

## Refactoring

After extracting or moving UI code, run the Playwright suite before making further edits.
