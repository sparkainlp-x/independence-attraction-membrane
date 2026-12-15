<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.3.0 — frozen before measuring

Jean: "use recalibrate for all pass". The two v0.2.0
FAILs are addressed head-on. D1 (trusted minority
restores lock) and D7 (voted anchor is punished) are
FALSE as stated and stay FAIL forever; no threshold
moves. This version freezes (a) the recalibrated
mechanism that breaks symmetry in EVERY kick, which
is what D1's mechanism lacked, (b) a fresh-seed
replication of the D1 boundary, and (c) the corrected
D7 claim (equivalence, not punishment), plus
(d) voted anchors rescued by disagreement-adaptive
recalibration of the non-anchors.

Classical toy, metaphor only. No nature/consciousness
claim. Model identical to v0.1.0/v0.2.0 (N=64 ring,
alpha=1.5, kappa=0.5, sigma=0.10, detune_sd=0.3,
nominal rho=1, lock = mean |wrap(phi)| < 0.20
sustained 100 steps, final err = median over seeds of
mean |wrap(phi)| last 100 steps) EXCEPT seed sets are
FRESH, never used in v0.1.0/v0.2.0: primary 301-364,
robustness 401-464, paired across conditions.
Verdicts must agree in both sets to count PASS.

Mechanism composition (new in v0.3.0, frozen here):
rho_i is built in layers. Base layer for every
oscillator: disagreement-adaptive
rho*exp(-(d_i/0.5)^2) if adaptive_d0=0.5 is set, else
rho capped at 1-floor_f (anchor floor in every kick).
Anchor layer overrides designated anchors: trusted
rho_i=0; voted rho_i=rho*(1-exp(-(d_i/0.5)^2)).
Defaults reproduce v0.2.0 exactly.

## Frozen claims

- F1 (recalibrated D1: subset + floor in every kick
  restores lock at D1's original bars): trusted subset
  f=0.25 PLUS anchor floor floor_f=0.08 applied to
  every non-anchor kick (rho_i <= 0.92), nominal
  rho=1: lock >= 0.90 AND final_err <= 0.5 *
  final_err(plain rho=1, same seeds). Same bars D1
  failed; mechanism now breaks symmetry in every
  kick, not only in the minority.
- F2 (D1 boundary replication, fresh seeds): trusted
  subset alone f=0.5, rest rho=1: lock <= 0.05 AND
  anchor-group err <= 0.10 AND non-anchor-group err
  >= 0.30 (D2 bars). Proves the boundary is not a
  seed artifact: minority alone cannot pass, ever,
  at f <= 0.5 in this regime.
- F3 (corrected D7: voting does not punish, equivalence
  form): voted vs trusted subset f=0.25: |final_err
  diff| <= 0.05 AND |anchor-group err diff| <= 0.05
  AND lock(voted) <= 0.05 AND lock(trusted) <= 0.05.
  This is the negation of D7 with an equivalence
  margin, stated as the corrected claim; D7 itself
  stays FAIL.
- F4 (voted anchors + adaptive recalibration of the
  rest): voted subset f=0.25 PLUS disagreement-
  adaptive base rho_i=exp(-(d_i/0.5)^2) for
  non-anchors, nominal rho=1: lock >= 0.90 AND
  final_err <= 0.20 (D5 bars). Recalibration in every
  non-anchor kick rescues even a voted anchor system.

Exploratory (no claim): trusted f=0.25 + adaptive;
subset+floor at floor_f in {0.05, 0.10}; energies.

No threshold moves after measuring. FAILs stay.
