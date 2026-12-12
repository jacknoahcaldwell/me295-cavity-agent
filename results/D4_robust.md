# D4: agent vs no-agent controls, rescored under frequency jitter

Each arm's delivered design is the best of its 12 new solves by nominal score (as in D4_local_control.md). Here that same design is rescored with every mode frequency moved by an independent 0.2 % rms error (32 draws, probe pair kept): the mean over the draws. The measured sim-to-bench scatter on the printed tapered cavity was about 0.2 % rms. No solver call.

| baseline | start: nominal | start: jitter | agent | global optimizer | hill climb | box 0.2 | box 0.4 | random half, 0.4 |
|---|---|---|---|---|---|---|---|---|
| loft3_s0 | 18.8 | 10.2 | 11.6 | 14.7 | 16.9, 21.2, 11.4 | 18.8 | 4.2 | 14.0 |
| loft3_s1 | 14.2 | 8.9 | 13.6 | 8.7 | 20.6, 11.5, 11.6 | 5.2 | 14.9 | 10.6 |
| loft3_s2 | 13.2 | 9.8 | 8.3 | 5.0 | 20.1, 7.0, 7.6 | 14.6 | 12.9 | 12.9 |
| loft3_s3 | 19.1 | 12.4 | 12.6 | 14.1 | 9.4, 22.0, 10.9 | 20.3 | 9.7 | 11.8 |
| loft3_s4 | 23.4 | 16.6 | 17.7 | 3.8 | 14.2, 12.7, 17.1 | 19.3 | 11.8 | 15.0 |
| posts3_s0 | 44.3 | 37.9 | 37.5, 28.8, 33.6 | 27.6, 31.8, 25.2 | 31.7, 34.2, 36.2 | 37.5 | 24.0 | 30.0 |
| posts3_s1 | 39.4 | 34.0 | 37.6, 31.8, 29.0 | 20.8, 13.1, 29.5 | 35.4, 26.7, 30.6 | 31.8 | 19.8 | 21.6 |
| posts3_s2 | 42.3 | 31.2 | 27.2, 31.6, 29.8 | 32.2, 38.1, 29.4 | 31.1, 24.6, 33.1 | 29.4 | 35.4 | 29.4 |
| posts3_s3 | 36.5 | 26.3 | 25.1, 22.0, 27.3 | 27.0, 19.0, 33.4 | 21.9, 29.4, 20.4 | 18.6 | 31.2 | 33.3 |
| posts3_s4 | 36.1 | 25.6 | 34.7, 27.2, 38.5 | 26.3, 24.8, 31.4 | 19.9, 37.1, 34.3 | 29.1 | 34.2 | 24.3 |

## Summary over baselines (each arm averaged over its repeats first)

| arm | baselines | nominal: mean gain over start | jitter: mean gain over start | jitter: beats the start | share of nominal score kept under jitter | agent minus arm (jitter) | agent ahead in (jitter) |
|---|---|---|---|---|---|---|---|
| agent | 10 | +0.6 | +0.5 | 5 / 10 | 74 % | - | - |
| global optimizer | 10 | -4.3 | -3.0 | 5 / 10 | 75 % | +3.5 | 6 / 10 |
| hill climb | 10 | +2.7 | +0.7 | 5 / 10 | 70 % | -0.3 | 4 / 10 |
| box 0.2 | 10 | -1.0 | +1.2 | 5 / 10 | 81 % | -0.7 | 5 / 10 |
| box 0.4 | 10 | -1.0 | -1.5 | 5 / 10 | 72 % | +2.0 | 5 / 10 |
| random half, 0.4 | 10 | +0.2 | -1.0 | 4 / 10 | 70 % | +1.5 | 7 / 10 |

Starting designs (the 20-solve optimizer baselines' best): nominal mean 28.7, jitter mean 21.3 (74 % kept).
Designs that could not be rescored (basis not in this cache): 0.

Read it as: every arm selected its design on the nominal score, so this is a test of how well nominal-score search transfers, not a search for robust designs. An arm whose gain over the start disappears here gained by fitting the trackability rule, not by a better cavity.
