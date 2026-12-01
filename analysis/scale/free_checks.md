# Reviewer checks from logged runs (no API spend)

## 1. Agent vs no-loop at equal spend

No-loop cut at each agent run's own spend (its trace at budget s equals a no-loop run at budget s).

| setting | arm | reviews | arm recall | arm spend | no-loop recall at that spend | no-loop recall at B | arm − no-loop@spend (recall) | arm − no-loop@spend (F1) |
|---|---|---|---|---|---|---|---|---|
| Haiku 5.5, closed, all 72 | agent | 72 | 0.488 | 30.0 | 0.522 | 0.581 | -0.034 [-0.058, -0.010] 24/47 p=0.00855 (n=72) | +0.056 [+0.041, +0.071] 60/12 p=8.06e-09 (n=72) |
| Haiku 5.5, closed, all 72 | prompt-only | 72 | 0.568 | 39.4 | 0.579 | 0.581 | -0.011 [-0.036, +0.014] 32/40 p=0.41 (n=72) | +0.060 [+0.047, +0.075] 66/6 p=7.26e-14 (n=72) |
| deepseek-v4.1-flash, closed, all 72 | agent | 72 | 0.488 | 36.1 | 0.500 | 0.518 | -0.012 [-0.046, +0.021] 26/39 p=0.136 (n=72) | +0.055 [+0.033, +0.078] 53/19 p=7.56e-05 (n=72) |
| deepseek-v4.1-flash, closed, all 72 | prompt-only | 72 | 0.524 | 39.5 | 0.517 | 0.518 | +0.007 [-0.027, +0.040] 29/35 p=0.532 (n=72) | +0.059 [+0.040, +0.077] 56/16 p=2.4e-06 (n=72) |
| gpt-6-luna, closed, all 72 | agent | 72 | 0.438 | 39.2 | 0.476 | 0.483 | -0.039 [-0.064, -0.015] 21/46 p=0.00307 (n=72) | +0.014 [-0.002, +0.030] 44/28 p=0.0764 (n=72) |
| gpt-6-luna, closed, all 72 | prompt-only | 72 | 0.472 | 40.0 | 0.483 | 0.483 | -0.010 [-0.030, +0.009] 28/38 p=0.268 (n=72) | +0.009 [-0.004, +0.022] 38/33 p=0.635 (n=72) |
| qwen3-32b, closed, all 72 | agent | 72 | 0.269 | 26.1 | 0.378 | 0.475 | -0.108 [-0.138, -0.079] 9/59 p=3.91e-10 (n=72) | -0.017 [-0.037, +0.003] 30/41 p=0.235 (n=72) |
| qwen3-32b, closed, all 72 | prompt-only | 72 | 0.374 | 38.2 | 0.471 | 0.475 | -0.097 [-0.123, -0.071] 13/55 p=2.75e-07 (n=72) | -0.002 [-0.019, +0.015] 35/37 p=0.906 (n=72) |
| Haiku, live web, transfer | agent | 24 | 0.098 | 26.0 | 0.149 | 0.181 | -0.051 [-0.084, -0.023] 3/15 p=0.00754 (n=24) | -0.011 [-0.035, +0.015] 11/13 p=0.839 (n=24) |
| Haiku, live web, transfer | prompt-only | 24 | 0.143 | 39.4 | 0.181 | 0.181 | -0.038 [-0.066, -0.013] 5/13 p=0.0963 (n=24) | +0.003 [-0.013, +0.019] 12/12 p=1 (n=24) |
| Haiku, live web, eval | agent | 8 | 0.171 | 21.2 | 0.331 | 0.368 | -0.160 [-0.269, -0.079] 0/8 p=0.00781 (n=8) | -0.053 [-0.125, +0.026] 2/6 p=0.289 (n=8) |
| Haiku, live web, eval | prompt-only | 8 | 0.258 | 39.2 | 0.368 | 0.368 | -0.110 [-0.174, -0.054] 0/7 p=0.0156 (n=8) | +0.008 [-0.063, +0.079] 4/4 p=1 (n=8) |
| Sonnet, live web, eval | agent | 8 | 0.324 | 36.6 | 0.343 | 0.351 | -0.019 [-0.085, +0.061] 3/5 p=0.727 (n=8) | +0.105 [+0.040, +0.174] 7/1 p=0.0703 (n=8) |

## 2. Frozen rule (f=0.5, k=3) on conditions it was not tuned on

Applied offline to full-budget no-stop traces (single runs, T=0).

| condition | reviews | full-budget recall | rule recall | kept | full spend | rule spend | own-stop recall | own-stop spend | rule − own stop (recall) | rule − full (recall) |
|---|---|---|---|---|---|---|---|---|---|---|
| Haiku closed transfer B=20 | 24 | 0.399 | 0.399 | 100% | 19.9 | 19.6 | 0.370 | 16.5 | +0.030 [+0.015, +0.047] 15/0 p=6.1e-05 (n=24) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=24) |
| Haiku closed eval B=20 | 8 | 0.538 | 0.538 | 100% | 20.0 | 20.0 | 0.432 | 14.1 | +0.106 [+0.007, +0.244] 4/0 p=0.125 (n=8) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=8) |
| Qwen3-1.7B GRPO transfer B=20 | 24 | 0.384 | 0.384 | 100% | 20.0 | 20.0 | 0.378 | 19.0 | +0.005 [+0.002, +0.010] 8/0 p=0.00781 (n=24) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=24) |
| Qwen3-1.7B GRPO eval B=20 | 8 | 0.429 | 0.429 | 100% | 20.0 | 20.0 | 0.420 | 18.9 | +0.009 [+0.000, +0.018] 3/0 p=0.25 (n=8) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=8) |
| Haiku closed transfer B=40 | 24 | 0.527 | 0.519 | 98% | 39.8 | 37.2 | 0.477 | 30.0 | +0.042 [+0.022, +0.069] 17/1 p=0.000145 (n=24) | -0.008 [-0.019, +0.000] 0/3 p=0.25 (n=24) |
| Haiku closed eval B=40 | 8 | 0.639 | 0.639 | 100% | 39.8 | 34.5 | 0.626 | 32.2 | +0.013 [+0.003, +0.026] 3/0 p=0.25 (n=8) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=8) |
| Qwen3-1.7B GRPO transfer B=40 | 24 | 0.488 | 0.488 | 100% | 40.0 | 39.6 | 0.483 | 38.5 | +0.005 [+0.002, +0.008] 8/0 p=0.00781 (n=24) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=24) |
| Qwen3-1.7B GRPO eval B=40 | 8 | 0.476 | 0.476 | 100% | 40.0 | 37.5 | 0.467 | 37.9 | +0.009 [+0.002, +0.018] 3/0 p=0.25 (n=8) | +0.000 [+0.000, +0.000] 0/0 p=1 (n=8) |
| Haiku live web transfer B=40 | 24 | 0.132 | 0.121 | 92% | 39.9 | 33.5 | 0.098 | 26.0 | +0.023 [+0.013, +0.035] 13/0 p=0.000244 (n=24) | -0.011 [-0.020, -0.003] 0/6 p=0.0312 (n=24) |
| Haiku live web eval B=40 | 8 | 0.218 | 0.175 | 80% | 39.8 | 28.5 | 0.171 | 21.2 | +0.004 [+0.000, +0.010] 2/0 p=0.5 (n=8) | -0.043 [-0.096, -0.003] 0/3 p=0.25 (n=8) |

## 3. LLM cost per episode (USD), held-out 32 reviews

| model | agent $ | prompt-only $ | no-loop $ | agent recall/$ | prompt-only recall/$ | no-loop recall/$ |
|---|---|---|---|---|---|---|
| Haiku 5.5 | 0.0080 | 0.0121 | 0.0045 | 59 | 46 | 135 |
| deepseek-v4.1-flash | 0.0080 | 0.0088 | 0.0035 | 59 | 57 | 156 |
| gpt-6-luna | 0.0101 | 0.0106 | 0.0079 | 45 | 46 | 65 |
| qwen3-32b | 0.0048 | 0.0089 | 0.0039 | 71 | 47 | 132 |

Cache-priced turns: 21077; estimated from characters: 0.

## 4. Holm correction over 61 secondary sign tests

| test | mean diff | up/down | n | p | Holm p | significant at .05 after Holm |
|---|---|---|---|---|---|---|
| equal spend: Haiku 5.5 agent − no-loop@spend, recall | -0.034 | 24/47 | 72 | 0.00855 | 0.234 | no |
| equal spend: Haiku 5.5 agent − no-loop@spend, F1 | +0.056 | 60/12 | 72 | 8.06e-09 | 4.35e-07 | yes |
| equal spend: Haiku 5.5 prompt-only − no-loop@spend, recall | -0.011 | 32/40 | 72 | 0.41 | 1 | no |
| equal spend: Haiku 5.5 prompt-only − no-loop@spend, F1 | +0.060 | 66/6 | 72 | 7.26e-14 | 4.28e-12 | yes |
| equal spend: deepseek-v4.1-flash agent − no-loop@spend, recall | -0.012 | 26/39 | 72 | 0.136 | 1 | no |
| equal spend: deepseek-v4.1-flash agent − no-loop@spend, F1 | +0.055 | 53/19 | 72 | 7.56e-05 | 0.00325 | yes |
| equal spend: deepseek-v4.1-flash prompt-only − no-loop@spend, recall | +0.007 | 29/35 | 72 | 0.532 | 1 | no |
| equal spend: deepseek-v4.1-flash prompt-only − no-loop@spend, F1 | +0.059 | 56/16 | 72 | 2.4e-06 | 0.00012 | yes |
| equal spend: gpt-6-luna agent − no-loop@spend, recall | -0.039 | 21/46 | 72 | 0.00307 | 0.104 | no |
| equal spend: gpt-6-luna agent − no-loop@spend, F1 | +0.014 | 44/28 | 72 | 0.0764 | 1 | no |
| equal spend: gpt-6-luna prompt-only − no-loop@spend, recall | -0.010 | 28/38 | 72 | 0.268 | 1 | no |
| equal spend: gpt-6-luna prompt-only − no-loop@spend, F1 | +0.009 | 38/33 | 72 | 0.635 | 1 | no |
| equal spend: qwen3-32b agent − no-loop@spend, recall | -0.108 | 9/59 | 72 | 3.91e-10 | 2.15e-08 | yes |
| equal spend: qwen3-32b agent − no-loop@spend, F1 | -0.017 | 30/41 | 72 | 0.235 | 1 | no |
| equal spend: qwen3-32b prompt-only − no-loop@spend, recall | -0.097 | 13/55 | 72 | 2.75e-07 | 1.4e-05 | yes |
| equal spend: qwen3-32b prompt-only − no-loop@spend, F1 | -0.002 | 35/37 | 72 | 0.906 | 1 | no |
| equal spend: Haiku, live web, transfer agent − no-loop@spend, recall | -0.051 | 3/15 | 24 | 0.00754 | 0.234 | no |
| equal spend: Haiku, live web, transfer prompt-only − no-loop@spend, recall | -0.038 | 5/13 | 24 | 0.0963 | 1 | no |
| equal spend: Haiku, live web, eval agent − no-loop@spend, recall | -0.160 | 0/8 | 8 | 0.00781 | 0.234 | no |
| equal spend: Haiku, live web, eval prompt-only − no-loop@spend, recall | -0.110 | 0/7 | 8 | 0.0156 | 0.406 | no |
| equal spend: Sonnet, live web, eval agent − no-loop@spend, recall | -0.019 | 3/5 | 8 | 0.727 | 1 | no |
| rule − own stop: Haiku closed transfer B=20 | +0.030 | 15/0 | 24 | 6.1e-05 | 0.00281 | yes |
| rule − own stop: Haiku closed eval B=20 | +0.106 | 4/0 | 8 | 0.125 | 1 | no |
| rule − own stop: Qwen3-1.7B GRPO transfer B=20 | +0.005 | 8/0 | 24 | 0.00781 | 0.234 | no |
| rule − own stop: Qwen3-1.7B GRPO eval B=20 | +0.009 | 3/0 | 8 | 0.25 | 1 | no |
| rule − own stop: Haiku closed transfer B=40 | +0.042 | 17/1 | 24 | 0.000145 | 0.00609 | yes |
| rule − own stop: Haiku closed eval B=40 | +0.013 | 3/0 | 8 | 0.25 | 1 | no |
| rule − own stop: Qwen3-1.7B GRPO transfer B=40 | +0.005 | 8/0 | 24 | 0.00781 | 0.234 | no |
| rule − own stop: Qwen3-1.7B GRPO eval B=40 | +0.009 | 3/0 | 8 | 0.25 | 1 | no |
| rule − own stop: Haiku live web transfer B=40 | +0.023 | 13/0 | 24 | 0.000244 | 0.00977 | yes |
| rule − own stop: Haiku live web eval B=40 | +0.004 | 2/0 | 8 | 0.5 | 1 | no |
| prompt − agent recall: Haiku 5.5 (72) | +0.079 | 61/6 | 72 | 1.49e-12 | 8.52e-11 | yes |
| prompt − no-loop recall: Haiku 5.5 (72) | -0.013 | 31/40 | 72 | 0.342 | 1 | no |
| prompt − no-loop F1: Haiku 5.5 (72) | +0.060 | 66/6 | 72 | 7.26e-14 | 4.28e-12 | yes |
| continue past STOP recall: Haiku 5.5 (72) | +0.051 | 60/0 | 72 | 1.73e-18 | 1.06e-16 | yes |
| rule − own stop (B=40 held-out): Haiku 5.5 | +0.076 | 26/3 | 32 | 1.52e-05 | 0.000731 | yes |
| prompt − agent recall: deepseek-v4.1-flash (72) | +0.036 | 45/18 | 72 | 0.000898 | 0.0334 | yes |
| prompt − no-loop recall: deepseek-v4.1-flash (72) | +0.006 | 29/35 | 72 | 0.532 | 1 | no |
| prompt − no-loop F1: deepseek-v4.1-flash (72) | +0.059 | 56/16 | 72 | 2.4e-06 | 0.00012 | yes |
| continue past STOP recall: deepseek-v4.1-flash (72) | +0.016 | 34/0 | 72 | 1.16e-10 | 6.52e-09 | yes |
| rule − own stop (B=40 held-out): deepseek-v4.1-flash | +0.009 | 16/12 | 32 | 0.572 | 1 | no |
| prompt − agent recall: gpt-6-luna (72) | +0.035 | 45/16 | 72 | 0.000264 | 0.0103 | yes |
| prompt − no-loop recall: gpt-6-luna (72) | -0.010 | 28/38 | 72 | 0.268 | 1 | no |
| prompt − no-loop F1: gpt-6-luna (72) | +0.009 | 38/33 | 72 | 0.635 | 1 | no |
| continue past STOP recall: gpt-6-luna (72) | +0.004 | 2/0 | 72 | 0.5 | 1 | no |
| rule − own stop (B=40 held-out): gpt-6-luna | +0.011 | 18/12 | 32 | 0.362 | 1 | no |
| prompt − agent recall: qwen3-32b (72) | +0.105 | 57/11 | 72 | 1.28e-08 | 6.76e-07 | yes |
| prompt − no-loop recall: qwen3-32b (72) | -0.100 | 11/57 | 72 | 1.28e-08 | 6.76e-07 | yes |
| prompt − no-loop F1: qwen3-32b (72) | -0.000 | 35/37 | 72 | 0.906 | 1 | no |
| continue past STOP recall: qwen3-32b (72) | +0.077 | 54/0 | 72 | 1.11e-16 | 6.66e-15 | yes |
| rule − own stop (B=40 held-out): qwen3-32b | +0.070 | 23/6 | 32 | 0.00232 | 0.0834 | no |
| wording 2 − agent recall: Haiku 5.5 (32) | +0.073 | 25/6 | 32 | 0.000878 | 0.0334 | yes |
| wording 2 − agent recall: deepseek-v4.1-flash (32) | +0.059 | 22/3 | 32 | 0.000157 | 0.00642 | yes |
| wording 2 − agent recall: gpt-6-luna (32) | +0.038 | 19/4 | 32 | 0.0026 | 0.091 | no |
| wording 2 − agent recall: qwen3-32b (32) | +0.092 | 20/5 | 32 | 0.00408 | 0.135 | no |
| Haiku transfer T07: no-stop − agent recall | +0.062 | 21/2 | 24 | 6.6e-05 | 0.00297 | yes |
| Haiku transfer T07: prompt − agent recall | +0.082 | 21/2 | 24 | 6.6e-05 | 0.00297 | yes |
| Haiku transfer T07: prompt − no-stop recall | +0.021 | 15/5 | 24 | 0.0414 | 1 | no |
| Haiku transfer T07: no-stop − no-loop F1 | +0.057 | 22/2 | 24 | 3.59e-05 | 0.00169 | yes |
| Haiku, live web, transfer: prompt − agent recall | +0.045 | 17/4 | 24 | 0.0072 | 0.23 | no |
| Haiku, live web, eval: prompt − agent recall | +0.088 | 5/2 | 8 | 0.453 | 1 | no |
