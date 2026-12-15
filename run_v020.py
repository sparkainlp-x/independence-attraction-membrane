# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Measure prereg_v0.2.0 claims D1-D8 + exploratory.
Writes results_v0.2.0.json and prints verdicts."""
import json

from independence import summarize

SEEDS = range(1, 65)
ROBUST = range(201, 265)
F_SUBSET = [0.0, 1 / 64, 0.125, 0.25, 0.5]
F_FLOOR = [0.0, 0.02, 0.05, 0.08, 0.1, 0.125, 0.2,
           0.25, 0.35, 0.5]
R = {}


def trusted(f, seeds=SEEDS, **kw):
    if f == 0:
        return summarize(seeds=seeds, rho=1.0, **kw)
    return summarize(seeds=seeds, rho=1.0, anchor_f=f,
                     anchor_mode="trusted", **kw)


def voted(f, seeds=SEEDS, **kw):
    return summarize(seeds=seeds, rho=1.0, anchor_f=f,
                     anchor_mode="voted", voted_d0=0.5, **kw)


def floor(f, seeds=SEEDS, **kw):
    return summarize(seeds=seeds, rho=1.0, floor_f=f, **kw)


def adaptive(seeds=SEEDS, rho=1.0, d0=0.5, **kw):
    return summarize(seeds=seeds, rho=rho,
                     adaptive_d0=d0, **kw)


def plain(rho, seeds=SEEDS, **kw):
    return summarize(seeds=seeds, rho=rho, **kw)


def bundle(seeds):
    """All claim-bearing conditions for one seed set."""
    b = {}
    b["subset"] = {str(f): trusted(f, seeds)
                   for f in F_SUBSET}
    b["floor"] = {str(f): floor(f, seeds) for f in F_FLOOR}
    b["floor_plain_equiv"] = {
        str(f): plain(1.0 - f, seeds)
        for f in [0.05, 0.1, 0.25, 0.5]}
    b["adaptive"] = adaptive(seeds)
    b["voted025"] = voted(0.25, seeds)
    b["hybrid_rho0"] = summarize(seeds=seeds,
                                 strategy="hybrid",
                                 alpha=0.5, rho=0.0)
    b["hybrid_rho1"] = summarize(seeds=seeds,
                                 strategy="hybrid",
                                 alpha=0.5, rho=1.0)
    b["hybrid_floor05"] = summarize(seeds=seeds,
                                    strategy="hybrid",
                                    alpha=0.5, rho=1.0,
                                    floor_f=0.5)
    return b


R["primary"] = bundle(SEEDS)
R["robust"] = bundle(ROBUST)

# --- exploratory (primary seeds only)
R["exploratory"] = {
    "adaptive_d0": {str(d0): adaptive(d0=d0)
                    for d0 in [0.25, 1.0]},
    "adaptive_rho095": adaptive(rho=0.95),
    "voted05": voted(0.5),
    "subset_contiguous": {
        str(f): trusted(f, placement="contiguous")
        for f in [0.25, 0.5]},
    "hybrid_trusted025": summarize(
        strategy="hybrid", alpha=0.5, rho=1.0,
        anchor_f=0.25, anchor_mode="trusted"),
    "hybrid_adaptive": summarize(
        strategy="hybrid", alpha=0.5, rho=1.0,
        adaptive_d0=0.5),
    # Post-registration exploratory (added after D7 soft
    # vote measured FAIL; no claim, not in prereg):
    # hard vote revokes anchor privilege outright when
    # disagreement exceeds voted_d0=0.5.
    "voted_hard": {
        str(f): summarize(seeds=SEEDS, rho=1.0, anchor_f=f,
                          anchor_mode="voted",
                          voted_d0=0.5, vote_hard=True)
        for f in [0.25, 0.5]},
    "voted_hard_robust": {
        str(f): summarize(seeds=ROBUST, rho=1.0, anchor_f=f,
                          anchor_mode="voted",
                          voted_d0=0.5, vote_hard=True)
        for f in [0.25, 0.5]},
}


def verdicts(b):
    sub = b["subset"]
    locks = [sub[str(f)]["lock_rate"] for f in F_SUBSET]
    d1 = (all(locks[i + 1] >= locks[i] - 0.05
              for i in range(len(locks) - 1))
          and max(locks) >= 0.90
          and sub["0.5"]["final_err_median"]
          <= 0.5 * sub["0.0"]["final_err_median"])
    d2 = (sub["0.5"]["anchor_err"] <= 0.10
          and sub["0.5"]["nonanchor_err"] >= 0.30)
    d3 = True
    for f in [0.05, 0.1, 0.25, 0.5]:
        a, p = b["floor"][str(f)], \
            b["floor_plain_equiv"][str(f)]
        d3 = d3 and a["lock_rate"] == p["lock_rate"] \
            and abs(a["final_err_median"]
                    - p["final_err_median"]) < 1e-9 \
            and abs(a["energy_median"]
                    - p["energy_median"]) < 1e-6
    fl = b["floor"]
    d4 = (fl["0.1"]["lock_rate"] >= 0.80
          and fl["0.5"]["lock_rate"] >= 0.95
          and fl["0.5"]["final_err_median"] <= 0.06
          and fl["0.25"]["lock_rate"]
          < fl["0.1"]["lock_rate"])
    ad, p1 = b["adaptive"], sub["0.0"]
    d5 = (ad["lock_rate"] >= 0.90
          and ad["final_err_median"] <= 0.20
          and ad["final_err_median"]
          <= 0.25 * p1["final_err_median"])
    d6 = ad["mean_rho"] >= 0.75 and ad["lock_rate"] >= 0.90
    vt, tr = b["voted025"], sub["0.25"]
    d7 = (vt["final_err_median"]
          >= tr["final_err_median"] + 0.15
          and vt["lock_rate"] <= tr["lock_rate"]
          and vt["anchor_err"] >= tr["anchor_err"] + 0.30)
    hf, h0 = b["hybrid_floor05"], b["hybrid_rho0"]
    d8 = (hf["lock_rate"] >= 0.95
          and hf["final_err_median"]
          <= 2 * h0["final_err_median"])
    return {"D1": bool(d1), "D2": bool(d2), "D3": bool(d3),
            "D4": bool(d4), "D5": bool(d5), "D6": bool(d6),
            "D7": bool(d7), "D8": bool(d8)}


V = verdicts(R["primary"])
V_rob = verdicts(R["robust"])
# D3 also vs v0.1.0 published rows (primary seeds)
with open("results_v0.1.0.json") as fh:
    v01 = json.load(fh)["A_rho_sweep"]
d3_v01 = {}
for f, rho_key in [(0.1, "0.9"), (0.5, "0.5")]:
    a = R["primary"]["floor"][str(f)]
    p = v01[rho_key]
    d3_v01[str(f)] = {
        "lock_diff": abs(a["lock_rate"] - p["lock_rate"]),
        "err_diff": abs(a["final_err_median"]
                        - p["final_err_median"]),
        "energy_diff": abs(a["energy_median"]
                           - p["energy_median"])}
R["D3_vs_v010"] = d3_v01
d3_extra = all(v["lock_diff"] == 0 and v["err_diff"] < 1e-9
               and v["energy_diff"] < 1e-6
               for v in d3_v01.values())
V["D3"] = bool(V["D3"] and d3_extra)

R["verdicts_primary"] = V
R["verdicts_robust"] = V_rob
R["verdicts"] = {k: bool(V[k] and V_rob[k]) for k in V}
with open("results_v0.2.0.json", "w") as fh:
    json.dump(R, fh, indent=1)


def show(label, d):
    print(f" {label:<28} lock={d['lock_rate']:.3f} "
          f"err={d['final_err_median']:.3f} "
          f"E={d['energy_median']:.1f} "
          f"mean_rho={d['mean_rho']:.3f} "
          f"anch_err={d['anchor_err']} "
          f"nonanch_err={d['nonanchor_err']}")


for name in ["primary", "robust"]:
    b = R[name]
    print(f"== {name} seeds ==")
    print("M1 trusted subset (rest rho=1):")
    for f in F_SUBSET:
        show(f"f={f:.4f}", b["subset"][str(f)])
    print("M2 floor sweep (nominal rho=1):")
    for f in F_FLOOR:
        show(f"f={f} rho_eff={1-f:.3f}", b["floor"][str(f)])
    print("M3 adaptive d0=0.5 rho=1:")
    show("adaptive", b["adaptive"])
    print("M4 voted f=0.25 vs trusted f=0.25:")
    show("voted", b["voted025"])
    show("trusted", b["subset"]["0.25"])
    print("hybrid rho0 / rho1 / rho1+floor0.5:")
    show("hybrid rho0", b["hybrid_rho0"])
    show("hybrid rho1", b["hybrid_rho1"])
    show("hybrid floor", b["hybrid_floor05"])

print("== exploratory (primary) ==")
ex = R["exploratory"]
for d0, d in ex["adaptive_d0"].items():
    show(f"adaptive d0={d0}", d)
show("adaptive rho=0.95", ex["adaptive_rho095"])
show("voted f=0.5", ex["voted05"])
for f, d in ex["subset_contiguous"].items():
    show(f"subset contiguous f={f}", d)
show("hybrid trusted f=0.25", ex["hybrid_trusted025"])
show("hybrid adaptive", ex["hybrid_adaptive"])
for f, d in ex["voted_hard"].items():
    show(f"voted HARD f={f} (post-hoc)", d)
for f, d in ex["voted_hard_robust"].items():
    show(f"voted HARD f={f} robust (post-hoc)", d)
print("D3 vs v0.1.0 rows:", d3_v01)
print("VERDICTS primary:", V)
print("VERDICTS robust: ", V_rob)
print("VERDICTS final:  ", R["verdicts"],
      "PASS", sum(R["verdicts"].values()), "/8")
