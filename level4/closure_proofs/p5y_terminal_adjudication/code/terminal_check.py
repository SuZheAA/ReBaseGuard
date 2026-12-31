#!/usr/bin/env python3
"""P5Y terminal theorem-instantiation checker (stdlib only, read-only, no science).

Every premise status is derived from a committed owner record read from disk; nothing is
hard-coded as a result. The table is rebuilt from those statuses by fixed rules and compared
with THEOREM_INSTANTIATION_TABLE.json.

    python -X utf8 -B code/terminal_check.py build   # print the rebuilt table
    python -X utf8 -B code/terminal_check.py verify  # rebuild and compare; exit 1 on mismatch
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

NS = Path(__file__).resolve().parents[1]
REPO = NS.parents[2]
CP = "level4/closure_proofs"
TABLE = NS / "THEOREM_INSTANTIATION_TABLE.json"

DETECTORS = ("CUSUM", "SR")
MS = (1, 2, 3, 5)

SOURCES = {
    "P5_THEOREM": f"{CP}/p5_nonlinear_dynamics/THEOREM.md",
    "FORWARD_AUDIT": f"{CP}/p5y_k2k5_forward_audit/FORWARD_AUDIT.md",
    "K1_OWNER": f"{CP}/p5y_k1_successor_final_adjudication/evidence/FINAL_ADJUDICATION.json",
    "K2K3_OWNER": f"{CP}/p5y_k2_k3_final_countersignature/FINAL_COUNTERSIGNATURE.json",
    "K4_OWNER": f"{CP}/p5y_k4r1_final_adjudication/K4R1_FINAL_VERDICT.json",
    "K5_STATUS": f"{CP}/p5y_k5_remaining_cell_closure/K5_STATUS.md",
    "R5_MAP": f"{CP}/p5y_k5_tail_c2_closure/evidence/coverage/K5_COVERAGE_MAP_R5.json",
    "K5B_COUNTERSIGNATURE": f"{CP}/p5y_k5b_independent_countersignature/README.md",
    "AUX3_SR": f"{CP}/p5y_k1_sr_o9_aux3_successor/config/AUX3_SR_RECORD.json",
}

ESTABLISHED = "ESTABLISHED"
REDUCED = "ESTABLISHED_BY_REDUCTION"
COVERED = "COVERAGE_COMPLETE_K5B_APPLICATION_NOT_ADJUDICATED"
OPEN = "OPEN"
NOT_ATTEMPTED = "NOT_ATTEMPTED"
NOT_LOCATED = "NOT_LOCATED"
MISSING = "SOURCE_MISSING_OR_CHANGED"


def read(rel: str, root: Path = REPO) -> str | None:
    p = root / rel
    return p.read_text(encoding="utf-8") if p.is_file() else None


def sha256(rel: str, root: Path = REPO) -> str | None:
    p = root / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def _json(rel: str, root: Path):
    t = read(rel, root)
    try:
        return json.loads(t) if t is not None else None
    except json.JSONDecodeError:
        return None


def premises(root: Path = REPO) -> dict:
    """Premise status per (D, m), each with the evidence string it was read from."""
    thm = read(SOURCES["P5_THEOREM"], root) or ""
    fwd = read(SOURCES["FORWARD_AUDIT"], root) or ""
    k1 = _json(SOURCES["K1_OWNER"], root) or {}
    k23 = _json(SOURCES["K2K3_OWNER"], root) or {}
    k4 = _json(SOURCES["K4_OWNER"], root) or {}
    k5s = read(SOURCES["K5_STATUS"], root) or ""
    r5 = _json(SOURCES["R5_MAP"], root) or {}
    k5b = read(SOURCES["K5B_COUNTERSIGNATURE"], root) or ""
    aux3 = _json(SOURCES["AUX3_SR"], root) or {}

    h1 = ESTABLISHED if re.search(r"## T3\. Symmetry\s+—\s+EXACT THEOREM", thm) and \
        re.search(r"\(H1\)\s+R is continuous and odd\s+\[T3 exact", thm) else MISSING

    sv = k1.get("scientific_verdict") or {}
    k1_closed = sv.get("k1_successor_verdict") == "K1_SUCCESSOR_CLOSED" and sv.get("residual_blockers") == "NONE"
    k1_det = {"CUSUM": k1_closed and sv.get("cusum_successor_science") == "PASS",
              "SR": k1_closed and sv.get("sr_successor_science") == "PASS"}

    scope = k4.get("K4_SCOPE", "")
    k4_closed = (k4.get("K4R1_SUCCESSOR_VERDICT") == "CLOSED" and k4.get("K4_RESIDUAL_BLOCKERS") == "NONE"
                 and k4.get("THRESHOLDS_RELAXED") is False and k4.get("SCOPE_NARROWED") is False)
    k4_scope_ok = "H2 on (0, 2]" in scope and "D in {CUSUM, SR}" in scope and "m in {1,2,3,5}" in scope

    reduction = bool(re.search(r"K4\(H2\)\s+->\s+K1\(H3b\)\s+MATHEMATICAL\s+for e >= 2, \|R\| < 2 <= e already excludes a",
                               fwd))

    k23_status = k23.get("status") or {}
    k23_sig = k23.get("independent_countersignature") or {}
    k2 = ESTABLISHED if k23_status.get("K2") == "CLOSED" and k23_sig.get("K2") == "PASS" else MISSING

    per_m = {k: (v or {}).get("open_ranges") for k, v in (r5.get("per_m") or {}).items()}
    k5b_ok = "K5_B_INDEPENDENT_REVIEW = PASS_WITH_SCOPE_LIMITATION" in k5b and "K5_B_LOGICAL_STATUS      = SUFFICIENT_ONLY" in k5b
    sr_row = re.search(r"^\| SR K5 \| NOT STARTED", k5s, re.M) is not None
    aux3_fail = aux3.get("classification") == "AUX3_SR_FEASIBILITY_FAIL"
    s_cont = NOT_LOCATED

    out = {}
    for d in DETECTORS:
        for m in MS:
            key = f"{d}|m={m}"
            h3b = ESTABLISHED if k1_det[d] else MISSING
            h2_local = ESTABLISHED if (k4_closed and k4_scope_ok) else MISSING
            h2_global = REDUCED if (h2_local == ESTABLISHED and h3b == ESTABLISHED and reduction) else MISSING
            if d == "CUSUM":
                rng = per_m.get(str(m))
                if rng is None or r5.get("detector") not in (None, "CUSUM"):
                    h3a = MISSING
                elif rng == [] and k5b_ok:
                    h3a = COVERED
                else:
                    h3a = OPEN
            else:
                h3a = NOT_ATTEMPTED if (sr_row and aux3_fail) else MISSING
            out[key] = {"H1": h1, "H2_on_0_2": h2_local, "H3b": h3b, "T8_reduction": h2_global,
                        "H3a": h3a, "S_continuous_at_0": s_cont, "K2_s_min_positive": k2,
                        "open_ranges_r5": per_m.get(str(m)) if d == "CUSUM" else None}
    return out


def conclude(p: dict) -> dict:
    def t8():
        if p["H1"] == ESTABLISHED and p["T8_reduction"] == REDUCED:
            return "UNCONDITIONAL_PROPOSED_PENDING_ADJUDICATION"
        return "CONDITIONAL"

    def t9():
        if p["H1"] == ESTABLISHED and p["H2_on_0_2"] == ESTABLISHED and p["H3b"] == ESTABLISHED:
            if p["H3a"] == COVERED:
                return "CONDITIONAL_ON_H3a_ADJUDICATION"
            return "CONDITIONAL_ON_H3a"
        return "CONDITIONAL"

    def t10():
        base = t9()
        if base == "CONDITIONAL":
            return base
        return base + "_AND_S_CONTINUITY"

    return {"T8": t8(), "T9": t9(), "T10": t10()}


def build(root: Path = REPO) -> dict:
    prem = premises(root)
    rows = {k: {"premises": v, "conclusions": conclude(v)} for k, v in prem.items()}
    return {
        "schema": "rebaseguard.p5y.terminal-instantiation.v1",
        "sources": {k: {"path": v, "sha256": sha256(v, root)} for k, v in SOURCES.items()},
        "rows": rows,
    }


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "verify"
    table = build()
    if mode == "build":
        print(json.dumps(table, indent=1, ensure_ascii=False))
        return 0
    if mode == "write":
        TABLE.write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0
    committed = json.loads(TABLE.read_text(encoding="utf-8"))
    ok = committed == table
    bad = [k for k in SOURCES if table["sources"][k]["sha256"] is None]
    print(json.dumps({"table_matches": ok, "missing_sources": bad, "pass": ok and not bad}, indent=1))
    return 0 if ok and not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
