# Task: design a pin structure on brief D5

Brief: Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of 150 mL (shape only), usable modes 2-6 GHz with the cavity full of mineral oil, measured in transmission between two probes whose placement is optimized for each geometry. Goal: locate a small heptane blob ANYWHERE in the cavity in 3D. Objective = percent of the fluid volume where a blob of radius 7% of the cavity size can be located to within its own radius in every direction, with no other position giving the same frequency-shift signature within 3x the line noise. Trackability follows measured printed-cavity behaviour: a mode counts only if the chosen probe pair actually sees it (peak transmission >= -20 dB, from the field along each probe at its tip) and its line, about 10-20 MHz wide (loaded Q ~300), is at least 2 linewidths from every other visible line. The body is a frustum with 1 to 6 off-axis pins, each standing on the floor or hanging from the ceiling; a pin is at most 10 diameters long, and a standing and a hanging pin that overlap in plan keep 5 mm between their tips.

## Where you start
Nothing has been solved yet. There is no baseline design: the whole solver budget is yours,
and the first solved design is one you choose (a layout of your own with `./dk try`, or random
placements of a structure you name with `./dk sample`).

## Your budget
48 solver calls in total. `./dk try --climb N` costs 1 + N, `./dk sample --n K` costs K,
`./dk climb --calls N` costs N; `./dk check`, `./dk show`, `./dk status` and `./dk validate` are free.
A failed solve costs its call. Run `./dk status` first.
Timing: one solver call takes about 2-6 minutes, so a command with N calls takes N times that.
Run every command in the foreground with a Bash timeout of up to 10800000 ms (3 h); do not run
anything in the background, and do not finish your turn while a command is still running.

## What is yours to decide, and what is not
Yours: how many pins, which stand and which hang, roughly where they go, and how to divide the
budget between trying structures and tuning the best one. Not yours: the fine numbers. After a
layout is solved, the hill climb moves its numbers; judge a structure by its climbed score, and
use the diagnostics of solved designs to choose the next structure.


## Deliverable
Spend the whole budget, then return the decision object: `decision` (deliver, or escalate if the
brief looks infeasible), `diagnosis`, every structure you proposed (`proposals`: its `ends`, the
deficiency it targeted, why, and what came of it), `best_eval_id` (from `./dk status`) and
`final_assessment` (what still limits the best design). It must pass `./dk validate`.