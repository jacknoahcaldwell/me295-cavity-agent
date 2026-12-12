# D2 designs rescored under D4 (probe visibility + isolation in linewidths)

352 designs solved under D2 (cache), rescored without solver calls.

| | D2 | D4 |
|---|---|---|
| median objective (% of fluid) | 23.3 | 6.8 |
| best objective | 77.1 | 44.3 |
| windows counted, median | 24 | 19 |

- Spearman rank correlation D2 vs D4: **0.85**
- top-10 overlap: 3 of 10
- windows lost under D4 (median per design): dark 6, crowded 0, of 25

## Top 10 under D4

| eval | family | D2 | D4 | tracked / windows | dark | crowded |
|---|---|---|---|---|---|---|
| 8f5caab2af7bcae8 | frustum | 48.1 | 44.3 | 26 / 32 | 6 | 0 |
| 7be55e16a96f95d2 | frustum | 53.6 | 34.9 | 24 / 32 | 8 | 0 |
| 5d451233f77d7523 | frustum | 49.0 | 33.6 | 24 / 30 | 5 | 1 |
| 6eb2470289c029da | harmonic | 46.8 | 32.1 | 22 / 26 | 3 | 1 |
| ee0d0bccb39e78bb | harmonic | 36.7 | 31.0 | 24 / 26 | 2 | 0 |
| e6a34ef1dedbd935 | frustum | 39.6 | 30.4 | 24 / 32 | 8 | 0 |
| bc2afaada6f5cef8 | frustum | 56.3 | 30.1 | 23 / 32 | 9 | 0 |
| 470c2a59a05b62c6 | loft | 45.5 | 29.5 | 21 / 27 | 6 | 0 |
| cafbd6e0dc0ce3f6 | loft | 41.2 | 28.7 | 22 / 26 | 4 | 0 |
| b5abd21e8867d551 | harmonic | 54.2 | 27.2 | 22 / 28 | 5 | 1 |
