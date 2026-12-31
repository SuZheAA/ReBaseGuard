# P5Y terminal theorem-instantiation table (proposed, pending independent adjudication)

**Status: PROPOSED.** Prepared by the terminal-closure author. It is not an adjudication. The machine-readable twin
is `THEOREM_INSTANTIATION_TABLE.json`, rebuilt from the owner records by `code/terminal_check.py`; its tests include
mutation controls that remove or weaken each premise.

The theorems are P5's conditional theorems (`level4/closure_proofs/p5_nonlinear_dynamics/THEOREM.md`):

```text
(H1)  R is continuous and odd
(H2)  R(e) < 0 for all e > 0
(H3a) s(e) := -R(e)/e is continuous and strictly decreasing on (0,2], with s(0+) = GammaTilde - 1 = 1/rho_c and s(2) < 1
(H3b) sup_e |R(e)| < 2
T8  (H1, H2)                              unique fixed point 0 of f_rho = rho R for every rho in (0,1]
T9  (H1–H3)                               symmetric period-2 branch exactly at s(e*) = 1/rho
T10 (H1–H3, plus S continuous at 0)       SNR(rho) -> 0 as rho -> rho_c+
```

## 1. Premise sources

| premise | source (owner record) | recorded state |
|---|---|---|
| H1 | P5-T3, EXACT THEOREM (`p5_nonlinear_dynamics/THEOREM.md` §T3) | exact |
| H2 on (0,2], both detectors, m ∈ {1,2,3,5} | K4R1 final verdict (`p5y_k4r1_final_adjudication/K4R1_FINAL_VERDICT.json`): `K4R1_SUCCESSOR_VERDICT = CLOSED`, `K4_RESIDUAL_BLOCKERS = NONE`, `THRESHOLDS_RELAXED = false`, `SCOPE_NARROWED = false`; `K4_SCOPE` "H2 on (0, 2] for D in {CUSUM, SR}, m in {1,2,3,5}" | closed by successor, independently adjudicated |
| H3b | K1 successor final adjudication (`p5y_k1_successor_final_adjudication/evidence/FINAL_ADJUDICATION.json`): `K1_SUCCESSOR_CLOSED`, residual blockers NONE, CUSUM and SR science PASS. K1's target is `R_max(D,m) = sup_e \|R\| < 2` (`p5y_k1_binding_campaign/CHECKPOINT.md`) | closed by successor, independently adjudicated |
| reduction H2 on (0,2] + H3b ⇒ T8's use of H2 | `p5y_k2k5_forward_audit/FORWARD_AUDIT.md`, DAG edge `K4(H2) -> K1(H3b) MATHEMATICAL` | design audit; proof in §2 |
| H3a, CUSUM m = 1, 2, 3 | r5 coverage map (`p5y_k5_tail_c2_closure/evidence/coverage/K5_COVERAGE_MAP_R5.json`): `open_ranges = []` for m = 1, 2, 3; Theorem K5-B countersigned `PASS_WITH_SCOPE_LIMITATION`, `SUFFICIENT_ONLY` | coverage complete; the per-m application of K5-B has **not** been adjudicated |
| H3a, CUSUM m = 5 | r5: open `[306, 309]` | OPEN |
| H3a, SR | `K5_STATUS.md` SR K5 row NOT STARTED; `AUX3_SR_FEASIBILITY_FAIL` on record | not attempted |
| S continuous at 0 (T10 only) | no committed, accepted record located | NOT_LOCATED |

## 2. The T8 reduction (proof)

Fix (D, m) and ρ ∈ (0,1]. A fixed point satisfies e = ρR(e).

1. **e = 0** is a fixed point: R(0) = 0 by oddness (H1).
2. **0 < e ≤ 2.** By H2 on (0,2], R(e) < 0, so ρR(e) < 0 < e. No fixed point.
3. **e > 2.** By H3b, |ρR(e)| ≤ sup|R| < 2 < e. No fixed point.
4. **e < 0.** R is odd, so e is a fixed point iff −e is. Steps 2–3 exclude it.

So 0 is the unique fixed point for every ρ ∈ (0,1]. This is T8's conclusion. H2 is used only on (0,2]; for e > 2 the
argument uses H3b, not R < 0. **H2 for e > 2 is not asserted** (K4 scope note), and this table does not assert it.

## 3. The table

| (D, m) | H1 | H2 on (0,2] | H3b | H3a | T8 | T9 | T10 |
|---|---|---|---|---|---|---|---|
| CUSUM, 1 | exact | closed | closed | coverage complete; K5-B application not adjudicated | **unconditional (proposed)** | conditional on adjudicating H3a | conditional on H3a adjudication and S-continuity |
| CUSUM, 2 | exact | closed | closed | coverage complete; K5-B application not adjudicated | **unconditional (proposed)** | conditional on adjudicating H3a | conditional on H3a adjudication and S-continuity |
| CUSUM, 3 | exact | closed | closed | coverage complete; K5-B application not adjudicated | **unconditional (proposed)** | conditional on adjudicating H3a | conditional on H3a adjudication and S-continuity |
| CUSUM, 5 | exact | closed | closed | OPEN (cells 306–309) | **unconditional (proposed)** | conditional on H3a | conditional on H3a and S-continuity |
| SR, 1 | exact | closed | closed | not attempted | **unconditional (proposed)** | conditional on H3a | conditional on H3a and S-continuity |
| SR, 2 | exact | closed | closed | not attempted | **unconditional (proposed)** | conditional on H3a | conditional on H3a and S-continuity |
| SR, 3 | exact | closed | closed | not attempted | **unconditional (proposed)** | conditional on H3a | conditional on H3a and S-continuity |
| SR, 5 | exact | closed | closed | not attempted | **unconditional (proposed)** | conditional on H3a | conditional on H3a and S-continuity |

## 4. Scope limits carried

* T8 is a statement about the deterministic conditional-mean skeleton f_ρ = ρR, not the stochastic chain.
* K5-B is sufficient-only. A failed, open or unattempted cell is not evidence against H3a; only a certified
  counterexample would count against it (`p5y_k5b_independent_countersignature/README.md` §10).
* The `= 1/ρ_c` clause of H3a needs certified Γ̃ > 1 for the (D, m) concerned. It is part of what the adjudicator
  checks before any T9 instantiation; it is not assumed here.
* K2 (s_min > 0) is closed but is not a hypothesis of T8/T9/T10 (forward audit, correction 3).
* No statement about novelty is made: `NOVELTY = NOT_ADJUDICATED`.
