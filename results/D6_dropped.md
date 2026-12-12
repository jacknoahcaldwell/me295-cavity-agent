# D6: primitives the geometry kernel dropped

A dropped primitive is in the design's spec but not in the solved cavity (see `analysis/dropped_prims.py`). 160 of 2698 solved designs have one. Per primitive type, dropped of solved: rod 3 of 9422, plate 2 of 1403, cut 0 of 1504, bump 171 of 2014.

| run | solved designs | with a dropped primitive | its best design affected | calls |
|---|---|---|---|---|
| D6_agent_s0 | 48 | 6 | no | 12 (bump 3), 15 (bump 5), 16 (bump 5), 19 (bump 3), 20 (plate 4), 21 (bump 3) |
| D6_agent_s0_b8 | 8 | 3 | no | 1 (bump 3), 2 (bump 3), 8 (bump 5) |
| D6_agent_s1 | 45 | 1 | no | 30 (bump 7) |
| D6_agent_s2 | 48 | 14 | no | 6 (bump 4), 7 (bump 4), 11 (bump 4), 12 (bump 4), 13 (bump 4), 14 (rod 2), 16 (bump 4), 30 (bump 4), 31 (bump 4), 39 (bump 4), 40 (bump 4), 41 (bump 4), 44 (bump 4), 47 (bump 4) |
| D6_agent_s3 | 48 | 3 | no | 15 (bump 3), 26 (bump 3), 38 (bump 3) |
| D6_agent_s4 | 48 | 24 | YES | 1 (bump 2), 2 (bump 2), 13 (bump 5), 18 (bump 2), 19 (bump 2), 21 (bump 2), 22 (bump 5), 23 (bump 2), 24 (bump 2), 25 (bump 2), 26 (bump 2), 27 (bump 2), 28 (bump 5), 30 (bump 5), 31 (bump 5), 32 (bump 5), 33 (bump 5), 34 (bump 5), 35 (bump 5), 40 (bump 5), 41 (bump 2), 42 (bump 5), 46 (bump 5), 48 (bump 5) |
| D6_agentscore_s0 | 48 | 5 | no | 7 (bump 5), 9 (bump 6), 12 (bump 6), 17 (bump 6), 37 (bump 7) |
| D6_agentscore_s1 | 48 | 0 | no | - |
| D6_agentscore_s2 | 48 | 3 | no | 2 (bump 4), 6 (bump 4), 7 (bump 4) |
| D6_finish_agent_s1_c120 | 120 | 0 | no | - |
| D6_finish_agent_s1_c250 | 250 | 0 | no | - |
| D6_finish_agent_s2_c120 | 120 | 8 | no | 7 (bump 4), 17 (bump 4), 36 (bump 4), 51 (bump 4), 54 (bump 4), 65 (bump 4), 111 (bump 4), 120 (bump 4) |
| D6_finish_agent_s3_c250 | 250 | 0 | no | - |
| D6_finish_fixed3_s2_c120 | 101 | 0 | no | - |
| D6_finish_fixed3_s2_c250 | 199 | 0 | no | - |
| D6_finish_predgreedy_s2_c250 | 184 | 59 | no | 2 (bump 3), 3 (bump 6), 5 (bump 4), 6 (bump 3), 8 (bump 6), 9 (bump 6), 12 (bump 6), 13 (bump 6), 18 (bump 3), 19 (bump 6), 20 (bump 6), 27 (bump 6), 30 (bump 6), 31 (bump 4), 32 (bump 6), 34 (bump 4), 50 (bump 6), 56 (bump 6), 63 (bump 6), 66 (bump 6), 67 (bump 3), 84 (bump 6), 86 (bump 3), 91 (bump 4), 94 (bump 6), 95 (bump 3), 97 (bump 3), 98 (bump 4), 101 (bump 4), 102 (bump 3), 113 (bump 4), 115 (bump 4), 123 (bump 4), 124 (bump 4), 131 (bump 4), 137 (bump 3), 138 (bump 4), 141 (bump 3), 142 (bump 4), 147 (bump 4), 154 (bump 4), 156 (bump 3), 160 (bump 3), 170 (bump 4), 173 (bump 4), 174 (bump 4), 178 (bump 4), 209 (bump 6), 212 (bump 4), 213 (bump 4), 220 (bump 4), 223 (bump 4), 224 (bump 4), 228 (bump 4), 241 (bump 3), 243 (bump 3), 245 (bump 3), 246 (bump 6), 249 (bump 3) |
| D6_finish_randgram_s4_c120 | 120 | 0 | no | - |
| D6_finish_randgram_s4_c250 | 250 | 0 | no | - |
| D6_fixed3_s0 | 48 | 0 | no | - |
| D6_fixed3_s0_b8 | 8 | 0 | no | - |
| D6_fixed3_s1 | 48 | 0 | no | - |
| D6_fixed3_s2 | 48 | 0 | no | - |
| D6_fixed3_s3 | 48 | 0 | no | - |
| D6_fixed3_s4 | 48 | 0 | no | - |
| D6_predgreedy_s0 | 48 | 0 | no | - |
| D6_predgreedy_s0_b8 | 8 | 0 | no | - |
| D6_predgreedy_s1 | 46 | 11 | no | 16 (bump 5), 24 (bump 3), 25 (bump 3), 26 (bump 3), 28 (bump 3), 29 (bump 3), 30 (bump 3), 31 (rod 1), 32 (bump 3), 33 (bump 3), 40 (bump 3) |
| D6_predgreedy_s2 | 48 | 11 | no | 19 (bump 3), 20 (bump 6), 21 (bump 5), 22 (bump 3), 23 (bump 6), 28 (bump 4), 30 (bump 6), 36 (bump 6), 38 (bump 6), 43 (bump 6), 46 (bump 6) |
| D6_predgreedy_s3 | 37 | 6 | no | 21 (bump 4), 22 (bump 4), 23 (bump 4), 25 (bump 4), 32 (bump 4), 47 (bump 4) |
| D6_predgreedy_s4 | 48 | 0 | no | - |
| D6_randgram_s0 | 32 | 2 | no | 14 (bump 0), 15 (bump 5) |
| D6_randgram_s0_b8 | 8 | 0 | no | - |
| D6_randgram_s1 | 48 | 1 | no | 20 (rod 0) |
| D6_randgram_s2 | 48 | 0 | no | - |
| D6_randgram_s3 | 48 | 1 | no | 14 (bump 5) |
| D6_randgram_s4 | 48 | 2 | no | 13 (bump 0), 15 (bump 4) |
