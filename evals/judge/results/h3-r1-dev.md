# Judge eval: h3-r1 on dev

26 repositories × 5 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T16:51:47+00:00, 76s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 92.3% |
| Accuracy per run | 96%, 88%, 88%, 96%, 92% |
| Accuracy on `fit` | 90.0% |
| Accuracy on `maybe` | 96.0% |
| Accuracy on `not-fit` | 92.3% |
| Same verdict every run | 21 of 26 repos |
| Mean agreement with the most common verdict | 95.4% |
| Fit/not-fit swaps | 0 of 130 |
| No verdict | 0 of 130 |
| Claude calls | 130 |
| Input tokens | 260 |
| Cache creation input tokens | 180,729 |
| Cache read input tokens | 453,628 |
| Output tokens | 51,908 |
| List-price cost | $1.29 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 36 | 4 | 0 | 0 |
| **maybe** | 0 | 24 | 1 | 0 |
| **not-fit** | 0 | 5 | 60 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `Jakubantalik/transitions.dev` | not-fit | maybe ×4, not-fit ×1 | 20% | 80% |
| `pydantic/monty` | fit | maybe ×3, fit ×2 | 40% | 60% |
| `aquasecurity/trivy` | maybe | maybe ×4, not-fit ×1 | 80% | 80% |
| `ccch1mneyyy/dsh-Go` | fit | fit ×4, maybe ×1 | 80% | 80% |
| `nextlevelbuilder/ui-ux-pro-max-skill` | not-fit | not-fit ×4, maybe ×1 | 80% | 80% |
| `0x0funky/agent-sprite-forge` | not-fit | not-fit ×5 | 100% | 100% |
| `1jehuang/jcode` | fit | fit ×5 | 100% | 100% |
| `Gamer92000/echo-dot-assist` | not-fit | not-fit ×5 | 100% | 100% |
| `Leonxlnx/cinetic` | not-fit | not-fit ×5 | 100% | 100% |
| `NVIDIA/NOCA` | fit | fit ×5 | 100% | 100% |
| `armanlife/arman-vpn-client` | not-fit | not-fit ×5 | 100% | 100% |
| `ccch1mneyyy/dsh-TUI` | fit | fit ×5 | 100% | 100% |
| `commaai/openpilot` | not-fit | not-fit ×5 | 100% | 100% |
| `debpalash/VoiceStudio` | not-fit | not-fit ×5 | 100% | 100% |
| `dottxt-ai/outlines` | fit | fit ×5 | 100% | 100% |
| `eslint/eslint` | maybe | maybe ×5 | 100% | 100% |
| `fastrepl/anarlog` | not-fit | not-fit ×5 | 100% | 100% |
| `google-gemini/demolab` | maybe | maybe ×5 | 100% | 100% |
| `google/GNM` | not-fit | not-fit ×5 | 100% | 100% |
| `mckaywrigley/chatbot-ui` | not-fit | not-fit ×5 | 100% | 100% |
| `openai/plugins` | maybe | maybe ×5 | 100% | 100% |
| `pingdotgg/t3code` | fit | fit ×5 | 100% | 100% |
| `qbittorrent/qBittorrent` | not-fit | not-fit ×5 | 100% | 100% |
| `rendercv/rendercv` | maybe | maybe ×5 | 100% | 100% |
| `srbhr/Resume-Matcher` | fit | fit ×5 | 100% | 100% |
| `twbs/bootstrap` | not-fit | not-fit ×5 | 100% | 100% |
