<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# independence-attraction-membrane

Classical Kuramoto toy testing Jean's theory
(2026-12-15): "Independency affects the law."
Bridge of membrane-collision (information is in error
independence) and law-of-attraction-membrane (need =
gap-measuring control, gain cliff alpha_c=2).

Question: if need correlates corrections across
oscillators (everyone corrects the same collective
gap, rho = shared fraction), does arrival collapse?
Metaphor only. No claim about nature, consciousness,
manifestation, or healing.

## v0.1.0 results (64 paired seeds, robustness agrees; 6/10 PASS)

Yes — as a cliff, not a gradient. At alpha=1.5 lock
holds 1.000 through rho=0.6, shelves non-monotonely
at rho 0.7-0.9 (0.73-0.89), then collapses
0.891 -> 0.094 between rho 0.90 and 0.95, and 0.000
at rho=1 with 40x final error (1.347 vs 0.034) at
lower energy (79 vs 106): shared wanting is cheaper
and never arrives. Full sharing locks at no gain
(alpha 0.3-2.5), no noise level, no coupling
(kappa up to 2). Independence widens the gain window
(7 vs 4 alpha values lock at rho 0 vs 0.9); weaker
need tolerates less sharing (rho_c 0.8 at alpha=0.5
vs 0.9 at alpha=1.5).

Correlated measurement noise (channel B, variance
fixed) leaves median error identical (0.163 -> 0.163)
while lock collapses 1.000 -> 0.000: correlation
destroys reliability, not average accuracy — the
membrane-collision law inside the attraction law.

FAILs kept: lock vs rho is non-monotone (shelf dip
rho 0.7-0.8, replicated); hybrid is poisoned by a
fully shared kick (lock 0.812, err 3.5x) — resonance
alone beats it; error correlation stays ~0 at every
rho (failure is loss of independent repair, not
synchronized error); N-scaling gap 0.125 < frozen
0.30. Independence does not rescue delayed need
(delay>=1 lock 0.000 at all rho).

Detail: results_v0.1.0.md; claims frozen first in
prereg_v0.1.0.md; numbers results_v0.1.0.json.

## v0.2.0 results (64 paired seeds, robustness agrees; 6/8 PASS)

Symmetry auto-correction: failures = unbroken
common-mode symmetry; correction must break it in
every oscillator's own kick. A trusted anchor subset
(even f=0.5 evenly spaced, rest rho=1) repairs only
itself — lock 0.000 at every f<=0.5, err falls
1.347 -> 0.305, anchor err 0.035 vs non-anchor
0.563 (D1 FAIL, D2 PASS). An own-gap floor f in
every kick is exactly rho_eff=1-f (D3 identity,
0.0 diff vs v0.1.0 rows); lock restores between
f=0.05 (0.094) and f=0.08 (0.938), and the shelf
dip mirrors (lock f=0.25 0.766 < f=0.1 0.891; D4
PASS). Best mechanism: disagreement-adaptive
rho_i=exp(-(d_i/0.5)^2) at nominal rho=1, no subset,
no floor — lock 1.000, err 0.124, energy 44.9,
mean rho_i back to 0.928 once repaired (D5/D6
PASS). Voting the anchor by agreement does NOT
punish it in final state, soft or hard vote (D7
FAIL kept; anchor err 0.035 voted vs 0.036 trusted
at f=0.25). Floor f=0.5 fixes hybrid poisoning at
the original C8 bars: lock 1.000, err 0.070 (D8
PASS). Detail: results_v0.2.0.md; claims frozen
first in prereg_v0.2.0.md; numbers
results_v0.2.0.json.

## Run

```
~/workspace/.py311/bin/python3.11 -m pytest -q   # 19 tests
~/workspace/.py311/bin/python3.11 run_v010.py    # ~3 min
~/workspace/.py311/bin/python3.11 run_v020.py    # ~2.5 min
~/workspace/.py311/bin/python3.11 run_v030.py
```

## v0.3.0 recalibration (4/4 PASS, fresh seeds)

D1/D7 stay FAIL. F1 subset f=0.25 + floor 0.08 in
every non-anchor kick: lock 1.000, err 0.122 (D1 bars).
F2 subset alone f=0.5 fresh-seed boundary: lock 0.016,
anchor 0.035 vs non-anchor 0.537. F3 corrected D7
equivalence: voted/trusted err diff 0.004. F4 voted +
adaptive rest: lock 1.000, err 0.100. Detail:
results_v0.3.0.md; prereg_v0.3.0.md.

## Honest limits

Toy discrete-time controllers on a ring; "energy" is
summed correction radians. Rho is an interpolation
weight on the collective gap (channel A) or noise
correlation at fixed variance (channel B) — two
operationalizations, not a measured property of any
real wanting. Lock threshold frozen from prior
package. Nothing here measures attraction or
intention in the world.

## Next by value

v0.3.0 candidates: anchor arrival-time (TTL)
diagnostic — does voting delay the anchor even
though final state is unpunished, and at what
horizon does hard voting bite?; adaptive d0 x alpha
map and adaptive under delay / channel B correlated
noise; fine rho* boundary map alpha x detune_sd
(own-anchor floor law alpha(1-rho*) = const?);
mechanism of the rho 0.7-0.8 shelf dip; channel B
reliability law vs N (averaging exponent).
