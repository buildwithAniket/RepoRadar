# Judge eval: h2-r4 on dev

26 repositories × 5 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T16:57:21+00:00, 72s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 76.9% |
| Accuracy per run | 81%, 69%, 69%, 81%, 85% |
| Accuracy on `fit` | 95.0% |
| Accuracy on `maybe` | 44.0% |
| Accuracy on `not-fit` | 78.5% |
| Same verdict every run | 22 of 26 repos |
| Mean agreement with the most common verdict | 94.6% |
| Fit/not-fit swaps | 0 of 130 |
| No verdict | 0 of 130 |
| Claude calls | 130 |
| Input tokens | 260 |
| Cache creation input tokens | 152,902 |
| Cache read input tokens | 355,916 |
| Output tokens | 46,234 |
| List-price cost | $1.11 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 38 | 2 | 0 | 0 |
| **maybe** | 14 | 11 | 0 | 0 |
| **not-fit** | 0 | 14 | 51 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `Jakubantalik/transitions.dev` | not-fit | maybe ×5 | 0% | 100% |
| `aquasecurity/trivy` | maybe | fit ×5 | 0% | 100% |
| `eslint/eslint` | maybe | fit ×5 | 0% | 100% |
| `nextlevelbuilder/ui-ux-pro-max-skill` | not-fit | maybe ×5 | 0% | 100% |
| `rendercv/rendercv` | maybe | fit ×4, maybe ×1 | 20% | 80% |
| `ccch1mneyyy/dsh-Go` | fit | fit ×3, maybe ×2 | 60% | 60% |
| `fastrepl/anarlog` | not-fit | not-fit ×3, maybe ×2 | 60% | 60% |
| `mckaywrigley/chatbot-ui` | not-fit | not-fit ×3, maybe ×2 | 60% | 60% |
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
| `google-gemini/demolab` | maybe | maybe ×5 | 100% | 100% |
| `google/GNM` | not-fit | not-fit ×5 | 100% | 100% |
| `openai/plugins` | maybe | maybe ×5 | 100% | 100% |
| `pingdotgg/t3code` | fit | fit ×5 | 100% | 100% |
| `pydantic/monty` | fit | fit ×5 | 100% | 100% |
| `qbittorrent/qBittorrent` | not-fit | not-fit ×5 | 100% | 100% |
| `srbhr/Resume-Matcher` | fit | fit ×5 | 100% | 100% |
| `twbs/bootstrap` | not-fit | not-fit ×5 | 100% | 100% |
