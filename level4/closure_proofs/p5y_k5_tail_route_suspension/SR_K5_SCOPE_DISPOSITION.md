# SR K5: scope disposition at terminal closure (2026-11-09)

`SR_K5 = NOT_ATTEMPTED_SCOPE_LIMITATION`. This is an owner scope decision under the instruction quoted in
`OWNER_DECISION_SUSPEND_308_309.md` §1 (approved plan, decision 3: "SR K5: close as NOT_ATTEMPTED_SCOPE_LIMITATION").
It is not a scientific result.

| item | record |
|---|---|
| state before this decision | NOT STARTED (`p5y_k5_remaining_cell_closure/K5_STATUS.md`, SR K5 row) |
| prerequisite (i): SR K1 records | met in substance: the K1 successor adjudication records `sr_successor_science = PASS` |
| prerequisite (ii): an SR order-3 producer | missing. The only SR third-derivative attempt is `AUX3_SR_FEASIBILITY_FAIL` (`p5y_k1_sr_o9_aux3_successor/config/AUX3_SR_RECORD.json`; tag `p5y-k1-sr-o9-aux3-sr-feasibility-fail`) |
| decision | no SR order-3 producer and no SR K5 campaign is started in this programme |

**Consequences.**
* H3a for SR is neither supported nor refuted. T9 and T10 stay conditional for SR at every m.
* T8 for SR does not depend on H3a; see `../p5y_terminal_adjudication/THEOREM_INSTANTIATION_TABLE.md` §2.
* Nothing is inferred from CUSUM K5 to SR K5.
* A future SR K5 would be new, separately authorized science. It needs its own order-3 producer, qualification and
  frozen protocol.
