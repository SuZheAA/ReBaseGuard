# Review briefs, R3 chain (paste each brief whole into a fresh context; never edit it into a placeholder)

Common to every brief:

* You are read-only. You create no file except your own output, and you never commit anything yourself.
* You may run only `git` read commands, `code/closeout_checks_r3.py`, `code/drift_selftest_r3.py`,
  `../p5y_terminal_adjudication/code/terminal_check.py`, its tests, and `docs/research_synthesis/verify_synthesis.py`.
* You compute no Γ, bound, sign, margin or proxy for any CUSUM m = 5 cell 305–309, and you open nothing under a C11R
  quarantine directory.
* Line 1 of your output is a title. Line 2 is exactly your verdict token. Then give your independence statement (who
  you are, what you had seen before, and whether you share an agent family with the author), then blockers, then
  notes.
* The repository is a full clone of `SuZheAA/ReBaseGuard` with all tags, at the commit named by the owner.

---

## Brief 1 — freeze reviewer → `review/CLOSEOUT_FREEZE_REVIEW_R3.md`

Verdict tokens: `CLOSEOUT_FREEZE_ACCEPTED` / `CLOSEOUT_FREEZE_REJECTED`.

Review the R3 freeze (`protocol/K5_PARTIAL_CLOSEOUT_PROTOCOL_R3.md` and every file in `config/R3_ALLOWLIST.json`
`frozen_files`). Decide:

1. Does R3 repair R2's B1 and B2 (`../p5y_k5_partial_closeout_r2/review/CLOSEOUT_FREEZE_REVIEW_R2.md`)? Try to
   construct a post-freeze change that alters K1–K5/P5Y state, coverage or a binding ref, yet gives CONTINUE.
2. Is the single-lineage premise true? Check that every owner record in `R2 REF_RULES_R2.json` exists at HEAD with
   the blob pinned in `config/R3_PINS.json`, and equals the blob at the tag of its original branch.
3. Do the merges that built the terminal line change only status documents, plus the K1-side portable-recovery files
   that only the K1 side edited? (`git diff --name-status <parent1> <merge>` for each terminal-integration merge.)
4. Run `--phase freeze` and the self-test, and compare with `evidence/PREFREEZE_CHECKS_R3.json` and
   `evidence/DRIFT_SELFTEST_R3.json`.
5. Is the inheritance of R2 §1–§3 and §6–§11 by reference sound, given the R2 review's own "everything else is sound"?
6. Is the authorization (route-suspension owner decision §1, with its provenance limitation) adequate for a closeout?

## Brief 2 — K5 adjudicator → `adjudication/K5_CUSUM_FINAL_ADJUDICATION_R3.md`

Verdict tokens: `K5_CLOSED` / `K5_FAIL_MATHEMATICAL` / `K5_INCONCLUSIVE`.

Only start once the freeze review is ACCEPTED and `evidence/PREADJUDICATION_CHECKS_R3.json` says CONTINUE. Then:

* Apply R2 protocol §6.2 mechanically.
* Produce the findings table (*item | authoritative finding | evidence | consequence*) with rows 306, 307, 308, 309,
  r5, r6, K1, K2/K3, K4, P5Y, SR K5, CUSUM K5 and H3a.
* Separate scientific non-certification, scientific falsification, governance non-adoption and unresolved future
  research.
* Use R2 §7's scoped wording for each cell, plus the R3 §3 facts for 307 and for 308/309.
* If computation would be needed, STOP.

## Brief 3 — K5 adjudication reviewer → `review/K5_ADJUDICATION_REVIEW_R3.md`

Verdict tokens: `K5_ADJUDICATION_ACCEPTED` / `K5_ADJUDICATION_REJECTED`.

* Check that the verdict follows from R2 §6.2, using r5's committed value.
* Check every row of the findings table against its cited line.
* Check that no cell is called closable or unclosable beyond R2 §7, and that H3a is neither refuted nor claimed.

## Brief 4 — P5Y terminal adjudicator → `../p5y_terminal_adjudication/adjudication/P5Y_TERMINAL_ADJUDICATION.md`

Verdict tokens: `P5Y_TERMINAL_PARTIAL` / `P5Y_TERMINAL_REJECTED_TABLE`.

Only start once the K5 adjudication review is ACCEPTED. Read `THEOREM_INSTANTIATION_TABLE.md` and its JSON, then run
`terminal_check.py verify` and the tests. Decide each (D, m) row per R3 §4:

* Is the T8 reduction proof (table §2) correct, and are its three premises closed for that (D, m)?
* Does r5's complete coverage for CUSUM m = 1, 2, 3 meet every K5-B premise (countersignature §10, including
  R(2) > −2 and certified Γ̃ > 1)? Cite a committed accepted record for each premise, or leave the entry conditional.
* Is there any committed accepted record of S continuous at 0?

State the resulting P5Y record: P5Y, K1–K5, `LEVEL4_GLOBAL_CLOSURE`, NOVELTY.

## Brief 5 — P5Y terminal adjudication reviewer → `../p5y_terminal_adjudication/review/P5Y_TERMINAL_ADJUDICATION_REVIEW.md`

Verdict tokens: `P5Y_TERMINAL_ADJUDICATION_ACCEPTED` / `P5Y_TERMINAL_ADJUDICATION_REJECTED`.

Re-derive the T8 reduction yourself. Check every premise citation, and check that every T9/T10 entry is no stronger
than its cited records allow.

## Brief 6 — publication-conformance checker → `review/PUBLICATION_CONFORMANCE_R3.md`

Verdict tokens: `PUBLICATION_CONFORMANT` / `PUBLICATION_NONCONFORMANT`.

Read the uncommitted publication diff. Check it semantically against R3 §7 (A)–(J) and against the accepted
adjudications. Check that `--phase publication` passes. Check that nothing in it is stronger than an accepted
adjudication.
