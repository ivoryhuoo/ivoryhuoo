#!/usr/bin/env python3
"""Writes the latest commits to Ivory's City into the README's Construction Log.

Replaces everything between the CONSTRUCTION-LOG markers in README.md. Reads
SITE_REPO (owner/name), LOG_LENGTH and, optionally, GH_TOKEN from the environment.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = os.environ.get("SITE_REPO", "ivoryhuoo/ivoryhuoo.github.io")
LENGTH = int(os.environ.get("LOG_LENGTH", "3"))
README = Path(__file__).resolve().parents[2] / "README.md"
START, END = "<!-- CONSTRUCTION-LOG:START -->", "<!-- CONSTRUCTION-LOG:END -->"


def fetch_commits() -> list[dict]:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/commits?per_page={LENGTH * 3}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "construction-log"},
    )
    token = os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def clean(message: str) -> str:
    """First line of the message, safe to drop into markdown."""
    line = message.strip().splitlines()[0] if message.strip() else "(no message)"
    line = re.sub(r"[<>]", "", line)
    line = re.sub(r"([\\`*_\[\]|])", r"\\\1", line)
    return line[:90] + ("…" if len(line) > 90 else "")


def render(commits: list[dict]) -> str:
    rows = []
    for c in commits:
        if len(c.get("parents", [])) > 1:  # skip merge commits
            continue
        when = datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00"))
        rows.append(
            f"| {when.day} {when:%b %Y} | {clean(c['commit']['message'])} | "
            f"[`{c['sha'][:7]}`]({c['html_url']}) |"
        )
        if len(rows) == LENGTH:
            break
    if not rows:
        return "_No construction this week. The crane is on a coffee break._"
    return "| Date | What went up | Commit |\n| :-- | :-- | :-- |\n" + "\n".join(rows)


def main() -> int:
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print("Construction Log markers not found in README.md", file=sys.stderr)
        return 1
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{render(fetch_commits())}\n{END}{tail}"
    if new != text:
        README.write_text(new, encoding="utf-8")
        print("Construction Log updated")
    else:
        print("Construction Log already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
