<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.3.0 — 4/4 claims PASS

Recalibration of the v0.2.0 FAILs D1/D7, which stay
FAIL forever (trusted minority restores lock: false;
voted anchor is punished: false). Claims frozen in
prereg_v0.3.0.md before measuring, FRESH seeds primary
301-364, robustness 401-464, verdicts agree in both.
Numbers: results_v0.3.0.json. Tests: 19/19.

| condition | lock | err | energy | anchor err | non-anchor err |
|---|---|---|---|---|---|
| plain rho=1 | 0.000 | 1.327 | 77.1 | — | 1.318 |
| F1 subset f=0.25 + floor 0.08 every kick | 1.000 | 0.122 | 59.4 | 0.034 | 0.151 |
| F2 subset alone f=0.5 | 0.016 | 0.287 | 65.0 | 0.035 | 0.537 |
| trusted f=0.25 | 0.000 | 0.718 | 47.2 | 0.036 | 0.942 |
| voted f=0.25 | 0.000 | 0.722 | 49.3 | 0.036 | 0.951 |
| F4 voted f=0.25 + adaptive rest | 1.000 | 0.100 | 60.1 | 0.034 | 0.122 |

Robustness: F1 lock 1.000 err 0.121; F2 lock 0.016
anchor 0.035 non-anchor 0.552; F3 voted err 0.706 vs
trusted 0.727, anchor 0.035 vs 0.035; F4 lock 1.000
err 0.100.

- F1 PASS: subset + own-gap floor 0.08 in EVERY
  non-anchor kick restores lock 1.000 at D1's original
  bars (lock >= 0.90, err 0.122 <= 0.5*1.327). The
  minority was never the mechanism; breaking symmetry
  in every kick is.
- F2 PASS boundary replication: subset alone f=0.5
  lock 0.016 (<= 0.05 bar; v0.2.0 seeds gave 0.000),
  anchor err 0.035, non-anchor 0.537. D1 is
  impossible at f <= 0.5 in this regime, fresh seeds
  confirm.
- F3 PASS corrected D7: voted vs trusted err diff
  0.004 (primary) / 0.021 (robust), anchor err diff
  < 0.001, lock 0.000 both. Voting does not punish;
  equivalence within 0.05 margin.
- F4 PASS: voted anchors + disagreement-adaptive
  recalibration of non-anchors lock 1.000, err 0.100
  (D5 bars). Even a voted system is rescued when
  every other kick recalibrates.
- Exploratory: trusted+adaptive lock 1.000 err 0.100;
  subset+floor 0.05 lock 0.891 err 0.167; floor 0.10
  lock 1.000 err 0.104.

Corrected statement: all pass is achievable only by
recalibrating every kick (floor or adaptive); a
trusted/voted minority alone is a proven boundary,
not a fix. Classical toy, metaphor only.
