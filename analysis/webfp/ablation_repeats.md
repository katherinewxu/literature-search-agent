# Stopping ablation robustness (closed graph, B=40)

## Haiku, transfer: T=0.7, 3 repeats (per-review mean over repeats)

| arm | reviews | runs | recall | precision | f1 | included_count | charged_cost | stops rejected | repeat SD of recall |
|---|---|---|---|---|---|---|---|---|---|
| agent | 24 | 72 | 0.446 | 0.378 | 0.355 | 78.8 | 28.8 | 0.000 | 0.003 |
| no-stop | 24 | 72 | 0.508 | 0.344 | 0.373 | 103.8 | 39.9 | 2.6 | 0.003 |
| prompt-only | 24 | 72 | 0.529 | 0.329 | 0.367 | 112.0 | 39.4 | 0.000 | 0.020 |
| no-loop | 24 | 72 | 0.593 | 0.252 | 0.316 | 165.0 | 40.0 | 0.000 | 0.009 |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 24 | +0.062 | [+0.042, +0.084] | 21/2 | 0.000 |
| no-stop - agent | f1 | 24 | +0.017 | [-0.003, +0.044] | 14/10 | 0.541 |
| prompt-only - agent | recall | 24 | +0.082 | [+0.056, +0.110] | 21/2 | 0.000 |
| prompt-only - agent | f1 | 24 | +0.012 | [-0.014, +0.041] | 13/11 | 0.839 |
| no-stop - prompt-only | recall | 24 | -0.021 | [-0.036, -0.006] | 5/15 | 0.041 |
| no-stop - prompt-only | f1 | 24 | +0.006 | [-0.003, +0.016] | 14/10 | 0.541 |
| agent - no-loop | recall | 24 | -0.146 | [-0.188, -0.110] | 0/24 | 0.000 |
| agent - no-loop | f1 | 24 | +0.039 | [-0.007, +0.085] | 16/8 | 0.152 |
| no-stop - no-loop | recall | 24 | -0.085 | [-0.120, -0.056] | 1/23 | 0.000 |
| no-stop - no-loop | f1 | 24 | +0.057 | [+0.029, +0.090] | 22/2 | 0.000 |

### Haiku, transfer: T=0 (single run)

| arm | n | recall | f1 | included | spent | stops rejected |
|---|---|---|---|---|---|---|
| agent | 24 | 0.477 | 0.390 | 87.7 | 30.0 | 0.00 |
| no-stop | 24 | 0.527 | 0.386 | 106.1 | 39.8 | 2.83 |
| prompt-only | 24 | 0.524 | 0.370 | 115.4 | 39.3 | 0.00 |

| comparison | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| prompt-only - agent | recall | 24 | +0.048 | [+0.012, +0.085] | 15/7 | 0.134 |
| prompt-only - agent | f1 | 24 | -0.020 | [-0.056, +0.014] | 10/14 | 0.541 |
| no-stop - prompt-only | recall | 24 | +0.003 | [-0.025, +0.030] | 12/9 | 0.664 |
| no-stop - prompt-only | f1 | 24 | +0.016 | [-0.007, +0.040] | 15/9 | 0.307 |

## Haiku, eval: T=0.7, 3 repeats (per-review mean over repeats)

| arm | reviews | runs | recall | precision | f1 | included_count | charged_cost | stops rejected | repeat SD of recall |
|---|---|---|---|---|---|---|---|---|---|
| agent | 8 | 24 | 0.554 | 0.283 | 0.352 | 70.5 | 26.0 | 0.000 | 0.030 |
| no-stop | 8 | 24 | 0.600 | 0.245 | 0.336 | 88.3 | 39.8 | 2.9 | 0.010 |
| prompt-only | 8 | 24 | 0.637 | 0.234 | 0.328 | 98.3 | 39.6 | 0.000 | 0.019 |
| no-loop | 8 | 24 | 0.636 | 0.179 | 0.265 | 140.0 | 40.0 | 0.000 | 0.015 |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 8 | +0.046 | [+0.022, +0.073] | 6/0 | 0.031 |
| no-stop - agent | f1 | 8 | -0.016 | [-0.034, +0.002] | 2/6 | 0.289 |
| prompt-only - agent | recall | 8 | +0.083 | [+0.027, +0.153] | 6/0 | 0.031 |
| prompt-only - agent | f1 | 8 | -0.024 | [-0.062, +0.004] | 3/5 | 0.727 |
| no-stop - prompt-only | recall | 8 | -0.037 | [-0.081, -0.004] | 1/5 | 0.219 |
| no-stop - prompt-only | f1 | 8 | +0.008 | [-0.015, +0.039] | 4/4 | 1.000 |
| agent - no-loop | recall | 8 | -0.082 | [-0.209, -0.003] | 1/4 | 0.375 |
| agent - no-loop | f1 | 8 | +0.087 | [+0.047, +0.130] | 8/0 | 0.008 |
| no-stop - no-loop | recall | 8 | -0.036 | [-0.139, +0.029] | 3/4 | 1.000 |
| no-stop - no-loop | f1 | 8 | +0.071 | [+0.038, +0.104] | 7/1 | 0.070 |

### Haiku, eval: T=0 (single run)

| arm | n | recall | f1 | included | spent | stops rejected |
|---|---|---|---|---|---|---|
| agent | 8 | 0.626 | 0.385 | 75.2 | 32.2 | 0.00 |
| no-stop | 8 | 0.639 | 0.377 | 80.6 | 39.8 | 2.50 |
| prompt-only | 8 | 0.662 | 0.330 | 102.9 | 39.6 | 0.00 |

| comparison | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| prompt-only - agent | recall | 8 | +0.036 | [-0.022, +0.089] | 5/2 | 0.453 |
| prompt-only - agent | f1 | 8 | -0.055 | [-0.083, -0.031] | 0/8 | 0.008 |
| no-stop - prompt-only | recall | 8 | -0.023 | [-0.077, +0.033] | 3/4 | 1.000 |
| no-stop - prompt-only | f1 | 8 | +0.047 | [+0.021, +0.077] | 7/1 | 0.070 |

