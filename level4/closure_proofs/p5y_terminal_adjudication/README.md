# P5Y terminal adjudication (proposed table; adjudication pending)

```text
TABLE                  = PROPOSED (THEOREM_INSTANTIATION_TABLE.md / .json), rebuilt from owner records by code/terminal_check.py
PROPOSED UPGRADE       = T8 unconditional for all 8 (D, m), by the reduction H1 + H2 on (0,2] + H3b
T9, T10                = conditional for every (D, m)
ADJUDICATION           = pending (R3 protocol §4; briefs 4 and 5 in ../p5y_k5_partial_closeout_r3/review/REVIEW_BRIEFS_R3.md)
P5Y                    = NOT_YET_CLOSED until the adjudication is accepted; the proposed terminal record is P5Y = PARTIAL
```

| file | role |
|---|---|
| `THEOREM_INSTANTIATION_TABLE.md` | premise sources, the T8 reduction proof, the per-(D, m) table, scope limits |
| `THEOREM_INSTANTIATION_TABLE.json` | machine-readable table with the sha256 of every source |
| `code/terminal_check.py` | stdlib checker: `build`, `write`, `verify` |
| `tests/test_terminal_check.py` | 14 tests, 11 of them mutation controls that weaken one premise each |

```bash
python -X utf8 -B level4/closure_proofs/p5y_terminal_adjudication/code/terminal_check.py verify
```

```bash
python -X utf8 -B level4/closure_proofs/p5y_terminal_adjudication/tests/test_terminal_check.py
```

No scientific computation is run. The checker reads committed JSON and Markdown only.
