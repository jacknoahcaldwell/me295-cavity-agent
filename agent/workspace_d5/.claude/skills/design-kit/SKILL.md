---
name: design-kit
description: Solve, audit and tune pin layouts of a fluid cavity for heptane-in-oil localization. Deterministic; every frequency and score comes from the script. Use for any layout check, solve, hill climb or decision validation.
allowed-tools: Bash(./dk *)
---

# design-kit (pin structures)

Every command prints one JSON object. Quote JSON arguments with single quotes.

## Layout spec (JSON)

```json
{"family": "frustum", "params": {"r_bot": 26, "r_top": 22},
 "features3d": [
   {"type": "offaxis_post", "end": "bottom", "r_frac": 0.5, "angle_deg": 0,   "post_r": 4, "post_len": 30},
   {"type": "offaxis_post", "end": "top",    "r_frac": 0.7, "angle_deg": 150, "post_r": 3, "post_len": 20}]}
```

1 to 6 pins. `end`: "bottom" = standing, "top" = hanging. `r_frac` 0..1 across the gap between
the port and the wall, `angle_deg` azimuth, `post_r` 1.5–6 mm, `post_len` 5–60 mm; `r_bot`,
`r_top` 18–40 mm. No `volume_mL` (fixed at 150 mL) and no other features.

## Commands

```bash
./dk status                                # budget, best design, one line per structure tried
./dk check --spec '<layout>'               # FREE: build + print audit
./dk try --spec '<layout>' --climb N       # 1 + N calls: solve the layout, then hill-climb its numbers
./dk sample --ends bottom,bottom,top --n K # K calls: K random printable layouts of that structure
./dk climb --eval-id <id> --calls N        # N calls: hill-climb a design already solved
./dk show --eval-id <id>                   # FREE: full output of a design solved in this round
./dk validate --decision '<decision JSON>' # FREE: checks your final decision
```

- `try`: your layout is solved first (1 call). The hill climb then moves every number of the
  layout a little at a time (pin positions, radii, lengths, body radii), keeps a move only if
  the score rises, and never changes the structure. `--climb 0` solves the layout only.
- `sample`: use it when you have a structure in mind but no reason to prefer one placement;
  the tool draws K printable placements at random and solves each.
- `climb`: continues from any design of this round, for example the best one so far.
- Every charged command returns its calls (score, failure reason), the full output of the best
  design it produced (`best_of_this_command`, with diagnostics) and the round's best so far.

Timing: about 2-6 minutes per call, so `--climb 11` can take an hour. Run every command in the
foreground with a Bash timeout of up to 10800000 ms (3 h). Do not run commands in the
background and do not finish your turn while one is still running.

## How to work

1. `./dk status`. Nothing has been solved yet: the budget starts from nothing.
2. Get a first solved design and read its diagnostics: which sectors and heights are blind,
   what the twins look like, how many lines are dark or crowded.
3. Propose the next structure from that reading (add a pin where the cavity is blind, turn a
   standing pin into a hanging one to break a top/bottom mirror, remove a pin that crowds the
   spectrum, ...). `./dk check` it (free), then `./dk try` it with a climb long enough to judge it.
4. Compare structures on their climbed scores, keep the better one, and repeat. Late in the
   budget, give the remaining calls to `./dk climb` on the best design.
5. `./dk validate`, then return the decision JSON: every structure you proposed with its
   reason and outcome, and `best_eval_id` from `./dk status`.

## May not

- Report any number that a command did not return.
- Run anything other than `./dk`.
- Exceed the budget (the tool refuses).
