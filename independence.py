# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Independence-attraction membrane: does correction
correlation rho destroy the law-of-attraction lock?

Bridge: membrane-collision (information in error
independence) x law-of-attraction-membrane (need =
gap-measuring proportional control, alpha_c=2 cliff).

Channel A (shared signal): needy kick_i =
  alpha*[(1-rho)*gap_i + rho*mean_gap].
Channel B (correlated measurement noise): kick_i =
  alpha*[gap_i + m*(sqrt(rho)*z0 + sqrt(1-rho)*z_i)],
  total noise variance fixed across rho.
Hybrid: as-if init + per-oscillator entrainment +
  needy kick outside deadband, rho on the kick only.
Focused/grateful: reference strategies from prior
package. Classical toy, metaphor only.

v0.2.0 symmetry auto-correction (prereg_v0.2.0.md):
failures = unbroken common-mode symmetry; a trusted
anchor breaks it, a voted anchor does not.
  M1 trusted subset: anchor_f fraction rho_i=0
     (unconditional), rest rho_i=rho.
  M2 anchor floor: rho_eff=min(rho,1-floor_f) for all.
  M3 disagreement-adaptive: rho_i =
     rho*exp(-(d_i/adaptive_d0)^2),
     d_i=|wrap(gap_i-mean_gap)|.
  M4 voted subset: anchor rho_i =
     rho*(1-exp(-(d_i/voted_d0)^2)) (agreement-voted;
     lone truth-teller forced back to shared kick).
Defaults reproduce v0.1.0 exactly.

v0.3.0 recalibration composition (prereg_v0.3.0.md):
base layer for every oscillator (adaptive rho_i or
rho capped at 1-floor_f), anchor layer overrides
designated anchors (trusted 0 / voted formula).
Anchor+floor and anchor+adaptive may combine;
floor+adaptive remains mutually exclusive.
"""
import numpy as np

STRATEGIES = ("needy", "hybrid", "focused", "grateful")


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def _pairwise_corr(samples):
    """samples: (seeds, T, N). Mean pairwise correlation
    across oscillators, averaged over seeds. Vectorized
    via correlation matrix per seed."""
    s, t, n = samples.shape
    x = samples - samples.mean(axis=1, keepdims=True)
    sd = x.std(axis=1, keepdims=True)
    sd = np.where(sd == 0, 1.0, sd)
    xn = x / sd
    corr = np.einsum("sti,stj->sij", xn, xn) / t
    iu = np.triu_indices(n, k=1)
    return float(np.mean(corr[:, iu[0], iu[1]]))


def anchor_mask(n, f, placement="spaced"):
    """Boolean mask of k=round(f*n) designated anchors.
    Spaced: indices floor(j*n/k), best-case ring reach.
    Contiguous: first k indices (placement control)."""
    k = int(round(f * n))
    mask = np.zeros(n, dtype=bool)
    if k <= 0:
        return mask
    if placement == "spaced":
        mask[(np.arange(k) * n) // k] = True
    elif placement == "contiguous":
        mask[:k] = True
    else:
        raise ValueError(f"unknown placement {placement!r}")
    return mask


def compute_rho_i(gap, mean_gap, rho, mask=None,
                  anchor_mode=None, adaptive_d0=None,
                  voted_d0=0.5, vote_hard=False,
                  floor_f=0.0):
    """Per-oscillator shared fraction rho_i.

    Base layer (every oscillator): adaptive
    rho*exp(-(d/adaptive_d0)^2) if adaptive_d0 set,
    else min(rho, 1-floor_f). Anchor layer overrides
    designated anchors: trusted 0 unconditionally;
    voted rho*(1-exp(-(d/voted_d0)^2)) (vote_hard:
    rho when d>voted_d0 else 0). v0.2.0 single-mechanism
    calls reproduce exactly."""
    d = np.abs(wrap(gap - mean_gap))
    if adaptive_d0 is not None:
        base = rho * np.exp(-(d / adaptive_d0) ** 2)
    else:
        base = np.full_like(gap, min(rho, 1.0 - floor_f)
                            if floor_f > 0 else rho)
    if anchor_mode == "trusted":
        return np.where(mask[None, :], 0.0, base)
    if anchor_mode == "voted":
        if vote_hard:
            voted = np.where(d > voted_d0, rho, 0.0)
        else:
            voted = rho * (1.0 - np.exp(-(d / voted_d0) ** 2))
        return np.where(mask[None, :], voted, base)
    if anchor_mode is not None:
        raise ValueError(f"unknown anchor_mode {anchor_mode!r}")
    return base


def simulate(strategy="needy", seeds=range(1, 65), n=64,
             steps=2000, dt=0.1, kappa=0.5, detune_sd=0.3,
             sigma=0.10, alpha=1.5, kf=None, rho=0.0,
             channel="A", m=0.10, delay=0, deadband=0.05,
             anchor_f=0.0, anchor_mode=None, floor_f=0.0,
             adaptive_d0=None, voted_d0=0.5,
             vote_hard=False, placement="spaced"):
    """Vectorized over seeds, paired init/detuning/noise
    across conditions sharing the seed list."""
    if anchor_mode not in (None, "trusted", "voted"):
        raise ValueError(f"unknown anchor_mode {anchor_mode!r}")
    if floor_f > 0 and adaptive_d0 is not None:
        raise ValueError("floor/adaptive are mutually "
                         "exclusive base layers")
    if (anchor_mode is not None or floor_f > 0
            or adaptive_d0 is not None) and channel != "A":
        raise ValueError("v0.2.0 mechanisms are channel A only")
    if anchor_mode is not None and anchor_f <= 0:
        raise ValueError("anchor_mode needs anchor_f > 0")
    mask = anchor_mask(n, anchor_f, placement) \
        if anchor_mode is not None else np.zeros(n, bool)
    rho_eff = min(rho, 1.0 - floor_f) if floor_f > 0 else rho
    seeds = list(seeds)
    s = len(seeds)
    if kf is None:
        kf = 1.0 if strategy == "hybrid" else 2.0
    phi = np.empty((s, n))
    detune = np.empty((s, n))
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        phi[i] = rng.uniform(-np.pi, np.pi, n)
        detune[i] = rng.normal(0.0, detune_sd, n)
    if strategy in ("grateful", "hybrid"):
        phi[:] = 0.0
    if strategy == "grateful":
        detune[:] = 0.0
    noise_rng = np.random.default_rng(seeds[0] * 100003 + len(seeds))
    meas_rng = np.random.default_rng(seeds[0] * 7919 + len(seeds))

    hist = np.empty((s, steps))
    energy = np.zeros(s)
    buf = [phi.copy() for _ in range(delay + 1)]
    kick_samples, err_samples, rho_samples = [], [], []
    err_accum = np.zeros((s, n))
    for t in range(steps):
        hist[:, t] = np.mean(np.abs(wrap(phi)), axis=1)
        if t >= steps - 100:
            err_accum += np.abs(wrap(phi))
        left = np.roll(phi, 1, axis=1)
        right = np.roll(phi, -1, axis=1)
        coup = kappa * 0.5 * (np.sin(left - phi)
                              + np.sin(right - phi))
        dphi = dt * (detune + coup)
        if sigma > 0:
            dphi = dphi + sigma * np.sqrt(dt) * \
                noise_rng.standard_normal((s, n))
        else:
            noise_rng.standard_normal((s, n))
        measured = buf[0]
        gap = wrap(-measured)
        mean_gap = wrap(-np.angle(
            np.mean(np.exp(1j * measured), axis=1)))[:, None]
        if anchor_mode is not None or adaptive_d0 is not None \
                or floor_f > 0:
            rho_i = compute_rho_i(
                gap, mean_gap, rho, mask=mask,
                anchor_mode=anchor_mode,
                adaptive_d0=adaptive_d0, voted_d0=voted_d0,
                vote_hard=vote_hard, floor_f=floor_f)
            shared = (1 - rho_i) * gap + rho_i * mean_gap
            rho_now = float(np.mean(rho_i))
        else:
            shared = (1 - rho_eff) * gap + rho_eff * mean_gap
            rho_now = float(rho_eff)
        kick = np.zeros((s, n))
        if strategy == "needy":
            if channel == "A":
                kick = alpha * shared
            else:  # channel B
                z0 = meas_rng.standard_normal((s, 1))
                zi = meas_rng.standard_normal((s, n))
                kick = alpha * (gap + m * (np.sqrt(rho) * z0
                                           + np.sqrt(1 - rho) * zi))
            dphi = dphi + kick
            energy += np.mean(np.abs(kick), axis=1)
        elif strategy in ("focused", "hybrid"):
            corr = dt * kf * np.sin(-phi)
            dphi = dphi + corr
            energy += np.mean(np.abs(corr), axis=1)
            if strategy == "hybrid":
                kick = np.where(np.abs(gap) > deadband,
                                alpha * shared, 0.0)
                dphi = dphi + kick
                energy += np.mean(np.abs(kick), axis=1)
            else:
                kick = corr
        if t >= steps - 500 and t % 5 == 0:
            kick_samples.append(kick.copy())
            err_samples.append(wrap(phi).copy())
            rho_samples.append(rho_now)
        phi = phi + dphi
        buf = buf[1:] + [phi.copy()] if delay > 0 else [phi.copy()]
    per_osc_err = err_accum / 100.0
    anchor_err = float(np.mean(per_osc_err[:, mask])) \
        if mask.any() else None
    nonanchor_err = float(np.mean(per_osc_err[:, ~mask])) \
        if (~mask).any() else None
    return {"hist": hist, "energy": energy,
            "phi_final": wrap(phi),
            "kick_samples": np.stack(kick_samples, axis=1),
            "err_samples": np.stack(err_samples, axis=1),
            "mean_rho": float(np.mean(rho_samples)),
            "anchor_err": anchor_err,
            "nonanchor_err": nonanchor_err,
            "anchor_mask": mask}


def lock_stats(hist, thresh=0.20, sustain=100):
    s, steps = hist.shape
    below = (hist < thresh).astype(np.int32)
    cs = np.concatenate([np.zeros((s, 1), dtype=np.int32),
                         np.cumsum(below, axis=1)], axis=1)
    win = cs[:, sustain:] - cs[:, :-sustain]
    locked = np.zeros(s, dtype=bool)
    ttl = np.full(s, -1, dtype=int)
    for i in range(s):
        idx = np.flatnonzero(win[i] == sustain)
        if len(idx):
            locked[i] = True
            ttl[i] = idx[0]
    return locked, ttl


def summarize(seeds=range(1, 65), **kw):
    out = simulate(seeds=seeds, **kw)
    hist = out["hist"]
    locked, ttl = lock_stats(hist)
    final_err = np.mean(hist[:, -100:], axis=1)
    return {
        "lock_rate": float(np.mean(locked)),
        "ttl_median_censored": float(np.median(
            np.where(locked, ttl, hist.shape[1]))),
        "energy_median": float(np.median(out["energy"])),
        "final_err_median": float(np.median(final_err)),
        "final_err_iqr": float(np.percentile(final_err, 75)
                               - np.percentile(final_err, 25)),
        "kick_corr": _pairwise_corr(out["kick_samples"]),
        "err_corr": _pairwise_corr(out["err_samples"]),
        "mean_rho": out["mean_rho"],
        "anchor_err": out["anchor_err"],
        "nonanchor_err": out["nonanchor_err"],
    }
