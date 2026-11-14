r"""trackability.py -- which modes could a bench tracker actually follow?

Rules from the bench evidence (BubbleTest census + June11 mode identification):
  * every tracked window had >= ~12 MHz (mostly 30-70 MHz) to the nearest foreign
    mode; clusters of closely spaced modes were never tracked;
  * degenerate m >= 1 partners within PAIR_TOL_MHZ are tracked as one doublet window.

Model:
  * classify each mode m0 / m>=1 from the azimuthal harmonics of |E|^2;
  * adjacent m>=1 modes within PAIR_TOL_MHZ form one doublet window, others are singlets;
  * a window is TRACKABLE if the nearest mode outside it is >= iso_MHz away
    (iso = 15 MHz: the demonstrated comfortable regime).
Q is not predicted (printed-surface Q is a plating decision).
"""
from __future__ import annotations

import numpy as np

PAIR_TOL_MHZ = 8.0
M0_HARMONIC_MAX = 0.15
ISO_MHZ = 15.0


def energy_weights(E):
    """Per-mode normalised electric-energy weights w (M, N) from fields E (M, N, 3)."""
    w = np.sum(np.abs(np.asarray(E, float)) ** 2, axis=2)
    return w / w.sum(axis=1, keepdims=True)


def azimuthal_kind(pts_mm, w):
    """'m0' or 'm>=1' per mode from the azimuthal harmonics of the energy weights w."""
    th = np.arctan2(pts_mm[:, 2], pts_mm[:, 0])
    harm = np.exp(1j * np.outer(np.arange(1, 9), th))          # (8, N)
    c = np.abs(w @ harm.T)                                      # (M, 8)
    return ["m0" if row.max() < M0_HARMONIC_MAX else "m>=1" for row in c]


def windows(freq_GHz, kinds, pair_tol_MHz=PAIR_TOL_MHZ):
    """Group modes (sorted by frequency) into tracker windows: [(idx_list, kind), ...]."""
    order = np.argsort(freq_GHz)
    wins, i = [], 0
    while i < len(order):
        a = order[i]
        if (kinds[a] == "m>=1" and i + 1 < len(order) and kinds[order[i + 1]] == "m>=1"
                and (freq_GHz[order[i + 1]] - freq_GHz[a]) * 1e3 < pair_tol_MHz):
            wins.append(([int(a), int(order[i + 1])], "doublet"))
            i += 2
        else:
            wins.append(([int(a)], kinds[a]))
            i += 1
    return wins


def window_isolation_MHz(freq_GHz, wins):
    """Gap (MHz) from each window to the nearest mode outside it."""
    gaps = []
    for idxs, _ in wins:
        lo = min(freq_GHz[j] for j in idxs)
        hi = max(freq_GHz[j] for j in idxs)
        others = [f for j, f in enumerate(freq_GHz) if j not in idxs]
        gaps.append(min((min(abs(f - lo), abs(f - hi)) for f in others), default=np.inf) * 1e3)
    return np.array(gaps)
