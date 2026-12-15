# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Measure prereg_v0.3.0 claims F1-F4 + exploratory.
Fresh seeds primary 301-364, robustness 401-464.
Writes results_v0.3.0.json and prints verdicts."""
import json

from independence import summarize

PRIMARY = range(301, 365)
ROBUST = range(401, 465)


def bundle(seeds):
    b = {}
    b["plain_rho1"] = summarize(seeds=seeds, rho=1.0)
    # F1 trusted subset + floor in every non-anchor kick
    b["subset025_floor008"] = summarize(
        seeds=seeds, rho=1.0, anchor_f=0.25,
        anchor_mode="trusted", floor_f=0.08)
    # F2 boundary: subset alone f=0.5
    b["subset05"] = summarize(seeds=seeds, rho=1.0,
                              anchor_f=0.5,
                              anchor_mode="trusted")
    # F3 voted vs trusted equivalence f=0.25
    b["trusted025"] = summarize(seeds=seeds, rho=1.0,
                                anchor_f=0.25,
                                anchor_mode="trusted")
    b["voted025"] = summarize(seeds=seeds, rho=1.0,
                              anchor_f=0.25,
                              anchor_mode="voted",
                              voted_d0=0.5)
    # F4 voted + adaptive base for non-anchors
    b["voted025_adaptive"] = summarize(
        seeds=seeds, rho=1.0, anchor_f=0.25,
        anchor_mode="voted", voted_d0=0.5,
        adaptive_d0=0.5)
    return b


def verdicts(b):
    f1 = (b["subset025_floor008"]["lock_rate"] >= 0.90
          and b["subset025_floor008"]["final_err_median"]
          <= 0.5 * b["plain_rho1"]["final_err_median"])
    s5 = b["subset05"]
    f2 = (s5["lock_rate"] <= 0.05
          and s5["anchor_err"] <= 0.10
          and s5["nonanchor_err"] >= 0.30)
    vt, tr = b["voted025"], b["trusted025"]
    f3 = (abs(vt["final_err_median"]
              - tr["final_err_median"]) <= 0.05
          and abs(vt["anchor_err"] - tr["anchor_err"]) <= 0.05
          and vt["lock_rate"] <= 0.05
          and tr["lock_rate"] <= 0.05)
    va = b["voted025_adaptive"]
    f4 = (va["lock_rate"] >= 0.90
          and va["final_err_median"] <= 0.20)
    return {"F1": bool(f1), "F2": bool(f2),
            "F3": bool(f3), "F4": bool(f4)}


if __name__ == "__main__":
    R = {"primary": bundle(PRIMARY),
         "robust": bundle(ROBUST)}
    R["exploratory"] = {
        "trusted025_adaptive": summarize(
            seeds=PRIMARY, rho=1.0, anchor_f=0.25,
            anchor_mode="trusted", adaptive_d0=0.5),
        "subset025_floor005": summarize(
            seeds=PRIMARY, rho=1.0, anchor_f=0.25,
            anchor_mode="trusted", floor_f=0.05),
        "subset025_floor010": summarize(
            seeds=PRIMARY, rho=1.0, anchor_f=0.25,
            anchor_mode="trusted", floor_f=0.10),
    }
    V, Vr = verdicts(R["primary"]), verdicts(R["robust"])
    R["verdicts_primary"] = V
    R["verdicts_robust"] = Vr
    R["verdicts"] = {k: bool(V[k] and Vr[k]) for k in V}
    with open("results_v0.3.0.json", "w") as fh:
        json.dump(R, fh, indent=1)
    for name in ("primary", "robust"):
        print(f"== {name} ==")
        for k, d in R[name].items():
            print(f" {k:<24} lock={d['lock_rate']:.3f} "
                  f"err={d['final_err_median']:.3f} "
                  f"E={d['energy_median']:.1f} "
                  f"anch={d['anchor_err']} "
                  f"nonanch={d['nonanchor_err']}")
    print("== exploratory ==")
    for k, d in R["exploratory"].items():
        print(f" {k:<24} lock={d['lock_rate']:.3f} "
              f"err={d['final_err_median']:.3f} "
              f"E={d['energy_median']:.1f}")
    print("VERDICTS primary:", V)
    print("VERDICTS robust: ", Vr)
    print("VERDICTS final:  ", R["verdicts"], "PASS",
          sum(R["verdicts"].values()), "/4")
