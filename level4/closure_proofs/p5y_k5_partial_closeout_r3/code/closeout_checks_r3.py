#!/usr/bin/env python3
"""K5 PARTIAL closeout R3 / P5Y terminal freeze: fail-closed administrative checks.

stdlib + read-only git. Runs no scientific code. Imports two modules only:
  * the frozen R2 checker, for its wording scan (r2_findings), unchanged;
  * the P5Y terminal checker, for its table rebuild.

Phases:
  --phase freeze        pre-freeze: owner pins, ref pins, coverage, wording hygiene, table rebuild
  --phase adjudication  adds I01 identity and D01 drift against the freeze commit
  --phase publication   as adjudication with the publication allowlist, plus W01 on publication text
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

NS = Path(__file__).resolve().parents[1]
REPO = NS.parents[2]
NS_REL = "level4/closure_proofs/p5y_k5_partial_closeout_r3"
PINS_REL = f"{NS_REL}/config/R3_PINS.json"
ALLOW_REL = f"{NS_REL}/config/R3_ALLOWLIST.json"
PROTOCOL_REL = f"{NS_REL}/protocol/K5_PARTIAL_CLOSEOUT_PROTOCOL_R3.md"
R2_CHECKER = "level4/closure_proofs/p5y_k5_partial_closeout_r2/code/closeout_checks_r2.py"
TERMINAL_CHECKER = "level4/closure_proofs/p5y_terminal_adjudication/code/terminal_check.py"
R6_NAME = re.compile(r"(?i)coverage[_-]?map[_-]?r6|coverage-map\.v6")


def git(repo: Path, *args: str, stdin: str | None = None) -> str:
    r = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True, input=stdin, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)[:120]} failed: {r.stderr.strip()[:200]}")
    return r.stdout


def load(repo: Path, rel: str, rev: str | None = None) -> dict:
    text = git(repo, "show", f"{rev}:{rel}") if rev else (repo / rel).read_text(encoding="utf-8")
    return json.loads(text)


def _module(path: Path, name: str):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strip_markup(text: str) -> str:
    text = re.sub(r"(?m)^\s*(>\s*)+", "", text)
    return re.sub(r"(?<![A-Za-z0-9])_{1,2}([^_\n]+?)_{1,2}(?![A-Za-z0-9])", r"\1", text)


def wording_findings(text: str) -> list:
    r2 = _module(REPO / R2_CHECKER, "closeout_checks_r2")
    return r2.r2_findings(strip_markup(text))


# ---------------------------------------------------------------- checks (repo-parametric)

def check_owner_pins(repo: Path, pins: dict, rev: str) -> dict:
    bad = {}
    for rel, blob in pins["owner_blobs"].items():
        try:
            got = git(repo, "rev-parse", f"{rev}:{rel}").strip()
        except RuntimeError:
            got = None
        if got != blob:
            bad[rel] = got
    return {"pass": not bad, "mismatch": bad}


def check_ref_pins(repo: Path, pins: dict) -> dict:
    bad = {}
    for ref, obj in pins["ref_pins"].items():
        try:
            got = git(repo, "rev-parse", "--verify", "-q", f"refs/tags/{ref}^{{}}").strip()
        except RuntimeError:
            got = None
        if got != obj:
            bad[ref] = got
    return {"pass": not bad, "mismatch": bad}


def check_no_r6(repo: Path, rev: str) -> dict:
    hits = [p for p in git(repo, "ls-tree", "-r", "--name-only", rev).splitlines() if R6_NAME.search(p)]
    return {"pass": not hits, "hits": hits}


def changed_paths(repo: Path, base: str, rev: str) -> list:
    """Every path touched by any commit in base..rev, merges included (-m), plus the net diff."""
    per_commit = git(repo, "log", "-m", "--format=", "--name-only", f"{base}..{rev}").split()
    net = git(repo, "diff", "--name-only", base, rev).split()
    return sorted(set(per_commit) | set(net))


def check_drift(repo: Path, base: str, rev: str, allowed: list) -> dict:
    paths = changed_paths(repo, base, rev)
    stray = [p for p in paths if not any(fnmatch.fnmatchcase(p, a) for a in allowed)]
    return {"pass": not stray, "changed": paths, "not_allowlisted": stray,
            "verdict": "CONTINUE" if not stray else "STOP_UNEXPECTED_CHANGE"}


def check_identity(repo: Path, frozen: list, rev: str, phase: str) -> dict:
    log = git(repo, "log", "--diff-filter=A", "--format=%H", rev, "--", PROTOCOL_REL).split()
    if len(log) != 1:
        return {"pass": False, "reason": f"expected exactly one commit adding the protocol, found {len(log)}"}
    freeze = log[0]
    bad = {}
    for rel in frozen:
        if phase == "publication" and rel.endswith("/README.md"):
            continue
        a = git(repo, "rev-parse", f"{freeze}:{rel}").strip()
        b = git(repo, "rev-parse", f"{rev}:{rel}").strip()
        w = git(repo, "hash-object", "--", rel).strip() if (repo / rel).is_file() else None
        if not (a == b == w):
            bad[rel] = {"freeze": a, "head": b, "worktree": w}
    return {"pass": not bad, "freeze_commit": freeze, "mismatch": bad}


def check_publication_wording(repo: Path, base: str, rev: str, files: list) -> dict:
    hits = {}
    for rel in files:
        try:
            diff = git(repo, "diff", "-U0", base, rev, "--", rel)
        except RuntimeError:
            continue
        added = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        f = wording_findings(added)
        if f:
            hits[rel] = f
    return {"pass": not hits, "hits": hits}


# ---------------------------------------------------------------- driver

def run(phase: str, repo: Path = REPO, rev: str = "HEAD", base: str | None = None,
        pins: dict | None = None, allow: dict | None = None) -> dict:
    pins = pins or load(repo, PINS_REL)
    allow = allow or load(repo, ALLOW_REL)
    checks = {
        "O01_owner_record_pins": check_owner_pins(repo, pins, rev),
        "R01_ref_pins": check_ref_pins(repo, pins),
        "C01_no_r6_coverage_map": check_no_r6(repo, rev),
    }
    if repo == REPO:
        term = _module(REPO / TERMINAL_CHECKER, "terminal_check")
        committed = json.loads((REPO / "level4/closure_proofs/p5y_terminal_adjudication/THEOREM_INSTANTIATION_TABLE.json")
                               .read_text(encoding="utf-8"))
        checks["T01_terminal_table_rebuild"] = {"pass": committed == term.build()}
        hygiene = {}
        for rel in allow["wording_hygiene_files"]:
            f = wording_findings((REPO / rel).read_text(encoding="utf-8"))
            if f:
                hygiene[rel] = f
        checks["W00_frozen_text_wording_hygiene"] = {"pass": not hygiene, "hits": hygiene}
    if phase in ("adjudication", "publication"):
        ident = check_identity(repo, allow["frozen_files"], rev, phase) if repo == REPO else {"pass": True, "skipped": "selftest"}
        checks["I01_frozen_identity"] = ident
        anchor = base or ident.get("freeze_commit")
        allowed = allow["phases"]["adjudication"] + (allow["phases"]["publication"] if phase == "publication" else [])
        checks["D01_drift_fail_closed"] = check_drift(repo, anchor, rev, allowed)
        if phase == "publication":
            checks["W01_publication_wording"] = check_publication_wording(repo, anchor, rev, allow["phases"]["publication"])
    ok = all(c["pass"] for c in checks.values())
    return {"schema": "rebaseguard.p5y.k5.partial-closeout-r3.checks.v1", "phase": phase,
            "head": git(repo, "rev-parse", rev).strip(), "checks": checks, "pass": ok,
            "verdict": "CONTINUE" if ok else "STOP"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=("freeze", "adjudication", "publication"), required=True)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    try:
        res = run(a.phase)
    except Exception as exc:  # fail closed
        res = {"phase": a.phase, "pass": False, "verdict": "STOP_DISCOVERY_ERROR", "error": repr(exc)}
    text = json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True)
    if a.out:
        a.out.write_text(text + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("phase", "pass", "verdict")}, indent=1))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
