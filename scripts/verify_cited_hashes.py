#!/usr/bin/env python3
"""Fail-closed check that every commit cited by a closure record stays reachable.

Hex tokens of 7-12 or exactly 40 characters (abbreviated and full git names;
longer runs are sha256 prefixes or numeric data) are collected from every tracked ``*.md``, ``*.json``
and ``*.jsonl`` file under the scanned roots. Each token is resolved against the
local object store. A token that resolves to a commit must be reachable from
HEAD or from a tag (the ``archive/*`` tags preserve every published branch).
Tokens that do not resolve, or resolve to a blob or tree, are counted but not
failed: many are sha256 prefixes, and some name commits that were never pushed.

Run it in a fresh full clone with all tags fetched.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOTS = ("level4/closure_proofs", "docs", "closure")
TOKEN = re.compile(r"(?<![0-9A-Za-z])(?:[0-9a-f]{40}|[0-9a-f]{7,12})(?![0-9A-Za-z])")
SUFFIXES = (".md", ".json", ".jsonl")


def git(*args: str, stdin: str | None = None) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, text=True, capture_output=True,
        input=stdin, encoding="utf-8",
    ).stdout


def tracked_files(roots: tuple[str, ...]) -> list[str]:
    out = git("ls-files", "-z", "--", *roots)
    return [p for p in out.split("\0") if p.endswith(SUFFIXES)]


def collect_tokens(files: list[str]) -> dict[str, str]:
    tokens: dict[str, str] = {}
    for rel in files:
        try:
            text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for tok in TOKEN.findall(text):
            if tok.isdigit():
                continue
            tokens.setdefault(tok, rel)
    return tokens


def resolve(tokens: list[str]) -> dict[str, tuple[str, str]]:
    if not tokens:
        return {}
    out = git("cat-file", "--batch-check=%(objectname) %(objecttype)",
              stdin="\n".join(tokens) + "\n").splitlines()
    result = {}
    for tok, line in zip(tokens, out):
        parts = line.split()
        if len(parts) == 2 and parts[1] in {"commit", "tree", "blob", "tag"}:
            result[tok] = (parts[0], parts[1])
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", nargs="*", default=list(DEFAULT_ROOTS))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    files = tracked_files(tuple(args.roots))
    tokens = collect_tokens(files)
    resolved = resolve(sorted(tokens))
    from_head = set(git("rev-list", "HEAD").split())
    from_any = from_head | set(git("rev-list", "--tags").split())

    commits = {t: v[0] for t, v in resolved.items() if v[1] == "commit"}
    unreachable = sorted(t for t, sha in commits.items() if sha not in from_any)
    tag_only = sorted(t for t, sha in commits.items() if sha not in from_head and sha in from_any)
    report = {
        "schema": "rebaseguard.verify-cited-hashes.v1",
        "head": git("rev-parse", "HEAD").strip(),
        "files_scanned": len(files),
        "hex_tokens": len(tokens),
        "resolved_commits": len(commits),
        "resolved_non_commit_objects": sum(1 for v in resolved.values() if v[1] != "commit"),
        "unresolved_tokens": len(tokens) - len(resolved),
        "commits_reachable_from_head": len(commits) - len(tag_only) - len(unreachable),
        "commits_reachable_only_via_tags": len(tag_only),
        "unreachable_commits": [{"token": t, "cited_in": tokens[t]} for t in unreachable],
        "pass": not unreachable,
    }
    text = json.dumps(report, indent=1, sort_keys=True)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
