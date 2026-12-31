# QC13-S governance records checked against the real repository (reviewQ6 R1; status only)

Run by the coordinator (editorR3C1, a holder, so a program may open the MBS-2 files on its behalf) on 2026-10-01 with
the verifier's own `check_record` from an export of successor revision (config revision r2). Only the status and, for
a verdict mismatch, the expected token and the file's line 2 (a public verdict label) are recorded.

| record id | kind | commit | status |
|---|---|---|---|
| GOVERNANCE_ACCEPTED | verdict | revision | VERDICT_MISMATCH: expected `GOVERNANCE_ACCEPTED`, line 2 is `DELTA_ACCEPTED` |
| ROUTE_ACCEPTED | verdict | revision | VERDICT_MISMATCH: expected `ROUTE_ACCEPTED`, line 2 is `DELTA_ACCEPTED` |
| INCIDENT_RERATING_ACCEPTED | verdict | revision | OK |
| T6_RULING | verdict | revision | OK |
| M4_USER_RULING_OPTION_B | jsonl_line | revision | OK |
| S14_MBR1_EXECUTION_REVIEW | verdict | a40211cc | OK |
| S14_MBR1_ADJUDICATION | presence | 9ad632c9 | OK |
| S14_MBR1_ADJUDICATION_REVIEW | verdict | e451e634 | OK |
| CONSTANTS_RATIFICATION | verdict | revision | OK |
| LIVENESS_DELTA_ACCEPTED | verdict | revision | OK |
| IMPLEMENTATION_REVIEW_ACCEPTED | verdict | (none) | PENDING_RECORD |
| USER_FREEZE_DECISION | presence | (none) | PENDING_RECORD |

Two records carry a status name where the named file's line 2 is the delta review's own token. The correction is the
repair builder's (R1); this file only reports what the verifier sees. To be re-run on the final bytes before the freeze.
