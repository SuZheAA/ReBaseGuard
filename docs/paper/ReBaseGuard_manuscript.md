# Post-alarm re-baselining as a stopped-selection feedback loop: local instability, operational degradation and certified global structure

**Project contributors (项目维护者)** · School of Information and Software Engineering · University of Electronic Science and
Technology of China · maintainer@example.invalid

**Manuscript draft, 2026-11-09.** This is not a peer-reviewed publication. Every result statement carries a
claim tag naming its row in `docs/research_synthesis/CLAIM_CATALOG.md`, and `docs/paper/verify_claims.py`
checks that each tag exists and that no forbidden wording appears. Statements about P5Y's terminal record are drafts
until the R3 closeout chain and the P5Y terminal adjudication are accepted.

## Abstract

Drift monitors are often run in cycles: raise an alarm, update the reference, monitor again. When the update reuses
observations that helped trigger the alarm, the reference data are selected by a data-dependent stopping time rather
than sampled afresh. We study the recursive feedback this creates.

For a frozen two-sided Gaussian CUSUM, the derivative of the conditional-mean reference map at the true state is
ρ(1 − Γ). Here ρ is the reuse fraction and Γ is a stopped gain. An outward-rounded interval certificate gives
Γ_CUSUM ∈ [3.9243482, 27.8493821], so zero is locally repelling at full reuse. A separate certificate gives the same
conclusion for a symmetric two-chart Shiryaev–Roberts detector, with Γ_SR ∈ [5.800391799508442, 28.781285803081492].
The differentiation and moment spine is kernel-checked in Lean.

Operationally, recursive re-baselining degrades run-length behaviour substantially. Nominal single-cycle ARL is about
465, against roughly 80–162 under fresh-reference recursion and 48–80 under full reuse. A pre-specified
operational-transition hypothesis at the local critical reuse fraction fails: 0/4 metrics peak at the crossing.

Globally, certified computation now establishes, for both detectors and m ∈ {1,2,3,5}, that the selection map R
satisfies sup|R| < 2 and R < 0 on (0,2]. These imply a unique fixed point of the deterministic skeleton (proposed,
pending adjudication). The period-2 structure remains conditional, because the monotonicity hypothesis H3a could be
certified only on part of the required cover.

## 1. Problem

The cycle is: monitor → alarm at a data-dependent stopping time → reuse alarm-participating observations → update the
next reference → monitor again. Because the alarm selected the reused observations, they need not behave like fresh
reference data, and the update changes later cycles. We model the reference error e as a Markov chain whose
conditional mean is a fixed function of e, determined by the detector, the window m and the reuse fraction ρ.

## 2. Local theory

**Derivative identity.** For m = 1, the conditional-mean map F_ρ satisfies F′_ρ(0) = ρ(1 − Γ), where Γ is the gain
of the stopped likelihood. A human theorem supplies the model bridge, Lean kernel-checks the differentiation and
moment spine, and Arb proves Γ_CUSUM > 2. Together, and not any one alone, these establish local repulsion of zero
for the frozen CUSUM with k = 1/2, h = 5. [claim: Terminal Level-4 status]

**Finite windows and a second detector.** The m > 1 derivative is closed for the Track-1B random-window convention.
The symmetric two-chart SR detector has its own derivative theorem and its own interval certificate. These results
concern two frozen detectors; they do not hold for every detector or every distribution.

**Critical reuse fraction.** The local multiplier crosses −1 at ρ_c = 1/|1 − Γ̃|. This is a local mathematical
boundary.

## 3. Operational consequence

Recursive re-baselining materially degrades monitoring performance under P7's frozen protocol. Detection delay
develops a heavy tail. One-cycle calibration can look normal while the second cycle collapses to a mean run length of
about 5.6–9.4. Under the frozen crossing study, 0/4 metrics peaked at ρ_c and 4/4 were monotone in log m. So ρ_c is
not an operational safety boundary under that criterion.

## 4. Stochastic and global structure

For the frozen Gaussian constant-policy chain, P5 proves existence and uniqueness of the invariant law with finite
moments, and the exact raw-mean identity.

The global nonlinear theorems are conditional on hypotheses about R:
* (H1) continuity and oddness;
* (H2) R < 0 on e > 0;
* (H3a) strict decrease of s = −R/e on (0,2];
* (H3b) sup|R| < 2.

H1 is exact. The P5Y successor line certified H2 and H3b by interval computation over compact covers, and H3a
on part of its required cover:
* K1 certifies H3b for both detectors (a 369-cell SR cover and a 326-cell CUSUM composite).
* K4 certifies H2 on (0,2] for all eight (detector, m) pairs. [claim: P5Y K1–K4]

**T8 (proposed, pending adjudication).** For every ρ ∈ (0,1] the skeleton ρR has the unique fixed point 0. Positive
fixed points in (0,2] are excluded by R < 0, and those beyond 2 by |ρR| < 2 < e; oddness covers e < 0. H2 is never
needed for e > 2. [claim: T8 instantiation (proposed)]

**T9 and T10 remain conditional.** The cell certificates that would yield H3a cover only part of the required
cover. For CUSUM, coverage is complete for
m = 1, 2, 3, and four cells remain open for m = 5. For SR, H3a was not attempted, because no third-order SR producer
exists. Open cells are not evidence against H3a; the bridge theorem from cell certificates to H3a is sufficient only.
[claim: P5Y K5] [claim: T9, T10]

## 5. Negative results and governance

The programme kept failed and narrowed results on record rather than replacing them: the original P4 gates; the P4X
governance failure; the P4Y measurement infeasibility; the O9 curvature, operator-norm and third-derivative routes; and
three rejected K5 closeout freezes. Each successor campaign was declared behind a pre-result anchor and never
recoloured an earlier verdict. [claim: Non-Gaussian extension]

## 6. Limitations

* Two frozen detectors.
* Gaussian location models (non-Gaussian robustness remains partial).
* Deterministic-skeleton statements are not statements about the stochastic chain.
* Semi-real policy evidence is regime-scoped.
* Novelty is not adjudicated.
* Reviewer independence in the late campaigns was session-level among AI agents, not human review.

## Reproducibility

The Lean library builds with `lake build` in `rebaseguard-lean/`, and the CUSUM certificate replays with
`rebaseguard_certify.audit`. Every campaign namespace carries its frozen protocol, code, evidence and reviews. The
terminal-state note is `docs/research_synthesis/TERMINAL_STATE.md`.
