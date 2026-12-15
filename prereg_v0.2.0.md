<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.2.0 — frozen before measuring

Principle recalibration (2026-12-15): the v0.1.0
failures are unbroken symmetry. At rho=1 every
oscillator applies the identical correction, so no
oscillator's own error is ever repaired (lock 0.000,
err 1.347, kick corr 1.000, err corr ~0); the shelf
dip (rho 0.7-0.8) and the hybrid poisoning (C8 FAIL,
lock 0.812, err 3.5x at rho=1) are the same symmetry
partially unbroken. Correction = breaking the
common-mode symmetry with a trusted anchor: an
own-gap component that is not itself subject to the
collective signal. Anchor must be trusted, not voted:
if the anchor's privilege is reweighted by agreement
with the collective, the lone truth-teller is punished
exactly when it disagrees, and symmetry re-forms.

Classical toy simulation, metaphor only. No claim
about nature, consciousness, manifestation, or healing.
No v0.1.0 threshold moves. FAILs stay.

## Model

Identical to v0.1.0 unless stated: Kuramoto ring,
target phase 0, N=64, steps=2000, dt=0.1, kappa=0.5,
detune_sd=0.3, sigma=0.10, alpha=1.5 (needy),
hybrid alpha=0.5, kf hybrid 1.0, deadband 0.05.
Seeds 1-64 paired across all conditions; robustness
seeds 201-264 re-check every claim D1-D8, verdicts
must agree (same PASS/FAIL) to count as PASS.
Lock: mean |wrap(phi)| < 0.20 sustained 100 steps
(frozen v0.1.0 threshold). Final error: median over
seeds of mean |wrap(phi)| over last 100 steps.
Energy: summed mean |correction| radians.
gap_i = wrap(-phi_i); mean_gap = wrap(-angle of mean
phase vector); disagreement d_i = |wrap(gap_i -
mean_gap)|. Nominal rho=1 (fully common-mode) for
all anchor mechanisms unless stated.

Four symmetry-breaking mechanisms:

- M1 trusted anchor subset: fraction f of oscillators
  (k = round(f*N), evenly spaced on the ring, indices
  floor(j*N/k)) use own gap only (rho_i = 0, trusted:
  unconditional, never reweighted); the rest keep
  rho_i = 1 (fully shared). f in {0, 1/64, 0.125,
  0.25, 0.5}.
- M2 anchor floor in every kick: rho_eff =
  min(rho, 1-f) for ALL oscillators, i.e. every kick
  keeps own-gap weight at least f. Nominal rho=1,
  f in {0, 0.02, 0.05, 0.08, 0.1, 0.125, 0.2, 0.25,
  0.35, 0.5} for the sweep; claims use f in
  {0.05, 0.1, 0.25, 0.5}.
- M3 disagreement-adaptive rho_i (auto-correction):
  rho_i = rho * exp(-(d_i/d0)^2), d0 = 0.5 rad frozen
  (2.5x the lock threshold; no cap, no floor: the
  disagreement itself breaks the symmetry). Nominal
  rho=1. Exploratory d0 in {0.25, 1.0}.
- M4 voted anchor control: same designated subset as
  M1, but the anchor's privilege is voted by
  agreement: anchor rho_i = rho * (1 -
  exp(-(d_i/d0)^2)), d0 = 0.5, so an anchor that
  disagrees with the collective is forced back to the
  shared correction; non-anchors rho_i = 1. Primary
  f = 0.25; f = 0.5 secondary.

Diagnostics: mean rho_i sampled last 500 steps every
5; final error split by anchor / non-anchor group
(mean over seeds of per-oscillator mean |wrap(phi)|
over last 100 steps, averaged within group).

## Frozen claims

- D1 (trusted subset restores lock): M1, alpha=1.5:
  lock non-decreasing in f allowing reversals <= 0.05,
  AND some f <= 0.5 reaches lock >= 0.90, AND
  final_err(f=0.5) <= 0.5 * final_err(f=0).
- D2 (subset anchor repairs only itself): M1 f=0.5:
  anchor-group final err <= 0.10 AND non-anchor-group
  final err >= 0.30. (If D1 fails and D2 passes, a
  trusted minority is not enough: symmetry must be
  broken in every oscillator's own correction.)
- D3 (floor equivalence law, exact): M2 at nominal
  rho=1, f in {0.05, 0.1, 0.25, 0.5}: lock, final
  err, and energy equal the plain channel-A condition
  rho = 1-f on the same paired seeds to < 1e-9 (lock,
  err) and < 1e-6 (energy); and at f=0.1 / f=0.5 they
  equal the v0.1.0 published rho=0.9 / rho=0.5 rows
  to the same tolerances. Only rho_eff matters.
- D4 (small floor restores; shelf mirrors): M2
  nominal rho=1: lock(f=0.1) >= 0.80 AND
  lock(f=0.5) >= 0.95 AND final_err(f=0.5) <= 0.06
  AND lock(f=0.25) < lock(f=0.1) (more floor, less
  lock inside the v0.1.0 shelf zone rho_eff 0.75 vs
  0.9: the shelf dip is a property of rho_eff, not of
  how the floor is imposed).
- D5 (disagreement auto-correction): M3, nominal
  rho=1, d0=0.5: lock >= 0.90 AND final_err <= 0.20
  AND final_err <= 0.25 * final_err(plain rho=1).
  No trusted subset, no imposed floor: disagreement
  alone restores arrival.
- D6 (auto-correction is transient symmetry
  breaking): M3 as D5: mean rho_i over last 500 steps
  >= 0.75 while D5's lock holds. Once repaired,
  oscillators agree and rho_i returns toward the
  nominal 1; the correction was the transient
  breaking, not a permanent own-gap floor.
- D7 (voted anchor is worse than trusted): M4 vs M1
  at f=0.25, alpha=1.5: final_err(voted) >=
  final_err(trusted) + 0.15 AND lock(voted) <=
  lock(trusted) AND anchor-group err(voted) >=
  anchor-group err(trusted) + 0.30 (the lone
  truth-teller is punished: agreement-voting destroys
  the anchor itself).
- D8 (floor fixes hybrid poisoning, original C8
  bars): hybrid alpha=0.5, nominal rho=1, M2 floor
  f=0.5: lock >= 0.95 AND final_err <= 2x
  final_err(hybrid rho=0, same seeds). Same thresholds
  C8 failed in v0.1.0; not moved.

Exploratory (no claim): full M2 f sweep above (fills
rho_eff 0.98-0.5 cliff/shelf); M3 d0 {0.25, 1.0} and
M3 at nominal rho=0.95; M4 f=0.5; M1 contiguous
placement f in {0.25, 0.5} (placement control);
hybrid + M1 trusted subset f=0.25 at nominal rho=1;
hybrid + M3 adaptive at nominal rho=1; energies and
kick/err correlations for all primary conditions.

No threshold moves after measuring. FAILs stay.
