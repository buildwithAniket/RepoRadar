# Judge eval: h1-r3 on heldout

14 repositories × 10 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T17:00:38+00:00, 67s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 71.4% |
| Accuracy per run | 71%, 71%, 71%, 71%, 71%, 71%, 71%, 71%, 71%, 71% |
| Accuracy on `fit` | 100.0% |
| Accuracy on `maybe` | 40.0% |
| Accuracy on `not-fit` | 75.0% |
| Same verdict every run | 13 of 14 repos |
| Mean agreement with the most common verdict | 98.6% |
| Fit/not-fit swaps | 2 of 140 |
| No verdict | 0 of 140 |
| Claude calls | 140 |
| Input tokens | 280 |
| Cache creation input tokens | 139,959 |
| Cache read input tokens | 525,127 |
| Output tokens | 53,578 |
| List-price cost | $1.15 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 50 | 0 | 0 | 0 |
| **maybe** | 30 | 20 | 0 | 0 |
| **not-fit** | 2 | 8 | 30 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `bitcoin/bitcoin` | not-fit | maybe ×8, fit ×2 | 0% | 80% |
| `beancount/beancount` | maybe | fit ×10 | 0% | 100% |
| `infiniflow/ragflow` | maybe | fit ×10 | 0% | 100% |
| `shiyu-coder/Kronos` | maybe | fit ×10 | 0% | 100% |
| `MadsLorentzen/ai-job-search` | fit | fit ×10 | 100% | 100% |
| `PathOfBuildingCommunity/PathOfBuilding-PoE2` | not-fit | not-fit ×10 | 100% | 100% |
| `astral-sh/uv` | fit | fit ×10 | 100% | 100% |
| `bregman-arie/devops-exercises` | maybe | maybe ×10 | 100% | 100% |
| `ghostfolio/ghostfolio` | fit | fit ×10 | 100% | 100% |
| `homeassistant-ai/ha-mcp` | not-fit | not-fit ×10 | 100% | 100% |
| `immich-app/immich` | not-fit | not-fit ×10 | 100% | 100% |
| `mlabonne/llm-course` | maybe | maybe ×10 | 100% | 100% |
| `moov-io/watchman` | fit | fit ×10 | 100% | 100% |
| `pytest-dev/pytest-xdist` | fit | fit ×10 | 100% | 100% |
