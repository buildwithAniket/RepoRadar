# Judge eval: h2-r1 on dev

26 repositories × 5 runs, model `sonnet` (claude-sonnet-5-6), 2026-12-31T16:52:40+00:00, 74s.

> Stars, description and release were not available: the judge saw only the name and README.

| Metric | Value |
|---|---|
| Accuracy | 80.0% |
| Accuracy per run | 77%, 81%, 77%, 85%, 81% |
| Accuracy on `fit` | 90.0% |
| Accuracy on `maybe` | 40.0% |
| Accuracy on `not-fit` | 89.2% |
| Same verdict every run | 23 of 26 repos |
| Mean agreement with the most common verdict | 97.7% |
| Fit/not-fit swaps | 0 of 130 |
| No verdict | 0 of 130 |
| Claude calls | 130 |
| Input tokens | 260 |
| Cache creation input tokens | 164,116 |
| Cache read input tokens | 400,788 |
| Output tokens | 46,975 |
| List-price cost | $1.17 |

## Confusion matrix

Rows are the confirmed label, columns the judge's verdict.

| | fit | maybe | not-fit | failed |
|---|---|---|---|---|
| **fit** | 36 | 4 | 0 | 0 |
| **maybe** | 15 | 10 | 0 | 0 |
| **not-fit** | 0 | 7 | 58 | 0 |

## Per repository

| Repository | Label | Verdicts | Correct | Agreement |
|---|---|---|---|---|
| `Jakubantalik/transitions.dev` | not-fit | maybe ×5 | 0% | 100% |
| `aquasecurity/trivy` | maybe | fit ×5 | 0% | 100% |
| `eslint/eslint` | maybe | fit ×5 | 0% | 100% |
| `rendercv/rendercv` | maybe | fit ×5 | 0% | 100% |
| `ccch1mneyyy/dsh-Go` | fit | maybe ×4, fit ×1 | 20% | 80% |
| `mckaywrigley/chatbot-ui` | not-fit | not-fit ×4, maybe ×1 | 80% | 80% |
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
| `fastrepl/anarlog` | not-fit | not-fit ×5 | 100% | 100% |
| `google-gemini/demolab` | maybe | maybe ×5 | 100% | 100% |
| `google/GNM` | not-fit | not-fit ×5 | 100% | 100% |
| `openai/plugins` | maybe | maybe ×5 | 100% | 100% |
| `pingdotgg/t3code` | fit | fit ×5 | 100% | 100% |
| `pydantic/monty` | fit | fit ×5 | 100% | 100% |
| `qbittorrent/qBittorrent` | not-fit | not-fit ×5 | 100% | 100% |
| `srbhr/Resume-Matcher` | fit | fit ×5 | 100% | 100% |
| `twbs/bootstrap` | not-fit | not-fit ×5 | 100% | 100% |
