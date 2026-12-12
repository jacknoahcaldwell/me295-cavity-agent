# freeform: free-body exploration (separate from briefs D0-D6)

An exploratory design space for one agent on its own: a "free tube" body (not a body of
revolution) with metal primitives inside. It is NOT part of the 48-call comparison of the arms and
proves nothing about it; any result from here is reported as unconstrained exploration.

## Boundary (keep it)

- Everything for this work lives in `freeform/`: code, tests (`freeform/tests/`), results
  (`freeform/results/`), run folders (`freeform/runs/`), cache (`freeform/cache/`).
- `freeform` may IMPORT from `cavity/` (constants, the revolved-solid builder, later the scoring
  code) but never edits a file outside `freeform/`. If something in `cavity/` has to behave
  differently here, it is wrapped or copied here, with a test that the copy agrees with the original.
- Nothing in `cavity/`, `agent/`, `baselines/`, `analysis/` or the queue scripts imports `freeform`.
  `freeform/tests/test_boundary.py` checks both directions.
- Tests: `..\.venv-me295\Scripts\python -m pytest -q freeform/tests` (the D6 suite stays
  `pytest tests`).
- The clean-room rule of the project applies here as everywhere.

## Stages

1. Geometry kernel and go/no-go (`tube.py`, `solve.py`, `stage1_check.py` ->
   `results/stage1.md`): can the body be built, meshed and solved reliably, and how accurate is a
   coarse mesh?
2. Sample grid, body frame for the primitives, probes, diagnostics, print check with the drain and
   air-trap rule, dropped-primitive guard.
3. Brief, agent tool and instructions, `repeat` modifier, gallery output.

## Stage 1 result (2026-12-03): go

Full numbers: `results/stage1.md` (`python -m freeform.stage1_check`; parts can be rerun one at a time).

- **Same physics as D6.** The D6 frustum built as a round tube (lofted) gives the revolved body's
  30 frequencies to 0.002 % (median) and 0.006 % (worst) at the same mesh settings.
- **Mesh accuracy.** Against a 3 mm reference mesh, the standard 5 mm mesh is 0.03-0.04 % off in
  the median and 0.08 % at worst for round bodies. For a wavy, twisted, bent tube: 0.03 % / 0.05 %
  at netgen's default curvature setting (94k unknowns), 0.05 % / 0.11 % at curvaturesafety 1 (45k),
  0.07 % / 0.16 % at 0.5 (37k). All below the 0.2 % frequency jitter the score already assumes.
  Suggested for stage 2: curvaturesafety 1, smallest element 1.5 mm.
- **Fidelity of the solid.** With loft sections every 1.25 mm the OCC wall is within 0.004 mm (mean)
  and 0.04 mm (worst) of the analytic wall on the test shape, 0.03-0.10 mm (median of the worst
  point) over random tubes; volume within 0.04 %. With 2.5 mm it was 0.7 mm off near the ends.
- **Robustness.** 36 random tubes (relief and centreline wander of 10 / 20 / 30 % of the mean
  radius): 28 solved as built. With two guards, 35 of 36: (1) after a mesher failure the sections
  are sampled again differently (`tube.ATTEMPTS`; a crashed or hung mesher process is started
  again from the next sampling), (2) a smallest element of 1.5 mm, which also brings the few
  exploding meshes (260-320k unknowns) down to about 100k. The one failure has a 2 mm wall crease.
- **A crease rule is NOT the answer to mesh failures.** Refusing every wall crease sharper than
  4 mm (`Tube.sharpest`) threw out 17 of the 36 tubes, most of which solve without trouble. Keep
  the number as a diagnostic and for a print rule set on print grounds.
- **Cost.** Build 15-45 s (almost all of it the boolean fuse of stubs, caps and barrel), mesh
  1-45 s, solve 4-10 s at 35-100k unknowns, under 1.2 GB. Median total 70-100 s per tube with the
  guards (four tubes at a time on a machine that was also running agent rounds).
- **Open for stage 2:** the fuse is the slow step (sewing the shells was slower still); metal
  primitives and their booleans are not in yet; `solve.py` returns frequencies only.

## Stage 2 result (2026-12-03): the pipeline is in and agrees with D6

Files: `design.py` (body frame, metal primitives, sample points, probes, the checked solid),
`printcheck.py` (D6's rules plus wall overhang, air traps, drain), `solve.py` (now with field
sampling: the same "basis" as `cavity.fem.solve_solid`), `evaluate.py` (`evaluate(spec)`; the score
is D6's own code called on the solved fields; cache in `freeform/cache/evals`), `stage2_check.py`
-> `results/stage2.md`. 30 tests (`pytest freeform/tests`).

A free design is `{"body": {tube}, "metal": [D6 primitives]}`. Metal is placed in the body frame
`[t, rho, phi]` (rho = fraction of the wall radius at that height and angle, about the centreline),
which for a round straight tube is exactly D6's frame. The body is scaled as a whole until the
fluid holds 150 mL.

- **Against D6.** Ten D6 best designs rewritten as round tubes with the same metal, same mesh
  settings: frequencies within 0.001-0.04 % (median), the same probe pair and tracked-line count,
  and the objective within 0.7 point on 8 of 10. The two that differ by 4-6 points
  (`D6_predgreedy_s1`: 35.2 here against 39.5; `D6_agent_s2`: 26.4 against 32.0) are the two of
  the ten whose D6 solve only meshed on a nudged retry. For `predgreedy_s1` the mesh-converged
  objective is 36.1, so there it is the D6 record that is off.
- **Mesh convergence of the SCORE.** At netgen's default curvature setting the objective stays
  within about 0.5 point from 5 mm elements down to 2.6 mm (four designs, 110k-510k unknowns).
  With the coarser curvature settings of stage 1 (1 or 0.5) it does NOT: 38.6 -> 30.8 and
  38.1 -> 30.5 on two designs, although the frequencies stay within 0.15 %. So the free brief
  uses D6's mesh settings plus the 1.5 mm smallest element (which changes nothing on these
  designs: 38.60 against 38.58). Stage 1's suggestion of curvaturesafety 1 is withdrawn.
- **The geometry kernel needs checking, always.** Subtracting the primitives one after the other
  from a lofted body went wrong on the first design tried (after a cut, the rods removed nothing;
  another sampling gave a negative volume). `Layout.solid` now fuses all primitives into one tool,
  subtracts once, and checks the metal volume and every primitive against the analytic design;
  a failed build is repeated with the sections sampled differently and the primitives moved by
  0.03 mm. All 20 D6 best designs then build, within two attempts.
- **New print rules, on D6's own finalists.** 6 of the 10 pass. `D6_randgram_s4` (a tilted top
  cut) traps 4.8 mL of air; `D6_agent_s1`, `_s2`, `_s3` (tilted bottom cuts) leave 2.9-4.7 mL
  that cannot drain. A tilted cut with the port in the middle always leaves a low or high corner;
  in a free tube the end is shaped by the tube itself instead.
- **Cost.** A full evaluation takes 25-110 s for 110k-290k unknowns (print check 2-3 s).
- **Not done (stage 3):** the brief's agent-facing side (tool, instructions, `repeat` modifier,
  named wall terms such as lobes / twist / ribs on top of the station grid, gallery output), a
  search driver, and a rendering of a design. The predictor (`cavity/predict.py`) has not been
  tried on free bodies; the field files are stored in the format it reads.

## Stage 3 result (2026-12-03): the agent's side is built and dry-run; no round with the model yet

Files: `spec.py` (the design language: a body as `terms` or as a `grid`, metal with `repeat`;
`expand`), `search.py` (child-process evaluation, the D6 charging rule, the (1+1) hill climb on
the numbers of the design AS WRITTEN, `--free` selectors), `dk.py` (the agent's `./dk`: `status`,
`check`, `try --climb`, `climb`, `show`, `validate`; state in the round's ledger),
`decision.py` (the result is a gallery of up to six structurally different concepts),
`workspace/` (the agent's instructions and skill; every print example in them was checked with the
tool), `run_agent.py` (one round; folder `freeform/runs/F1_free_s<n>[_b<budget>]`), `link.py`
(solver here, model elsewhere: the project's link worker pointed at the free brief for one
process, a package push, `gofree.py`), `gallery.py` (pictures + `results/gallery/<round>/gallery.md`).
42 tests.

- **Dry run without the model** (real link worker, real tool processes, real solves, removed
  afterwards): a bent, three-lobed, ribbed tube with a pin and a spiral of four bumps scored 22.5
  after one climb step (16.4 as proposed); a flared tube with a spiral ladder of three rods 9.8.
  Decision check, round closing and gallery all ran through the link.
- **Speed.** A free evaluation took 5.6 min at first, nearly all of it in OCC booleans on the
  lofted body (10-60 s each). Now 65-95 s: loft sections every 2.5 mm plus two near each end
  (the same fidelity as every 1.25 mm, a third of the boolean time), and the per-primitive check
  is done on the finished mesh (points inside each primitive must be outside the mesh) instead of
  one boolean per primitive. A climb step costs a few seconds of print checks on top.
- **To run** (the model is on the WorkSpace, the solver here). Only ONE worker may serve a link
  folder: stop the D6 worker first.
    desktop, standalone PowerShell, from `me295-d4`:
      `python -m freeform.link worker --link <link folder> --threads 16`
    WorkSpace, from `me295-d4`:
      `python <link folder>/gofree.py --seed 0 --budget 10`     (short live check)
      `python <link folder>/gofree.py --seed 0 --budget 120`
    (python = the project's venv; link folder = the Dropbox `me295_link` folder on each machine)
  After a round: `freeform/results/gallery/<round>/gallery.md` (the worker writes it).
- **Not done:** no live round; the predictor and mode maps of D6 are not offered to the agent
  here; tolerance copies of the gallery's designs; the agent cannot see its pictures.


## Print-tolerance pass (2026-12-04)

`post.py`: copies of a round's delivered designs with every dimension moved by about N(0, 0.15 mm)
(each wall radius and centre of the scaled body, the height, every number of the metal), each
print-checked and solved; `runs/<round>/robust.json`; shown in the gallery. `gallery --run` makes
the copies itself for a finished round that has none (so the link worker does it at round end;
`--no-post` to skip). On the 10-call pilot `F1_free_s0_b10` (5 copies each): the best design 28.5
-> 23.8 mean (17.2 lowest); plate only 15.3 -> 11.1; rods only 12.2 -> 15.8; the bare lobed bent
tube 7.2 -> 11.4. For scale: the best designs of D6's 48-call agent rounds average 25.7 in their
copies, the no-agent arms 18-23.
A control on the same pilot: its five plate-and-rods arrangements on a round straight body of the
same proportions average 16.0 against 20.4 on the lobed bent body (3 of 5 ahead): suggestive only.

## Solver retry for a poor eigen residual (2026-12-04)

Call 3 of the live round `F1_free_s0` failed, charged, with "eigen residual 6.4e-05". Both
factorisations give that residual on that body: it is the fixed shift (the middle of the band),
not the factorisation. `solve._eigen` now solves again with the shift moved into the widest gap
between the eigenvalues near the middle of the band (residual 1e-10 on that design, which then
scores 34.9), and only then falls back to the default factorisation. Swapped in at 14:42:40 while
the round ran (every solve is a new process); the cached failure of that design was set aside
(`*.residual_failure`). The D6 solver (`cavity/fem.py`) has the same fixed shift and only records
the residual: 1 of its 2,546 solved D6 results is above 1e-6 (4.6e-3, objective 20.5, not a run's
best), so D6 is not affected in practice.

## Finishing climbs for free designs (2026-12-04, built, not run)

`finish.py` (one long climb from a design of a round, then tolerance copies and a gallery page;
`--free` = what moves), `run_finish.py` (queue: items `ROUND:EVALID:FREE`, resumes, retries),
`finalists.py` -> `results/finalists.md` (every design with tolerance copies, ranked by them).
A real 3-call check ran (start from the cache, two climb solves, two copies) and was removed.
Suggested first queue, the user's to launch from `me295-d4` in a standalone PowerShell window:
`python -m freeform.run_finish --items "F1_free_s0::metal,F1_free_s0::all,F1_free_s0:8bf6309d:metal" --calls 250`
(the round's best with only the rod moving, the same with every number moving, and the second
concept with only its rod moving; 10 tolerance copies each). No model, no link.

Overnight queue (2026-12-04, prepared): the free link worker now serves several rounds at once
(`python -m freeform.link worker ... --rounds 3 --threads 6`; a round's end no longer sweeps the
other rounds' forwarders on the model's machine), and a `run_finish` item may name a round that is
still running (`F1_free_s1::auto`): it is planned when that round's `robust.json` appears, and
skipped after `--wait-hours`. `auto` = climb the metal if the design has any, else every number.
`--jobs 6 --threads 5` fits three climbs beside three rounds on the 32-core desktop. The waiting
loop was checked live on a copy of the pilot (picked up 45 s in; a round that never came was
skipped), then removed.

## Overnight results (2026-12-04 to 12-05): four rounds, nine climbs

Numbers: `results/finalists.md`, `results/arms.md`. Round bests 42.2 / 47.3 / 38.7 / 43.2 (120
calls; at call 48: 36.0 / 46.9 / 38.7 / 43.2), copies of those bests 38.8 / 39.4 / 28.1 / 38.5.
250-call climbs raise the objective by 1-8 points (to 45-51) but the copies stay at about 40:
eight different designs sit at 39-41.5 (sd 4-5 over 6-10 copies), so print tolerance, not the
search, now looks like the limit. All pass fill / drain by construction. On both seed-0 concepts a
climb of the body alone ended above a climb of the metal alone (50.1 against 45.3, copies 40.6
against 36.1; 46.1 against 39.4, copies 37.2 against 33.2). The highest objective (50.9) is the
seed-1 design, a plain tapered round tube with eight rods, which D6 could also express. Two
gallery entries rest on 2 and 1 solved copies of 6 and are not to be trusted. A second queue
(body / all climbs of the seed-1 and seed-3 bests, second climbs from the climbed designs, rounds
for seeds 4-6) was started by the user on 2026-12-06.

## The no-agent arm (2026-12-06)

The rounds above have no counterpart without a model, so they cannot say whether the agent or the
wide design space gave the result. `randarm.py` is that counterpart: D6's `randgram` recipe in the
free space (40 random printable designs, each with its own random structure, then a climb of
every number of the best; 120 charged calls; the same evaluator, objective, charging rule and
climb). Random bodies are written in the agent's language (radius and centre knots, 0-3 wall
terms, one in ten a raw grid); the metal entries are the draws of D6's random arm (imported, not
copied) without tilted end cuts, repeated with probability 0.2; nothing was tuned on what the
rounds found. `run_rand.py` is the queue (resumes, retries), `run_rand_all.ps1` the whole job
(seeds 0-6, then one `auto` finishing climb per run), `arms.py` -> `results/arms.md` the
seed-by-seed comparison with the agent rounds. Runs: `runs/F1_rand_s<n>`.
- A random printable design costs about 100 s of print checks (8-20 s a check on the loaded
  machine, about half the candidates pass); not charged, as the agent's checks are not. A design
  drawn with 7-8 entries could not place its last one and, restarted from scratch as in D6, cost
  10+ minutes; so an entry gets 12 tries and a design that cannot take its next entry is used
  with the entries it has. The entry count is uniform in 1..8 only as drawn.
- `run_rand --max-jobs N` starts extra runs while the machine has room (under 60 % CPU and over
  20 GB free for a minute), so the queue speeds up when the other queues finish.
- The free evaluator has no memory gate; the arm has its own (`FREEFORM_RAM_GB`, default 8: no
  solve starts with less memory free), because it shares the machine with the other queues.
