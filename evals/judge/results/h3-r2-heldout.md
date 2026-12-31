# Judge eval: h3-r2 on heldout

14 repositories × 10 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T17:00:38+00:00, 67s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 74.3% |
| Accuracy per run | 71%, 71%, 86%, 71%, 71%, 64%, 86%, 79%, 71%, 71% |
| Accuracy on `fit` | 98.0% |
| Accuracy on `maybe` | 50.0% |
| Accuracy on `not-fit` | 75.0% |
| Same verdict every run | 11 of 14 repos |
| Mean agreement with the most common verdict | 95.7% |
| Fit/not-fit swaps | 0 of 140 |
| No verdict | 0 of 140 |
| Claude calls | 140 |
| Input tokens | 280 |
| Cache creation input tokens | 139,526 |
| Cache read input tokens | 530,013 |
| Output tokens | 57,964 |
| List-price cost | $1.19 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 49 | 1 | 0 | 0 |
| **maybe** | 15 | 25 | 10 | 0 |
| **not-fit** | 0 | 10 | 30 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `bitcoin/bitcoin` | not-fit | maybe ×10 | 0% | 100% |
| `mlabonne/llm-course` | maybe | not-fit ×10 | 0% | 100% |
| `infiniflow/ragflow` | maybe | fit ×8, maybe ×2 | 20% | 80% |
| `beancount/beancount` | maybe | fit ×7, maybe ×3 | 30% | 70% |
| `MadsLorentzen/ai-job-search` | fit | fit ×9, maybe ×1 | 90% | 90% |
| `PathOfBuildingCommunity/PathOfBuilding-PoE2` | not-fit | not-fit ×10 | 100% | 100% |
| `astral-sh/uv` | fit | fit ×10 | 100% | 100% |
| `bregman-arie/devops-exercises` | maybe | maybe ×10 | 100% | 100% |
| `ghostfolio/ghostfolio` | fit | fit ×10 | 100% | 100% |
| `homeassistant-ai/ha-mcp` | not-fit | not-fit ×10 | 100% | 100% |
| `immich-app/immich` | not-fit | not-fit ×10 | 100% | 100% |
| `moov-io/watchman` | fit | fit ×10 | 100% | 100% |
| `pytest-dev/pytest-xdist` | fit | fit ×10 | 100% | 100% |
| `shiyu-coder/Kronos` | maybe | maybe ×10 | 100% | 100% |
