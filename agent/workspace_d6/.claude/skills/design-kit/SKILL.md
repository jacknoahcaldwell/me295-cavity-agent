---
name: design-kit
description: Check, solve, predict and tune open-vocabulary designs of a fluid cavity (a revolved base plus rods, plates, cuts and bumps) for heptane-in-oil localization. Deterministic; every frequency and score comes from the script. Use for any print check, solve, prediction, hill climb or decision validation.
allowed-tools: Bash(./dk *)
---

# design-kit (open vocabulary)

Every command prints one JSON object. Quote JSON arguments with single quotes.

## Design spec (JSON)

```json
{"family": "frustum", "params": {"r_bot": 30, "r_top": 24},
 "metal": [
   {"type": "rod",   "a": [0.0, 0.4, 20],  "b": [0.45, 0.5, 35], "ra": 3.5, "rb": 2.5},
   {"type": "plate", "a": [0.2, 1.1, 200], "b": [0.6, 1.1, 200], "width": 24, "thick": 4, "roll_deg": 0},
   {"type": "cut",   "end": "bottom", "t": 0.08, "tilt_deg": 20, "toward_deg": 90},
   {"type": "bump",  "c": [0.5, 1.0, 120], "r": 6}]}
```

Base: `frustum` (`r_bot`, `r_top`) or `{"family": "wall", "params": {"knots": [22, 26, 25, 18]}}`;
radii 18–40 mm. Positions are `[t, rho, phi_deg]` in the body frame (t 0..1 along the barrel,
rho = fraction of the wall radius, phi = azimuth). Up to 8 primitives. No `volume_mL` (fixed at
150 mL). Ranges: rod `ra`, `rb` 1.5–8; plate `width` 3–40, `thick` 3–10; cut `tilt_deg` 0–75,
`t` 0–1; bump `r` 3–12; `t` -0.5..1.5, `rho` 0..1.4. A number outside its range is refused.

## Commands

```bash
./dk status                                   # budget, best design, one line per structure tried
./dk check --spec '<design>'                  # FREE: print check with reasons and locations
./dk try --spec '<design>' --climb N          # 1 + N calls: solve the design, then hill-climb its numbers
./dk sample --kinds rod,rod,bump --n K        # K calls: K random printable designs with those primitives
./dk climb --eval-id <id> --calls N           # N calls: hill-climb a design already solved
./dk show --eval-id <id>                      # FREE: full output of a design of this round
./dk maps --eval-id <id>                      # FREE: per mode, where it lives and where metal moves it most
./dk predict --eval-id <id> --add '<primitive or list of up to 16>'   # FREE: first-order estimate
./dk validate --decision '<decision JSON>'    # FREE: checks your final decision
```

- `check`: `print_issues` lists what fails and where (`[t, rho, phi]`); `print_check` has the
  measured numbers (largest thin gap, largest shallow down-facing patch, metal share). Repair
  and check again; it costs nothing.
- `try`: your design is solved first (1 call). If it solves, the hill climb then moves its
  numbers a little at a time, keeps a move only if the objective rises, and never changes the
  structure. If your design fails, the climb is not started and its calls are kept.
  `--climb 0` solves the design only.
- Which numbers a climb moves (`try` and `climb`): all of them by default.
  `--free 'base,metal[2],metal[0].ra'` moves only those (`base`, `params.r_top`, `metal[i]`,
  `metal[i].<field>`, `metal[i].<field>.t|rho|phi`).
  `--tie 'metal[0].a.phi=metal[0].b.phi'` makes numbers move by the same amount (here: the rod
  turns about the axis as a whole); several ties are separated by commas. Quote both.
- `sample`: use it when you have primitives in mind but no reason to prefer one placement; the
  tool draws K printable random placements (rods standing, hanging or from the wall; wall fins
  and bars; wall bumps; tilted end cuts) on a random frustum and solves each.
- `climb`: continues from any design of this round, for example the best one so far.
- `predict`: `--add` takes one primitive (the answer then has the full mode table) or a list
  of up to 16 to compare. Each candidate comes back with its predicted change of the objective,
  isolated lines and twin pairs before -> after, its largest mode shifts, whether the design
  would still print, and how far to trust the estimate for that kind of primitive. The size of
  the predicted objective change is not a forecast of the solved one (see the instructions).
- Every charged command returns its calls (score, failure reason, whether charged), the full
  output of the best design it produced (`best_of_this_command`, with diagnostics) and the
  round's best so far.

Timing: about 2-6 minutes per call (longest for designs with many primitives), so `--climb 11`
can take an hour; keep one command to about 20 calls. Run every command in
the foreground with a Bash timeout of up to 10800000 ms (3 h). Do not run commands in the
background and do not finish your turn while one is still running.

## How to work

1. `./dk status`. Nothing has been solved yet: the budget starts from nothing.
2. Get a first solved design and read its diagnostics: which sectors and heights are blind,
   what the twins look like, how many lines are dark or crowded, how far the objective is
   below the nominal score.
3. Decide what the design lacks and propose the next structure from that reading. Use
   `./dk maps` to see where each mode lives and `./dk predict` to rank candidate additions
   before spending a call; `./dk check` until the design prints; then `./dk try` it with a
   climb long enough to judge it.
4. Compare structures on their climbed scores, keep the better one, and repeat. Late in the
   budget, give the remaining calls to `./dk climb` on the best design.
5. `./dk validate`, then return the decision JSON: every structure you proposed (with the
   `eval_id` of a design that has it, the reason and the outcome), and `best_eval_id` from
   `./dk status`.

## May not

- Report any number that a command did not return.
- Run anything other than `./dk`.
- Exceed the budget (the tool refuses).
