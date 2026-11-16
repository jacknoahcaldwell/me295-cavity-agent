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


# ---------------------------------------------------------------- linewidth model (brief D4)
# Added 2026-11-16 after comparing simulated and measured mode lists on a printed 316L
# cavity filled with oil: of the modes the 15 MHz rule called trackable, about half gave a
# usable line.  Two effects explained most of the loss:
#   * VISIBILITY: a mode whose field is (nearly) perpendicular to every probe, or that has a
#     node at the probes, never shows up.  The lost modes coupled ~100x more weakly than any
#     usable one.  An absolute coupling floor is needed, not only a dynamic range relative
#     to the strongest mode.
#   * LINEWIDTH: printed-metal loaded Q is only ~250-450 in oil, so lines are 8-20 MHz wide.
#     A fixed 15 MHz isolation is too coarse; resolvability scales with the linewidth.  Only
#     VISIBLE neighbours can mask a line (a dark mode next door is harmless).
# Model (constants calibrated on the bench comparison):
#   beta_p   = C_PROBE * 1e6 * (E(tip_p) . n_p)^2        coupling of probe p (E: unit energy, mm)
#   S21_peak = 2 sqrt(beta_a beta_b) / (1 + beta_a + beta_b)   (transmission at resonance)
#   visible  : S21_peak >= S21_MIN_DB
#   Q_L      = Q0 / (1 + beta_a + beta_b),  linewidth = f / Q_L
#   isolated : gap to the nearest mode of another VISIBLE window >= ISO_LW x linewidth
#   windows  : adjacent m>=1 modes closer than one nominal linewidth (f / QL_NOM) are one line
LW = dict(q0=600.0, ql_nom=330.0, c_probe=0.05, s21_min_db=-20.0, iso_lw=2.0)


def windows_lw(freq_GHz, kinds, cfg=LW):
    """Tracker windows with the doublet tolerance set by the nominal linewidth."""
    order = np.argsort(freq_GHz)
    wins, i = [], 0
    while i < len(order):
        a = order[i]
        if (kinds[a] == "m>=1" and i + 1 < len(order) and kinds[order[i + 1]] == "m>=1"
                and (freq_GHz[order[i + 1]] - freq_GHz[a]) < freq_GHz[a] / cfg["ql_nom"]):
            wins.append(([int(a), int(order[i + 1])], "doublet"))
            i += 2
        else:
            wins.append(([int(a)], kinds[a]))
            i += 1
    return wins


def make_windows(freq_GHz, kinds, track_model=None):
    return windows_lw(freq_GHz, kinds) if track_model == "linewidth" else windows(freq_GHz, kinds)


def lw_trackable(freq_GHz, wins, beta_a, beta_b, cfg=LW):
    """Per-window (visible, trackable, s21_db, linewidth_MHz, iso_lw) for one probe pair.
    beta_a, beta_b: (W,) couplings of the window to probes a and b."""
    ba, bb = np.maximum(beta_a, 0.0), np.maximum(beta_b, 0.0)
    s21 = 2 * np.sqrt(ba * bb) / (1 + ba + bb)
    with np.errstate(divide="ignore"):
        s21_db = 20 * np.log10(np.maximum(s21, 1e-300))
    vis = s21_db >= cfg["s21_min_db"]
    fw = np.array([np.mean([freq_GHz[j] for j in idx]) for idx, _ in wins])
    lw = fw * 1e3 * (1 + ba + bb) / cfg["q0"]                    # MHz
    lo = np.array([min(freq_GHz[j] for j in idx) for idx, _ in wins])
    hi = np.array([max(freq_GHz[j] for j in idx) for idx, _ in wins])
    gap = np.full(len(wins), np.inf)
    vi = np.flatnonzero(vis)
    for k in range(len(wins)):
        o = vi[vi != k]
        if len(o):
            d = np.minimum(np.abs(lo[o] - hi[k]), np.abs(hi[o] - lo[k]))
            d = np.minimum(d, np.minimum(np.abs(lo[o] - lo[k]), np.abs(hi[o] - hi[k])))
            gap[k] = d.min() * 1e3
    iso = gap / lw
    return vis, vis & (iso >= cfg["iso_lw"]), s21_db, lw, iso


def basis_weights(basis, inb):
    """Normalised energy weights of the in-band modes (from E, or from a cached 'w' array)."""
    if "w" in basis:
        w = np.asarray(basis["w"], float)[inb]
        return w / w.sum(axis=1, keepdims=True)
    return energy_weights(np.asarray(basis["E"])[inb])
