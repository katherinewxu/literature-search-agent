# Where missed gold studies go (B=40, macro over reviews)

## 1. End of each arm

| setting | arm | reviews | found | rejected | never shown |
|---|---|---|---|---|---|
| closed, 32 held-out, Haiku 5.5 | agent | 32 | 0.473 | 0.132 | 0.395 |
| closed, 32 held-out, Haiku 5.5 | no-stop | 32 | 0.531 | 0.164 | 0.305 |
| closed, 32 held-out, Haiku 5.5 | prompt-only | 32 | 0.556 | 0.149 | 0.295 |
| closed, 32 held-out, Haiku 5.5 | no-loop | 32 | 0.604 | 0.073 | 0.323 |
| closed, 32 held-out, deepseek-v4.1-flash | agent | 32 | 0.469 | 0.188 | 0.343 |
| closed, 32 held-out, deepseek-v4.1-flash | no-stop | 32 | 0.476 | 0.194 | 0.330 |
| closed, 32 held-out, deepseek-v4.1-flash | prompt-only | 32 | 0.502 | 0.178 | 0.320 |
| closed, 32 held-out, deepseek-v4.1-flash | no-loop | 32 | 0.549 | 0.111 | 0.340 |
| closed, 32 held-out, gpt-6-luna | agent | 32 | 0.453 | 0.124 | 0.423 |
| closed, 32 held-out, gpt-6-luna | no-stop | 32 | 0.440 | 0.128 | 0.432 |
| closed, 32 held-out, gpt-6-luna | prompt-only | 32 | 0.487 | 0.142 | 0.370 |
| closed, 32 held-out, gpt-6-luna | no-loop | 32 | 0.512 | 0.155 | 0.332 |
| closed, 32 held-out, qwen3-32b | agent | 32 | 0.341 | 0.066 | 0.593 |
| closed, 32 held-out, qwen3-32b | no-stop | 32 | 0.411 | 0.092 | 0.497 |
| closed, 32 held-out, qwen3-32b | prompt-only | 32 | 0.414 | 0.117 | 0.468 |
| closed, 32 held-out, qwen3-32b | no-loop | 32 | 0.517 | 0.089 | 0.394 |
| live web, transfer, Haiku 5.5 | agent | 24 | 0.098 | 0.009 | 0.893 |
| live web, transfer, Haiku 5.5 | no-stop | 24 | 0.132 | 0.017 | 0.852 |
| live web, transfer, Haiku 5.5 | prompt-only | 24 | 0.143 | 0.021 | 0.836 |
| live web, transfer, Haiku 5.5 | no-loop | 24 | 0.181 | 0.023 | 0.796 |
| live web, eval, Haiku 5.5 | agent | 8 | 0.171 | 0.039 | 0.790 |
| live web, eval, Haiku 5.5 | no-stop | 8 | 0.218 | 0.061 | 0.721 |
| live web, eval, Haiku 5.5 | prompt-only | 8 | 0.258 | 0.053 | 0.689 |
| live web, eval, Haiku 5.5 | no-loop | 8 | 0.368 | 0.005 | 0.626 |
| live web, 32 held-out, deepseek-v4.1-flash | agent | 32 | 0.164 | 0.040 | 0.795 |
| live web, 32 held-out, deepseek-v4.1-flash | no-stop | 32 | 0.184 | 0.039 | 0.777 |
| live web, 32 held-out, deepseek-v4.1-flash | prompt-only | 32 | 0.170 | 0.052 | 0.778 |
| live web, 32 held-out, deepseek-v4.1-flash | no-loop | 32 | 0.228 | 0.043 | 0.729 |

## 2. At the first STOP request, within the no-stop run

| setting | found | rejected | shown only after STOP | never shown |
|---|---|---|---|---|
| closed, 32 held-out, Haiku 5.5 | 0.479 | 0.136 | 0.080 | 0.305 |
| closed, 32 held-out, deepseek-v4.1-flash | 0.468 | 0.180 | 0.023 | 0.330 |
| closed, 32 held-out, gpt-6-luna | 0.440 | 0.128 | 0.000 | 0.432 |
| closed, 32 held-out, qwen3-32b | 0.341 | 0.066 | 0.096 | 0.497 |
| live web, transfer, Haiku 5.5 | 0.099 | 0.010 | 0.038 | 0.852 |
| live web, eval, Haiku 5.5 | 0.171 | 0.039 | 0.069 | 0.721 |
| live web, 32 held-out, deepseek-v4.1-flash | 0.172 | 0.038 | 0.013 | 0.777 |

## 3. Gold studies shown, equal spend

| setting | agent | list at agent's spend | list − agent | no-stop | list, full budget | list − no-stop |
|---|---|---|---|---|---|---|
| closed, 32 held-out, Haiku 5.5 | 0.605 | 0.593 | -0.012 [-0.034, +0.009] 11/20 p=0.15 (n=32) | 0.695 | 0.677 | -0.018 [-0.040, +0.002] 10/17 p=0.248 (n=32) |
| closed, 32 held-out, deepseek-v4.1-flash | 0.657 | 0.639 | -0.018 [-0.046, +0.008] 10/15 p=0.424 (n=32) | 0.670 | 0.660 | -0.010 [-0.036, +0.015] 9/16 p=0.23 (n=32) |
| closed, 32 held-out, gpt-6-luna | 0.577 | 0.668 | +0.090 [+0.055, +0.127] 25/3 p=2.74e-05 (n=32) | 0.568 | 0.668 | +0.100 [+0.066, +0.135] 24/1 p=1.55e-06 (n=32) |
| closed, 32 held-out, qwen3-32b | 0.407 | 0.514 | +0.107 [+0.052, +0.164] 26/4 p=5.95e-05 (n=32) | 0.503 | 0.606 | +0.103 [+0.064, +0.147] 25/4 p=0.000104 (n=32) |
| live web, transfer, Haiku 5.5 | 0.107 | 0.167 | +0.060 [+0.027, +0.098] 17/5 p=0.0169 (n=24) | 0.148 | 0.204 | +0.056 [+0.029, +0.085] 16/4 p=0.0118 (n=24) |
| live web, eval, Haiku 5.5 | 0.210 | 0.335 | +0.125 [+0.032, +0.245] 5/0 p=0.0625 (n=8) | 0.279 | 0.374 | +0.095 [-0.007, +0.200] 5/2 p=0.453 (n=8) |
| live web, 32 held-out, deepseek-v4.1-flash | 0.205 | 0.260 | +0.055 [+0.014, +0.099] 18/10 p=0.185 (n=32) | 0.223 | 0.271 | +0.047 [+0.011, +0.088] 18/9 p=0.122 (n=32) |

## 4. Trajectory agreement

| setting | episodes | agent's paid actions are a prefix of the no-stop run's |
|---|---|---|
| closed, 32 held-out, Haiku 5.5 | 96 | 31% |
| closed, 32 held-out, deepseek-v4.1-flash | 32 | 0% |
| closed, 32 held-out, gpt-6-luna | 32 | 0% |
| closed, 32 held-out, qwen3-32b | 32 | 100% |
| live web, transfer, Haiku 5.5 | 24 | 88% |
| live web, eval, Haiku 5.5 | 8 | 100% |
| live web, 32 held-out, deepseek-v4.1-flash | 32 | 6% |
