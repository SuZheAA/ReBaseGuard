# Terminal state of the ReBaseGuard programme (prepared 2026-11-09)

This note is additive. It changes no frozen record, and every historical verdict keeps its recorded value. It
describes the terminal integration line and what remains before the terminal record is final.

## 1. Historical verdicts (unchanged)

P1, P2, P3, P6, P7, P8R and P9R are `CLOSED`. P4 = `PARTIAL` (its scientific line is
`CLOSED_BY_LATER_SUCCESSOR` through P4Z), P5 = `PARTIAL`, P8 = `FAIL`, P9 = `PARTIAL`. The Level-4 ledger records
`LEVEL-4-CLOSED`, 16/16 mandatory requirements, with L4R-13 nonmandatory `PARTIAL`. `SR-GAMMA-CERTIFIED` is the
later additive SR certificate.

## 2. The P5Y successor line

| obligation | hypothesis | state | owner record |
|---|---|---|---|
| K1 | H3b, sup\|R\| < 2, CUSUM and SR | CLOSED_BY_LATER_SUCCESSOR_CAMPAIGN | `level4/closure_proofs/p5y_k1_successor_final_adjudication/evidence/FINAL_ADJUDICATION.json` |
| K2, K3 | s_min > 0; M_2 < ∞ | CLOSED (independent countersignature) | `level4/closure_proofs/p5y_k2_k3_final_countersignature/FINAL_COUNTERSIGNATURE.json` |
| K4 | H2 on (0,2], all 8 (D, m) | CLOSED_BY_LATER_SUCCESSOR_CAMPAIGN (K4R1) | `level4/closure_proofs/p5y_k4r1_final_adjudication/K4R1_FINAL_VERDICT.json` |
| K5, CUSUM | H3a | coverage PARTIAL: r5 complete for m = 1, 2, 3; m = 5 cells 306–309 open | `level4/closure_proofs/p5y_k5_tail_c2_closure/evidence/coverage/K5_COVERAGE_MAP_R5.json` |
| K5, SR | H3a | NOT_ATTEMPTED_SCOPE_LIMITATION | `level4/closure_proofs/p5y_k5_tail_route_suspension/SR_K5_SCOPE_DISPOSITION.md` |

**Tail cells (CUSUM m = 5):**
* 306: OPEN / NOT ADOPTED.
* 307: closed scientifically under RLR, not adopted; r5 still lists it open.
* 308, 309: routes SUSPENDED_NOT_REFUTED by owner decision OD-1 = V-C.

r5 stays the authoritative coverage map, and no r6 exists. Open, failed or suspended cells are not evidence against
H3a: Theorem K5-B is a sufficient-only bridge.

## 3. Proposed theorem instantiation

`level4/closure_proofs/p5y_terminal_adjudication/THEOREM_INSTANTIATION_TABLE.md` proposes the following:
* **T8**, unique fixed point 0 of the deterministic skeleton ρR for ρ ∈ (0,1], **unconditional for all 8 (D, m)**.
  It follows from H1 (exact oddness), H2 on (0,2] (K4) and H3b (K1); for e > 2, |ρR(e)| < 2 < e rules out a fixed
  point. H2 is not asserted for e > 2.
* **T9 and T10 conditional for every (D, m).**
  * For CUSUM m = 1, 2, 3 the adjudicator decides whether r5's complete coverage meets every K5-B premise.
  * T10 also needs "S continuous at 0", which no committed accepted record supplies.

T8 concerns the conditional-mean skeleton, not the stochastic chain. No novelty is claimed.

## 4. What remains before the terminal record is final

The K5 PARTIAL closeout successor R2 was rejected at its freeze review (`CLOSEOUT_FREEZE_REJECTED`; the drift
detector could miss bundled or prose status changes). It is preserved and stopped. Successor R3
(`level4/closure_proofs/p5y_k5_partial_closeout_r3/`) puts every owner record on one lineage, freezes every other ref
with a tag, and stops on any non-allowlisted change after its freeze. Its drift self-test reproduces both R2 blockers
as stops.

The remaining steps are reviews by fresh contexts, with briefs in `p5y_k5_partial_closeout_r3/review/REVIEW_BRIEFS_R3.md`:
1. the R3 freeze review;
2. the CUSUM K5 adjudication and its review (expected token under R2 §6.2: `K5_INCONCLUSIVE`, because r5 coverage is
   incomplete and no certified counterexample exists);
3. the P5Y terminal adjudication and its review;
4. publication and its conformance check.

The proposed terminal record is: `P5Y = PARTIAL`; K1–K4 closed (by successor where applicable); K5 as adjudicated;
`LEVEL4_GLOBAL_CLOSURE = TERMINAL_PARTIAL`, meaning the programme ends here and the open items are scoped future
research; `NOVELTY = NOT_ADJUDICATED`. Until those reviews are accepted, the recorded state is `P5Y = NOT_YET_CLOSED`.

## 5. Optional future research (not required, reopenable under fresh authorization)

* CUSUM m = 5 cells 306–309: the RSO lemma, assembly or clause tightening, real order-3, sup-norm tightening and
  cover refinement (route audit r1 §9).
* SR K5: a new SR order-3 producer.
* "S continuous at 0", which would make T10 instantiable.
* L4R-13 non-Gaussian robustness.
* Lean instantiation of the regular location-family analytic obligations.

## 6. Reproducibility notes

* Every published branch tip is preserved as an `archive/<branch>` tag. Governance markers whose objects are public
  are preserved as `archive/governance/*`.
* `scripts/verify_cited_hashes.py` checks that every cited commit resolves from HEAD or a tag.
* Two forensic objects pinned by R2 (`b83cc6f5`, `def4e453`) were never pushed and cannot be verified from the
  public repository. So R2's checker cannot pass in a public clone; R3 does not depend on them.
* Several campaigns record commits that were "not pushed" when written. Their content is public now; any commit
  that was never published is unreachable, and `verify_cited_hashes.py` reports its count.
