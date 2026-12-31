# P5Y / K5: PARTIAL closeout, successor R3 (CUSUM m = 5 tail), with the P5Y terminal step

```text
R2 FREEZE REVIEW        = CLOSEOUT_FREEZE_REJECTED (B1, B2), preserved; R2 stopped
R3 DESIGN               = single lineage: all owner records at HEAD, every other ref frozen by a tag,
                          fail-closed path allowlist after the freeze
R3 STATE                = FROZEN; awaiting the independent freeze review (Brief 1)
NEW Γ EVALUATIONS       = 0 (306, 307, 308, 309)
r5                      = authoritative, unchanged; no r6
```

| step | artifact | state |
|---|---|---|
| protocol, frozen | `protocol/K5_PARTIAL_CLOSEOUT_PROTOCOL_R3.md` | FROZEN |
| checker and drift self-test, frozen | `code/closeout_checks_r3.py`, `code/drift_selftest_r3.py` | FROZEN (stdlib + read-only git) |
| pins and allowlist, frozen | `config/R3_PINS.json`, `config/R3_ALLOWLIST.json` | FROZEN |
| pre-freeze checks and self-test, frozen | `evidence/PREFREEZE_CHECKS_R3.json`, `evidence/DRIFT_SELFTEST_R3.json` | FROZEN |
| review briefs, frozen | `review/REVIEW_BRIEFS_R3.md` | FROZEN |
| freeze review | `review/CLOSEOUT_FREEZE_REVIEW_R3.md` | pending (fresh context) |
| pre-adjudication gate, K5 adjudication, its review | `evidence/PREADJUDICATION_CHECKS_R3.json`, `adjudication/K5_CUSUM_FINAL_ADJUDICATION_R3.md`, `review/K5_ADJUDICATION_REVIEW_R3.md` | pending |
| P5Y terminal adjudication and its review | `../p5y_terminal_adjudication/{adjudication,review}/` | pending |
| publication and conformance | `publication/K5_CUSUM_CLOSEOUT_STATUS.md`, `review/PUBLICATION_CONFORMANCE_R3.md`, `evidence/PUBLICATION_CHECKS_R3.json` | pending |

Reproduce from the repository root (a full clone with all tags):

```bash
python -X utf8 -B level4/closure_proofs/p5y_k5_partial_closeout_r3/code/closeout_checks_r3.py --phase freeze --out /tmp/checks_r3.json
```

```bash
python -X utf8 -B level4/closure_proofs/p5y_k5_partial_closeout_r3/code/drift_selftest_r3.py --out /tmp/selftest_r3.json
```

The checks need the `archive/*` and closure tags. Without them R01 stops, which is intended.
