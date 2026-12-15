# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np

from independence import (anchor_mask, compute_rho_i,
                          lock_stats, simulate, summarize,
                          wrap)


def test_wrap():
    assert abs(wrap(0.0)) < 1e-12
    assert abs(wrap(3 * np.pi) + np.pi) < 1e-9 or \
        abs(wrap(3 * np.pi) - np.pi) < 1e-9


def test_rho0_reproduces_prior_needy():
    # law-of-attraction v0.1.0 primary: lock 1.000, err ~0.034
    r = summarize(seeds=range(1, 65), rho=0.0)
    assert r["lock_rate"] == 1.0
    assert r["final_err_median"] < 0.08


def test_rho1_kicks_identical():
    out = simulate(seeds=range(1, 9), rho=1.0, steps=600)
    ks = out["kick_samples"]
    assert np.allclose(ks, ks[:, :, :1])


def test_channel_b_variance_fixed():
    # rho changes correlation, not marginal noise scale:
    # kick spread across oscillators shrinks as rho -> 1
    a = simulate(seeds=range(1, 17), channel="B", rho=0.0,
                 m=0.2, steps=600)
    b = simulate(seeds=range(1, 17), channel="B", rho=1.0,
                 m=0.2, steps=600)
    assert b["kick_samples"].std(axis=2).mean() < \
        a["kick_samples"].std(axis=2).mean()


def test_lock_stats():
    hist = np.full((2, 300), 0.5)
    hist[0, 50:] = 0.1
    locked, ttl = lock_stats(hist)
    assert locked[0] and ttl[0] == 50
    assert not locked[1]


def test_hybrid_locks_rho0():
    r = summarize(strategy="hybrid", alpha=0.5, rho=0.0)
    assert r["lock_rate"] >= 0.95


def test_focused_reference():
    r = summarize(strategy="focused")
    assert r["lock_rate"] == 1.0
    assert 0.05 < r["final_err_median"] < 0.20


def test_paired_determinism():
    a = summarize(seeds=range(1, 17), rho=0.5, steps=800)
    b = summarize(seeds=range(1, 17), rho=0.5, steps=800)
    assert a == b


# --- v0.2.0 symmetry auto-correction mechanisms ---

def test_anchor_mask_counts_and_spacing():
    assert anchor_mask(64, 0.0).sum() == 0
    assert anchor_mask(64, 1 / 64).sum() == 1
    m = anchor_mask(64, 0.25)
    assert m.sum() == 16
    assert np.flatnonzero(m).tolist() == list(range(0, 64, 4))
    assert anchor_mask(64, 0.5).sum() == 32
    c = anchor_mask(64, 0.25, placement="contiguous")
    assert np.flatnonzero(c).tolist() == list(range(16))


def test_trusted_anchor_rho_unconditional():
    gap = np.array([[0.0, 2.0, -2.0, 0.1]])
    mean_gap = np.array([[0.0]])
    mask = np.array([True, True, False, False])
    r = compute_rho_i(gap, mean_gap, 1.0, mask=mask,
                      anchor_mode="trusted")
    # anchors keep rho_i=0 however far they disagree
    assert r[0, 0] == 0.0 and r[0, 1] == 0.0
    assert r[0, 2] == 1.0 and r[0, 3] == 1.0


def test_voted_anchor_punishes_disagreement():
    gap = np.array([[0.0, 0.5, 2.0, -2.0]])
    mean_gap = np.array([[0.0]])
    mask = np.array([True, True, True, False])
    r = compute_rho_i(gap, mean_gap, 1.0, mask=mask,
                      anchor_mode="voted", voted_d0=0.5)
    # agreeing anchor keeps privilege, disagreeing anchor
    # is forced back toward the shared correction
    assert r[0, 0] == 0.0
    assert 0.5 < r[0, 1] < r[0, 2]
    assert r[0, 2] > 0.99
    assert r[0, 3] == 1.0


def test_adaptive_rho_falls_with_disagreement():
    gap = np.array([[0.0, 0.5, 2.0]])
    mean_gap = np.array([[0.0]])
    r = compute_rho_i(gap, mean_gap, 1.0, adaptive_d0=0.5)
    assert r[0, 0] == 1.0
    assert r[0, 0] > r[0, 1] > r[0, 2]
    assert r[0, 2] < 0.01  # far oscillator: own gap rules


def test_floor_equivalence_exact():
    # M2 floor f at nominal rho=1 == plain rho=1-f,
    # paired seeds, to machine precision (D3 identity)
    for f in (0.05, 0.1, 0.25, 0.5):
        a = summarize(seeds=range(1, 17), rho=1.0,
                      floor_f=f, steps=800)
        b = summarize(seeds=range(1, 17), rho=1.0 - f,
                      steps=800)
        assert a["lock_rate"] == b["lock_rate"]
        assert abs(a["final_err_median"]
                   - b["final_err_median"]) < 1e-9
        assert abs(a["energy_median"]
                   - b["energy_median"]) < 1e-6
        assert abs(a["mean_rho"] - (1.0 - f)) < 1e-12


def test_trusted_subset_kicks():
    # rho=1: non-anchor kicks identical (common-mode),
    # anchor kicks differ (symmetry broken)
    out = simulate(seeds=range(1, 9), rho=1.0,
                   anchor_f=0.25, anchor_mode="trusted",
                   steps=600)
    ks = out["kick_samples"]
    mask = out["anchor_mask"]
    assert np.allclose(ks[:, :, ~mask],
                       ks[:, :, ~mask][:, :, :1])
    assert not np.allclose(ks[:, :, mask],
                           ks[:, :, ~mask][:, :, :1])


def test_mechanisms_mutually_exclusive():
    import pytest
    with pytest.raises(ValueError):
        simulate(rho=1.0, floor_f=0.1, adaptive_d0=0.5,
                 steps=10)
    with pytest.raises(ValueError):
        simulate(rho=1.0, anchor_mode="trusted",
                 anchor_f=0.0, steps=10)
    with pytest.raises(ValueError):
        simulate(channel="B", rho=1.0, floor_f=0.1,
                 steps=10)


def test_hard_vote_revokes_privilege():
    # post-registration exploratory variant: disagreement
    # beyond voted_d0 revokes the anchor outright
    gap = np.array([[0.0, 0.4, 0.6, 2.0]])
    mean_gap = np.array([[0.0]])
    mask = np.array([True, True, True, False])
    r = compute_rho_i(gap, mean_gap, 1.0, mask=mask,
                      anchor_mode="voted", voted_d0=0.5,
                      vote_hard=True)
    assert r[0, 0] == 0.0 and r[0, 1] == 0.0
    assert r[0, 2] == 1.0 and r[0, 3] == 1.0


# --- v0.3.0 recalibration composition ---

def test_subset_plus_floor_every_kick():
    gap = np.array([[0.0, 2.0, -2.0, 0.1]])
    mean_gap = np.array([[0.0]])
    mask = np.array([True, False, False, False])
    r = compute_rho_i(gap, mean_gap, 1.0, mask=mask,
                      anchor_mode="trusted", floor_f=0.08)
    assert r[0, 0] == 0.0          # trusted anchor
    assert np.allclose(r[0, 1:], 0.92)  # floor in every kick


def test_voted_plus_adaptive_base():
    gap = np.array([[0.0, 2.0, -2.0]])
    mean_gap = np.array([[0.0]])
    mask = np.array([True, False, False])
    r = compute_rho_i(gap, mean_gap, 1.0, mask=mask,
                      anchor_mode="voted", voted_d0=0.5,
                      adaptive_d0=0.5)
    assert r[0, 0] == 0.0  # agreeing voted anchor
    assert r[0, 1] < 0.01 and r[0, 2] < 0.01  # adaptive rest


def test_floor_adaptive_still_exclusive():
    import pytest
    with pytest.raises(ValueError):
        simulate(rho=1.0, anchor_mode="trusted", anchor_f=0.25,
                 floor_f=0.08, adaptive_d0=0.5, steps=10)
