# Task: design the metal inside a fluid cavity on brief D6

Brief: Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of 150 mL (shape only), usable modes 2-6 GHz with the cavity full of mineral oil, measured in transmission between two probes whose placement is optimized for each geometry. Goal: locate a small heptane blob ANYWHERE in the cavity in 3D. Objective = percent of the fluid volume where a blob of radius 7% of the cavity size can be located to within its own radius in every direction, with no other position giving the same frequency-shift signature within 3x the line noise. Trackability follows measured printed-cavity behaviour: a mode counts only if the chosen probe pair actually sees it (peak transmission >= -20 dB, from the field along each probe at its tip) and its line, about 10-20 MHz wide (loaded Q ~300), is at least 2 linewidths from every other visible line. The body is a revolved base (frustum or wall) with up to 8 metal primitives placed freely inside it: rods at any tilt, plates, plane cuts and bumps. The shape as a whole must print: connected fluid with a passage at least 2 mm wide from port to port, no trapped pockets, no fluid gaps under 2 mm, all metal attached, and no down-facing surface shallower than 45 degrees larger than 30 mm2.

## Where you start
Nothing has been solved yet. There is no baseline design: the whole solver budget is yours, and
the first solved design is one you choose (a design of your own with `./dk try`, or random
placements of primitives you name with `./dk sample`).

## Your budget
48 charged solver calls in total. `./dk try --climb N` costs 1 + N, `./dk sample --n K` costs K,
`./dk climb --calls N` costs N. `./dk check`, `./dk show`, `./dk maps`, `./dk predict`, `./dk status` and `./dk validate` are free.
A design that fails before its field solve starts (the mesher fails or crashes, or the mesh is too
large) is not charged, for the first 20 such designs of the round; after that, and for any
failure during the field solve, a failed design costs its call. Run `./dk status` first.
Timing: one solver call takes about 2-6 minutes (designs with many primitives take the longest, and
other rounds may share the solver machine), so a command with N calls takes N times that. Keep a
single command to about 20 calls so that it ends inside the 3 h limit; a longer climb is two commands.
Run every command in the foreground with a Bash timeout of up to 10800000 ms (3 h); do not run
anything in the background, and do not finish your turn while a command is still running.

## What is yours to decide, and what is not
Yours: the base, which primitives the cavity carries and where, which numbers a hill climb may
move, and how to divide the budget between trying structures and tuning the best one. Not yours:
tuning numbers call by call. After a design is solved, the hill climb moves its numbers; judge a
structure by its climbed score.
Use the diagnostics and mode maps of solved designs, and the predictor, to choose what to try next.

## Deliverable
Spend the whole budget, then return the decision object: `decision` (deliver, or escalate if the
brief looks infeasible), `diagnosis`, every structure you proposed (`proposals`: the `eval_id` of
a design that has it, the structure in words, the deficiency it targeted, why, and what came of
it), `best_eval_id` (from `./dk status`) and `final_assessment` (what still limits the best
design). It must pass `./dk validate`.