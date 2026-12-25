"""Tests for the headless Claude wrapper in src/claude_cli.py and its use by src/judge.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import claude_cli  # noqa: E402
import judge  # noqa: E402

VERDICT = {"repo": "a/b", "verdict": "fit", "judgment": "ok"}


def done(output=None, *, code=0, is_error=False, result="", stdout=None, stderr=""):
    body = {"is_error": is_error, "result": result}
    if output is not None:
        body["structured_output"] = output
    return subprocess.CompletedProcess([], code, json.dumps(body) if stdout is None else stdout, stderr)


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setattr(claude_cli.time, "sleep", lambda s: None)
    monkeypatch.setattr(claude_cli, "load_config", lambda: {"model": "m", "attempts": 2, "timeout_seconds": 5})


def call(*outcomes, **kwargs):
    with patch.object(claude_cli.subprocess, "run", side_effect=list(outcomes)) as run:
        try:
            return claude_cli.call_claude("prompt", {"type": "object"}, label="Test", **kwargs), run
        except RuntimeError as e:
            return e, run


def test_success_passes_prompt_on_stdin_with_tools_disabled():
    out, run = call(done({"x": 1}))
    assert out == {"x": 1} and run.call_count == 1
    cmd = run.call_args.args[0]
    assert cmd[cmd.index("--tools") + 1] == ""
    assert {"--safe-mode", "--strict-mcp-config"} <= set(cmd)
    assert "prompt" not in cmd and run.call_args.kwargs["input"] == "prompt"


@pytest.mark.parametrize(
    "bad",
    [
        done(code=1, is_error=True, result="overloaded"),
        done(is_error=True, result="limit reached"),
        done(stdout="not json", stderr="crash"),
        done(),
        done(stdout="[]"),
        subprocess.TimeoutExpired("claude", 5),
    ],
)
def test_failed_attempt_is_retried_once(bad):
    out, run = call(bad, done({"x": 1}))
    assert out == {"x": 1} and run.call_count == 2


def test_all_attempts_failing_raises_with_reasons():
    err, run = call(done(code=1, is_error=True, result="first"), done(code=1, is_error=True, result="second"))
    assert isinstance(err, RuntimeError) and run.call_count == 2
    assert "first" in str(err) and "second" in str(err)


def test_missing_cli_raises_without_retry():
    err, run = call(FileNotFoundError("claude"))
    assert isinstance(err, RuntimeError) and "npm install" in str(err) and run.call_count == 1


def _judge(tmp_path, monkeypatch, *outcomes):
    monkeypatch.setattr(judge, "load_env_file", lambda: None)
    needs = tmp_path / "needs.json"
    needs.write_text(json.dumps({"repos": [{"repo": "a/b", "prior": {"verdict": "not-fit", "reason": "OLD"}}]}))
    out = tmp_path / "verdicts.json"
    with patch.object(claude_cli.subprocess, "run", side_effect=list(outcomes)) as run:
        try:
            judge.judge_repositories(
                needs_evaluation_path=str(needs), profile_path=str(tmp_path / "none.md"), output_path=str(out)
            )
        except RuntimeError:
            pass
    return out, run


def test_judge_writes_verdicts_and_hides_prior_judgment(tmp_path, monkeypatch):
    out, run = _judge(tmp_path, monkeypatch, done({"verdicts": [VERDICT]}))
    assert json.loads(out.read_text()) == [VERDICT]
    assert "OLD" not in run.call_args.kwargs["input"]


@pytest.mark.parametrize("bad", [[], [VERDICT, VERDICT], [{**VERDICT, "repo": "other/repo"}], [{}], "x"])
def test_judge_never_writes_incomplete_verdicts(tmp_path, monkeypatch, bad):
    out, run = _judge(tmp_path, monkeypatch, done({"verdicts": bad}), done({"verdicts": bad}))
    assert run.call_count == 2 and not out.exists()
