---
name: design-kit
description: Check, solve and tune free-body designs of a fluid cavity (a free tube body plus rods, plates, bumps and cuts) for heptane-in-oil localization. Deterministic; every frequency and score comes from the script. Use for any print check, solve, hill climb or decision validation.
allowed-tools: Bash(./dk *)
---

# design-kit (free body)

Every command prints one JSON object. Quote JSON arguments with single quotes.

## Design spec (JSON)

These two designs show the SYNTAX only. They are not starting points: do not reuse their bodies
or their numbers.

A body written with terms, and metal with a repeat:

```json
{"body": {"kind": "tube", "height_mm": 80, "radius": [24, 28, 26, 22],
          "centre": [[0, 0], [5, 0], [8, 3], [4, 6]],
          "terms": [{"type": "lobes", "m": 3, "amp": 0.10, "phase_deg": 20, "twist_deg": 120},
                    {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0}]},
 "metal": [{"type": "rod", "a": [0.0, 0.45, 30], "b": [0.4, 0.5, 40], "ra": 3, "rb": 2.5},
           {"type": "bump", "c": [0.3, 1.0, 100], "r": 5, "repeat": {"n": 4, "dt": 0.12, "dphi": 60}}]}
```

A body written as a grid (here 3 stations of 8 radii; any count from 2x8 to 24x32):

```json
{"body": {"kind": "tube", "height_mm": 70,
          "stations": [{"c": [0, 0], "r": [26, 24, 22, 24, 26, 28, 30, 28]},
                       {"c": [4, 0], "r": [28, 28, 24, 22, 24, 28, 30, 30]},
                       {"c": [8, 2], "r": [22, 22, 22, 22, 22, 22, 22, 22]}]},
 "metal": []}
```

Ranges (a number outside its range is refused): `height_mm` 30–160; wall radii 10–45;
centre coordinates ±30; lobes `m` 1–8, `amp` 0–0.35, `twist_deg` ±540; ribs `n` 1–8,
`amp` 0–0.2; dimple `depth` ±0.35, `size_t` 0.05–0.5, `size_deg` 10–120; positions
`t` -0.5..1.5, `rho` 0..1.4; rod `ra`, `rb` 1.5–8; plate `width` 3–40, `thick` 3–10;
bump `r` 3–12; cut `tilt_deg` 0–75, `t` 0–1; repeat `n` 2–12, `dt` and `drho` ±0.3,
`dphi` ±180. The body is scaled as a whole to hold 150 mL, so `height_mm` and the radii
set the proportions.

## Commands

```bash
./dk status                                   # budget, best design, one line per structure tried
./dk check --spec '<design>'                  # FREE: build + print check, with reasons and locations
./dk try --spec '<design>' --climb N          # 1 + N calls: solve the design, then hill-climb its numbers
./dk climb --eval-id <id> --calls N           # N calls: hill-climb a design already solved
./dk show --eval-id <id>                      # FREE: full output of a design of this round
./dk validate --decision '<decision JSON>'    # FREE: checks your final decision
```

- `check`: `print_issues` lists what fails and where (`[t, rho, phi]`); `print_check` has the
  measured numbers (overhang patches of the metal and of the wall, air trapped, fluid that does
  not drain, thin gaps, metal share); `build` the scaled body (`scale`, `sharpest_crease_mm`,
  where the ports are); `numbers.moved_by_a_climb` names every number a climb would move.
- `try`: your design is solved first (1 call). If it solves, the hill climb then moves its
  numbers a little at a time, keeps a move only if the objective rises, and never changes the
  structure. If your design fails, the climb is not started and its calls are kept.
  `--climb 0` solves the design only.
- Which numbers a climb moves (`try` and `climb`): all of them by default.
  `--free 'body.terms,metal[0]'` moves only those: any prefix of the names `check` lists
  (`body`, `body.radius`, `body.terms[1]`, `body.stations[3]`, `metal[2]`, `metal[2].ra`,
  `metal[1].repeat`). Quote it.
- `climb`: continues from any design of this round, for example the best one so far.
- Every charged command returns its calls (objective, failure reason, whether charged), the full
  output of the best design it produced (`best_of_this_command`, with diagnostics) and the round's
  best so far.

Timing: about 1-2 minutes per call (plus a few seconds of print checks per climb step), so
`--climb 20` takes about 40 minutes. Keep one command to about 25 calls. Run every command in
the foreground with a Bash timeout of up to 10800000 ms (3 h). Do not run commands in the
background and do not finish your turn while one is still running.

## How to work

1. `./dk status`. Nothing has been solved yet.
2. Start broad: several different ideas, each checked for free until it prints, each solved once
   (`--climb 0`) or with a short climb. Read the diagnostics of each: which sectors and heights
   are blind, what the twins look like, how many lines are dark or crowded.
3. Let the diagnostics suggest the next idea: a blind region wants a mode that lives there, twins
   want the symmetry behind them broken, dark lines want a field that reaches a probe.
4. Give the more promising concepts a real climb (15-25 calls, with `--free` on the part that
   matters) before you compare them: single solves differ by several points for no reason.
5. Late in the budget, climb the best design.
6. `./dk validate`, then return the decision JSON: up to six concepts with different structures
   (each with the `eval_id` of its best solved design, the idea and the evidence), the round's
   best `best_eval_id` from `./dk status`, a summary and the lessons.

## May not

- Report any number that a command did not return.
- Run anything other than `./dk`.
- Exceed the budget (the tool refuses).
