# Judge eval: h1-r2 on dev

26 repositories × 5 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T16:53:06+00:00, 76s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 86.9% |
| Accuracy per run | 88%, 88%, 85%, 88%, 85% |
| Accuracy on `fit` | 100.0% |
| Accuracy on `maybe` | 80.0% |
| Accuracy on `not-fit` | 81.5% |
| Same verdict every run | 23 of 26 repos |
| Mean agreement with the most common verdict | 96.9% |
| Fit/not-fit swaps | 0 of 130 |
| No verdict | 0 of 130 |
| Claude calls | 130 |
| Input tokens | 260 |
| Cache creation input tokens | 174,609 |
| Cache read input tokens | 442,824 |
| Output tokens | 47,713 |
| List-price cost | $1.22 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 40 | 0 | 0 | 0 |
| **maybe** | 5 | 20 | 0 | 0 |
| **not-fit** | 0 | 12 | 53 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `Jakubantalik/transitions.dev` | not-fit | maybe ×5 | 0% | 100% |
| `eslint/eslint` | maybe | fit ×5 | 0% | 100% |
| `mckaywrigley/chatbot-ui` | not-fit | maybe ×4, not-fit ×1 | 20% | 80% |
| `nextlevelbuilder/ui-ux-pro-max-skill` | not-fit | not-fit ×3, maybe ×2 | 60% | 60% |
| `0x0funky/agent-sprite-forge` | not-fit | not-fit ×4, maybe ×1 | 80% | 80% |
| `1jehuang/jcode` | fit | fit ×5 | 100% | 100% |
| `Gamer92000/echo-dot-assist` | not-fit | not-fit ×5 | 100% | 100% |
| `Leonxlnx/cinetic` | not-fit | not-fit ×5 | 100% | 100% |
| `NVIDIA/NOCA` | fit | fit ×5 | 100% | 100% |
| `aquasecurity/trivy` | maybe | maybe ×5 | 100% | 100% |
| `armanlife/arman-vpn-client` | not-fit | not-fit ×5 | 100% | 100% |
| `ccch1mneyyy/dsh-Go` | fit | fit ×5 | 100% | 100% |
| `ccch1mneyyy/dsh-TUI` | fit | fit ×5 | 100% | 100% |
| `commaai/openpilot` | not-fit | not-fit ×5 | 100% | 100% |
| `debpalash/VoiceStudio` | not-fit | not-fit ×5 | 100% | 100% |
| `dottxt-ai/outlines` | fit | fit ×5 | 100% | 100% |
| `fastrepl/anarlog` | not-fit | not-fit ×5 | 100% | 100% |
| `google-gemini/demolab` | maybe | maybe ×5 | 100% | 100% |
| `google/GNM` | not-fit | not-fit ×5 | 100% | 100% |
| `openai/plugins` | maybe | maybe ×5 | 100% | 100% |
| `pingdotgg/t3code` | fit | fit ×5 | 100% | 100% |
| `pydantic/monty` | fit | fit ×5 | 100% | 100% |
| `qbittorrent/qBittorrent` | not-fit | not-fit ×5 | 100% | 100% |
| `rendercv/rendercv` | maybe | maybe ×5 | 100% | 100% |
| `srbhr/Resume-Matcher` | fit | fit ×5 | 100% | 100% |
| `twbs/bootstrap` | not-fit | not-fit ×5 | 100% | 100% |
