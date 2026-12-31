# ReBaseGuard terminal release notes (DRAFT, pending the R3 chain)

**Draft status.** The terminal tag `rebaseguard-terminal-v1.0` is cut only after:
* the R3 closeout chain is accepted;
* the P5Y terminal adjudication is accepted;
* the publication-conformance check is CONFORMANT.

Until then, nothing in these notes is a release statement.

## What the terminal line contains

* **One history-preserving lineage.** `main`, the K1 successor, the K2/K3 countersignature and the K4R1 closure were
  merged with merge commits. The cell-308 MBS candidate line and review were recorded with the `ours` strategy, which
  keeps their commits reachable without changing content.
* **Archive tags.** Every published branch tip is preserved as `archive/<branch>`, and governance markers are
  preserved as `archive/governance/*`. `scripts/verify_cited_hashes.py` checks that cited commits stay reachable.
* **Route suspension.** The cell-308 and cell-309 routes are `SUSPENDED_NOT_REFUTED` (owner decision OD-1 = V-C), and
  SR K5 is `NOT_ATTEMPTED_SCOPE_LIMITATION`.
* **K5 closeout R3**, frozen. It replaces R2, which was rejected at its freeze review; it uses a single lineage and a
  fail-closed path allowlist.
* **P5Y terminal instantiation table**, proposed: T8 unconditional for all 8 (D, m); T9 and T10 conditional.
* **Documentation.** The terminal-state note, additive synthesis and limitations sections, claim-catalog rows, and a
  manuscript draft with a claim checker.

## Publication-phase items (after acceptance)

* Regenerate the Research Brief with the pinned toolchain (`docs/releases/publication-requirements.txt`), and update
  `BRIEF_PDF_SHA256` in `scripts/verify_academic_presentation.py`.
* Add figures for the K-ledger and the theorem-instantiation table, via `scripts/generate_final_figures.py`.
* Bump `CITATION.cff` to the terminal tag.
* Owner steps: enable Zenodo for the repository, mint a DOI, and optionally submit the manuscript as a preprint.
