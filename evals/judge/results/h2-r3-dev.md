# Judge eval: h2-r3 on dev

26 repositories × 5 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T16:55:52+00:00, 74s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 82.3% |
| Accuracy per run | 81%, 81%, 77%, 88%, 85% |
| Accuracy on `fit` | 100.0% |
| Accuracy on `maybe` | 44.0% |
| Accuracy on `not-fit` | 86.2% |
| Same verdict every run | 22 of 26 repos |
| Mean agreement with the most common verdict | 96.2% |
| Fit/not-fit swaps | 0 of 130 |
| No verdict | 0 of 130 |
| Claude calls | 130 |
| Input tokens | 260 |
| Cache creation input tokens | 154,096 |
| Cache read input tokens | 360,720 |
| Output tokens | 46,555 |
| List-price cost | $1.12 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 40 | 0 | 0 | 0 |
| **maybe** | 14 | 11 | 0 | 0 |
| **not-fit** | 0 | 9 | 56 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `Jakubantalik/transitions.dev` | not-fit | maybe ×5 | 0% | 100% |
| `aquasecurity/trivy` | maybe | fit ×5 | 0% | 100% |
| `eslint/eslint` | maybe | fit ×5 | 0% | 100% |
| `rendercv/rendercv` | maybe | fit ×4, maybe ×1 | 20% | 80% |
| `nextlevelbuilder/ui-ux-pro-max-skill` | not-fit | not-fit ×3, maybe ×2 | 60% | 60% |
| `fastrepl/anarlog` | not-fit | not-fit ×4, maybe ×1 | 80% | 80% |
| `mckaywrigley/chatbot-ui` | not-fit | not-fit ×4, maybe ×1 | 80% | 80% |
| `0x0funky/agent-sprite-forge` | not-fit | not-fit ×5 | 100% | 100% |
| `1jehuang/jcode` | fit | fit ×5 | 100% | 100% |
| `Gamer92000/echo-dot-assist` | not-fit | not-fit ×5 | 100% | 100% |
| `Leonxlnx/cinetic` | not-fit | not-fit ×5 | 100% | 100% |
| `NVIDIA/NOCA` | fit | fit ×5 | 100% | 100% |
| `armanlife/arman-vpn-client` | not-fit | not-fit ×5 | 100% | 100% |
| `ccch1mneyyy/dsh-Go` | fit | fit ×5 | 100% | 100% |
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
