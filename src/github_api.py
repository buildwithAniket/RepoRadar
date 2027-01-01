"""GitHub API helpers for RepoRadar.

Minimal, read-only calls:
- Repository metadata (stars, description)
- Latest release published_at
- README excerpt (raw.githubusercontent.com, never sent the token)

Uses GITHUB_TOKEN when set, for a higher rate limit; works without it.
"""

from __future__ import annotations

import os
import time
from typing import TypedDict

import requests

GH_BASE = "https://api.github.com"
UA = "RepoRadarV3Agent"


class RepoMeta(TypedDict):
    stars: int
    description: str


def _headers() -> dict[str, str]:
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_repo_metadata(full_name: str) -> RepoMeta:
    """Return ``stars`` and ``description`` for *full_name* (owner/name)."""
    from logger import log

    url = f"{GH_BASE}/repos/{full_name}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            meta: RepoMeta = {
                "stars": data.get("stargazers_count", 0),
                "description": (data.get("description") or "").strip(),
            }
            log.debug("API metadata for %s: %d★", full_name, meta["stars"])
            return meta
        log.warning("GitHub API returned %d for %s", resp.status_code, full_name)
    except Exception as e:
        log.error("GitHub API metadata failed for %s: %s", full_name, e)
    return RepoMeta(stars=0, description="")


def get_latest_release(full_name: str) -> str | None:
    """Return the ``published_at`` timestamp of the latest release, or None."""
    from logger import log

    url = f"{GH_BASE}/repos/{full_name}/releases/latest"
    try:
        resp = requests.get(url, headers=_headers(), timeout=10)
        if resp.status_code == 200:
            published = resp.json().get("published_at")
            log.debug("API release for %s: %s", full_name, published)
            return published
        if resp.status_code == 404:
            log.debug("No releases for %s", full_name)
            return None
        log.warning("GitHub API releases returned %d for %s", resp.status_code, full_name)
    except Exception as e:
        log.error("GitHub API release failed for %s: %s", full_name, e)
    return None


_README_NAMES = ("README.md", "readme.md", "README.rst", "README")
_README_RETRY_SECONDS = 2


def get_readme_excerpt(full_name: str, max_chars: int = 8000) -> str:
    """Return the first *max_chars* of the repo README, or "" when none is found.

    Reads raw.githubusercontent.com directly: no REST API call, no token. Raises
    ``RuntimeError`` when a download still fails after one retry, so an outage is
    never mistaken for a missing README.
    """
    from logger import log

    for attempt in range(2):
        if attempt:
            time.sleep(_README_RETRY_SECONDS)
        failure = ""
        for fname in _README_NAMES:
            url = f"https://raw.githubusercontent.com/{full_name}/HEAD/{fname}"
            try:
                resp = requests.get(url, headers={"User-Agent": UA}, timeout=10)
            except Exception as e:
                failure = f"{fname}: {e}"
                log.warning("README fetch failed for %s/%s", full_name, failure)
                continue
            if resp.status_code == 200:
                log.debug("README for %s: %s", full_name, fname)
                return resp.text[:max_chars]
            log.debug("README %s for %s returned %d", fname, full_name, resp.status_code)
            if resp.status_code != 404:
                failure = f"{fname}: HTTP {resp.status_code}"
        if not failure:
            log.warning("No README found for %s", full_name)
            return ""
    raise RuntimeError(f"README download failed for {full_name}: {failure}")
