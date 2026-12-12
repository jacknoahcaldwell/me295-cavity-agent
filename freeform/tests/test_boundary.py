"""freeform stays in its own domain: it edits nothing outside, and nothing outside imports it."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUTSIDE = ["cavity", "agent", "baselines", "analysis", "tests", "tools"]
ALLOWED = {"cavity", "cavity.geometry", "cavity.fem", "cavity.open3d", "cavity.probes", "cavity.briefs", "cavity.robust",   # read-only use of the D6 code
           "agent.link", "agent.link_worker", "agent.run_round", "agent.run_d6",                             # the link and the model launcher
           "baselines.openarms"}                         # the primitive draws of D6's random arm, for the free random arm
READS_D6_RESULTS = {"stage2_check.py"}      # may READ runs/ and cache/ of D6 (to compare with them); writes nothing there


def test_nothing_outside_imports_freeform():
    hits = []
    for d in OUTSIDE:
        for p in (REPO / d).rglob("*.py"):
            if re.search(r"^\s*(from|import)\s+freeform\b", p.read_text(encoding="utf-8", errors="replace"), re.M):
                hits.append(str(p.relative_to(REPO)))
    for p in REPO.glob("*.py"):
        if re.search(r"^\s*(from|import)\s+freeform\b", p.read_text(encoding="utf-8", errors="replace"), re.M):
            hits.append(p.name)
    assert hits == []


def test_freeform_imports_only_the_allowed_d6_modules():
    seen = set()
    for p in (REPO / "freeform").rglob("*.py"):
        if "tests" in p.parts:
            continue
        for m in re.finditer(r"^\s*(?:from|import)\s+((?:cavity|agent|baselines|analysis)[\w.]*)", p.read_text(encoding="utf-8"), re.M):
            seen.add(m.group(1))
    assert seen <= ALLOWED, seen - ALLOWED


def test_freeform_writes_only_under_its_own_folder():
    for p in (REPO / "freeform").rglob("*.py"):
        if p.name in READS_D6_RESULTS:
            txt = p.read_text(encoding="utf-8")
            assert "write_text" not in "".join(ln for ln in txt.splitlines() if "REPO /" in ln)   # reads only
            continue
        txt = p.read_text(encoding="utf-8")
        for bad in ('REPO / "runs"', 'REPO / "results"', 'REPO / "cache"', "'runs/", '"runs/', '"results/', '"cache/'):
            assert bad not in txt or "tests" in p.parts, "%s refers to %s" % (p.name, bad)
