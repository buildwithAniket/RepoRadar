"""Check the judge against the confirmed verdicts in tests/judge_answer_key.yaml.

Run it after changing the judge prompt, the Claude model or profile.md:

    python src/check_judge.py

Calls Claude once per repo on live GitHub data, so it is not part of pytest or
CI. Exits 1 when any verdict differs from the answer key.
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from claude_cli import load_env_file
from github_api import get_latest_release, get_readme_excerpt, get_repo_metadata
from judge import judge_repository

REPO_ROOT = Path(__file__).resolve().parent.parent
ANSWER_KEY = REPO_ROOT / "tests" / "judge_answer_key.yaml"


def _actual_verdict(repo: str, profile_text: str) -> tuple[str, str]:
    entry = {
        "repo": repo,
        **get_repo_metadata(repo),
        "latest_release": get_latest_release(repo),
        "reason": "new",
        "prior": None,
    }
    try:
        result = judge_repository(entry, profile_text, get_readme_excerpt)
    except RuntimeError as e:
        return "failed", str(e)
    return result["verdict"], result["judgment"]


def main() -> int:
    load_env_file()
    profile_text = (REPO_ROOT / "profile.md").read_text()
    key = yaml.safe_load(ANSWER_KEY.read_text())
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda item: _actual_verdict(item["repo"], profile_text), key))

    wrong = 0
    for item, (actual, detail) in zip(key, results):
        if actual != item["verdict"]:
            wrong += 1
            print(f"DIFFERS  {item['repo']}: expected {item['verdict']}, got {actual}\n         {detail}")
    print(f"{len(key) - wrong} of {len(key)} verdicts match the answer key")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
