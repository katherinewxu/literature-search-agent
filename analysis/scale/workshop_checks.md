# Robustness checks for the stopping results (held-out 32 reviews, B=40)

## 1. Floor+patience rule (f=0.5, k=3) enforced online vs offline truncation

| model | episodes | exact match (spend and recall) | online recall | offline recall | online spend | offline spend | online − agent's own stop (recall) | online − own stop (F1) |
|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 96 | 100% | 0.549 | 0.549 | 36.7 | 36.7 | +0.076 [+0.052, +0.103] 26/3 p=1.52e-05 (n=32) | +0.006 [-0.014, +0.030] 16/16 p=1 (n=32) |
| deepseek-v4.1-flash | 32 | 100% | 0.478 | 0.478 | 29.7 | 29.7 | +0.009 [-0.017, +0.036] 16/12 p=0.572 (n=32) | +0.005 [-0.016, +0.025] 16/15 p=1 (n=32) |
| gpt-6-luna | 32 | 100% | 0.464 | 0.464 | 33.4 | 33.4 | +0.011 [-0.017, +0.038] 18/12 p=0.362 (n=32) | -0.003 [-0.022, +0.017] 16/16 p=1 (n=32) |
| qwen3-32b | 32 | 100% | 0.410 | 0.410 | 37.5 | 37.5 | +0.070 [+0.032, +0.113] 23/6 p=0.00232 (n=32) | +0.004 [-0.023, +0.032] 13/19 p=0.377 (n=32) |

## 2. Second wording of the budget instruction (T=0, one run per review)

Wording 2: "NOTE ON BUDGET: unused budget is wasted, and there is no credit for finishing early. Keep choosing search or citation actions until your remaining budget is 0; choose stop only once no budget is left." (no search-strategy hints). Haiku's original-wording comparator is its T=0 prompt-only run; its agent and no-loop comparators are T=0.7 means over three runs.

| model | reviews | wording 2 recall | F1 | spend | − agent (recall) | − agent (F1) | − wording 1 (recall) | − wording 1 (F1) | − no-loop (recall) | − no-loop (F1) |
|---|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 32 | 0.546 | 0.368 | 39.3 | +0.073 [+0.039, +0.114] 25/6 p=0.000878 (n=32) | +0.014 [-0.008, +0.038] 18/14 p=0.597 (n=32) | -0.013 [-0.036, +0.010] 13/15 p=0.851 (n=32) | +0.008 [-0.007, +0.024] 18/14 p=0.597 (n=32) | -0.057 [-0.091, -0.025] 9/23 p=0.0201 (n=32) | +0.065 [+0.042, +0.090] 28/4 p=1.93e-05 (n=32) |
| deepseek-v4.1-flash | 32 | 0.528 | 0.414 | 39.3 | +0.059 [+0.032, +0.089] 22/3 p=0.000157 (n=32) | +0.021 [-0.003, +0.044] 22/10 p=0.0501 (n=32) | +0.025 [+0.000, +0.052] 18/9 p=0.122 (n=32) | +0.012 [-0.004, +0.029] 19/13 p=0.377 (n=32) | -0.022 [-0.060, +0.018] 13/17 p=0.585 (n=32) | +0.054 [+0.022, +0.086] 23/9 p=0.0201 (n=32) |
| gpt-6-luna | 32 | 0.492 | 0.409 | 40.0 | +0.038 [+0.014, +0.063] 19/4 p=0.0026 (n=32) | +0.006 [-0.009, +0.022] 16/16 p=1 (n=32) | +0.004 [-0.019, +0.027] 14/11 p=0.69 (n=32) | +0.006 [-0.014, +0.027] 17/15 p=0.86 (n=32) | -0.021 [-0.057, +0.014] 9/20 p=0.0614 (n=32) | +0.006 [-0.019, +0.030] 17/15 p=0.86 (n=32) |
| qwen3-32b | 32 | 0.433 | 0.268 | 35.3 | +0.092 [+0.046, +0.143] 20/5 p=0.00408 (n=32) | +0.017 [-0.009, +0.044] 20/12 p=0.215 (n=32) | +0.018 [-0.021, +0.061] 14/15 p=1 (n=32) | +0.014 [-0.005, +0.034] 19/13 p=0.377 (n=32) | -0.084 [-0.117, -0.052] 5/27 p=0.000113 (n=32) | +0.009 [-0.009, +0.030] 16/16 p=1 (n=32) |
