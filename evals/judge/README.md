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

The held-out set is only for the final comparison. Never use its results to design a change. While experiments run it stays out of the repository; its SHA-256 is fixed here in advance:

```
0df541c02cdb59a8f8a34bac4a57ead7202717294b14c79f43defed16c238729
```
