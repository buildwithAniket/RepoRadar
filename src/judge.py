"""LLM-as-judge step for RepoRadar V3.

Evaluates repos from .needs_evaluation.json against the user's profile
and writes structured verdicts to verdicts.json.

Calls headless Claude Code (see claude_cli.py; config.yaml ``claude``). FAILS
LOUDLY when every attempt fails, rather than fabricating verdicts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict

from claude_cli import ClaudeCallError, call_claude, load_env_file

# --------------------------------------------------------------------------- #
# Types
# --------------------------------------------------------------------------- #


class Verdict(TypedDict):
    repo: str
    verdict: str
    judgment: str


# --------------------------------------------------------------------------- #
# Response contract
# --------------------------------------------------------------------------- #

_SCHEMA = {
    "type": "object",
    "properties": {
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "repo": {"type": "string"},
                    "verdict": {"type": "string", "enum": ["fit", "maybe", "not-fit"]},
                    "judgment": {"type": "string"},
                },
                "required": ["repo", "verdict", "judgment"],
            },
        }
    },
    "required": ["verdicts"],
}


def _check_verdicts(output: dict, expected: list[str]) -> None:
    """Reject a malformed answer, or one that does not judge exactly the requested repos, once each."""
    verdicts = output.get("verdicts")
    if not isinstance(verdicts, list) or not all(
        isinstance(v, dict) and all(isinstance(v.get(k), str) for k in ("repo", "verdict", "judgment"))
        for v in verdicts
    ):
        raise ClaudeCallError("malformed verdicts")
    got = [v["repo"] for v in verdicts]
    if sorted(got) != sorted(expected):
        missing = sorted(set(expected) - set(got))
        raise ClaudeCallError(f"verdicts do not match the {len(expected)} requested repos (missing: {missing})")


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #


def judge_repositories(
    *,
    needs_evaluation_path: str = ".needs_evaluation.json",
    profile_path: str = "profile.md",
    output_path: str = "verdicts.json",
) -> list[Verdict]:
    """Run LLM judgment on the repos from *needs_evaluation_path*.

    Returns the parsed verdicts list. Raises ``RuntimeError`` when every
    Claude attempt fails, so the pipeline stops instead of proceeding with
    fabricated or partial verdicts.
    """
    from logger import log

    load_env_file()

    needs_file = Path(needs_evaluation_path)
    if not needs_file.exists():
        raise FileNotFoundError(f"{needs_evaluation_path} not found. Run `prepare` first.")

    payload = json.loads(needs_file.read_text())
    repos = payload.get("repos", [])
    if not repos:
        log.info("No repositories to evaluate.")
        Path(output_path).write_text("[]")
        return []

    profile_text = Path(profile_path).read_text() if Path(profile_path).exists() else ""

    # Show the model only factual history from the prior check. The prior
    # verdict and judgment text would anchor it to its earlier answer.
    prompt_repos = []
    for entry in repos:
        prior = entry.get("prior")
        facts = {k: prior[k] for k in ("first_seen", "stars_at_check") if k in prior} if prior else None
        prompt_repos.append({**entry, "prior": facts})

    # Judgments are published in public reports, so the prompt never names the
    # profile owner and tells the model not to either.
    prompt = f"""You are an expert AI engineering scout evaluating GitHub repositories against an interest profile.
Profile criteria & Interests:
{profile_text}

Repositories to evaluate:
{json.dumps(prompt_repos, indent=2)}

Return "verdicts" with exactly one entry per repository above. Each entry has:
- "repo": "owner/name", copied exactly
- "verdict": one of "fit", "maybe", "not-fit"
- "judgment": one concise paragraph explaining why it is or isn't relevant to the profile.
In judgments, refer to "the profile" and its focus areas. Never use a person's name, pronouns, or possessives like "his" or "the user's"."""

    expected = [entry["repo"] for entry in repos]
    output = call_claude(
        prompt, _SCHEMA, label=f"Judging {len(repos)} repo(s)", check=lambda o: _check_verdicts(o, expected)
    )
    verdicts: list[Verdict] = output["verdicts"]

    Path(output_path).write_text(json.dumps(verdicts, indent=2))
    log.info("Wrote %d verdicts to %s", len(verdicts), output_path)
    return verdicts
