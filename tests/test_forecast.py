"""Score tests on synthetic mode bases (no solver needed)."""
import numpy as np

from cavity import forecast, trackability as trk


def _line_basis(freqs, centres, n=400, length=100.0, width=6.0):
    """Synthetic m0 modes on an axial line: mode i is a Gaussian energy blob at centres[i]."""
    y = np.linspace(-length / 2, length / 2, n)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False) * 37 % (2 * np.pi)   # spread in angle -> m0
    pts = np.c_[5 * np.cos(th), y, 5 * np.sin(th)]
    E = np.zeros((len(freqs), n, 3), np.float32)
    for i, c in enumerate(centres):
        E[i, :, 1] = np.exp(-0.5 * ((y - c) / width) ** 2)
    return dict(pts_mm=pts, E=E, freq_GHz=np.array(freqs, float))


def test_identical_modes_have_no_localization():
    b = _line_basis([3.0, 3.5, 4.0, 4.5], [0, 0, 0, 0])
    s = forecast.localization_score(b, 0.0, diagnostics=False)
    assert s["n_resolvable"] == 0          # only the common mode, which is removed


def test_separated_modes_resolve_more_than_clustered_ones():
    f = [3.0, 3.3, 3.6, 3.9, 4.2, 4.5]
    spread = forecast.localization_score(_line_basis(f, [-40, -24, -8, 8, 24, 40]), 0.0, diagnostics=False)
    clustered = forecast.localization_score(_line_basis(f, [-4, -2, 0, 1, 2, 4]), 0.0, diagnostics=False)
    assert spread["dof"] > clustered["dof"]
    assert spread["n_resolvable"] >= clustered["n_resolvable"]


def test_untrackable_neighbours_are_dropped():
    # two modes 5 MHz apart are not isolated by 15 MHz: neither window counts
    b = _line_basis([3.000, 3.005, 3.6, 4.2], [-30, 30, 0, 10])
    s = forecast.localization_score(b, 0.0)
    assert s["n_trackable_windows"] == 2
    assert s["n_windows"] == 4


def test_out_of_band_modes_ignored():
    b = _line_basis([1.5, 3.0, 3.6, 4.2, 6.5], [-40, -20, 0, 20, 40])
    s = forecast.localization_score(b, 0.0, diagnostics=False)
    assert s["n_modes_in_band"] == 3


def test_doublet_pairing_rule():
    kinds = ["m>=1", "m>=1", "m0"]
    wins = trk.windows(np.array([4.000, 4.004, 4.5]), kinds)
    assert wins[0][1] == "doublet" and len(wins) == 2
