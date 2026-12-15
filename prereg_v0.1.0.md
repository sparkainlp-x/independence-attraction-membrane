<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — frozen before measuring

Jean's theory (2026-12-15): "Independency affects the
law." Bridge of two prior measured laws:
membrane-collision (information is in error
independence; correlated errors kill repair) and
law-of-attraction-membrane v0.2.0 (need = gap-measuring
proportional control; stable/fast/precise inside gain
boundary alpha_c = 2 at 2.45x energy, annihilates past
it or under measurement delay; resonance cheapest
robust holder; as-if cannot stay).

Hypothesis: need correlates corrections across
oscillators (common-mode error), destroying lock;
resonance/gratitude preserves independent errors,
enabling self-repair.

Classical toy simulation, metaphor only. No claim about
nature, consciousness, manifestation, or healing.

## Model

Kuramoto ring, target phase 0 (rotating frame), as in
law-of-attraction-membrane. Primary parameters:
N=64, steps=2000, dt=0.1, kappa=0.5, detune_sd=0.3,
sigma=0.10, alpha=1.5, kf: focused 2.0 / hybrid 1.0,
hybrid deadband 0.05, hybrid alpha 0.5. Seeds 1-64
paired across all conditions; robustness seeds 201-264
for primary claims. Lock: mean |wrap(phi)| < 0.20
sustained 100 steps (same frozen threshold as prior
package). Energy: summed mean |correction| radians.
Final error: median over seeds of mean |wrap(phi)|
averaged over last 100 steps. TTL censored at horizon.

Two correlation channels, kept separate for attribution:

- Channel A (shared signal): needy kick_i =
  alpha * [(1-rho)*gap_i + rho*mean_gap], gap_i =
  wrap(-phi_i), mean_gap = wrap(-mean phase vector
  angle). rho = shared fraction of correction.
  rho=0: each corrects own gap (independent need).
  rho=1: all apply identical correction from the
  collective gap (fully common-mode need).
- Channel B (correlated measurement noise): kick_i =
  alpha * [gap_i + m*(sqrt(rho)*z0 + sqrt(1-rho)*z_i)],
  z0 shared, z_i independent, redrawn each step; total
  measurement-noise variance m^2 fixed across rho, so
  only correlation varies.

Hybrid channel A: rho applies to its needy kick only;
entrainment term stays per-oscillator.

Measured diagnostics: mean pairwise correlation of
kicks (sampled last 500 steps, every 5) and of phase
errors phi_i (same samples), averaged over seeds.

## Frozen claims

- C1 (common-mode need fails): channel A, alpha=1.5:
  lock(rho=0) >= 0.95 AND lock(rho=1) <= 0.10.
- C2 (cliff): channel A, alpha=1.5, rho grid
  {0,.1,...,.9,.95,1}: some adjacent pair spanning
  <= 0.10 in rho shows lock drop >= 0.50.
- C3 (monotone harm + error blow-up): channel A lock
  non-increasing in rho allowing reversals <= 0.05,
  AND final_err(rho=1) >= 3x final_err(rho=0).
- C4 (cheap wanting): channel A energy(rho=1) <
  energy(rho=0) despite lock collapse (shared
  correction is smaller because mean gap < mean
  individual gap).
- C5 (independence widens the gain window): channel A,
  alpha grid {.3,.5,.8,1.1,1.5,1.8,1.9,2.1,2.5} x
  rho {0,.5,.9,1}: count of alpha with lock >= 0.50
  at rho=0 exceeds count at rho=0.9 by >= 3.
- C6 (critical rho falls as gain falls): channel A
  rho_c (largest grid rho with lock >= 0.50, rho grid
  as C2) at alpha=0.5 is <= rho_c at alpha=1.5
  minus 0.10. (Own-anchor coefficient alpha(1-rho)
  must clear a floor; weaker need tolerates less
  sharing.)
- C7 (correlated noise kills reliability, not mean):
  channel B map m {.05,.10,.15,.20} x alpha
  {1.0,1.5,1.9} x rho {0,1}: exists a cell with
  lock(rho=0) - lock(rho=1) >= 0.30 while median
  final errors differ by <= 25% relative.
- C8 (hybrid preserves independence): hybrid channel
  A rho {0,.5,1}: lock(rho=1) >= 0.95 AND
  final_err(rho=1) <= 2x final_err(rho=0).
- C9 (manipulation + error correlation): channel A
  alpha=1.5: kick pairwise correlation at rho=1
  >= 0.99, AND error pairwise correlation at rho=0.9
  exceeds that at rho=0 by >= 0.20.
- C10 (bigger membrane, less tolerance): channel A
  alpha=1.5, rho=0.9: lock(N=8) >= lock(N=256)
  + 0.30. (Ring low modes weaken with N; shared
  correction cannot repair spread.)

Exploratory (no claim): delay {0,1,2} x rho {0,.5,1}
at alpha=1.5; sigma {.03,.10,.30} x rho {0,.5,.9,1};
kappa {0,.5,2} x rho {0,1}; focused/grateful
reference rows at primary parameters; full alpha x
rho map lock table.

Robustness: C1-C4, C8, C9 re-checked on seeds
201-264; verdicts must agree to count as PASS
(agreement = same PASS/FAIL per claim).

No threshold moves after measuring. FAILs stay.
