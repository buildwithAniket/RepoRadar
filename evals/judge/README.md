# Judge eval

Measures whether the judge's verdicts match labels the profile owner confirmed, and whether it gives the same verdict every time. Run it before and after any change to the judge prompt, the README handling, the Claude model or `profile.md`.

```bash
python evals/judge/run_eval.py fetch                  # cache READMEs and metadata once (GITHUB_TOKEN raises the rate limit)
python evals/judge/run_eval.py run --name baseline    # 26 repos × 5 runs, writes results/baseline-dev.{json,md}
python evals/judge/run_eval.py run --name candidate --src ../other-worktree/src
python evals/judge/run_eval.py compare results/baseline-dev.json results/candidate-dev.json
```

- **Same inputs for every version.** The real judge code runs with GitHub replaced by `cache/`, which is not committed because it holds other projects' READMEs. Results store a hash of every input, and `compare` refuses results whose inputs, labels, profile or model differ.
- **Failures count.** A call with no verdict is scored as wrong.
- **Uncertainty.** `compare` resamples repositories to give a 95% interval. More runs do not make up for few repositories.

## Answer key

40 repositories, labelled on 2026-12-31: `dev.yaml` has 26 and the held-out set has 14. The first 20 are all in `dev.yaml` because earlier versions of the judge were tuned or tested on them. The other 20 were split at random within each label (seed 20261231).

The held-out set is only for final comparisons; never use its results to design a change. It was kept out of the repository until the experiments in [EXPERIMENTS.md](EXPERIMENTS.md) finished, and `heldout.yaml` still matches the SHA-256 committed here beforehand:

```
0df541c02cdb59a8f8a34bac4a57ead7202717294b14c79f43defed16c238729
```

The recorded runs had no stars, descriptions or releases (`fetch --no-metadata`), so they are not production accuracy.

The held-out results are now known, so the next round of experiments needs new held-out repos.

## CI

CI never calls Claude, so it cannot measure verdict quality. `tests/test_judge_eval.py` fails when `src/judge.py`, or the Claude command or prompt it produces, no longer matches `accepted.json`: the judge changed without a new eval. It does not notice edits to `profile.md`, timeouts and retries, or a new model behind the `sonnet` alias; rerun the eval for those.

To accept a change, run the eval, compare it with the accepted result, then:

```bash
python evals/judge/run_eval.py accept evals/judge/results/<name>-dev.json
```

`accept` refuses a result that is worse by more than normal run-to-run noise unless you pass `--allow-drop`.
