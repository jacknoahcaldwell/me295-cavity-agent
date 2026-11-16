# Running the family comparison on another computer

This folder is self-contained: the code, the solver cache from the WorkSpace (so finished designs
are never re-solved), the finished 3-section-loft run(s), and scripts to set up and run.

**What it runs:** which way of breaking symmetry localizes best, on brief D2 (150 mL, 2 probes,
score = % of the fluid where a small blob can be located in 3D). There are three families, each
searched with the same optimizer, the same seeds and 20 solver calls per run:

| family | what it is | numbers |
|---|---|---|
| `loft3` | 3 elliptical cross-sections, offset and rotated, joined by straight walls | 15 |
| `harmonic` | cylinder whose wall radius has low-order ripples (shift, oval, 3-lobed) varying along the height | 15 |
| `posts3` | plain tapered body + 3 metal posts at free angles (2 standing, 1 hanging) | 14 |

**Order of the runs:**
1. A smoke test: one design of each new family must solve, or that family is skipped.
2. Bayesian optimization, seeds 0-2.
3. Random search, seeds 0-2.
4. Bayesian optimization, seeds 3-4.

That makes 24 runs of 20 solves each, minus any already done (finished loft runs are included).
One solve takes 1-9 minutes, so the whole set takes about 20-30 h with one solve at a time, and
proportionally less with several.

## 1. Set up (once)

You need Python 3.14 from python.org; on Windows, tick "Add to PATH". 3.12 or 3.13 also work: the
setup falls back to unpinned package versions. Unzip somewhere with about 2 GB free, then:

- **Windows:** double-click `setup_windows.bat`
- **macOS / Linux:** `bash setup_unix.sh`

Setup creates `.venv`, installs NGSolve and the other packages, and runs the quick tests (a few
minutes). The tests must end in `passed`.

## 2. Run

- **Windows:** double-click `run_windows.bat`
- **macOS / Linux:** `bash run_unix.sh`

The run:
- prints the plan, then works through it;
- chooses how many solves run at once from your cores and RAM (each needs about 3 GB);
- blocks sleep while it runs on Windows and macOS (Linux: `systemd-inhibit bash run_unix.sh`).

Options (append to the command):

| option | effect |
|---|---|
| `--plan` | only show what would run |
| `--jobs 2` | solves at once (default: automatic) |
| `--hours 12` | don't start new runs after 12 h (default 24) |
| `--families harmonic,posts3` | only these families |
| `--more-bo-seeds 3,4,5,6` | extra seeds after the main block |

**Stopping and resuming:** close the window or press Ctrl-C at any time. Running it again skips
every finished run; a run cut off mid-way restarts, with its finished solves coming from the cache
in seconds.

**Progress:**
- `runs/remote.log`: one line per run started or finished;
- `runs/logs/<run>.log`: each solve as it happens;
- `results/D3_family_compare.md`: the table, refreshed after every run;
- `results/D3_family_curves.png`: best-so-far curves for each family;
- `results/D3_family_gallery.png`: the best design of each family.

## 3. Bring the results back

Run `.venv\Scripts\python pack_results.py` (Windows) or `.venv/bin/python pack_results.py`. It
writes `me295_results_<date>.zip` next to this folder, containing `runs/`, `results/` and
`cache/`. Copy that zip to the WorkSpace and ask Claude to merge it into `me295-d3`.

## Notes
- **Safety nets:** a solve that crashes the mesher, or runs longer than 20 min, counts as a
  failed design (score 0) and the run continues.
- **Agents not included:** the agent rounds (headless Claude Code) are not part of this bundle.
  This is optimizer-only compute.
- **Code version:** this is git branch `portable` of the project; `git log` shows the history if you
  have git.
