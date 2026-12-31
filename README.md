# RepoRadar

**Autonomous GitHub scouting with deterministic pre-filtering, LLM-as-judge, and an A24-inspired 3D WebGL vinyl record archive.**

[![CI](https://github.com/buildwithAniket/RepoRadar/actions/workflows/ci.yml/badge.svg)](https://github.com/buildwithAniket/RepoRadar/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![Three.js](https://img.shields.io/badge/three.js-r128-000000?logo=threedotjs&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**[🚀 Live Interactive 3D Experience](https://buildwithaniket.github.io/RepoRadar/)** &nbsp;·&nbsp; **[📑 System flow](#system-flow)**

[![RepoRadar archive: each judged repository is a vinyl disc; the panel beside it shows the LLM verdict, the reasoning and a use-case suggestion](docs/assets/hero-desktop.jpg)](https://buildwithaniket.github.io/RepoRadar/)

<sub>Edition 2026-12-25: 9 repositories judged. The panel shows the verdict, the reasoning and a suggested use case; the filmstrip at the bottom is the daily archive.</sub>

---

## The engineering problem

**Signal-to-noise.** GitHub Trending is a popularity feed, not a relevance feed. The same repositories trend for days, hype cycles crowd out useful tools, and nothing on the page knows what *you* care about.

**LLM cost.** Throwing an LLM at the whole feed every day fixes relevance but pays for it on every run: the same repositories are re-judged daily, context windows fill with unchanged metadata, and a failed API call either blocks the run or, worse, gets silently papered over.

RepoRadar's answer is to make the LLM the *last* resort: a deterministic engine decides **whether** a repository deserves judgment, and the model only decides **what** it thinks.

## Architecture: a deterministic filter, two LLM steps, and a presentation layer

### Stage 1 — Deterministic diff engine (zero LLM calls)
Every trending repository is compared against a persistent state store (`seen-repos.json`). A repository is sent to the judge only if one of these rules fires ([`src/diff_engine.py`](src/diff_engine.py)):

| Rule | Trigger |
| :--- | :--- |
| `new` | Never seen before |
| `resurfaced` | Stars **≥ 2×** the count at last check, or a **new release** since then |
| `profile-changed` | Previously judged `maybe` / `not-fit`, and `profile.md` has changed since |

Everything else is skipped. The latest release of each trending repository is looked up through the GitHub API, using the workflow token for a higher rate limit.

**Measured on the 99 daily reports in [`reports/`](reports/), as of 25 December 2026:** 1,383 trending repositories scanned, **934 (68%) skipped deterministically**, 449 judged. **16 days needed no LLM call at all.** A repository is judged once, then again only when a rule fires or its last verdict is more than 90 days old.

### Stage 2 — LLM-as-judge
Each surviving candidate is evaluated **in its own request**, so repositories cannot influence each other's verdicts, against the scouting taxonomy in [`profile.md`](profile.md) ([`src/judge.py`](src/judge.py)):

- **Evidence:** the judge reads the repository's metadata and the first 4,000 characters of its README, because a one-line description is often too vague to judge.
- **Order of reasoning:** Claude states what the repository does for its users, ignoring packaging such as "agent skill"; picks the profile focus area that serves, if any; then gives a verdict of `fit`, `maybe` or `not-fit`. Every `maybe` must name a specific doubt.
- The answer format is enforced with a JSON Schema, and a `fit` or `maybe` that names no focus area is rejected. Up to four requests run at a time.
- Runs headless Claude Code (`claude -p`, [`src/claude_cli.py`](src/claude_cli.py)) on a Claude subscription, with all tools disabled because repository text is untrusted. Model, attempts and timeout live in [`config.yaml`](config.yaml) (`claude`).
- **Never fabricates a verdict:** a repository whose README download or request fails twice, or that is not reached within 12 minutes, is named in the report as not judged, and is judged the next time it trends. If none can be judged, the run fails with a `RuntimeError`.

### Stage 3 — Use-case suggestions
`ideate` asks Claude for up to two concrete use cases for each `fit` or `maybe` repository, one call per repository ([`src/ideate.py`](src/ideate.py)). Code then checks every suggestion: its evidence must be an exact README quote, its first step must name a command, file or API from the README, and its focus must be one of the profile's labels. Anything that fails is dropped. This step is best-effort, so a failure never blocks the digest.

### Stage 4 — Sync and presentation
`finalize` merges verdicts into state, prunes entries **last judged more than 90 days ago** (configurable in [`config.yaml`](config.yaml)), renders `reports/YYYY-MM-DD.md`, emails the digest, rebuilds the UI bundle, and commits the result. The UI bundle ([`src/build_ui_data.py`](src/build_ui_data.py)) joins every markdown report with state metadata into `ui/data/digests.js`, which the static WebGL archive reads directly. No server, no API.

## System flow

```mermaid
flowchart LR
    A[GitHub Trending<br/>scraper.py] --> B{Diff engine<br/>diff_engine.py}
    S[(seen-repos.json)] --> B
    P[profile.md] --> B
    B -- skip<br/>no LLM call --> R
    B -- new / resurfaced /<br/>profile-changed --> C[.needs_evaluation.json]
    C --> D[LLM judge<br/>headless Claude Code]
    D --> E[verdicts.json]
    E -- fit / maybe --> U[Use-case suggestions<br/>headless Claude Code]
    U --> V[use_cases.json]
    V --> F
    E --> F[finalize<br/>merge + 90-day prune]
    F --> S
    F --> R[reports/YYYY-MM-DD.md]
    F --> M[Email digest]
    R --> G[build_ui_data.py]
    S --> G
    G --> H[ui/data/digests.js]
    H --> I[3D vinyl archive<br/>Three.js + GSAP]
    I --> J[GitHub Pages]
```

## Key technical decisions

- **Deterministic first.** Scraping, diffing, and state are pure mechanics with no model in the loop, so they're unit-testable and rate-limit safe. The LLM only receives what the rules could not decide, and its output never silently replaces a failed call.
- **One judgment call per new or changed repository,** plus one suggestion call per `fit` or `maybe` repository. Cost scales with *change*, not with the size of the trending page. A quiet day costs nothing.
- **State hygiene.** Entries expire 90 days after their last verdict, which keeps `seen-repos.json` bounded. An expired repository counts as new the next time it trends.
- **Static, hardware-accelerated UI.** Each judged repository is a vinyl disc rendered with Three.js: canvas-generated groove and label textures, `MeshPhysicalMaterial` discs, `THREE.Raycaster` picking, and `polygonOffset` on the label and groove layers to prevent coplanar Z-fighting. GSAP drives the transitions. The UI supports light and dark themes and respects `prefers-reduced-motion`. See [`ui/README.md`](ui/README.md).
- **Tests that don't rot.** The suite asserts invariants (every report is discovered, repo counts match the markdown source, the Node-loaded bundle mirrors the Python build) rather than today's data. Adding a report never breaks the Python or UI unit tests, and tests never write into the working tree.

## Quickstart

Needs Python 3.9+ and Node 22 (the Python suite also runs Node).

```bash
git clone https://github.com/buildwithAniket/RepoRadar.git && cd RepoRadar
python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
pytest                                   # Python suite
node --test 'ui/tests/*.test.mjs'        # UI unit tests
(cd e2e && npm ci && npx playwright install chromium && npx playwright test)  # UI e2e
```

**View the archive locally**

```bash
python src/build_ui_data.py              # regenerate ui/data/digests.js from reports/
python -m http.server 8000 --directory ui  # then open http://localhost:8000
```

The UI uses native ES modules, so it must be served over HTTP; opening `ui/index.html` from `file://` will not load.

**Run the pipeline**

```bash
npm install -g @anthropic-ai/claude-code # then log in with `claude`, or set CLAUDE_CODE_OAUTH_TOKEN in .env
cp .env.example .env
python src/scan.py prepare               # scrape + diff → .needs_evaluation.json
python src/scan.py judge                 # LLM verdicts → verdicts.json
python src/scan.py ideate                # use-case suggestions → use_cases.json
python src/scan.py finalize --dry-run    # report + state + UI bundle, no email/commit
```

`prepare` works without a GitHub token; export `GITHUB_TOKEN` in your shell for a higher rate limit. `finalize` writes that day's report, so running it again on the same day replaces the earlier one.

**Check the judge**

```bash
python src/check_judge.py                # compare live verdicts with tests/judge_answer_key.yaml
```

Run this after changing the judge prompt, the Claude model or `profile.md`. It calls Claude once per repository in the answer key, so CI does not run it.

## Automation

| Workflow | Trigger | What it does |
| :--- | :--- | :--- |
| [`ci.yml`](.github/workflows/ci.yml) | push / PR to `main` | Ruff + Black, pytest with coverage on Python 3.9–3.12, bundle build, UI unit tests |
| [`e2e.yml`](.github/workflows/e2e.yml) | push / PR touching `ui/` or `e2e/` | Playwright suite (never blocks a deploy) |
| [`deploy-pages.yml`](.github/workflows/deploy-pages.yml) | changes to `ui/`, `reports/`, state or the bundle builder; called by the daily run | Regenerates the bundle and deploys the archive to GitHub Pages |
| [`daily-radar.yml`](.github/workflows/daily-radar.yml) | cron `17 2 * * *` (UTC) | `prepare → judge → ideate → finalize`, commits the new edition, redeploys Pages |

The daily workflow is inert until you set the repository variable `RADAR_ENABLED=true` and add the `CLAUDE_CODE_OAUTH_TOKEN` secret, generated with `claude setup-token` (plus `GMAIL_USER` / `GMAIL_APP_PASSWORD` for email).

## Repository layout

```
src/        pipeline: scan.py (entry point), scraper, GitHub API, diff engine, state,
            Claude CLI wrapper, judge, judge check, ideate, report, mailer, UI bundle builder
tests/      pytest suite (unit, adversarial, and finalize integration tests)
ui/         static WebGL archive: index.html, css/ and js/ per-feature modules (no build step),
            vendored Three.js + GSAP in lib/, generated data/, Node unit tests in tests/
e2e/        Playwright suite for the UI (serves ui/ over HTTP)
reports/    one markdown report per day
.github/    workflows: tests, Pages deploy and the daily run
docs/       product definition, ADRs, and notes for coding agents

profile.md        what the judge scores repositories against
config.yaml       Claude model and retries, scraper and state settings
seen-repos.json   state: every repository judged in the last 90 days
GLOSSARY.md       the vocabulary used across code and docs
```

## License

[MIT](LICENSE)
