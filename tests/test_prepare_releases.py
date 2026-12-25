"""Tests for the new-release rule in the prepare step of src/scan.py."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import github_api  # noqa: E402
import src.scan as scan  # noqa: E402

OLD, NEW = "2026-01-01T00:00:00Z", "2026-02-01T00:00:00Z"


def seen(release):
    return {
        "verdict": "fit",
        "stars_at_check": 100,
        "latest_release_at_check": release,
        "profile_checked_against": "2026-01-02",
    }


@pytest.fixture
def prepare(tmp_path, monkeypatch):
    def run(state, releases, repos=("a/b",)):
        needs = tmp_path / "needs.json"
        monkeypatch.setattr(scan, "NEEDS_EVALUATION", needs)
        monkeypatch.setattr(scan, "load_state", lambda: state)
        monkeypatch.setattr(scan, "_profile_mtime", lambda *a: "2026-01-01")
        trending = [{"repo": r, "stars": 100, "description": "", "latest_release": None} for r in repos]
        monkeypatch.setattr(scan, "fetch_trending_repos", lambda: trending)
        with patch.object(scan, "get_latest_release", side_effect=releases.get) as fetch:
            scan.cmd_prepare(argparse.Namespace(profile="profile.md", repo=None))
        return json.loads(needs.read_text()), fetch

    return run


def test_seen_repo_with_a_newer_release_is_judged_again(prepare):
    out, _ = prepare({"a/b": seen(OLD)}, {"a/b": NEW})
    assert [(r["repo"], r["reason"], r["latest_release"]) for r in out["repos"]] == [("a/b", "resurfaced", NEW)]


def test_seen_repo_with_the_same_release_is_skipped(prepare):
    out, _ = prepare({"a/b": seen(OLD)}, {"a/b": OLD})
    assert out["repos"] == [] and out["skipped"] == 1


def test_failed_release_lookup_does_not_resurface(prepare):
    out, _ = prepare({"a/b": seen(OLD)}, {})
    assert out["repos"] == [] and out["skipped"] == 1


def test_each_release_is_looked_up_once(prepare):
    out, fetch = prepare({"a/b": seen(None)}, {"c/new": NEW}, repos=("a/b", "c/new"))
    assert sorted(c.args[0] for c in fetch.call_args_list) == ["a/b", "c/new"]
    assert [r["repo"] for r in out["repos"]] == ["c/new"]


def test_api_calls_use_the_token_when_present(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert "Authorization" not in github_api._headers()
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    assert github_api._headers()["Authorization"] == "Bearer t"
