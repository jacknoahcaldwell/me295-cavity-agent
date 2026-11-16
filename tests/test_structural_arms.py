"""Logic test of the structural arms with a fake objective (no solver)."""
import json
import numpy as np
import baselines.structural_arms as sa
import baselines.run_baseline as rb


def test_multi_family_allocates_across_menu(monkeypatch, tmp_path):
    def fake_eval(spec, brief, log_path=None, run_tag=None):
        bonus = 3.0 if spec.get("features3d") else 0.0      # pretend pins help
        return dict(ok=True, eval_id=json.dumps(spec)[:12], seconds=0.0, cached=False,
                    score=dict(dof=10.0 + bonus + 0.01 * spec["volume_mL"] / 25, n_resolvable=10))
    monkeypatch.setattr(sa, "evaluate", fake_eval)
    t, b = sa.MENU["frustum"]
    rng = np.random.default_rng(0)
    xs = rb.make_sampler(t, b, "D0")(8, rng)
    base = dict(brief="D0", seed=0, best_dof=10.5, x_unit=[list(x) for x in xs],
                history=[dict(dof=10.0 + 0.01 * i) for i in range(8)])
    hist = sa.run_multi(base, 24, 1, "t", tmp_path)
    fams = [h["family"] for h in hist]
    assert len(hist) == 24
    assert set(fams) >= {f for f in sa.brief_menu("D0") if f != "frustum"}   # every family sampled
    late = fams[-6:]
    assert sum(f.startswith("offaxis") for f in late) >= 3               # EI concentrates on what pays
