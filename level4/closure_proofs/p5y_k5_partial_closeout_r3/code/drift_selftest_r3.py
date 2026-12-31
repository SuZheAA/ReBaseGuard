#!/usr/bin/env python3
"""Drift self-test for the R3 checker (administrative; no science).

Builds a throwaway `git clone --shared --no-checkout` of this repository under --workdir
(outside the repository), then, one scenario at a time, writes commits and refs into the
clone only (plumbing: temporary index, write-tree, commit-tree) and runs the R3 adjudication
phase against the clone. The real repository's refs are never written; the clone is deleted.

Scenarios include the two R2 freeze-review blockers: B1 (a new carrier bundled with an
owner-record edit) and B2 (a K-state claim in prose at a new path).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import closeout_checks_r3 as c3  # noqa: E402

K5_STATUS = "level4/closure_proofs/p5y_k5_remaining_cell_closure/K5_STATUS.md"
K4_OWNER = "level4/closure_proofs/p5y_k4r1_final_adjudication/K4R1_FINAL_VERDICT.json"
ALLOWED_FILE = f"{c3.NS_REL}/adjudication/K5_CUSUM_FINAL_ADJUDICATION_R3.md"


def g(repo, *a, env=None, stdin=None):
    r = subprocess.run(["git", *a], cwd=repo, text=True, capture_output=True, env=env, input=stdin, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(f"git {a}: {r.stderr.strip()[:200]}")
    return r.stdout.strip()


def commit(clone, parents, changes, msg="selftest"):
    idx = Path(clone) / "selftest.index"
    env = {**os.environ, "GIT_INDEX_FILE": str(idx), "GIT_AUTHOR_NAME": "selftest", "GIT_AUTHOR_EMAIL": "selftest@invalid",
           "GIT_COMMITTER_NAME": "selftest", "GIT_COMMITTER_EMAIL": "selftest@invalid"}
    g(clone, "read-tree", parents[0], env=env)
    for path, data in changes.items():
        if data is None:
            g(clone, "update-index", "--force-remove", path, env=env)
        else:
            blob = g(clone, "hash-object", "-w", "--stdin", stdin=data)
            g(clone, "update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
    tree = g(clone, "write-tree", env=env)
    idx.unlink(missing_ok=True)
    args = ["commit-tree", tree, "-m", msg]
    for p in parents:
        args += ["-p", p]
    return g(clone, *args, env=env)


def show(clone, rev, path):
    return g(clone, "show", f"{rev}:{path}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", type=Path, default=Path(tempfile.gettempdir()))
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    pins = json.loads((c3.REPO / c3.PINS_REL).read_text(encoding="utf-8"))
    allow = json.loads((c3.REPO / c3.ALLOW_REL).read_text(encoding="utf-8"))
    work = Path(tempfile.mkdtemp(prefix="r3_selftest_", dir=a.workdir))
    clone = work / "clone"
    real_refs_before = g(c3.REPO, "for-each-ref", "--format=%(refname) %(objectname)")
    results = []
    try:
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(c3.REPO), str(clone)], check=True)
        common = ("rev-parse", "--path-format=absolute", "--git-common-dir")
        if Path(g(clone, *common)).resolve() == Path(g(c3.REPO, *common)).resolve():
            raise RuntimeError("clone shares the real common dir")
        for t in g(c3.REPO, "tag", "-l").split():
            g(clone, "update-ref", f"refs/tags/{t}", g(c3.REPO, "rev-parse", f"refs/tags/{t}"))
        base = g(clone, "rev-parse", "HEAD")

        def scenario(name, expect_pass, rev, setup=None, undo=None):
            if setup:
                setup()
            try:
                res = c3.run("adjudication", repo=clone, rev=rev, base=base, pins=pins, allow=allow)
            except Exception as exc:  # noqa: BLE001
                res = {"pass": False, "verdict": "STOP_DISCOVERY_ERROR", "checks": {}, "error": repr(exc)}
            finally:
                if undo:
                    undo()
            failed = sorted(k for k, v in res.get("checks", {}).items() if not v["pass"])
            results.append({"scenario": name, "expected": "CONTINUE" if expect_pass else "STOP",
                            "observed": res["verdict"], "failed_checks": failed, "ok": res["pass"] == expect_pass})

        scenario("S0 no change", True, base)
        k5 = show(clone, base, K5_STATUS)
        s1 = commit(clone, [base], {K5_STATUS: k5 + "\n", "level4/closure_proofs/new_line/K5_COVERAGE_MAP_R6.json":
                                    '{"schema": "x.coverage-map.v6", "K5_COVERAGE_COMPLETE": false}\n'})
        scenario("S1 (R2 B1) owner-record edit bundled with a new coverage map", False, s1)
        s2 = commit(clone, [base], {"level4/closure_proofs/p5y_k4r1_final_adjudication/review/LATE_REVIEW.md":
                                    "K4R1 adjudication REJECTED. The public status is K4 OPEN.\n"})
        scenario("S2 (R2 B2) prose K-state claim at a new path", False, s2)
        k4 = json.loads(show(clone, base, K4_OWNER))
        k4["non_blocking_notes"] = ["late edit"]
        s3 = commit(clone, [base], {K4_OWNER: json.dumps(k4, indent=1)})
        scenario("S3 owner-record edit in an unparsed field", False, s3)
        tag = "p5y-k4-successor-closed"
        orig = g(clone, "rev-parse", f"refs/tags/{tag}")
        scenario("S4 binding tag rewound", False, base,
                 lambda: g(clone, "update-ref", f"refs/tags/{tag}", g(clone, "rev-parse", f"{orig}^^{{commit}}")),
                 lambda: g(clone, "update-ref", f"refs/tags/{tag}", orig))
        s5 = commit(clone, [base], {ALLOWED_FILE: "# placeholder\nK5_INCONCLUSIVE\n"})
        scenario("S5 change inside the adjudication allowlist", True, s5)
        btag = "archive/governance/c12r2/cell306-pending-result"
        borig = g(clone, "rev-parse", f"refs/tags/{btag}")
        scenario("S6 blob-valued governance tag retargeted", False, base,
                 lambda: g(clone, "update-ref", f"refs/tags/{btag}", g(clone, "hash-object", "-w", "--stdin", stdin="x\n")),
                 lambda: g(clone, "update-ref", f"refs/tags/{btag}", borig))
        readme = show(clone, base, "README.md")
        s7a = commit(clone, [base], {"README.md": readme + "\nK5 = CLOSED\n"})
        s7 = commit(clone, [s7a], {"README.md": readme})
        scenario("S7 change then revert (net diff empty)", False, s7)
        side = commit(clone, [base], {ALLOWED_FILE: "# side\n"})
        s8 = commit(clone, [base, side], {ALLOWED_FILE: "# side\n", "docs/research_synthesis/README.md":
                                          show(clone, base, "docs/research_synthesis/README.md") + "\nP5Y = CLOSED\n"})
        scenario("S8 evil merge edits a non-allowlisted file", False, s8)
        scenario("S9 binding tag deleted", False, base,
                 lambda: g(clone, "update-ref", "-d", f"refs/tags/{tag}"),
                 lambda: g(clone, "update-ref", f"refs/tags/{tag}", orig))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    real_refs_after = g(c3.REPO, "for-each-ref", "--format=%(refname) %(objectname)")
    out = {"schema": "rebaseguard.p5y.k5.partial-closeout-r3.drift-selftest.v1",
           "real_repository_refs_unchanged": real_refs_before == real_refs_after,
           "scenarios": results,
           "pass": all(r["ok"] for r in results) and real_refs_before == real_refs_after}
    text = json.dumps(out, indent=1)
    if a.out:
        a.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
