# Judge experiments, 2026-12-31

## Baseline diagnosis (development set, 2 × 5 runs)

Accuracy 79.2% and 80.0%; 23 and 22 of 26 repos gave the same verdict every run. No fit/not-fit swaps. Two identical runs differ by up to 40 points on a single repo and about 1 point overall, so smaller gains are noise.

1. **Fit is too generous.** `trivy`, `eslint` and `rendercv` serve only part of a focus area. The judge names the narrow scope in its judgment but still answers "fit".
2. **Maybe absorbs off-topic repos.** `transitions.dev`, `ui-ux-pro-max-skill` and `chatbot-ui` have a subject outside the profile, but touching a focus area is enough to avoid "not-fit".
3. **Weak excerpts.** 4,000 raw characters can hold about 500 of readable text, and the judge cites cut-off or missing text as its doubt.

## Hypotheses

- **H1, rubric wording:** sharper boundaries between the verdicts, in prose, fix patterns 1 and 2.
- **H2, input preparation:** a cleaner, denser README excerpt fixes pattern 3 and steadies borderline repos.
- **H3, structured decision:** having the model answer separate factual questions, then deriving the verdict from them by a fixed rule, beats asking for the verdict directly.

## Finalists

- **H1 round 3** (`exp/h1`): 98.5% on the development set in one run. Log: `experiments/h1.md`.
- **H3 round 2** (`exp/h3`): 92.3% and 94.6% in two runs. Log: `experiments/h3.md`.
- **H2**: no finalist. Its best version averaged 81.9%, within noise. Log: `experiments/h2.md`.

## Selection rule, fixed before the held-out set was opened

Baseline and both finalists each judge the 14 held-out repos 10 times. One repo is worth 7.1 points.

1. A finalist qualifies if it beats the baseline by more than 7.1 points of accuracy, or by at least 2 stable repos, and the other measure is not worse by more than that amount.
2. It must not add fit/not-fit swaps.
3. If both qualify, the higher accuracy wins. Within 7.1 points of each other, the one with more stable repos wins; if still tied, the one with the smaller drop from development to held-out accuracy.
4. If neither qualifies, the baseline stays. No candidate is edited after this point on the basis of held-out results.
