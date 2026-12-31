# K5 PARTIAL closeout protocol, successor R3, with the P5Y terminal adjudication

**Status: FROZEN** by the unique commit that adds this file. Checker I01 finds that commit and enforces blob identity of
every frozen file (`config/R3_ALLOWLIST.json` `frozen_files`) before adjudication and before publication.

**No scientific computation is authorized.** No Γ; no target-equivalent proxy; no Monte-Carlo science; no new
interval or certificate; no supply search; no floor or limb; no adoption; no coverage map created or modified.

---

## 0. Why R3 exists

| freeze | review | verdict | blocker in one line |
|---|---|---|---|
| revision (`p5y_k5_partial_closeout/`) | revision | CLOSEOUT_FREEZE_REJECTED | K1/P5Y read from a remembered commit |
| revision (`p5y_k5_partial_closeout_r1/`) | revision | CLOSEOUT_FREEZE_REJECTED | re-read keyed to three branch names; wording scan weaker |
| revision (`p5y_k5_partial_closeout_r2/`) | `review/CLOSEOUT_FREEZE_REVIEW_R2.md` (blob pinned in `config/R3_PINS.json`) | **CLOSEOUT_FREEZE_REJECTED** | B1: a new carrier bundled with an owner-record edit is dropped; B2: prose state forms are not recognized |

All three namespaces stay unchanged. Under none of them did an adjudication, publication or scientific computation
occur. R2 cannot be resumed (its protocol §12 step 2: "REJECTED ⇒ preserve and STOP"). R2 has a second, independent
limitation: its G02 check requires objects `b83cc6f5` and `def4e453`, which exist on no published ref, so R2's checker
cannot pass in any clone of the public repository.

**Authorization.** The owner's instruction of 2026-11-09, recorded verbatim in
`level4/closure_proofs/p5y_k5_tail_route_suspension/OWNER_DECISION_SUSPEND_308_309.md` §1, together with the approved
terminal-closure plan ("Run the frozen K5 PARTIAL closeout chain … If it is REJECTED, open R3 with the findings
absorbed").

## 1. What changed since R2: one lineage

R2's B1 and B2 both arise from content-based discovery across about 134 diverging refs. R3 removes the problem at its
source rather than patching the heuristic.

* **All owner records are on one line.** The terminal integration branch merges the K1 successor
  (`p5y-k1-successor-final-assembly`), the K2/K3 countersignature (`p5y-k2-k3-final-closure`) and the K4R1 closure
  (`p5y-k4r1-final-closure`) with merge commits, so every owner record named in R2's `REF_RULES_R2.json` lives at
  HEAD.
* **Every other ref is frozen by a tag.** Each published branch tip is preserved as `archive/<branch>`, and the
  governance refs that existed only on the owner's machine are preserved as `archive/governance/*` wherever their
  objects are public. `config/R3_PINS.json` pins the binding and governance tags.
* **Relevance is decided by path, not by content.** After the freeze, any path touched by any commit (merges included,
  `git log -m`) or by the net diff must match the current phase's allowlist. Anything else is
  **STOP_UNEXPECTED_CHANGE**. That is the fail-closed alternative named in the R2 review ("stop on every new commit
  … unless a frozen rule marks it unrelated").

## 2. R2 review findings → R3 disposition

| item | finding | R3 |
|---|---|---|
| B1 | bundled carrier dropped by the dict merge | gone: no carrier classification. D01 takes the union of every commit's paths and the net diff; any non-allowlisted path stops. Self-test S1 bundles a `K5_STATUS.md` edit with a new `coverage-map.v6` file and must stop |
| B2 | prose state forms missed | gone: no carrier regex. Self-test S2 writes "K4R1 adjudication REJECTED. The public status is K4 OPEN." at a new path and must stop |
| N1 | blob refs and blob-peeling tags never inspected | R01 pins blob-valued tags (`archive/governance/c12r2/cell306-pending-result`, `…/p5y-k5-cell307-rlr-r1/pending-result`); self-test S6 |
| N2 | binding-ref rewind or deletion continues | R01 pins the binding tags; self-tests S4, S9 |
| N3 | owner-record edits in unparsed fields | O01 pins the full blob of every owner record; self-test S3 |
| N4 | scope `level4 docs README.md` | D01 covers the whole tree |
| N5 | detached worktree HEADs | out of model: the checker reads only the committed tree and tags |
| N6 | snapshot granularity | no snapshot; pins are exact |
| N7 | diff does not bind the snapshot | the anchor is the freeze commit, found by I01 |
| N8 | blockquote and `_` emphasis evade the wording scan | W00/W01 strip `>` markers and `_…_` / `__…__` before calling R2's frozen `r2_findings` |
| N9 | "R2 ⊇ R1" label | R3 adds no wording rule; it reuses R2's scan unchanged |
| N10, N11 | stale-line provenance; extra stale PS1 bullets | publication replaces the PS1 section wholesale and names every superseded bullet (§7) |
| N12 | 309 attribution | carried: C7 README and C8 adjudication are both cited |
| N13 | freeze found by history | I01 records the freeze commit; the R2 blobs are pinned |
| N14 | evil merges; old non-tip refs | `git log -m`; self-test S8. Old non-tip refs are irrelevant to a path-based gate |
| N15 | "inspects every commit" | now literally true for the terminal line |

## 3. Scientific content inherited from R2 unchanged

The R2 review found everything except the drift mechanism sound: the cell dispositions, H3a handling, r5 / no-r6,
SR K5 treatment and N4.1–N4.9 (review §15–§19, "What would change the verdict"). R3 therefore inherits, by reference
and without restating, R2 protocol §1 (scope), §2 (question), §3 (evidence classes), §6 (vocabulary and rule), §7
(cell dispositions), §8 (H3a and P5Y consequence), §9 (deferred research), §10 (coverage) and §11 (SR K5). The R2
protocol blob is frozen here (`frozen_files`) and its text governs those sections.

Two facts post-date R2 and are added as Class A:
* **Cell 307:** `CELL307_CLOSED_UNDER_RLR`, scientific closure only, not adopted, r5 unchanged
  (`p5y_k5_cell307_rlr_r1/adjudication/RLR307_CELL307_ADJUDICATION.md`, blob pinned). It does not change §6.2's
  outcome, because limb 2 requires r5 coverage complete.
* **Cells 308 and 309:** `SUSPENDED_NOT_REFUTED` by owner decision OD-1 = V-C
  (`p5y_k5_tail_route_suspension/`).

## 4. The P5Y terminal step (new in R3)

After the CUSUM K5 adjudication is accepted, a separate fresh-context adjudicator issues
`level4/closure_proofs/p5y_terminal_adjudication/adjudication/P5Y_TERMINAL_ADJUDICATION.md`, line 2 exactly one of
`P5Y_TERMINAL_PARTIAL` or `P5Y_TERMINAL_REJECTED_TABLE`, from:
* the frozen `THEOREM_INSTANTIATION_TABLE.{md,json}` and its checker (`code/terminal_check.py verify` must pass);
* the accepted K5 adjudication;
* the owner records pinned in `config/R3_PINS.json`.

The adjudicator decides, per (D, m), whether each **proposed** entry is licensed:
1. T8 via the reduction (table §2): H1 exact, H2 on (0,2] by K4R1, H3b by K1.
2. Whether any T9 entry for CUSUM m ∈ {1,2,3} may be raised from "conditional on adjudicating H3a". That requires a
   finding that r5's complete coverage meets **every** K5-B premise listed in the countersignature §10, including the
   K1 gate R(2) > −2 and certified Γ̃ > 1 for the `= 1/ρ_c` clause. If any premise is not located in a committed
   accepted record, the entry stays conditional. Finding no record is not a failure.
3. T10 stays conditional while "S continuous at 0" is NOT_LOCATED.

`P5Y_TERMINAL_PARTIAL` sets, in `P5Y_TERMINAL_VERDICT.json` at publication: `P5Y = PARTIAL`, K1–K4 as recorded, K5 =
the K5 adjudication's token, `LEVEL4_GLOBAL_CLOSURE = TERMINAL_PARTIAL` (the programme ends; open items are scoped
future research), and `NOVELTY = NOT_ADJUDICATED`. The historical P1–P9 verdicts are restated unchanged.

## 5. Checks (`code/closeout_checks_r3.py`)

| id | phases | check |
|---|---|---|
| O01 | all | every owner-record blob at HEAD equals its pin |
| R01 | all | every pinned tag peels to its pinned object |
| C01 | all | no coverage-map r6 / `coverage-map.v6` path exists |
| T01 | all | the terminal table rebuilds exactly from the owner records |
| W00 | all | the listed publication-facing texts pass R2's frozen wording scan, after markup stripping |
| I01 | adjudication, publication | exactly one commit adds this protocol; every frozen file has freeze blob = HEAD blob = worktree hash (a namespace README may change at publication) |
| D01 | adjudication, publication | every path touched after the freeze is allowlisted for the phase |
| W01 | publication | lines added to publication files pass the wording scan |

Any exception becomes STOP_DISCOVERY_ERROR. The self-test (`code/drift_selftest_r3.py`) runs S0–S9 in a throwaway
shared clone and records `evidence/DRIFT_SELFTEST_R3.json`; every scenario must match its expected verdict and the
real repository's refs must be byte-identical before and after.

## 6. Chain, roles and gates

**Roles.** Five distinct fresh contexts, none of them the author, each read-only, each putting its verdict on line 2:
freeze reviewer, K5 adjudicator, K5 adjudication reviewer, P5Y terminal adjudicator (with its own reviewer, who may be
the K5 adjudication reviewer), and publication-conformance checker. Each records its independence scope: if author
and reviewer are agents of the same family, the record says so (as K5-B §0 did). A human or different-family reviewer
is preferred for the P5Y terminal adjudication. Briefs: `review/REVIEW_BRIEFS_R3.md`.

**Steps.**
1. Freeze: one commit adding the R3 frozen files.
2. Freeze review → `review/CLOSEOUT_FREEZE_REVIEW_R3.md` (`CLOSEOUT_FREEZE_ACCEPTED` / `CLOSEOUT_FREEZE_REJECTED`).
   REJECTED ⇒ preserve and STOP.
3. `--phase adjudication` → `evidence/PREADJUDICATION_CHECKS_R3.json`; STOP unless CONTINUE.
4. K5 adjudication → `adjudication/K5_CUSUM_FINAL_ADJUDICATION_R3.md`. Line 2 is exactly `K5_CLOSED`,
   `K5_FAIL_MATHEMATICAL` or `K5_INCONCLUSIVE`, per R2 §6.2. It has the R2 §12 step-4 findings table, with rows 306,
   307, 308, 309, r5, r6, K1, K2/K3, K4, P5Y, SR K5, CUSUM K5 and H3a.
5. K5 adjudication review → `review/K5_ADJUDICATION_REVIEW_R3.md`. REJECTED ⇒ STOP.
6. P5Y terminal adjudication (§4) and its review → `p5y_terminal_adjudication/{adjudication,review}/…`. REJECTED ⇒ STOP.
7. `--phase adjudication` again → `evidence/PREPUBLICATION_CHECKS_R3.json`.
8. Publication by the author, from the accepted adjudications only: the files in the publication allowlist. Then
   `--phase publication` must pass, and a fresh publication-conformance check reads the uncommitted diff →
   `review/PUBLICATION_CONFORMANCE_R3.md` (`PUBLICATION_CONFORMANT` / `PUBLICATION_NONCONFORMANT`). CONFORMANT ⇒
   commit with `evidence/PUBLICATION_CHECKS_R3.json`.

## 7. Publication content

The R2 §14 required content (A)–(G) applies, plus:
* (H) the P5Y terminal verdict and the per-(D, m) table as accepted, with every unaccepted entry marked conditional;
* (I) the README's PS1 section is replaced as a whole by a terminal-state section that names as superseded, with
  their dates, the PS1 bullets "NOT STARTED, 0 cells" (2026-09-12), "CURRENTLY_GRACEFUL_DRAINING" and "separate,
  ongoing" (2026-09-13), and "K1 and P5Y remain NOT CLOSED" (2026-09-16);
* (J) the reproducibility gap: R2's two local-only forensic objects, and the commits that were never pushed.

## 8. Stop conditions

Any failed check; any verdict other than the accepting one at steps 2, 5, 6 and 8; any adoption or coverage mutation;
any scientific computation; any host contact; any edit of a historical namespace (caught by D01).

## 9. Computation declaration

| item | count |
|---|---|
| new Γ evaluations, 306 / 307 / 308 / 309 | **0 / 0 / 0 / 0** |
| target-equivalent proxies | **0** |
| scientific Monte-Carlo | **0** |
| new load-bearing intervals / certificates | **0** |
