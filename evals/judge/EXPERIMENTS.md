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
