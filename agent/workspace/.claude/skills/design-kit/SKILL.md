---
name: design-kit
description: Evaluate, audit and optimize fluid-cavity designs for heptane-in-oil localization. Deterministic; every frequency and score comes from the script. Use for any design evaluation, print check, optimizer run or decision validation.
allowed-tools: Bash(./dk *)
---

# design-kit

Every command prints one JSON object. Quote JSON arguments with single quotes.

## Design spec (JSON)

```json
{"family": "frustum", "params": {"r_bot": 30, "r_top": 20}}
{"family": "wall", "params": {"knots": [30, 34, 26, 18]}}
{"family": "frustum", "params": {"r_bot": 30, "r_top": 20},
 "features": [{"type": "coax_post", "end": "top", "post_r": 6, "post_len": 40}]}
```

Add `"volume_mL": V` only if the brief gives a volume range; with a fixed reference volume
leave it out. Radii in mm. `knots`: 2–8 wall radii at equally spaced heights, bottom to top.
`coax_post`: `end` is "bottom" or "top", `post_r` between 3 mm and the first wall radius,
`post_len` measured from the end's cone apex. At most one coax_post.

Lofted cavity (fully non-symmetric), 2-6 sections from bottom to top:

```json
{"family": "loft", "params": {"sections": [[22, 16, 3, -2, 0], [18, 24, -4, 3, 30], [25, 15, 2, 4, 70]]}}
```

Each section is `[a, b, dx, dz, rot_deg]`: semi-axes (mm, >= 6), centre offset from the axis
(mm, at most half the smaller semi-axis), rotation (deg). A template may free any of the 5
numbers of any section, e.g. `[["$a0", "$b0", 0, 0, 0], ...]`.

Harmonic-perturbed cylinder (fully non-symmetric, smooth; 15 numbers):

```json
{"family": "harmonic", "params": {"r0": 24, "taper": 0.05, "bulge": -0.1,
 "m1": [0.1, 0, 0, 0.05], "m2": [0.08, -0.05, 0.03, 0], "m3": [0, 0.04, 0, 0]}}
```

Wall radius r0 x (1 + taper P1 + bulge P2 + sum_m (a0 + a1 P1) cos(m phi) + (b0 + b1 P1) sin(m phi)),
each `mK` = `[a0, b0, a1, b1]`, P1 = 2t - 1, P2 = (3 P1^2 - 1)/2 over the barrel height t in 0..1.
Coefficients are fractions of r0 (|m1| <~ 0.3, |m2| <~ 0.2, |m3| <~ 0.15 keep it printable);
taper, bulge and any `mK` may be omitted (= 0).

Off-axis pins (non-axisymmetric designs), up to 3, in `features3d`:

```json
{"family": "frustum", "params": {"r_bot": 30, "r_top": 20},
 "features3d": [{"type": "offaxis_post", "end": "bottom", "r_center": 14,
                 "angle_deg": 0, "post_r": 4, "post_len": 35}]}
```

`end` "bottom" (standing) or "top" (hanging, gets a 45 deg coned tip automatically);
`r_center` = distance of the pin axis from the cavity axis (or `r_frac` in 0..1: placed across the
free gap between the port and the narrowest wall, so it never hits either); `post_len` measured from the end of
the barrel wall into the cavity. Print rules: post_r >= 1.5 mm, >= 1 mm metal clearance to the
wall and to the axial port, shorter than the barrel, pins must not overlap. The fluid volume
stays at the target volume (the base is re-sized to make up for the pin metal).

## A parameterised family = a template + bounds

Write each free number as a "$name" string and give bounds for every name:

```json
template: {"family": "wall", "params": {"knots": ["$a", "$b", "$c", "$d"]}}
bounds:   {"a": [12, 70], "b": [12, 70], "c": [12, 70], "d": [12, 70]}

(with a volume-range brief, add "volume_mL": "$vol" and "vol": [lo, hi])
```

Fixed numbers stay numbers. Fewer free numbers make the optimizer's budget go further.

## Commands

```bash
./dk status                                   # budget used/remaining, best design so far
./dk check --spec '<spec>'                    # FREE: build + print audit, returns the polygon
./dk evaluate --spec '<spec>'                 # 1 solver call: modes, score, diagnostics
./dk optimize --template '<t>' --bounds '<b>' --budget N [--seed S]
                                              # N solver calls of Bayesian optimization
./dk validate --decision '<decision JSON>'    # FREE: checks your final decision
```

A solver call takes about 30 s or more. `optimize` with N calls takes N times that.

## How to work

1. Read the baseline history and the best design's diagnostics in the prompt.
2. Diagnose: which deficiency limits the score? Cite diagnostic numbers.
3. Decide parameter / structural / escalate.
4. For parameter or structural: write the template and bounds, `./dk check` a few points
   of it (free), then `./dk optimize` with the remaining budget (keep 0 unspent if you can).
5. Validate and return the decision JSON, with `best_eval_id` from the tool output.

## May not

- Report any number that a command did not return.
- Run anything other than `./dk`.
- Exceed the budget (the tool refuses).
