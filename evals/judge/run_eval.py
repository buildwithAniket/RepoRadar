"""Evaluate the judge (src/judge.py) against labelled repositories.

    python evals/judge/run_eval.py fetch                     # cache inputs once
    python evals/judge/run_eval.py run --name baseline       # judge every repo 5 times
    python evals/judge/run_eval.py compare A.json B.json     # paired comparison
    python evals/judge/run_eval.py accept A.json             # hold CI to this dev result

``run`` executes the real judge code from ``--src`` with GitHub replaced by the
cache, so every version sees identical inputs. Point ``--src`` at another
worktree to evaluate a candidate with this script and answer key.

A call that yields no verdict counts as wrong; it is never dropped.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib
import json
import os
import random
import subprocess
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import requests
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERDICTS = ("fit", "maybe", "not-fit")
FAILED = "failed"
README_NAMES = ("README.md", "readme.md", "README.rst", "README")
RAW = "https://raw.githubusercontent.com/"
API = "https://api.github.com/repos/"
TOKEN_FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")

# --------------------------------------------------------------------------- #
# Inputs
# --------------------------------------------------------------------------- #


def load_key(path: Path) -> list[dict]:
    key = yaml.safe_load(path.read_text())
    repos = [item["repo"] for item in key]
    if len(set(repos)) != len(repos):
        raise ValueError(f"{path}: duplicate repositories")
    bad = [item["repo"] for item in key if item["verdict"] not in VERDICTS]
    if bad:
        raise ValueError(f"{path}: invalid verdict for {bad}")
    return key


def cache_path(cache: Path, repo: str) -> Path:
    return cache / (repo.replace("/", "__") + ".json")


def _fetch_metadata(repo: str) -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    meta = requests.get(API + repo, headers=headers, timeout=20)
    meta.raise_for_status()
    release = requests.get(f"{API}{repo}/releases/latest", headers=headers, timeout=20)
    if release.status_code != 404:
        release.raise_for_status()
    data = meta.json()
    return {
        "stars": data["stargazers_count"],
        "description": (data.get("description") or "").strip(),
        "latest_release": release.json().get("published_at") if release.status_code == 200 else None,
    }


def fetch_inputs(repo: str, metadata: dict | None) -> dict:
    """Full README and metadata for one repo. Raises on anything but a clean answer."""
    for name in README_NAMES:
        resp = requests.get(f"{RAW}{repo}/HEAD/{name}", timeout=20)
        if resp.status_code == 200:
            break
        if resp.status_code != 404:
            resp.raise_for_status()
    else:
        raise RuntimeError(f"{repo}: no README found")
    return {
        "repo": repo,
        "metadata": _fetch_metadata(repo) if metadata is None else metadata,
        "readme_name": name,
        "readme": resp.text,
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }


def cmd_fetch(args) -> None:
    args.cache.mkdir(parents=True, exist_ok=True)
    given = json.loads(args.metadata.read_text()) if args.metadata else {}
    todo = [i["repo"] for i in load_key(args.key) if args.refresh or not cache_path(args.cache, i["repo"]).exists()]
    missing = [r for r in todo if r not in given]
    if args.metadata and missing:
        sys.exit(f"--metadata lacks {missing}")

    def one(repo: str) -> str | None:
        try:
            meta = {} if args.no_metadata else given.get(repo)
            cache_path(args.cache, repo).write_text(json.dumps(fetch_inputs(repo, meta), indent=1, ensure_ascii=False))
        except (requests.RequestException, RuntimeError) as e:
            return f"{repo}: {e}"
        return None

    with ThreadPoolExecutor(8) as pool:
        errors = [e for e in pool.map(one, todo) if e]
    print(f"cached {len(todo) - len(errors)} new input(s) in {args.cache}")
    if errors:
        sys.exit("failed:\n  " + "\n  ".join(errors))


# --------------------------------------------------------------------------- #
# Judge under test
# --------------------------------------------------------------------------- #


def offline_get(inputs: dict[str, dict], blocked: list[str]):
    """A ``requests.get`` that serves cached READMEs and refuses everything else.

    Refused URLs also go in *blocked*, because github_api turns errors into an empty README.
    """

    def get(url: str, **kwargs):
        if url.startswith(RAW):
            owner, name, _ref, path = url[len(RAW) :].split("/", 3)
            item = inputs.get(f"{owner}/{name}")
            if item:
                found = path == item["readme_name"]
                return SimpleNamespace(status_code=200 if found else 404, text=item["readme"] if found else "")
        blocked.append(url)
        raise RuntimeError(f"eval blocks live requests: {url}")

    return get


class UsageRecorder:
    """Wraps ``subprocess.run`` to keep the token usage that claude_cli discards, retries included."""

    def __init__(self, run):
        self._run, self._local = run, threading.local()

    def start(self) -> None:
        self._local.calls = []

    def calls(self) -> list[dict]:
        return self._local.calls

    def __call__(self, *args, **kwargs):
        try:
            proc = self._run(*args, **kwargs)
        except subprocess.TimeoutExpired:
            self._local.calls.append({**dict.fromkeys(TOKEN_FIELDS, 0), "cost_usd": 0, "models": []})
            raise
        try:
            envelope = json.loads(proc.stdout)
            usage = envelope.get("usage") or {}
            call = {f: usage.get(f) or 0 for f in TOKEN_FIELDS}
            call["cost_usd"] = envelope.get("total_cost_usd") or 0
            call["models"] = sorted(envelope.get("modelUsage") or {})
        except (ValueError, AttributeError):
            call = {**dict.fromkeys(TOKEN_FIELDS, 0), "cost_usd": 0, "models": []}
        self._local.calls.append(call)
        return proc


def load_judge(src: Path):
    sys.path.insert(0, str(src))
    judge = importlib.import_module("judge")
    if Path(judge.__file__).resolve().parent != src.resolve():
        raise RuntimeError(f"imported judge from {judge.__file__}, not {src}")
    if not hasattr(judge, "judge_repository"):
        raise RuntimeError(f"{src}/judge.py has no judge_repository(); this eval needs the one-call-per-repo judge")
    return judge, importlib.import_module("claude_cli")


def cmd_run(args) -> None:
    key = load_key(args.key)
    absent = [i["repo"] for i in key if not cache_path(args.cache, i["repo"]).exists()]
    if absent:
        sys.exit(f"no cached inputs for {absent}; run `fetch` first")
    inputs = {i["repo"]: json.loads(cache_path(args.cache, i["repo"]).read_text()) for i in key}
    judge, claude_cli = load_judge(args.src)
    claude_cli.load_env_file()
    blocked: list[str] = []
    requests.get = offline_get(inputs, blocked)
    recorder = UsageRecorder(subprocess.run)
    claude_cli.subprocess = SimpleNamespace(run=recorder, TimeoutExpired=subprocess.TimeoutExpired)
    profile = args.profile.read_text()

    def one(job: tuple[int, dict]) -> dict:
        run, item = job
        repo = item["repo"]
        entry = {"repo": repo, **inputs[repo]["metadata"], "reason": "new", "prior": None}
        recorder.start()
        row = {"repo": repo, "run": run, "expected": item["verdict"]}
        try:
            out = judge.judge_repository(entry, profile, judge.get_readme_excerpt)
            valid = out["verdict"] in VERDICTS
            row.update(verdict=out["verdict"] if valid else FAILED, judgment=out["judgment"])
        except RuntimeError as e:
            row.update(verdict=FAILED, judgment=str(e))
        return {**row, "calls": recorder.calls()}

    jobs = [(run, item) for run in range(1, args.runs + 1) for item in key]
    start = time.time()
    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(one, jobs))
    if blocked:
        sys.exit(f"the judge asked for inputs that are not cached: {sorted(set(blocked))}")
    result = {
        "meta": {
            "name": args.name,
            "set": args.key.stem,
            "runs": args.runs,
            "model": str(claude_cli.load_config()["model"]),
            "resolved_models": sorted({m for r in rows for c in r["calls"] for m in c["models"]}),
            "metadata_included": all(i["metadata"] for i in inputs.values()),
            "seconds": round(time.time() - start),
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "sha256": {
                "answer_key": _sha(args.key.read_text()),
                "profile": _sha(profile),
                "judge": _sha(Path(judge.__file__).read_text()),
                "inputs": {r: _sha(json.dumps([i["metadata"], i["readme"]])) for r, i in inputs.items()},
            },
        },
        "summary": summarize(rows),
        "rows": rows,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"{args.name}-{args.key.stem}"
    Path(f"{stem}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    Path(f"{stem}.md").write_text(render(result))
    print(render(result))


def fingerprint(judge, claude_cli) -> str:
    """Hash of judge.py and of the exact Claude commands and prompts it sends for fixed inputs."""
    base = {
        "repo": "owner/name",
        "stars": 1,
        "description": "D",
        "latest_release": None,
        "reason": "new",
        "prior": None,
    }
    seen = {**base, "reason": "resurfaced", "prior": {"first_seen": "2026-01-01", "stars_at_check": 1}}
    sent = []

    def capture(cmd, **kwargs):
        sent.append([cmd, kwargs["input"]])
        return subprocess.CompletedProcess(cmd, 0, json.dumps({"structured_output": {}}), "")

    original = claude_cli.subprocess, claude_cli.time
    claude_cli.subprocess = SimpleNamespace(run=capture, TimeoutExpired=subprocess.TimeoutExpired)
    claude_cli.time = SimpleNamespace(sleep=lambda seconds: None)
    try:
        for entry, readme in ((base, "README"), (seen, ""), (base, "long " * 20000)):
            try:
                judge.judge_repository(
                    entry, "1. **FOCUS:** area", lambda repo, max_chars, text=readme: text[:max_chars]
                )
            except RuntimeError:
                pass  # the stub never answers; only the request matters
    finally:
        claude_cli.subprocess, claude_cli.time = original
    return _sha(json.dumps([Path(judge.__file__).read_text(), sent]))


def cmd_accept(args) -> None:
    """Record a development-set result as the one the shipped judge is held to."""
    result = json.loads(args.result.read_text())
    meta, summary = result["meta"], result["summary"]
    judge, claude_cli = load_judge(ROOT / "src")
    current = (_sha(Path(judge.__file__).read_text()), str(claude_cli.load_config()["model"]))
    if meta["set"] != "dev" or (meta["sha256"]["judge"], meta["model"]) != current:
        sys.exit("not a dev result of the current judge and model; run the eval again")
    target = HERE / "accepted.json"
    if target.exists() and not args.allow_drop:
        drops = accepted_drops(json.loads(target.read_text()), summary)
        if drops:
            sys.exit("worse than the accepted result: " + "; ".join(drops) + ". Use --allow-drop to accept anyway")
    accepted = {
        "result": args.result.name,
        "fingerprint": fingerprint(judge, claude_cli),
        "resolved_models": meta["resolved_models"],
        **{k: summary[k] for k in ("accuracy", "stable_repos", "opposite_errors", "failed")},
    }
    target.write_text(json.dumps(accepted, indent=1) + "\n")
    print(json.dumps(accepted, indent=1))


def accepted_drops(accepted: dict, summary: dict) -> list[str]:
    """What got worse by more than two identical runs have been seen to differ."""
    drops = []
    if summary["accuracy"] < accepted["accuracy"] - 0.05:
        drops.append(f"accuracy {summary['accuracy']:.1%} from {accepted['accuracy']:.1%}")
    if summary["stable_repos"] < accepted["stable_repos"] - 2:
        drops.append(f"stable repos {summary['stable_repos']} from {accepted['stable_repos']}")
    for field in ("opposite_errors", "failed"):
        if summary[field] > accepted[field]:
            drops.append(f"{field} {summary[field]} from {accepted[field]}")
    return drops


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #


def summarize(rows: list[dict]) -> dict:
    by_repo: dict[str, list[dict]] = {}
    by_run: dict[int, list[bool]] = {}
    confusion = {e: dict.fromkeys((*VERDICTS, FAILED), 0) for e in VERDICTS}
    for r in rows:
        by_repo.setdefault(r["repo"], []).append(r)
        by_run.setdefault(r["run"], []).append(r["verdict"] == r["expected"])
        confusion[r["expected"]][r["verdict"]] += 1

    repos = {}
    for repo, rs in by_repo.items():
        counts = Counter(r["verdict"] for r in rs if r["verdict"] != FAILED)
        repos[repo] = {
            "expected": rs[0]["expected"],
            "verdicts": [r["verdict"] for r in rs],
            "accuracy": sum(r["verdict"] == r["expected"] for r in rs) / len(rs),
            "agreement": max(counts.values(), default=0) / len(rs),
        }
    calls = [c for r in rows for c in r.get("calls", [])]
    return {
        "accuracy": _mean([r["accuracy"] for r in repos.values()]),
        "accuracy_by_run": [_mean(v) for _, v in sorted(by_run.items())],
        "accuracy_by_label": {
            v: _mean([r["accuracy"] for r in repos.values() if r["expected"] == v])
            for v in VERDICTS
            if any(r["expected"] == v for r in repos.values())
        },
        "stable_repos": sum(r["agreement"] == 1 for r in repos.values()),
        "total_repos": len(repos),
        "mean_agreement": _mean([r["agreement"] for r in repos.values()]),
        "opposite_errors": confusion["fit"]["not-fit"] + confusion["not-fit"]["fit"],
        "failed": sum(r["verdict"] == FAILED for r in rows),
        "confusion": confusion,
        "tokens": {f: sum(c[f] for c in calls) for f in TOKEN_FIELDS},
        "cost_usd": round(sum(c["cost_usd"] for c in calls), 4),
        "claude_calls": len(calls),
        "repos": repos,
    }


def _mean(values) -> float:
    values = list(values)
    return round(sum(values) / len(values), 4) if values else 0.0


def render(result: dict) -> str:
    m, s = result["meta"], result["summary"]
    judged = sum(len(r["verdicts"]) for r in s["repos"].values())
    runs = ", ".join(f"{a:.0%}" for a in s["accuracy_by_run"])
    out = [
        f"# Judge eval: {m['name']} on {m['set']}",
        "",
        f"{s['total_repos']} repositories × {m['runs']} runs, model `{m['model']}`"
        f" ({', '.join(m['resolved_models']) or 'unknown'}), {m['at']}, {m['seconds']}s.",
        "",
    ]
    if not m["metadata_included"]:
        out += ["> Stars, description and release were not available: the judge saw only the name and README.", ""]
    out += [
        "| Metric | Value |",
        "|---|---|",
        f"| Accuracy | {s['accuracy']:.1%} |",
        f"| Accuracy per run | {runs} |",
        *(f"| Accuracy on `{v}` | {a:.1%} |" for v, a in s["accuracy_by_label"].items()),
        f"| Same verdict every run | {s['stable_repos']} of {s['total_repos']} repos |",
        f"| Mean agreement with the most common verdict | {s['mean_agreement']:.1%} |",
        f"| Fit/not-fit swaps | {s['opposite_errors']} of {judged} |",
        f"| No verdict | {s['failed']} of {judged} |",
        f"| Claude calls | {s['claude_calls']} |",
        *(f"| {f.replace('_', ' ').capitalize()} | {n:,} |" for f, n in s["tokens"].items()),
        f"| List-price cost | ${s['cost_usd']:.2f} |",
        "",
        "## Confusion matrix",
        "",
        "Rows are the confirmed label, columns the judge's verdict.",
        "",
        "| | " + " | ".join((*VERDICTS, FAILED)) + " |",
        "|---|---|---|---|---|",
        *(f"| **{e}** | " + " | ".join(str(n) for n in row.values()) + " |" for e, row in s["confusion"].items()),
        "",
        "## Per repository",
        "",
        "| Repository | Label | Verdicts | Correct | Agreement |",
        "|---|---|---|---|---|",
    ]
    for repo, r in sorted(s["repos"].items(), key=lambda kv: (kv[1]["accuracy"], kv[1]["agreement"], kv[0])):
        counts = ", ".join(f"{v} ×{n}" for v, n in Counter(r["verdicts"]).most_common())
        out.append(f"| `{repo}` | {r['expected']} | {counts} | {r['accuracy']:.0%} | {r['agreement']:.0%} |")
    return "\n".join(out) + "\n"


def compare(a: dict, b: dict, samples: int = 10000) -> dict:
    """Paired difference b - a. The interval resamples repositories, the unit that limits certainty."""
    ra, rb = a["summary"]["repos"], b["summary"]["repos"]
    for field in ("answer_key", "profile", "inputs"):
        if a["meta"]["sha256"][field] != b["meta"]["sha256"][field]:
            raise ValueError(f"not comparable: {field} differs")
    if a["meta"]["resolved_models"] != b["meta"]["resolved_models"] or a["meta"]["runs"] != b["meta"]["runs"]:
        raise ValueError("not comparable: model or number of runs differs")
    rng = random.Random(0)
    out = {}
    for metric in ("accuracy", "agreement"):
        diffs = [rb[r][metric] - ra[r][metric] for r in ra]
        means = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(samples))
        out[metric] = {
            "difference": _mean(diffs),
            "interval_95": [round(means[int(samples * 0.025)], 4), round(means[int(samples * 0.975) - 1], 4)],
            "better": [r for r in ra if rb[r][metric] > ra[r][metric]],
            "worse": [r for r in ra if rb[r][metric] < ra[r][metric]],
        }
    return out


def cmd_compare(args) -> None:
    a, b = (json.loads(p.read_text()) for p in (args.a, args.b))
    print(json.dumps({"from": a["meta"]["name"], "to": b["meta"]["name"], **compare(a, b)}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    fetch, run, comp, accept = (sub.add_parser(n) for n in ("fetch", "run", "compare", "accept"))
    for p in (fetch, run):
        p.add_argument("--key", type=Path, default=HERE / "dev.yaml")
        p.add_argument("--cache", type=Path, default=HERE / "cache")
    fetch.add_argument("--refresh", action="store_true", help="refetch inputs that are already cached")
    source = fetch.add_mutually_exclusive_group()
    source.add_argument("--metadata", type=Path, help="JSON {repo: {stars, description, latest_release}}, not the API")
    source.add_argument("--no-metadata", action="store_true", help="cache READMEs only")
    run.add_argument("--name", required=True)
    run.add_argument("--src", type=Path, default=ROOT / "src", help="src/ directory of the judge to evaluate")
    run.add_argument("--profile", type=Path, default=ROOT / "profile.md")
    run.add_argument("--runs", type=int, default=5)
    run.add_argument("--workers", type=int, default=8)
    run.add_argument("--out", type=Path, default=HERE / "results")
    comp.add_argument("a", type=Path)
    comp.add_argument("b", type=Path)
    accept.add_argument("result", type=Path)
    accept.add_argument("--allow-drop", action="store_true", help="accept a result worse than the current one")
    args = ap.parse_args()
    {"fetch": cmd_fetch, "run": cmd_run, "compare": cmd_compare, "accept": cmd_accept}[args.cmd](args)


if __name__ == "__main__":
    main()
