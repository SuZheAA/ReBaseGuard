"""Checkpoint-E (R2 result) git-based invariants."""
from __future__ import annotations
import subprocess
from pathlib import Path

NS = Path(__file__).resolve().parents[1]
ROOT = NS.parents[2]
REL_NS = NS.relative_to(ROOT).as_posix()
P5 = "level4/closure_proofs/p5_nonlinear_dynamics"
P5_COMMIT = "0000000000000000000000000000000000000000"
CHAIN = ["0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000",
         "0000000000000000000000000000000000000000"]
ANCHOR_D = CHAIN[-1]
R1_RESULT = CHAIN[-2]


def _git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()


def test_no_r2_result_in_the_checkpoint_d_anchor():
    listing = _git("ls-tree", "-r", "--name-only", ANCHOR_D, "--", REL_NS).split()
    for f in ("r2_benchmark.json", "r2_selftest.json"):
        assert not any(p.endswith(f) for p in listing), f


def test_original_p5_byte_identical():
    assert _git("rev-parse", f"HEAD:{P5}") == _git("rev-parse", f"{P5_COMMIT}:{P5}")


def test_prior_campaign_namespaces_untouched_by_r2():
    for sub in ("certified_method_repair_ra", "compute_optimization_r1"):
        p = f"{REL_NS}/{sub}"
        assert _git("rev-parse", f"HEAD:{p}") == _git("rev-parse", f"{R1_RESULT}:{p}")


def test_full_chain_intact_and_unsquashed():
    for c in CHAIN:
        assert _git("merge-base", "--is-ancestor", c, "HEAD") == ""
    assert _git("rev-list", "--parents", "-n", "1", ANCHOR_D).split()[1] == R1_RESULT


def test_no_campaign_commit_wrote_outside_p5x():
    for c in CHAIN:
        files = _git("show", "--name-only", "--pretty=format:", c).split()
        outside = [f for f in files if f and not f.startswith(REL_NS)]
        assert not outside, f"{c} touched {outside}"
