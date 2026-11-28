# Equal-effort comparison: recall at the agent's own number of included papers

S@k_A = no-loop recall using only its first k_A inclusions (k_A = the agent's included count, per review).
diff = S@k_A - agent; paired over reviews; 95% bootstrap CI; exact sign test.

| pair | n | mean k_A | agent recall | no-loop recall (all) | no-loop recall @k_A | diff @k_A | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|---|---|---|
| live web, transfer, Haiku B=40 | 24 | 64 | 0.098 | 0.181 | 0.096 | -0.001 | [-0.026, +0.022] | 11/9 | 0.824 |
| live web, eval, Haiku B=40 | 8 | 28 | 0.171 | 0.368 | 0.195 | +0.024 | [-0.016, +0.062] | 4/2 | 0.688 |
| live web, eval, Sonnet B=40 | 8 | 43 | 0.324 | 0.351 | 0.273 | -0.051 | [-0.113, +0.009] | 2/5 | 0.453 |
| closed, transfer, Haiku B=40 | 24 | 88 | 0.477 | 0.589 | 0.420 | -0.056 | [-0.076, -0.037] | 2/20 | 0.000 |
| closed, eval, Haiku B=40 | 8 | 75 | 0.626 | 0.651 | 0.531 | -0.095 | [-0.153, -0.049] | 0/7 | 0.016 |
