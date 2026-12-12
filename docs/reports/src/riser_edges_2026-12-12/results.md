# Results

## 1. Synthetic photo (corners known, about 52 px/mm), rough corners ±15 px, 20 trials

| blur σ (px) | noise σ (grey levels) | corner error RMS (px) | max (px) |
|---|---|---|---|
| 0 | 0 | 0.03 | 0.09 |
| 2 | 5 | 0.06 | 0.10 |
| 4 | 10 | 0.79 | 1.62 |
| 6 | 20 | 3.71 | 8.05 |

## 2. Gating plate photo of the tests (800 x 850 px, oblique)

- from the hand-clicked corners: moved by 0.5, 2.5, 0.8, 0.3 px; edge fit rms 0.48, 0.40, 0.36, 0.67 px
- rough corners ±15 px: 100% succeed; median deviation 0.16, 0.09, 0.07, 0.17 px
- one click per edge (anywhere in its middle 60 %, ±6 px across): 90% succeed

## 3. Photos of the owner, rough guides ±20 px, 30 trials

| photo | edge fit rms (px) | success | median deviation (px) |
|---|---|---|---|
| mounted_front | 0.54, 0.72, 0.29, 0.61 | 97% | 0.07, 0.13, 0.17, 0.05 |
| gating_tilted | 0.65, 0.62, 0.44, 0.46 | 83% | 0.17, 0.17, 0.14, 0.07 |
| box, middle left | 0.19, 0.55, 0.21, 0.19 | 87% | 0.10, 0.19, 0.32, 0.13 |
| box, bottom left | 0.26, 0.48, 0.20, 0.34 | 50% | 0.15, 0.19, 0.44, 0.40 |
| gating_above (two corners: top + side edges) | – | 87% | 0.24, 0.34 |

