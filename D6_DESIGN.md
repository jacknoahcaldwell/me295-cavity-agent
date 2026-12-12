# Brief D6: open geometry vocabulary (design 2026-12-02; steps 1-4 of the build order are done; one live 8-call agent round, no 48-call round yet)

**Built (step 1):** `cavity/open3d.py` (primitives in the body frame, OCC solid + inside-test,
fluid-volume re-solve, sample points, mesher nudge), `cavity/printcheck.py` (the generic voxel
check), `BRIEFS["D6"]` and the hook in `cavity/evaluate.py` (`_solve_open`: retry after a mesher
failure; `failed_stage` on a failed solve), `tests/test_open3d.py`. Differences from the text
below, decided while building:

- A rod is rooted: it continues 40 mm straight behind its end `a` at radius `ra` (as the old pins
  continue into the end metal), and only its tip `b` is rounded. A plate is a rectangular bar from
  `a` to `b` with `width`, `thick`, `roll_deg`. A cut keeps a channel of the port's radius open
  along the axis.
- The overhang rule measures the horizontal area of down-facing surface whose smoothed normal is
  within 42 deg of straight down (so exact 45 deg surfaces pass); patches up to 30 mm2 are accepted.
  That admits a rounded tip pointing straight down up to about 4.5 mm radius.
- A thin gap is fluid a 2 mm ball cannot reach that also has metal on two opposite sides; the
  rounded-off corner of a junction is not counted, an acute wedge is.
- The mesh cap is 400k unknowns (17 GB, a known figure) until 450k has been measured.
- Not built yet: the "not charged before the eigen solve" rule (it belongs to the search layer,
  step 3), the jitter score as the objective (step 3), H in the cache and `predict` (step 2).

**Built (step 2):** `fem.solve_solid(with_curl=True)` samples H = curl E / k; for briefs with
`cache_fields` (D6) the cache keeps E and H vectors on half of the sample points (float16, about
3.5 MB per solved design); `cavity/predict.py` (`load`, `predict`, `mode_maps`);
`analysis/predict_check.py` -> `results/D6_predict_check.md`; `tests/test_predict.py`.
**What the check found:** the first-order predictor is good for wall bumps (correlation 0.8-0.9
with solved shifts, sign right on 40 of 42 shifts over 5 MHz, real shifts about 2.5 times the plain
Slater estimate, which is now the built-in gain), usable for wall fins, and NOT reliable for rods
or cuts: a 20-35 mm rod is resonant in the band, moves modes by 100-200 MHz and can add a line.
`predict` states this per primitive type in its notes. So the arm "predictor greedy" below can
only be trusted to place wall bumps and fins; for rods every arm, the agent included, has to solve.

**Built (step 3):** `baselines/openarms.py` (the arms `fixed3`, `randgram`, `predgreedy`; a design
as numbers: `Pins` for the three-pin family, `Free` for any open design; the charging rule; the
hill climb), `baselines/open_post.py` (print-tolerance copies of a run's best design),
`analysis/open_report.py` -> `results/D6_open.md`, the queue `runs_d6.py`, `tests/test_openarms.py`.
In the shared layer: `predict.rank_additions`, `robust.jitter_basis` / `jitter_objective` /
`upgrade_cached`, `fem.solve_solid(on_meshed=)`, and the brief keys `jitter`, `exact_lattice`,
`free_fails`. Decided while building:

- **The objective is the jitter mean, computed inside `evaluate`** (16 draws of 0.2 % per mode,
  probe pair kept, seeded by the design's id; about 9 s, no solver). `score["objective"]` is that
  mean and `score["objective_nominal"]` the nominal value, so every arm, tool and report reads the
  same number. A D6 result cached before this is rescored from its cached fields on its next read.
- **Charging.** A failed design is free if the mesh never existed: `evaluate` prints `@@MESHED@@`
  once the mesh is built and within the cap, and the result carries `failed_stage` = `mesh`, `cap`
  or `solve`. Free for the first 20 such designs of a run (`free_fails`), charged after that; a
  failure in the eigen solve is always charged. Any failure before the mesh exists is now retried
  with a nudge (step 1 retried only "Meshing failed"; the OCC surface triangulation also gives up
  on some bodies, and a 0.03 mm nudge fixes those as well).
- **Thin gaps are judged per gap**, like overhang patches: a single connected gap over 0.05 mL is
  an issue. Step 1 summed all gaps of a design, so the rounded-off leftovers at each junction added
  up and a fifth primitive almost never fitted.
- **`randgram`** draws the number of primitives uniformly in 1-8 and grows the design one primitive
  at a time, each redrawn (up to 40 times) until the design so far prints. Measured share of single
  random primitives that print: rod 53 %, wall plate 37 %, bump 58 %, cut 25 %; three random pins
  55 %. An 8-primitive design takes 25-70 s to draw.
- **`predgreedy`** explores 12 three-pin designs, then spends up to 16 calls on additions: the wall
  bump or axial wall fin (104 candidates: 5 heights x 8 azimuths x 2 bump sizes, 3 heights x 8
  azimuths of fin) with the largest predicted gain is solved and kept if the solved score rose;
  it stops after 3 additions in a row that did not, or when no candidate has a predicted gain.
  The predicted gain is the objective recomputed with the predicted frequencies and the unchanged
  fields (the predictor gives no new fields), 3 jitter draws, about 3 min per ranking. Then every
  number of the best design is hill climbed, the pins no longer held parallel.
- **A scoring defect found on the way (`localize._lattice`).** The blob score indexed its 2 mm grid
  by rounding coordinates. The grid is centred on the axial midpoint, which for a frustum is
  (r_top - r_bot) / 2, so radii differing by exactly 2, 6, 10 ... mm put every height on a half
  step and layers rounded into each other. Random searches never produce such radii; hand-written
  round numbers do. In D5 it lowered the search-time score of 27 of 224 agent designs (the first
  proposals of rounds s0, s1, s2, s4; mean of the 16 solved ones 14.5 recorded, 19.9 corrected; one
  scored 0.0 instead of 19.8) and of no design of any other arm; no round's best design is
  affected. D5 stays as run. D6 (`exact_lattice`) indexes from the grid's own corner, which gives
  identical indices for every other design.
- **A rod is now one solid of revolution** (`open3d._rod_occ`: its outline revolved about its own
  axis). Step 1 fused a cylinder with a tip sphere; the two touch tangentially along the rim, and
  the kernel's boolean looped forever on one random three-pin design, inside the print check of a
  search run. The shape, the inside-test and the cache keys are unchanged.
- **The print check of a search runs in a helper process with a 120 s limit**
  (`openarms.printable`): a check that does not return counts as an unprintable design and the
  helper is replaced. A hang in native geometry code costs one design, not the run.
- **Not done:** RAM and time at a 450k mesh cap were not measured; the cap stays at 400k.

**Built (step 4), 2026-12-02:** the agent arm. `agent/dk6.py` (the agent's `./dk`), `agent/run_d6.py`
(one round), `agent/workspace_d6/` (its instructions and skill; covered by the clean-room test),
`DECISION_SCHEMA_D6` / `validate_decision_d6` in `agent/schema.py`, queue `runs_d6_agent.py`,
D6 rounds through the link (`agent/link_worker.py`, `agent/dk_link.py`), an agent-rounds table in
`analysis/open_report.py`, `tests/test_dk6.py` (152 tests pass in total). What was decided:

- **Commands:** `status`, `check` (free print check with reasons, locations and the measured
  numbers), `try --spec [--climb N]`, `sample --kinds rod,rod,bump --n K` (random printable
  placements of primitives the agent names, grown like the random grammar), `climb --eval-id
  --calls N`, `show`, `maps` (per mode: energy by height fifth and 60 deg sector, isolation, where
  metal would move it most), `predict --eval-id --add <one primitive or up to 16>` (predicted
  objective change, isolated lines and twin pairs before -> after, largest shifts, whether the
  design would still print, how far to trust the estimate for that primitive type), `validate`.
- **Free and tied numbers:** `--free 'base,metal[2],metal[0].ra'` limits what a climb moves;
  `--tie 'metal[0].a.phi=metal[0].b.phi'` makes numbers move by the same amount (`dk6.Part`).
- **Same search machinery as the no-agent arms:** `dk6.LedgerSearch` is an `openarms.Search` whose
  state lives in the round's ledger (saved after every evaluation), so the evaluator, the charging
  rule (20 uncharged failures before the solve), the guarded print check and the hill climb are
  the same code. A proposal that fails is not climbed (its climb calls are kept). Calls the agent
  leaves are spent by the harness on a climb from the round's best design.
- **A design is stored in canonical form** (`dk6.canonical`: every number checked against its
  range and refused with the reason if outside, angles wrapped, 4 decimals), which is exactly what
  a search rebuilds, so a design solved by any arm is a cache hit for every other arm.
- **Decision object:** as D5, but each proposal names the `eval_id` of a design of the round that
  has the structure, and describes the structure in words; `best_eval_id` must be the round's best.
- **Ablations:** `--variant score` (scores only: no diagnostics, maps or predictor) and
  `--variant nopred` (diagnostics, and maps without the "where metal moves it" columns; no
  predictor). Run ids `D6_agent_s<n>`, `D6_agentscore_s<n>`, `D6_agentnopred_s<n>`.
- **Guard:** a free command that does not answer in 300 s ends with an error answer (hung
  geometry kernel); the ledger records how often each free command was used (`free_cmds`).
- **Dry run without the model** (the real tool as separate processes, real solves, budget 6, then
  removed): a cached four-primitive design (25.0), `predict` over 13 candidates in 37 s, the best
  predicted bump (+1.9 predicted, +0.8 solved), climbs with `--free` / `--tie` to 28.5, one random
  `sample` (1.2), budget and range refusals, decision check, harness fill, tolerance pass and
  report. Tool answers are 13-16k characters for a solved design, 13k for `maps`. A D6 round also
  ran through the link with real processes on a scratch folder (init, forwarded commands, the
  `nopred` gating).
- **Not done:** no round with the model has run (the model is on the WorkSpace only). The first
  one should be a short live round: `runs_d6_agent.py --seeds 0 --budget 8`.

**First live round and what it changed, 2026-12-03.** `D6_agent_s0_b8` (8 calls, over the link):
8 of 8 calls by the agent, 3 structures, 11.2 -> 23.8 (second design, 8 primitives) -> 27.5 after a
5-call climb (1 step kept), decision PASS, $4.14, 2.0 h of which 1.7 h was solving beside the
no-agent queue (model and free tools: 19 min). No no-agent run had reached 27.5 by call 8 (best
24.6). Read against the 15 finished no-agent runs:
- the no-agent arms get their final score from the climb (best random design about 20 -> 31-35 in
  32 calls), by rare kept steps: 40 of 449 solved steps kept, +3.7 each;
- tolerance copies of one design differ by 4.7 points (sd) and keep 74 % of its objective, so a
  single solve does not rank two structures (the agent dropped one on 18.2 against 23.8);
- the objective correlates 0.90 with the tolerance-copy mean over the 15 best designs (nominal
  score: 0.84);
- score follows the number of tracked lines (16-18: 5; 19-21: 13; 22-24: 22; 25+: 30);
- the predictor's objective change does not predict: the top-ranked additions of the greedy arm
  were +4.7 predicted, -2.0 solved, 8 of 22 raised the objective, correlation -0.33;
- best-so-far at call 24 has rank correlation 0.64 with the final ranking (0.27 at 8 or 16).
Changes made before the 48-call rounds (the agent's instructions were therefore revised after a
pilot round on this brief: say so in the write-up): (1) a section of measured facts in
`agent/workspace_d6/CLAUDE.md` (single-solve spread, climb statistics, predictor objective change);
(2) timing text 2-6 min per call, one command to about 20 calls; (3) `agent/link_worker.py` serves
rounds side by side (`--rounds`, default 3; one thread per round, commands of a round in order;
default solver threads = cores / rounds); (4) `agent/ramgate.py`: every solve of an agent round,
and a round's tolerance pass, registers in `runs/_solving/`; a solve starts when free RAM minus
16 GB per solve started in the last 5 min is at least `ME295_MIN_FREE_GB` (12), or after 60 min;
(5) `run_d6.make_workspace` no longer sweeps tool processes in link mode (it would end other
rounds' forwarders). Interim reading for the 48-call rounds: no-agent best-so-far means at call
16 / 24 / 32 are fixed3 21.9 / 26.0 / 29.3, randgram 20.6 / 27.9 / 31.2, predgreedy 23.4 / 25.2 /
27.6.

**Geometry defect found 2026-12-03 (D6 stays as run): dropped primitives.** The OCC boolean that
removes a primitive from the fluid can silently do nothing, mostly for a bump (a sphere that
straddles the wall; not only at rho exactly 1.0). The design is then meshed and solved without
that primitive, while its spec, the print check and the sample points still carry it; the fluid
volume is re-solved on the solid, so the score is that of a real cavity (the design minus the
primitive). `analysis/dropped_prims.py` -> `results/D6_dropped.md` rebuilds every solved design
(geometry only, about a minute): 40 of 751 solved designs have a dropped primitive (42 bumps of
449 solved, 2 rods, 1 plate). By run: predgreedy s1 11, s2 11, s3 6; randgram s0 2, s1 1, s3 1,
s4 2; fixed3 none; pilot agent round 3 (calls 1, 2, 8); no no-agent run's best design is
affected. Of the 22 predictor-ranked additions of the greedy arm, 1 was dropped, so the
predictor finding stands. The pilot agent's remark that its 40-deg bump "was pulling its weight"
is about a bump that was not in the solved cavity. Handling: the evaluator is NOT changed while
the agent rounds run (the no-agent arms used the same one). After the rounds, rerun the script;
for any run whose best design has a dropped primitive, report the design as solved (without that
primitive) and take its tolerance copies from that spec, since copies of the written spec get
the primitive back and are a different cavity. Any later brief must check that each boolean
removed the volume it should, and nudge or refuse otherwise.

**Finishing stage (planned 2026-12-03, scripts built, NOT run).** The user's aim, relayed from a
side session: "at the end of the day we care about getting 1 or maybe 2 final designs that are
overall ideal. agent+optimizer winning is a totally fine result (or just the ability for the agent
to cover lots of design space quickly to see what the optimizer should be turned loose on is also
fine)". Steps, after the three 48-call agent rounds finish: (1) rank the best design of every run
of every arm on its print-tolerance copies, not on its objective: `python -m analysis.finalists`
-> `results/D6_finalists.md` (today: randgram s4 34.4, fixed3 s2 30.1, predgreedy s1 29.2 with 2
copies failed; the agent rounds join when they have a summary); (2) a long hill climb on the
jitter objective from the top three or four: `baselines/open_finish.py`, runs
`D6_finish_<source>_c<calls>`, queue `runs_d6_finish.py --from A,B,C --calls 120 --copies 10`
(the user's to launch); (3) 10 tolerance copies of each result (the queue does it) and
`python -m analysis.dropped_prims` on the finalists; a best design with a dropped primitive is
climbed from the design as solved (`RUN::I` in --from leaves primitive I out); (4) report the one
or two final designs with their tolerance spread. This stage is outside the 48-call comparison:
own run names, own section in the write-up; performance stays model-only.
Tests: `tests/test_open_finish.py`; a real 2-call check ran (start from cache 38.96, one climb
solve) and was removed.

**Solver and mesher profile, 2026-12-03 (scratch scripts; `cavity/fem.py` NOT changed while the
agent rounds run).** Where a solve's time goes, design `D6_agent_s0` call 4 (238k unknowns, 128 s
as recorded): mesh 1.8 s, assembly 0.3 s, factorisation 16.8 s, eigen iterations 93 s (93
back-solves of about 1 s, single-threaded). `ks.mat.Inverse(freedofs)` uses NGSolve's default
factorisation, a general serial LU here. With `inverse="sparsecholesky"` (NGSolve's own symmetric
factorisation, multithreaded) the same design takes 6.8 s to factorise and 14.9 s for the eigen
iterations, peak RAM 3.6 GB against 8.8 GB, frequencies equal to 2e-11 GHz. A 296k-unknown design
(recorded 506 s beside other solves, about 14 GB): 10.9 s + 18.4 s, 4.5 GB. With 2 threads the
238k case takes 15 s + 23 s. `inverse="umfpack"` is as slow as the default; MKL Pardiso is not
installed. So the 400k mesh cap and the 2-15 min solves are set by the choice of factorisation,
not by the method. To adopt (next stage, not mid-comparison): pass the inverse type behind the
brief, check frequencies and objective against the cache on about ten solved designs, keep the
eigen-residual check, fall back to the default if it fails (the shifted matrix is indefinite and
this factorisation does not pivot).
Mesher: netgen sizes elements on curved faces by `curvaturesafety` (default 2). A ribbed lofted
body with a bar, a pin and a bump (223 mL): 493k unknowns at the default, 173k at 1.0, 89k at
0.5, 58k at 0.25 (today's plain frustum: 53k). Accuracy against this setting is not yet measured.
Free-form body routes tried (mesh only): spline loft through 33-65 free cross-sections builds and
meshes with metal subtracted (one wild test shape did not build); the same surface triangulated
directly meshes in 1 s at 55k unknowns but cannot take metal; a fully implicit shape (marching
tetrahedra -> STL) is watertight but netgen's STL mesher gives up or makes 9.5 M unknowns.

**Equivalence check of the faster factorisation, 2026-12-03 (passed; the user approved the switch
for the stages AFTER the running agent rounds).** Eleven solved D6 designs (114k-392k unknowns;
the bests of randgram s4/s1/s0, fixed3 s2/s0/s3, predgreedy s1/s2, the pilot agent round's best and
its call 3, agent s0 call 3) were re-solved through the real `evaluate()` with
`ks.mat.Inverse(freedofs, inverse="sparsecholesky")` and the `eigsh` call inside
`ngsolve.TaskManager()` (patched in memory, scratch cache, `cavity/fem.py` on disk untouched). All
eleven: same number of modes, frequencies equal at the recorded precision, objective, nominal
score and tracked-line count identical to the third decimal, eigen residual 6e-11 to 3e-9. Whole
evaluation 22-181 s against 44-1617 s as recorded (those were beside other solves), peak RAM
1.3-6.1 GB (392k unknowns: 5.8 GB; the old factorisation needs about 17-20 GB there). The
factorisation WITHOUT the TaskManager around `eigsh` is not usable (a 300k design took 610 s).
To apply after the rounds, in `fem.solve_solid`: (1) inverse type from `ME295_INVERSE` (unset =
today's behaviour, so D0-D6 reruns stay as they were); (2) with it set, `eigsh` inside the
TaskManager; (3) record the inverse type in the result's solver info; (4) if the eigen residual
exceeds 1e-6, solve again with the default factorisation. Then set it for the finishing queue and
any new brief, and lower `ME295_SOLVE_GB` (the RAM reservation per solve) from 16 to about 8.
Still open: what the remaining 2-3 min of a 350k evaluation is spent on (the `k` loop restarts
`eigsh` from scratch with a larger k; field sampling; scoring).

**Solver switched 2026-12-03 13:27:50, WHILE agent rounds s0-s2 were running (the user's decision,
after the equivalence check).** `cavity/fem.py` now takes the factorisation from `ME295_INVERSE` or
from the one-line file `cavity/solver_inverse.txt` (present, "sparsecholesky"; delete it or write
"default" to go back: every solve is a new process, so it takes effect on the next solve). With a
fast factorisation the eigen iterations run inside the TaskManager; a residual above 1e-6, an
exception, or an unknown name falls back to the default and says so. Every result records
`solver.inverse` (results without it are from the default). `agent/ramgate.py` reserves 7 GB per
starting solve instead of 16. The rounds were not stopped; the first calls on the new
factorisation are s0 call 25, s1 call 24, s2 call 30 (31-35 s at 190k unknowns, 44 s at 317k,
99 s at 392k; before: 85-550 s). So the agent arm's later calls and all later stages use
sparsecholesky, the no-agent arms and the agent rounds' earlier calls the default; on the 13
designs compared the scores are identical to the third decimal. Validated before the swap on every
path (off, on, unknown name, forced residual fallback, file switch) through the real evaluate;
`tests/test_solver_switch.py`; 164 tests pass. Previous files: `_solver_backup_20261203/`.
Note for tests and scripts: netgen meshes the same OCC solid object slightly differently the
second time it is asked in one process (12.7k vs 13.2k unknowns on a small frustum), so compare
solves on freshly built solids, as production does.

**Trial (step 3), 2026-12-02:** `runs_d6.py --budget 8 --seeds 0 --explore 3 --jobs 2 --copies 1`
ran end to end in 23 min (`runs/D6_*_s0_b8`, `results/D6_open_b8.md`): 24 charged calls, none
failed, no uncharged failure, 56-128 s per solve, 132k-233k unknowns. Eight calls say nothing
about which arm is better; the numbers only show that every part works.

| arm | best (jitter mean) | nominal of the best | best design | one tolerance copy |
|---|---|---|---|---|
| fixed3 | 12.9 | 15.2 | 3 rods | 13.7 |
| randgram | 25.0 | 34.2 | 3 rods + 1 plate | 29.7 |
| predgreedy | 20.8 | 21.3 | 3 rods + 1 fin | 20.2 |

- randgram: the climb took a 4-primitive draw from 11.8 to 25.0 in four accepted steps.
- predgreedy: one ranking of the 104 candidates takes 70 s; on the trial's base design 5 of 104
  had a positive predicted gain. Two candidates tied at +4.9: the bump solved at -0.5, the fin at
  +9.5 (accepted). On the new base the best predicted gain was 0.02 and three additions in a row
  solved lower, so the arm stopped adding. The predicted gain is a ranking aid, not a forecast.
- The jitter mean is below the nominal score by construction, so D6 numbers are not comparable
  with D5's nominal numbers.

## Why

D5 left the agent one kind of decision (which end each of 1-6 axis-parallel pins grows from) and
then ran the same hill climb as the baselines; it tied the fixed three-pin search. D6 removes the
requirement that a standard optimizer can be pointed at the design space. Fair now means the same
solver budget, tools, print rules and score for every arm, not the same hand-written family.

Question D6 answers: in a space where nobody has written a parameterisation, does the agent reach
better designs than (a) the best fixed family and (b) blind sampling of the same space, and which
of its inputs (diagnostics, predictor) does the work?

## Design space

Base: a revolved body (`frustum`, or `wall` with free radius knots), fluid volume fixed by the
brief exactly as in D5. Loft and harmonic bases are a later stage (their probe and sampling code
is separate).

Up to 8 metal primitives inside the base. Coordinates are in the body frame (t = 0..1 along the
barrel, rho = fraction of the local wall radius, phi in degrees), so a design keeps its meaning
when the base is re-sized to hold the fluid volume.

| primitive | parameters | what it can make |
|---|---|---|
| `rod` | end points A, B; radii rA, rB >= 1.5 mm; rounded free end | pins at any tilt, cross-bars, wall ridges, tapered posts |
| `plate` | centre, orientation, width, height, thickness >= 3 mm | fins, baffles, flats (non-circular section), steps |
| `cut` | a plane; everything beyond it is metal | tilted ends, stepped ends (with a plate) |
| `bump` | centre, radius >= 3 mm | wall bumps |

Every primitive has two implementations that must agree: an OCC solid (for the mesh) and a
vectorised inside-test (for the print check, the volume, the field sample points and the probe
candidates). Not in the first version: primitives that ADD fluid (pockets, side chambers).

## Print check (generic; replaces the per-feature rules)

On a 0.5 mm voxel grid of the body, no solver:

- one connected fluid region that contains both ports; ports clear to R_PORT + 1 mm;
- no fluid gap thinner than 2 mm (a gap is either closed or wide enough to clear powder and to mesh);
  judged per connected gap (over 0.05 mL), see "Built (step 3)";
- no metal feature thinner than 3 mm;
- down-facing metal at 45 deg or steeper. A feature that starts from a point (a hanging pin tip)
  is accepted, as in D0-D5: this is an inherited rule and has not been checked with a print shop;
- added metal at most 35 % of the fluid volume; build envelope as before.

Each issue comes back with its location, so a design can be repaired without a solver call.

## Solver changes (all arms)

- Hanging tips are never sharp: the 45 deg cone ends in a 0.6 mm flat (or the rod's rounded end).
  See "Measured" below: the sharp apex is the cause of the D5 "Meshing failed" results.
- Fallback: if a mesh still fails, retry up to 4 times with a 0.03 mm nudge of the primitives; the
  nudged design is the one recorded.
- Mesh cap raised for the desktop (target 450k unknowns; RAM and time at that size to be measured
  before the number is fixed).
- A design that fails before the eigen solve starts is not charged (at most 20 such per run).
- The field cache also stores H at the sample points (needed by the predictor).

## Score

The D4/D5 objective under 0.2 % frequency jitter (mean of 16 draws with fixed seeds, probe pair
kept): about 5 s per design, no solver. The nominal score is still reported.

## Agent tools (`./dk`), 48 charged calls per round

- `check` (free): print check with reasons.
- `show` (free): diagnostics of a solved design plus per-mode maps: where each mode is blind,
  which modes are twins, which windows are crowded.
- `predict` (free): first-order (Slater) estimate, from the cached E and H, of every mode's shift
  for a candidate primitive on a solved design, and of the resulting change in twins and crowding.
- `try` (1 call): solve one design.
- `climb` (N calls): hill climb; the agent names which numbers are free and which are tied.
- `status`, `validate` as in D5. Decision object as in D5: each proposed structure with its
  targeted deficiency and outcome, checked against the ledger.
- As built: see "Built (step 4)" (`sample`, `maps` as its own command, `--free` / `--tie`).

## Arms (5 seeds each, same 48 calls, same rules and score)

| arm | what it is | what it shows |
|---|---|---|
| fixed three pins + hill climb | D5's strongest arm, re-run under D6 rules | the bar without an agent |
| random grammar + hill climb | random count, type and pose of primitives (redrawn until the print check passes), then climb the best | whether the open space is simply easy |
| predictor greedy (no model) | explore three-pin designs, add the wall bump or fin with the best predicted gain, solve, repeat, then climb | cover-up test: does a short script with the same predictor match the agent |
| agent | all tools | the claim |
| agent, score only | no diagnostics, no predictor | whether the diagnostics matter |
| agent, no predictor | diagnostics only | whether the predictor matters |

## Build order

1. Primitives (OCC + inside-test), print check, volume re-solve, sample points, probe candidates;
   tip fix, nudge retry, cap. Regression: a D5 pin design written as rods gives the same mode
   frequencies; D0-D5 results are untouched (everything is behind the brief name).
2. H in the cache; `predict`; per-mode maps. Validation: predicted against actual shifts on pairs
   of already-solved D5 designs that differ by one pin.
3. No-agent arms and their queue; a short trial; the user launches the full queue.
4. Agent tool, workspace instructions, decision schema, link support; a short live round; the user
   launches the rounds.

## Measured on 2026-12-02 (scratch scripts, mesh only)

- D5 meshing failures come from hanging pins only: 0 of 47 designs without a hanging pin failed,
  16 % with one, 33 % with two, 39 % with three, 53 % with four; the number of standing pins
  makes no difference. With a 0.6 mm flat on the tip, 60 of 60 previously failed designs mesh and
  20 of 20 previously good ones still do (mesh about 10 % larger; 7 of the 60 exceed 330k, max
  396k). A 0.02-0.05 mm nudge rescued 8 of 9. Changing the mesh size never helped (0 of 24).
- Open vocabulary: 25 of 25 random designs with 3-6 mixed primitives (tilted round-ended rods, wall
  fins, tilted end cuts, wall bumps) meshed on the first try, 52k-299k unknowns (fluid volume not
  yet held fixed in that probe). OCC and voxel fluid volumes agree within 0.5 mL.
- With the final geometry (rods as one revolved solid, nudge retries, 150 mL held): axis-parallel
  three-pin designs 19 of 20 meshed (17 on the first try, 2 after one nudge, 1 mesher crash, exit
  3221226356), 95k-189k unknowns, median 152k. Random-grammar designs with 1-8 primitives 12 of
  14 meshed, all on the first try (1 mesher crash, exit 3221225477; 1 "Meshing failed" after every
  retry), 52k-303k unknowns, median 127k. None reached the 400k cap.
- Random single primitives that pass the print check (measured under the older, summed gap rule):
  three random pins 55 %, one rod 53 %, wall plate 37 %, bump 58 %, cut 25 %. A print check takes
  1-2 s; growing an 8-primitive random design takes 25-70 s.
- The voxel check takes 0.6 s on 3.8 M voxels and separates designs with large shallow overhangs
  (about 900-1500 mm2 flagged) from clean ones (under 100 mm2).

## Limits to state in any write-up

- About 20 trackable modes in band: scores saturate, so the arms may still end close together.
- `predict` is first order and will be poor for large primitives.
- The print check is a 0.5 mm approximation; the hanging-feature rule is inherited, not verified.
- More complex bodies solve more slowly; expect rounds longer than D5's 1.5-3.5 h.

## Open choices (the user's)

- Budget: 48 calls (comparable with D5) or more, to leave room for several restructure cycles.
- Which agent ablations to run (each is another five rounds).
- Whether fluid-adding primitives and loft/harmonic bases belong in the first version.
