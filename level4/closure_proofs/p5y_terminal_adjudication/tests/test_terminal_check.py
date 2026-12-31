"""Tests for the P5Y terminal instantiation checker, including mutation controls.

Each control copies only the source files into a temporary root, breaks one premise, and
requires the rebuilt table to downgrade. A control that cannot change the table fails the test.

    python -X utf8 -B tests/test_terminal_check.py
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import terminal_check as tc  # noqa: E402


class Sandbox:
    def __enter__(self):
        self.root = Path(tempfile.mkdtemp(prefix="p5y_terminal_"))
        for rel in tc.SOURCES.values():
            dst = self.root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(tc.REPO / rel, dst)
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.root, ignore_errors=True)

    def edit_text(self, key, old, new):
        p = self.root / tc.SOURCES[key]
        t = p.read_text(encoding="utf-8")
        assert old in t, (key, old)
        p.write_text(t.replace(old, new), encoding="utf-8")

    def edit_json(self, key, fn):
        p = self.root / tc.SOURCES[key]
        d = json.loads(p.read_text(encoding="utf-8"))
        fn(d)
        p.write_text(json.dumps(d), encoding="utf-8")

    def rows(self):
        return tc.build(self.root)["rows"]


class TestCommitted(unittest.TestCase):
    def test_committed_table_matches_rebuild(self):
        committed = json.loads(tc.TABLE.read_text(encoding="utf-8"))
        self.assertEqual(committed, tc.build())

    def test_sandbox_reproduces_repository(self):
        with Sandbox() as s:
            self.assertEqual(s.rows(), tc.build()["rows"])

    def test_expected_shape(self):
        rows = tc.build()["rows"]
        self.assertEqual(len(rows), 8)
        for k, v in rows.items():
            self.assertEqual(v["conclusions"]["T8"], "UNCONDITIONAL_PROPOSED_PENDING_ADJUDICATION", k)
            self.assertNotIn("UNCONDITIONAL", v["conclusions"]["T9"], k)
            self.assertNotIn("UNCONDITIONAL", v["conclusions"]["T10"], k)
            self.assertEqual(v["premises"]["S_continuous_at_0"], tc.NOT_LOCATED)
        for m in (1, 2, 3):
            self.assertEqual(rows[f"CUSUM|m={m}"]["premises"]["H3a"], tc.COVERED)
        self.assertEqual(rows["CUSUM|m=5"]["premises"]["H3a"], tc.OPEN)
        for m in tc.MS:
            self.assertEqual(rows[f"SR|m={m}"]["premises"]["H3a"], tc.NOT_ATTEMPTED)


class TestMutationControls(unittest.TestCase):
    def assert_all_t8_conditional(self, rows):
        for k, v in rows.items():
            self.assertEqual(v["conclusions"]["T8"], "CONDITIONAL", k)

    def test_k4_not_closed(self):
        with Sandbox() as s:
            s.edit_json("K4_OWNER", lambda d: d.update(K4R1_SUCCESSOR_VERDICT="NOT_CLOSED"))
            self.assert_all_t8_conditional(s.rows())

    def test_k4_scope_narrowed(self):
        with Sandbox() as s:
            s.edit_json("K4_OWNER", lambda d: d.update(SCOPE_NARROWED=True))
            self.assert_all_t8_conditional(s.rows())

    def test_k4_scope_text_missing_sr(self):
        with Sandbox() as s:
            s.edit_json("K4_OWNER", lambda d: d.update(K4_SCOPE=d["K4_SCOPE"].replace("D in {CUSUM, SR}", "D in {CUSUM}")))
            self.assert_all_t8_conditional(s.rows())

    def test_k1_residual_blocker(self):
        with Sandbox() as s:
            s.edit_json("K1_OWNER", lambda d: d["scientific_verdict"].update(residual_blockers="SR"))
            self.assert_all_t8_conditional(s.rows())

    def test_k1_sr_science_fail_only_hits_sr(self):
        with Sandbox() as s:
            s.edit_json("K1_OWNER", lambda d: d["scientific_verdict"].update(sr_successor_science="FAIL"))
            rows = s.rows()
            for m in tc.MS:
                self.assertEqual(rows[f"SR|m={m}"]["conclusions"]["T8"], "CONDITIONAL")
                self.assertEqual(rows[f"CUSUM|m={m}"]["conclusions"]["T8"], "UNCONDITIONAL_PROPOSED_PENDING_ADJUDICATION")

    def test_reduction_edge_removed(self):
        with Sandbox() as s:
            s.edit_text("FORWARD_AUDIT", "K4(H2)  -> K1(H3b)   MATHEMATICAL", "K4(H2)  -> K1(H3b)   UNVERIFIED  ")
            self.assert_all_t8_conditional(s.rows())

    def test_oddness_tier_downgraded(self):
        with Sandbox() as s:
            s.edit_text("P5_THEOREM", "## T3. Symmetry  — EXACT THEOREM", "## T3. Symmetry  — NUMERICAL EVIDENCE")
            rows = s.rows()
            self.assert_all_t8_conditional(rows)
            for v in rows.values():
                self.assertEqual(v["conclusions"]["T9"], "CONDITIONAL")

    def test_r5_reopens_m2(self):
        with Sandbox() as s:
            s.edit_json("R5_MAP", lambda d: d["per_m"]["2"].update(open_ranges=[[40, 41]]))
            rows = s.rows()
            self.assertEqual(rows["CUSUM|m=2"]["premises"]["H3a"], tc.OPEN)
            self.assertEqual(rows["CUSUM|m=1"]["premises"]["H3a"], tc.COVERED)

    def test_k5b_countersignature_not_pass(self):
        with Sandbox() as s:
            s.edit_text("K5B_COUNTERSIGNATURE", "PASS_WITH_SCOPE_LIMITATION", "REJECTED")
            for m in (1, 2, 3):
                self.assertEqual(s.rows()[f"CUSUM|m={m}"]["premises"]["H3a"], tc.OPEN)

    def test_sr_k5_row_changed(self):
        with Sandbox() as s:
            s.edit_text("K5_STATUS", "| SR K5 | NOT STARTED", "| SR K5 | RUNNING")
            for m in tc.MS:
                self.assertEqual(s.rows()[f"SR|m={m}"]["premises"]["H3a"], tc.MISSING)

    def test_missing_source(self):
        with Sandbox() as s:
            (s.root / tc.SOURCES["K4_OWNER"]).unlink()
            self.assert_all_t8_conditional(s.rows())


if __name__ == "__main__":
    unittest.main(verbosity=1)
