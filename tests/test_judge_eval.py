"""Offline tests for evals/judge/run_eval.py. No network or Claude calls."""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "evals" / "judge"
sys.path.insert(0, str(EVAL))

import run_eval

import claude_cli
import judge


def rows(repo, expected, *verdicts):
    return [{"repo": repo, "expected": expected, "run": i, "verdict": v} for i, v in enumerate(verdicts, 1)]


def result(rs, key="k"):
    sha = {"answer_key": key, "profile": "p", "inputs": {}}
    return {"meta": {"sha256": sha, "resolved_models": ["m"], "runs": 2}, "summary": run_eval.summarize(rs)}


def test_summary_scores_accuracy_consistency_and_confusion():
    s = run_eval.summarize(rows("a/a", "fit", "fit", "not-fit") + rows("b/b", "maybe", "maybe", "maybe"))
    assert s["accuracy"] == 0.75 and s["accuracy_by_run"] == [1.0, 0.5]
    assert s["stable_repos"] == 1 and s["mean_agreement"] == 0.75
    assert s["confusion"]["fit"] == {"fit": 1, "maybe": 0, "not-fit": 1, "failed": 0}
    assert s["opposite_errors"] == 1


def test_failed_calls_count_as_wrong_and_never_as_stable():
    s = run_eval.summarize(rows("a/a", "fit", "failed", "failed"))
    assert s["accuracy"] == 0 and s["failed"] == 2 and s["stable_repos"] == 0 and s["mean_agreement"] == 0


def test_compare_pairs_repos_and_rejects_different_answer_keys():
    a = result(rows("a/a", "fit", "fit", "maybe") + rows("b/b", "maybe", "maybe", "maybe"))
    b = result(rows("a/a", "fit", "fit", "fit") + rows("b/b", "maybe", "maybe", "fit"))
    diff = run_eval.compare(a, b, samples=100)["accuracy"]
    assert diff["difference"] == 0 and diff["better"] == ["a/a"] and diff["worse"] == ["b/b"]
    with pytest.raises(ValueError, match="answer_key"):
        run_eval.compare(a, result(rows("a/a", "fit", "fit", "fit"), key="other"))


def test_offline_get_serves_cache_and_blocks_everything_else():
    blocked = []
    get = run_eval.offline_get({"a/a": {"readme_name": "README.md", "readme": "hello"}}, blocked)
    assert get(run_eval.RAW + "a/a/HEAD/README.md").text == "hello"
    assert get(run_eval.RAW + "a/a/HEAD/readme.md").status_code == 404
    for url in (run_eval.API + "a/a", run_eval.RAW + "b/b/HEAD/README.md"):
        with pytest.raises(RuntimeError, match="blocks live requests"):
            get(url)
    assert len(blocked) == 2


def test_usage_recorder_keeps_tokens_of_every_attempt():
    good = json.dumps(
        {"usage": {"input_tokens": 3, "output_tokens": 2}, "total_cost_usd": 0.1, "modelUsage": {"m": {}}}
    )
    replies = iter([subprocess.CompletedProcess([], 1, "crash"), subprocess.CompletedProcess([], 0, good)])
    recorder = run_eval.UsageRecorder(lambda *a, **k: next(replies))
    recorder.start()
    recorder(), recorder()
    s = run_eval.summarize([{**rows("a/a", "fit", "fit")[0], "calls": recorder.calls()}])
    assert s["claude_calls"] == 2 and s["tokens"]["input_tokens"] == 3 and s["cost_usd"] == 0.1


def test_run_uses_cached_inputs_and_writes_both_reports(tmp_path, monkeypatch):
    src = tmp_path / "src"
    src.mkdir()
    (tmp_path / "key.yaml").write_text("- {repo: a/a, verdict: fit}\n- {repo: b/b, verdict: maybe}\n")
    cache = tmp_path / "cache"
    cache.mkdir()
    for repo, text in (("a/a", "FIT"), ("b/b", "")):
        item = {"repo": repo, "metadata": {"stars": 1}, "readme_name": "README.md", "readme": text}
        run_eval.cache_path(cache, repo).write_text(json.dumps(item))

    def judge_repository(entry, profile, fetch):
        if not fetch(entry["repo"], 10):
            raise RuntimeError("no answer")
        return {"repo": entry["repo"], "verdict": "fit", "judgment": profile}

    fake = SimpleNamespace(
        __file__=str(src / "judge.py"),
        judge_repository=judge_repository,
        get_readme_excerpt=lambda r, n: run_eval.requests.get(f"{run_eval.RAW}{r}/HEAD/README.md").text[:n],
    )
    (src / "judge.py").write_text("")
    cli = SimpleNamespace(load_env_file=lambda: None, load_config=lambda: {"model": "m"})
    monkeypatch.setattr(run_eval, "load_judge", lambda s: (fake, cli))
    monkeypatch.setattr(run_eval.requests, "get", None)
    profile = tmp_path / "profile.md"
    profile.write_text("P")
    monkeypatch.setattr(
        sys,
        "argv",
        ["x", "run", "--name", "t", "--runs", "2", "--key", str(tmp_path / "key.yaml"), "--cache", str(cache)]
        + ["--src", str(src), "--profile", str(profile), "--out", str(tmp_path / "out")],
    )
    run_eval.main()
    saved = json.loads((tmp_path / "out" / "t-key.json").read_text())
    assert saved["summary"]["accuracy"] == 0.5 and saved["summary"]["failed"] == 2
    assert "Confusion matrix" in (tmp_path / "out" / "t-key.md").read_text()


def test_answer_keys_are_valid_and_do_not_overlap():
    keys = {p.stem: run_eval.load_key(p) for p in EVAL.glob("*.yaml")}
    assert Counter(i["verdict"] for i in keys["dev"]) == {"fit": 8, "maybe": 5, "not-fit": 13}
    if "heldout" in keys:
        assert not {i["repo"] for i in keys["dev"]} & {i["repo"] for i in keys["heldout"]}


def test_shipped_judge_is_the_one_that_was_evaluated():
    """Fails when judge.py, or the Claude command or prompt it produces, changes without a new eval."""
    accepted = json.loads((EVAL / "accepted.json").read_text())
    assert (
        run_eval.fingerprint(judge, claude_cli) == accepted["fingerprint"]
    ), "The judge changed. Run evals/judge/run_eval.py `run`, `compare` with the accepted result, then `accept`."


def test_accepted_scores_match_the_recorded_verdicts_and_current_labels():
    accepted = json.loads((EVAL / "accepted.json").read_text())
    rows = json.loads((EVAL / "results" / accepted["result"]).read_text())["rows"]
    labels = {i["repo"]: i["verdict"] for i in run_eval.load_key(EVAL / "dev.yaml")}
    assert {r["repo"] for r in rows} == set(labels)
    summary = run_eval.summarize([{**r, "expected": labels[r["repo"]]} for r in rows])
    for field in ("accuracy", "stable_repos", "opposite_errors", "failed"):
        assert summary[field] == accepted[field], field
    assert summary["opposite_errors"] == 0 and summary["failed"] == 0


def test_fingerprint_notices_the_system_prompt_and_readme_budget(monkeypatch):
    before = run_eval.fingerprint(judge, claude_cli)
    monkeypatch.setattr(claude_cli, "_SYSTEM_PROMPT", "other")
    changed = run_eval.fingerprint(judge, claude_cli)
    monkeypatch.undo()
    monkeypatch.setattr(judge, "_README_CHARS", 10)
    assert len({before, changed, run_eval.fingerprint(judge, claude_cli)}) == 3


def test_accept_refuses_a_material_drop_but_not_noise():
    accepted = {"accuracy": 0.8, "stable_repos": 23, "opposite_errors": 0, "failed": 0}
    assert run_eval.accepted_drops(accepted, {**accepted, "accuracy": 0.78, "stable_repos": 22}) == []
    worse = {"accuracy": 0.7, "stable_repos": 20, "opposite_errors": 1, "failed": 1}
    assert len(run_eval.accepted_drops(accepted, worse)) == 4


def test_recorder_counts_a_timed_out_attempt():
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired("claude", 1)

    recorder = run_eval.UsageRecorder(hang)
    recorder.start()
    with pytest.raises(subprocess.TimeoutExpired):
        recorder()
    assert len(recorder.calls()) == 1


def test_check_judge_labels_agree_with_the_dev_set():
    dev = {i["repo"]: i["verdict"] for i in run_eval.load_key(EVAL / "dev.yaml")}
    old = run_eval.load_key(ROOT / "tests" / "judge_answer_key.yaml")
    assert all(dev[i["repo"]] == i["verdict"] for i in old)
