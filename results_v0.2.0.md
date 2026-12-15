<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.2.0 — 6/8 claims PASS

Symmetry auto-correction. Primary: N=64 ring,
alpha=1.5, kappa=0.5, sigma=0.10, detune_sd=0.3,
nominal rho=1, 64 paired seeds; robustness seeds
201-264 agree on every verdict D1-D8. Claims frozen
in prereg_v0.2.0.md before measuring; no v0.1.0
threshold moved. Numbers: results_v0.2.0.json.
Group errors are means over seeds; lock/final err/
energy are medians as in v0.1.0.

## M1 trusted anchor subset — D1 FAIL, D2 PASS

Fraction f use own gap only (rho_i=0, unconditional),
rest fully shared (rho_i=1), anchors evenly spaced.

| f | lock | final err | energy | anchor err | non-anchor err |
|---|---|---|---|---|---|
| 0 | 0.000 | 1.347 | 79.3 | — | 1.333 |
| 1/64 | 0.000 | 1.296 | 61.6 | 0.037 | 1.305 |
| 0.125 | 0.000 | 1.071 | 47.2 | 0.036 | 1.204 |
| 0.25 | 0.000 | 0.712 | 47.2 | 0.036 | 0.964 |
| 0.5 | 0.000 | 0.305 | 64.4 | 0.035 | 0.563 |

Robust lock 0.000 at every f; err 1.335 -> 0.299.

- D1 FAIL: lock is flat 0.000 at every f <= 0.5 —
  no trusted minority restores arrival. The error
  half passes easily (err falls monotonically,
  1.347 -> 0.305 = 0.23x), but mean error stays
  above the 0.20 lock threshold in every seed.
- D2 PASS: at f=0.5 anchors repair themselves
  (err 0.035, as at rho=0) while non-anchors stay
  unrepaired (err 0.563 >= 0.30 frozen bar). A common
  kick preserves the majority's spread; coupling to
  alternating anchors only halves it. Symmetry must
  be broken in every oscillator's own correction,
  not delegated to a trusted minority.
- Placement control (exploratory): contiguous anchors
  are far worse — err 0.954 vs 0.712 at f=0.25,
  0.640 vs 0.305 at f=0.5 — spaced anchors help via
  coupling reach, still not enough to lock.

## M2 anchor floor in every kick — D3, D4 PASS

rho_eff = min(rho, 1-f) for all oscillators,
nominal rho=1.

| f | rho_eff | lock | final err | energy |
|---|---|---|---|---|
| 0 | 1.00 | 0.000 | 1.347 | 79.3 |
| 0.02 | 0.98 | 0.000 | 0.438 | 35.6 |
| 0.05 | 0.95 | 0.094 | 0.218 | 43.9 |
| 0.08 | 0.92 | 0.938 | 0.154 | 49.6 |
| 0.10 | 0.90 | 0.891 | 0.131 | 52.6 |
| 0.125 | 0.875 | 0.828 | 0.112 | 55.7 |
| 0.20 | 0.80 | 0.734 | 0.077 | 57.5 |
| 0.25 | 0.75 | 0.766 | 0.065 | 57.6 |
| 0.35 | 0.65 | 0.938 | 0.049 | 60.0 |
| 0.50 | 0.50 | 1.000 | 0.039 | 64.2 |

- D3 PASS, exact: floor f at nominal rho=1 equals
  plain rho=1-f on paired seeds (lock/err/energy
  differences 0.0 at f = 0.05/0.1/0.25/0.5), and
  equals the v0.1.0 published rho=0.9 / rho=0.5 rows
  exactly. Only rho_eff matters; the floor is a
  reparameterization, and its value is the law it
  exposes: an own-gap floor of f >= ~0.08 in every
  kick is sufficient at nominal full sharing.
- D4 PASS: lock(f=0.1)=0.891 >= 0.80 (robust 0.828),
  lock(f=0.5)=1.000, err(f=0.5)=0.039 <= 0.06, and
  the shelf mirrors: lock(f=0.25)=0.766 <
  lock(f=0.1)=0.891 (robust 0.688 < 0.828). More
  floor, less lock inside the shelf zone — the dip
  is a property of rho_eff, not of the mechanism.
  The cliff in f sits between 0.05 (lock 0.094) and
  0.08 (lock 0.938), mirroring rho* in (0.92, 0.95).
  Even f=0.02 cuts err 1.347 -> 0.438 at lock 0:
  a 2% own-gap floor breaks the spread, a 5-8%
  floor restores arrival.

## M3 disagreement-adaptive rho_i — D5, D6 PASS

rho_i = rho * exp(-(d_i/0.5)^2), d_i = disagreement
with the collective gap, nominal rho=1, no subset,
no imposed floor.

- D5 PASS: lock 1.000 (robust 1.000), final err
  0.124 <= 0.20 and 0.09x the plain rho=1 err
  (1.347), TTL median 3 steps, energy 44.9 —
  cheaper than plain rho=1 (79.3) and rho=0 (106.0).
  Disagreement alone auto-corrects the common-mode
  failure: oscillators far from the collective gap
  automatically reclaim their own correction.
- D6 PASS: mean rho_i over the last 500 steps is
  0.928 (robust 0.928) while lock holds. The repair
  is transient symmetry breaking; once oscillators
  agree, rho_i returns toward nominal 1 and no
  permanent floor is being paid.
- Scale (exploratory): d0=0.25 lock 1.000 err 0.080
  E=49.8 mean_rho 0.881; d0=1.0 lock 0.672 err
  0.188 E=39.7 mean_rho 0.958 — too wide a
  disagreement scale re-admits the shelf. Adaptive
  at nominal rho=0.95: lock 1.000 err 0.104.

## M4 voted anchor — D7 FAIL (kept)

Anchor privilege voted by agreement, f=0.25:
anchor rho_i = 1 - exp(-(d_i/0.5)^2).

- D7 FAIL, cleanly: voted err 0.723 vs trusted
  0.712 (frozen bar: +0.15 worse), lock 0.000 both,
  anchor-group err 0.035 vs trusted 0.036 (bar:
  +0.30). Robust agrees (0.735 vs 0.742; anchor err
  0.035 both). At f=0.5 voted err 0.306 vs trusted
  0.305. The lone truth-teller is NOT punished in
  the final state: agreement windows ratchet the
  anchor in — anchors near the collective gap keep
  their privilege, pull the mean to target, and
  far anchors diffuse/couple into the basin over
  2000 steps. "Trusted, not voted" is not supported
  by this operationalization at this horizon.
- Post-registration exploratory (no claim): hard
  vote (privilege revoked outright when d_i > 0.5)
  also fails to destroy the anchor — f=0.25 err
  0.713, anchor err 0.040; f=0.5 err 0.309, anchor
  err 0.046; robust agrees. Voting by agreement
  with a collective that the anchors themselves pull
  to target is self-defeating as punishment here.
  Whether voting delays anchor arrival (transient,
  not final state) was not measured; anchor TTL is
  the v0.3.0 diagnostic.

## Hybrid poisoning fixed — D8 PASS

Hybrid alpha=0.5, nominal rho=1, floor f=0.5:
lock 1.000 (robust 1.000), err 0.070 <= 2x hybrid
rho=0 err 0.051 — the original C8 bars, unmoved,
now pass (v0.1.0 C8: lock 0.812, err 0.178).
Exploratory: hybrid + trusted subset f=0.25 lock
1.000 err 0.146 (subset anchor fixes hybrid lock,
unlike needy, because entrainment is already
per-oscillator; err still 2.9x rho=0); hybrid +
adaptive lock 1.000 err 0.121 E=40.0.

## Corrected theory statement

The v0.1.0 failures are unbroken common-mode
symmetry, and the correction must break it in every
oscillator's own kick: a trusted minority, even
half the membrane evenly spaced, repairs only
itself (lock 0.000 at f=0.5, anchor err 0.035 vs
non-anchor 0.563). An own-gap floor f in every kick
is exactly rho_eff = 1-f (D3 identity), restoring
lock at f >= ~0.08 and mirroring the shelf dip at
f=0.2-0.25. Best mechanism measured: disagreement-
adaptive rho_i auto-corrects at nominal rho=1 with
no subset and no floor — lock 1.000, err 0.124,
energy 44.9, mean rho_i back to 0.928 once repaired.
Voting the anchor by agreement does not punish it
in final state, soft or hard; that half of the
principle fails here and stays failed. Hybrid
poisoning is fixed by the floor at the original C8
bars. Classical toy, metaphor only. No nature or
consciousness claim.
