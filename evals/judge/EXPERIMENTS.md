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

## Held-out result: the baseline stays

14 repos × 10 runs each.

| | Baseline | H1 round 3 | H3 round 2 |
|---|---|---|---|
| Development accuracy | 79.2%, 80.0% | 98.5% | 92.3%, 94.6% |
| **Held-out accuracy** | **69.3%** | **71.4%** | **74.3%** |
| Difference from baseline (95% interval) | | +2.1 (0.0 to +6.4) | +5.0 (-16.4 to +25.0) |
| Accuracy on fit / maybe / not-fit | 100 / 40 / 67.5 | 100 / 40 / 75 | 98 / 50 / 75 |
| Same verdict every run | 13 of 14 | 13 of 14 | 11 of 14 |
| Fit/not-fit swaps | 0 of 140 | 2 of 140 | 0 of 140 |
| Output tokens | 51,203 | 53,578 | 57,964 |

Neither finalist gained more than 7.1 points or 2 stable repos, so neither qualifies. This means no improvement was demonstrated on 14 repos, not that the finalists are shown to be no better. H1 also added fit/not-fit swaps (`bitcoin`), and H3 lost 2 stable repos.

H1 improved all six development misses but none of the four held-out repos the baseline always gets wrong; its whole held-out gain is one repo (`ha-mcp`). Overfitting is the likely reason, since several of its clauses trace to development repos, but a change of domain explains it too: three of those four are finance-related and the development set has no FinTech repo. H3 fixed one of those four (`Kronos`) every time and two sometimes, but turned `llm-course` from always right to always wrong.

The held-out set has now been used. Results on it can no longer count as unseen for ideas inspired by this table; a new round needs new held-out repos.

## Independent review

A separate agent recomputed every summary from the raw rows, checked the git timeline and read the experiment transcripts. It found no answer leakage and agreed the baseline should stay. Limits it raised:

- **Not production accuracy.** The judge saw only the name and README here. Production also sends stars, description and latest release. No case covers a repo judged before or one without a README.
- **Labels are not independent.** Claude proposed them after reading the READMEs and the owner approved them. Several "maybe" labels are debatable, so part of the low "maybe" score may be label ambiguity.
- **Held out from tuning, not new to RepoRadar.** 10 of the 14 have old verdicts in `seen-repos.json`. No agent was found reading them.
- **The rule had a dead branch.** The baseline was stable on 13 of 14 repos, so a gain of 2 was impossible. A next round should use mean agreement, more repos, and matching domains in both sets.

After the review, `src/judge.py` gained one change: README text can no longer open or close its own prompt block. None of the 40 cached READMEs contains those markers, so their prompts are unchanged. The shipped judge was evaluated again (`results/shipped-dev.md`): 80.0%, 23 of 26 stable.

## Two caveats on the method

- **The session that designed the experiments was not blind to the held-out set.** It had proposed those repos and labels, so it had seen them before writing the hypotheses and the agents' briefs. The hypotheses cite only development misses, and the reviewer found no held-out names in the agents' transcripts. A stricter setup would hide the set from the designer too.
- **H3 went beyond the allowed changes.** Only the prompt, rubric and input preparation were meant to change; H3 also changed the answer format and derived the verdict in code. It did not win, so none of that shipped.

## Fixes after the experiments

These fix faults, not accuracy, and no held-out result was used to design them:

- A README download that fails (after one retry) leaves the repo unjudged. It used to be judged as having no README.
- Judging stops after 12 minutes and saves the verdicts it has, inside the 15-minute CI limit.
- The judge's focus choices are only the profile's focus areas. `RepoRadar`, a project, is no longer one of them.

Only the last changes what the judge is asked. Two development runs of 26 repos × 5 gave 78.5% (`results/focus-r1-dev.json`, same code before a docstring edit) and 77.7% (`results/focus-dev.md`, accepted), both 25 of 26 stable with no fit/not-fit swaps. That is 1.5 and 2.3 points below the 80.0% before it; both 95% intervals reach zero. The held-out set was not run again.

The finalists' code is in `experiments/h1-finalist.patch` and `experiments/h3-finalist.patch`.
