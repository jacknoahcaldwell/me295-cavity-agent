r"""pack_results.py -- zip everything this machine produced, to bring back:
runs/ (every run's history and logs), results/ (report + figures) and cache/evals/ (every solved
design, so nothing has to be re-solved).

    python pack_results.py          ->  me295_results_<date>_<time>.zip next to this folder
"""
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent
out = REPO.parent / ("me295_results_%s.zip" % time.strftime("%Y%m%d_%H%M"))
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for top in ("runs", "results", "cache"):
        for p in sorted((REPO / top).rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(REPO)); n += 1
print("%d files -> %s (%.0f MB)" % (n, out, out.stat().st_size / 2**20))
