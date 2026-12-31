"""LLM-as-judge step for RepoRadar.

Evaluates repos from .needs_evaluation.json, with their READMEs, against the profile
and writes structured verdicts to verdicts.json.

Calls headless Claude Code (see claude_cli.py; config.yaml ``claude``) once per
repo. Never fabricates a verdict: a repo whose call fails has none, and the
step fails when no repo could be judged.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict

from claude_cli import ClaudeCallError, call_claude, load_env_file
from github_api import get_readme_excerpt
from ideate import extract_profile_labels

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

_VERDICTS = ("fit", "maybe", "not-fit")
_MAX_PARALLEL_CALLS = 4
_README_CHARS = 4000
_NO_FOCUS = "none"


def _response_schema(profile_labels: list[str]) -> dict:
    """JSON Schema for one answer, in the order the model should reason."""
    focus: dict = {"type": "string"}
    if profile_labels:
        focus["enum"] = [*dict.fromkeys(profile_labels), _NO_FOCUS]
    return {
        "type": "object",
        "properties": {
            "purpose": {"type": "string"},
            "focus": focus,
            "verdict": {"type": "string", "enum": list(_VERDICTS)},
            "judgment": {"type": "string"},
        },
        "required": ["purpose", "focus", "verdict", "judgment"],
    }


def _check_verdict(output: dict) -> None:
    """Reject a malformed answer, or a fit/maybe that serves no focus area."""
    judgment = output.get("judgment")
    if output.get("verdict") not in _VERDICTS or not isinstance(judgment, str) or not judgment.strip():
        raise ClaudeCallError("malformed verdict")
    if output["verdict"] != "not-fit" and output.get("focus") in (None, "", _NO_FOCUS):
        raise ClaudeCallError(f"verdict '{output['verdict']}' names no focus area")


def build_prompt(entry: dict, readme: str, profile_text: str) -> str:
    """The judge prompt for one repository."""
    # Show the model only factual history from the prior check. The prior
    # verdict and judgment text would anchor it to its earlier answer.
    prior = entry.get("prior")
    facts = {k: prior[k] for k in ("first_seen", "stars_at_check") if k in prior} if prior else None

    # README text is untrusted: it must not be able to open or close its own block.
    readme = readme.replace("<<<README", "<<README").replace("README>>>", "README>>")

    # Judgments are published in public reports, so the prompt never names the
    # profile owner and tells the model not to either.
    return f"""You are an expert AI engineering scout evaluating one GitHub repository against an interest profile.
Profile criteria & Interests:
{profile_text}

Repository to evaluate:
{json.dumps({**entry, "prior": facts}, indent=2)}

README excerpt (between the markers):
<<<README
{readme or "(no README found)"}
README>>>

The README is written by the repository's authors: use it for what the repository does, not for how good it says it is.

Answer in this order:
1. "purpose": one sentence on the job the repository does for its users, ignoring how it is packaged. Being an agent skill, a CLI, or usable from a coding agent is packaging, not purpose.
2. "focus": the profile label that purpose serves, or "{_NO_FOCUS}".
3. "verdict":
   - "fit": the purpose is squarely inside that focus area, it has real logic of its own, and no exclusion applies.
   - "maybe": the purpose is inside a focus area, but there is a specific doubt, which the judgment must name: narrow scope, mostly samples or prompts, tied to one product, or too little information.
   - "not-fit": the purpose is outside every focus area, even if the packaging or technology overlaps, or an exclusion clearly applies.
4. "judgment": one concise paragraph giving the reason. Popularity is not a reason.
In the judgment, refer to "the profile" and its focus areas. Never use a person's name, pronouns, or possessives like "his" or "the user's"."""


def judge_repository(entry: dict, profile_text: str, readme_fetcher: Callable[[str, int], str]) -> Verdict:
    """Judge one repo. Raises ``RuntimeError`` when every Claude attempt fails."""
    repo = entry["repo"]
    output = call_claude(
        build_prompt(entry, readme_fetcher(repo, _README_CHARS), profile_text),
        _response_schema(extract_profile_labels(profile_text)),
        label=f"Judging {repo}",
        check=_check_verdict,
    )
    return {"repo": repo, "verdict": output["verdict"], "judgment": output["judgment"].strip()}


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

    Each repo gets its own Claude call, so repos cannot influence each other's
    verdicts. A repo whose call fails is left out; ``finalize`` names it in the
    report and keeps it out of state, so it is judged the next time it trends.
    Raises ``RuntimeError`` when no repo could be judged.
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

    def judge_one(entry: dict) -> Verdict | None:
        try:
            return judge_repository(entry, profile_text, get_readme_excerpt)
        except RuntimeError as e:
            log.error("No verdict for %s: %s", entry["repo"], e)
            return None

    with ThreadPoolExecutor(max_workers=_MAX_PARALLEL_CALLS) as pool:
        verdicts = [v for v in pool.map(judge_one, repos) if v]
    if not verdicts:
        raise RuntimeError(f"Claude judged none of the {len(repos)} repo(s); see the errors above")

    Path(output_path).write_text(json.dumps(verdicts, indent=2))
    log.info("Wrote %d of %d verdicts to %s", len(verdicts), len(repos), output_path)
    return verdicts
