<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 — 6/10 claims PASS

Primary: N=64 ring, alpha=1.5, kappa=0.5, sigma=0.10,
detune_sd=0.3, 64 paired seeds; robustness seeds
201-264 agree on every primary verdict (C1-C4, C8, C9).
Claims frozen in prereg_v0.1.0.md before measuring.
Numbers: results_v0.1.0.json.

## Channel A — shared-signal need (rho = shared fraction)

| rho | lock | final err | energy | kick corr | err corr |
|---|---|---|---|---|---|
| 0 | 1.000 | 0.034 | 106.0 | -0.002 | -0.002 |
| 0.3 | 1.000 | 0.033 | 74.1 | 0.025 | 0.004 |
| 0.5 | 1.000 | 0.039 | 64.2 | 0.058 | 0.004 |
| 0.6 | 1.000 | 0.045 | 61.6 | 0.087 | 0.002 |
| 0.7 | 0.828 | 0.056 | 58.9 | 0.265 | -0.000 |
| 0.8 | 0.734 | 0.077 | 57.5 | 0.409 | 0.005 |
| 0.9 | 0.891 | 0.131 | 52.6 | 0.477 | -0.005 |
| 0.95 | 0.094 | 0.218 | 43.9 | 0.641 | -0.011 |
| 1.0 | 0.000 | 1.347 | 79.3 | 1.000 | -0.004 |

- C1 PASS: lock 1.000 at rho=0 -> 0.000 at rho=1.
  Fully common-mode need never arrives.
- C2 PASS: cliff rho 0.9 -> 0.95, lock 0.891 -> 0.094
  (drop 0.797 over delta-rho 0.05). Critical
  rho* in (0.90, 0.95) at alpha=1.5. TTL censored
  4 -> 16 -> 2000 steps across rho 0 / 0.9 / 0.95.
- C3 FAIL (monotonicity): lock dips at rho 0.7-0.8
  (0.828 / 0.734; robust 0.828 / 0.562) then recovers
  at 0.9 (0.891 / 0.828) before the cliff — a
  non-monotone shelf, replicated on robust seeds.
  Error blow-up part passes hugely: err 1.347 vs
  0.034 = 40x.
- C4 PASS: energy falls with rho (106.0 -> 43.9 at
  rho=0.95; 79.3 at rho=1, still below rho=0).
  Shared wanting is cheaper and does not arrive.

## Alpha x rho — independence widens the gain window

Lock at rho=0: 1.000 for alpha 0.3-1.9, 0.000 at
2.1/2.5 (alpha_c=2 cliff reproduced). At rho=0.9:
0.000 (alpha<=0.5), 0.234 (0.8), 0.938 (1.1),
0.891 (1.5), 0.672 (1.8), 0.656 (1.9), 0.000 (>=2.1).
At rho=1: 0.000 at every alpha. At rho=0.5: 1.000
for alpha 0.3-1.9.

- C5 PASS: alpha values with lock>=0.50: 7 at rho=0
  vs 4 at rho=0.9.
- C6 PASS: rho_c = 0.8 at alpha=0.5 (lock 0.828 at
  0.8, 0.000 at 0.9) vs rho_c = 0.9 at alpha=1.5.
  Weaker need tolerates less sharing, as predicted
  by own-anchor coefficient alpha(1-rho).

## Channel B — correlated measurement noise (variance fixed)

- C7 PASS, cleanly: median final error is identical
  across rho (e.g. m=0.20, alpha=1.0: err 0.163 ->
  0.163) while lock collapses 1.000 -> 0.000.
  Four qualifying cells; strongest m=0.10 alpha=1.5:
  lock 1.000 -> 0.000, err 0.148 -> 0.142.
  Correlation does not worsen average error; it
  destroys reliability — common-mode error cannot
  average out. This is the membrane-collision law
  inside the attraction law.

## FAILs kept

- C8 FAIL: hybrid does NOT preserve independence
  under fully shared kick: lock 1.000 (rho=0) /
  1.000 (0.5) -> 0.812 (rho=1; robust 0.734), err
  0.051 -> 0.178 (3.5x). Per-oscillator entrainment
  resists but the shared kick actively fights it;
  resonance alone (focused reference lock 1.000,
  err 0.104) beats hybrid-with-common-mode-need.
- C9 FAIL (error half): kick correlation behaves
  (1.000 at rho=1, 0.477 at 0.9) but error pairwise
  correlation stays ~0 at every rho (-0.011..0.005).
  Correlated corrections do not produce correlated
  errors; they produce incoherent spread — nobody
  repairs anybody. The failure mode is loss of
  repair, not synchronized error.
- C10 FAIL: N effect at rho=0.9 is real but small:
  lock 0.984 (N=8) / 0.891 (64) / 0.859 (256),
  gap 0.125 < frozen 0.30.

## Exploratory

- Delay: alpha=1.5 delay>=1 lock 0.000 at every rho —
  independence does not rescue delayed need.
- Sigma: rho=1 lock 0.000 at sigma .03/.10/.30;
  rho=0 lock 1.000 at all three; rho=0.9 degrades
  0.875 / 0.891 / 0.734.
- Kappa: rho=1 lock 0.000 even at kappa=2.0 —
  membrane coupling cannot substitute for
  independent correction.
- Reference: focused lock 1.000 err 0.104; grateful
  lock 1.000 err 0.247 (primary parameters).

## Corrected theory statement

Independence affects the law as a cliff, not a
gradient: need tolerates up to ~90% shared correction
at hard gain (rho* in (0.90,0.95) at alpha=1.5;
rho_c=0.8 at alpha=0.5), then arrival collapses —
cheaper energy, 40x error, zero lock at full sharing
at every gain, noise level, and coupling tested.
Correlated measurement error leaves average error
unchanged and annihilates reliability. The mechanism
is not synchronized error (error correlation ~0) but
loss of independent repair: when everyone corrects
the same collective gap, no one corrects their own.
Resonance (per-oscillator entrainment) is immune by
construction; hybrid is not — a shared needy kick
poisons it.

Classical toy, metaphor only. No nature/consciousness
claim.
