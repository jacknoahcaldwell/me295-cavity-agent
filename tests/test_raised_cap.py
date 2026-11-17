r"""Raised mesh-size cap (ME295_MAX_DOFS_3D): the cap is not in the cache key, so a cached
'mesh too large' refusal must not be served once the cap admits that design, and raised-cap
results must stay out of the default cache folder.  No solver is called here."""
import importlib
import json

import pytest

REFUSAL = "solver: ValueError('mesh too large for this machine: %d unknowns > 260000 (thin or long pins')"


def _load(monkeypatch, tmp_path, cap):
    if cap:
        monkeypatch.setenv("ME295_MAX_DOFS_3D", str(cap))
    else:
        monkeypatch.delenv("ME295_MAX_DOFS_3D", raising=False)
    import cavity.evaluate as ev
    ev = importlib.reload(ev)
    monkeypatch.setattr(ev, "CACHE_DIR", tmp_path / "evals")
    monkeypatch.setattr(ev, "CACHE_DIR_RAISED", tmp_path / "evals_raised_cap")
    ev.CACHE_DIR.mkdir()
    for key, res in (("small", dict(ok=False, reason=REFUSAL % 300000)),
                     ("huge", dict(ok=False, reason=REFUSAL % 900000)),
                     ("solved", dict(ok=True, score={})),
                     ("nomesh", dict(ok=False, reason="solver: NgException('Meshing failed!')"))):
        (ev.CACHE_DIR / (key + ".json")).write_text(json.dumps(res))
    return ev


@pytest.fixture(autouse=True)
def _restore():
    yield
    import cavity.evaluate as ev
    importlib.reload(ev)            # back to the environment's real setting for the other tests


def test_default_cap_serves_cached_refusals(monkeypatch, tmp_path):
    ev = _load(monkeypatch, tmp_path, None)
    assert ev.MAX_DOFS_3D == ev.DEFAULT_MAX_DOFS_3D and not ev.RAISED_CAP
    for key in ("small", "huge", "solved", "nomesh"):
        assert ev._cache_lookup(ev.CACHE_DIR, key) is not None


def test_raised_cap_resolves_only_what_it_admits(monkeypatch, tmp_path):
    ev = _load(monkeypatch, tmp_path, 400000)
    assert ev.RAISED_CAP and ev.MAX_DOFS_3D == 400000
    assert ev._cache_lookup(ev.CACHE_DIR, "small") is None          # 300k now fits: must be solved
    assert ev._cache_lookup(ev.CACHE_DIR, "huge")["ok"] is False    # 900k is still refused
    assert ev._cache_lookup(ev.CACHE_DIR, "solved")["ok"] is True   # cap-independent results are reused
    assert ev._cache_lookup(ev.CACHE_DIR, "nomesh")["ok"] is False
    # a raised-cap result is read from its own folder, and the default folder is unchanged
    ev.CACHE_DIR_RAISED.mkdir()
    (ev.CACHE_DIR_RAISED / "small.json").write_text(json.dumps(dict(ok=True, score={})))
    assert ev._cache_lookup(ev.CACHE_DIR, "small")["ok"] is True
    assert json.loads((ev.CACHE_DIR / "small.json").read_text())["ok"] is False


def test_cap_cannot_be_lowered(monkeypatch, tmp_path):
    ev = _load(monkeypatch, tmp_path, 1000)
    assert ev.MAX_DOFS_3D == ev.DEFAULT_MAX_DOFS_3D and not ev.RAISED_CAP
