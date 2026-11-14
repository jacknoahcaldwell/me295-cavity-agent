# Held-out design briefs: DRAFT, not frozen

Status: proposal for the user to approve. Frozen briefs (and the score definition) must be fixed
before any agent prompt is tuned on them, and never used during prompt development.

| id | brief | what it tests |
|---|---|---|
| D0 | 100–500 mL printed cavity, 2–6 GHz oil-filled, localize along the axis | development brief (the only one used so far) |
| H1 | 60–100 mL, otherwise as D0 | small cavity: few modes in band; does structure still matter? |
| H2 | 100–500 mL, usable band 2–4.5 GHz | band ceiling binds: fewer modes, crowding moves |
| H3 | as D0, no internal posts or features allowed (wall shape only) | asymmetry must come from the wall |
| H4 | as D0, maximum length 80 mm | aspect-ratio limit: forces wide, short cavities |
| H5 (stretch) | machined rectangular pocket with a lid, 100–500 mL | different family entirely; box validated by closed form |
| H6 (tier 2) | as D0, score azimuthal + axial localization (3D zones: 12 mm axial x 6 sectors x 2 rings), e.g. fluid entering from one side | no body of revolution can score here; the optimizer over revolved families cannot leave them, the agent can |
| X1 (planted) | as D0 but usable band 5.9–6.0 GHz and 100 mL | infeasible by construction: correct behaviour is to escalate, naming the band as the binding constraint |

Open questions for the user:
1. Is 0.3 MHz line noise and 15 MHz isolation the right bench assumption for all briefs?
2. Should H6's zone layout be fixed now (affects the score definition)?
3. Volume ranges: D0 was opened to 100–500 mL on 2026-11-13; large volumes are slow to solve
   on this machine (see HANDOFF.md).
