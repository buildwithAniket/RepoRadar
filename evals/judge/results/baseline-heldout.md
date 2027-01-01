# Judge eval: baseline on heldout

14 repositories × 10 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T17:00:35+00:00, 64s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 69.3% |
| Accuracy per run | 71%, 64%, 71%, 71%, 71%, 71%, 71%, 64%, 71%, 64% |
| Accuracy on `fit` | 100.0% |
| Accuracy on `maybe` | 40.0% |
| Accuracy on `not-fit` | 67.5% |
| Same verdict every run | 13 of 14 repos |
| Mean agreement with the most common verdict | 97.9% |
| Fit/not-fit swaps | 0 of 140 |
| No verdict | 0 of 140 |
| Claude calls | 140 |
| Input tokens | 280 |
| Cache creation input tokens | 136,095 |
| Cache read input tokens | 490,477 |
| Output tokens | 51,203 |
| List-price cost | $1.11 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 50 | 0 | 0 | 0 |
| **maybe** | 30 | 20 | 0 | 0 |
| **not-fit** | 0 | 13 | 27 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `beancount/beancount` | maybe | fit ×10 | 0% | 100% |
| `bitcoin/bitcoin` | not-fit | maybe ×10 | 0% | 100% |
| `infiniflow/ragflow` | maybe | fit ×10 | 0% | 100% |
| `shiyu-coder/Kronos` | maybe | fit ×10 | 0% | 100% |
| `homeassistant-ai/ha-mcp` | not-fit | not-fit ×7, maybe ×3 | 70% | 70% |
| `MadsLorentzen/ai-job-search` | fit | fit ×10 | 100% | 100% |
| `PathOfBuildingCommunity/PathOfBuilding-PoE2` | not-fit | not-fit ×10 | 100% | 100% |
| `astral-sh/uv` | fit | fit ×10 | 100% | 100% |
| `bregman-arie/devops-exercises` | maybe | maybe ×10 | 100% | 100% |
| `ghostfolio/ghostfolio` | fit | fit ×10 | 100% | 100% |
| `immich-app/immich` | not-fit | not-fit ×10 | 100% | 100% |
| `mlabonne/llm-course` | maybe | maybe ×10 | 100% | 100% |
| `moov-io/watchman` | fit | fit ×10 | 100% | 100% |
| `pytest-dev/pytest-xdist` | fit | fit ×10 | 100% | 100% |
