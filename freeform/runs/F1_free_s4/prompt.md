# Task: explore free-body designs of a fluid cavity

Find out what kinds of cavity shape let a small heptane blob be located inside mineral oil from the shifts of
the resonant lines. You have a wide design language (a free tube body, metal primitives, repeats) and a solver.
There is no opponent and no target score. Deliver a gallery of up to six structurally different concepts,
each with the design that represents it best, and the best design you found.

## Where you start
Nothing has been solved yet. Every design is yours to invent. Your instructions describe the physics of the
score, the design language and the print rules; the skill `design-kit` has the JSON forms and the commands.

## Your budget
120 charged solver calls in total. `./dk try --climb N` costs 1 + N, `./dk climb --calls N` costs N.
`./dk check`, `./dk show`, `./dk status` and `./dk validate` are free.
A design that fails before its field solve starts (the geometry kernel or the mesher fails, or the mesh is too
large) is not charged, for the first 30 such designs of the round; after that, and for any failure during
the field solve, a failed design costs its call. Run `./dk status` first.
Timing: one solver call takes about 1-2 minutes, so a command with N calls takes N times that. Keep a single
command to about 25 calls. Run every command in the foreground with a Bash timeout of up to 10800000 ms (3 h);
do not run anything in the background, and do not finish your turn while a command is still running.

## What is yours to decide, and what is not
Yours: the body, the metal, which numbers a hill climb may move, and how to divide the budget between trying
ideas and tuning the promising ones. Not yours: tuning numbers call by call (the hill climb does that), and
any number the tool did not return.

## When you are done
Run `./dk validate --decision '<JSON>'` until it passes, then return that JSON as your final answer:
`decision` ("deliver"), `summary`, `concepts` (1 to 6, each with `eval_id`, `name`, `idea`, `evidence`; every
concept a different structure, and at least half of them with different BODIES), `best_eval_id` (the round's
best, from `./dk status`) and `lessons`.