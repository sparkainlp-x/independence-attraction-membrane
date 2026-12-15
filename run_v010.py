# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Measure prereg_v0.1.0 claims C1-C10 + exploratory maps.
Writes results_v0.1.0.json and prints verdicts."""
import json

from independence import summarize

SEEDS = range(1, 65)
ROBUST = range(201, 265)
RHO_GRID = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.0]
ALPHAS = [.3, .5, .8, 1.1, 1.5, 1.8, 1.9, 2.1, 2.5]
R = {}


def needy(rho, alpha=1.5, seeds=SEEDS, **kw):
    return summarize(seeds=seeds, strategy="needy",
                     rho=rho, alpha=alpha, **kw)


# --- channel A rho sweep, primary + robustness
R["A_rho_sweep"] = {str(r): needy(r) for r in RHO_GRID}
R["A_rho_sweep_robust"] = {str(r): needy(r, seeds=ROBUST)
                           for r in RHO_GRID}
# --- alpha x rho map
R["A_alpha_rho"] = {str(a): {str(r): needy(r, alpha=a)
                             for r in [0, .5, .9, 1.0]}
                    for a in ALPHAS}
R["A_rho_sweep_alpha05"] = {str(r): needy(r, alpha=0.5)
                            for r in RHO_GRID}
# --- channel B map
R["B_map"] = {str(m): {str(a): {str(r): needy(
    r, alpha=a, channel="B", m=m) for r in [0, 1.0]}
    for a in [1.0, 1.5, 1.9]} for m in [.05, .10, .15, .20]}
# --- hybrid
R["hybrid"] = {str(r): summarize(strategy="hybrid", alpha=0.5,
                                 rho=r) for r in [0, .5, 1.0]}
R["hybrid_robust"] = {str(r): summarize(
    seeds=ROBUST, strategy="hybrid", alpha=0.5, rho=r)
    for r in [0, .5, 1.0]}
# --- N scaling at rho=0.9
R["N_scaling"] = {str(n): needy(0.9, n=n) for n in [8, 64, 256]}
# --- exploratory
R["delay"] = {str(d): {str(r): needy(r, delay=d)
                       for r in [0, .5, 1.0]} for d in [0, 1, 2]}
R["sigma"] = {str(sg): {str(r): needy(r, sigma=sg)
                        for r in [0, .5, .9, 1.0]}
              for sg in [.03, .10, .30]}
R["kappa"] = {str(k): {str(r): needy(r, kappa=k)
                       for r in [0, 1.0]} for k in [0, .5, 2.0]}
R["reference"] = {st: summarize(strategy=st)
                  for st in ["focused", "grateful"]}

# --- verdicts
def locks(sweep):
    return [sweep[str(r)]["lock_rate"] for r in RHO_GRID]

def verdicts(sweep, hybrid):
    lk = locks(sweep)
    c1 = lk[0] >= 0.95 and lk[-1] <= 0.10
    c2 = any(lk[i] - lk[i + 1] >= 0.50
             for i in range(len(RHO_GRID) - 1)
             if RHO_GRID[i + 1] - RHO_GRID[i] <= 0.10 + 1e-9)
    mono = all(lk[i + 1] <= lk[i] + 0.05
               for i in range(len(lk) - 1))
    c3 = mono and sweep["1.0"]["final_err_median"] >= \
        3 * sweep["0"]["final_err_median"]
    c4 = sweep["1.0"]["energy_median"] < \
        sweep["0"]["energy_median"]
    c8 = hybrid["1.0"]["lock_rate"] >= 0.95 and \
        hybrid["1.0"]["final_err_median"] <= \
        2 * hybrid["0"]["final_err_median"]
    c9 = sweep["1.0"]["kick_corr"] >= 0.99 and \
        sweep["0.9"]["err_corr"] - sweep["0"]["err_corr"] >= 0.20
    return {"C1": c1, "C2": c2, "C3": c3, "C4": c4,
            "C8": c8, "C9": c9}

V = verdicts(R["A_rho_sweep"], R["hybrid"])
V_rob = verdicts(R["A_rho_sweep_robust"], R["hybrid_robust"])
for k in V:
    V[k] = bool(V[k] and V_rob[k])

cnt0 = sum(R["A_alpha_rho"][str(a)]["0"]["lock_rate"] >= 0.50
           for a in ALPHAS)
cnt9 = sum(R["A_alpha_rho"][str(a)]["0.9"]["lock_rate"] >= 0.50
           for a in ALPHAS)
V["C5"] = bool(cnt0 - cnt9 >= 3)
R["C5_counts"] = {"rho0": cnt0, "rho09": cnt9}

def rho_c(sweep):
    ok = [r for r in RHO_GRID
          if sweep[str(r)]["lock_rate"] >= 0.50]
    return max(ok) if ok else None

rc05, rc15 = rho_c(R["A_rho_sweep_alpha05"]), rho_c(R["A_rho_sweep"])
V["C6"] = bool(rc05 is not None and rc15 is not None
               and rc05 <= rc15 - 0.10)
R["rho_c"] = {"alpha05": rc05, "alpha15": rc15}

c7_cells = []
for m in [.05, .10, .15, .20]:
    for a in [1.0, 1.5, 1.9]:
        c0 = R["B_map"][str(m)][str(a)]["0"]
        c1 = R["B_map"][str(m)][str(a)]["1.0"]
        rel = abs(c1["final_err_median"]
                  - c0["final_err_median"]) / c0["final_err_median"]
        if c0["lock_rate"] - c1["lock_rate"] >= 0.30 and rel <= 0.25:
            c7_cells.append({"m": m, "alpha": a,
                             "lock0": c0["lock_rate"],
                             "lock1": c1["lock_rate"],
                             "err0": c0["final_err_median"],
                             "err1": c1["final_err_median"]})
V["C7"] = bool(c7_cells)
R["C7_cells"] = c7_cells
V["C10"] = bool(R["N_scaling"]["8"]["lock_rate"]
                >= R["N_scaling"]["256"]["lock_rate"] + 0.30)

R["verdicts"] = {k: V[k] for k in
                 ["C1", "C2", "C3", "C4", "C5",
                  "C6", "C7", "C8", "C9", "C10"]}
R["verdicts_robust_primary"] = V_rob
with open("results_v0.1.0.json", "w") as f:
    json.dump(R, f, indent=1)

print("rho sweep A alpha=1.5 (lock/err/energy/errcorr):")
for r in RHO_GRID:
    d = R["A_rho_sweep"][str(r)]
    print(f" rho={r:<5} lock={d['lock_rate']:.3f} "
          f"err={d['final_err_median']:.3f} "
          f"E={d['energy_median']:.1f} "
          f"kickcorr={d['kick_corr']:.3f} "
          f"errcorr={d['err_corr']:.3f}")
print("alpha x rho lock:")
for a in ALPHAS:
    row = R["A_alpha_rho"][str(a)]
    print(f" alpha={a:<4} " + " ".join(
        f"rho{r}={row[str(r)]['lock_rate']:.3f}"
        for r in [0, .5, .9, 1.0]))
print("B map lock0->lock1 / err0->err1:")
for m in [.05, .10, .15, .20]:
    for a in [1.0, 1.5, 1.9]:
        c0 = R["B_map"][str(m)][str(a)]["0"]
        c1 = R["B_map"][str(m)][str(a)]["1.0"]
        print(f" m={m} a={a}: {c0['lock_rate']:.3f}->"
              f"{c1['lock_rate']:.3f}  "
              f"{c0['final_err_median']:.3f}->"
              f"{c1['final_err_median']:.3f}")
print("hybrid:", {r: (round(d['lock_rate'], 3),
                       round(d['final_err_median'], 3))
                  for r, d in R["hybrid"].items()})
print("N scaling rho=.9:", {n: round(d['lock_rate'], 3)
                            for n, d in R["N_scaling"].items()})
print("rho_c:", R["rho_c"], "C5 counts:", R["C5_counts"])
print("C7 cells:", c7_cells)
print("delay lock:", {d: {r: round(x['lock_rate'], 3)
                          for r, x in v.items()}
                      for d, v in R["delay"].items()})
print("sigma lock:", {s: {r: round(x['lock_rate'], 3)
                          for r, x in v.items()}
                      for s, v in R["sigma"].items()})
print("kappa lock:", {k: {r: round(x['lock_rate'], 3)
                          for r, x in v.items()}
                      for k, v in R["kappa"].items()})
print("reference:", {s: (round(d['lock_rate'], 3),
                          round(d['final_err_median'], 3))
                      for s, d in R["reference"].items()})
print("VERDICTS:", R["verdicts"],
      "PASS", sum(R["verdicts"].values()), "/10")
