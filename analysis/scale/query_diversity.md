# Query similarity: agent vs no-loop list (held-out reviews, first 8 searches, B=40)

| setting | measure | reviews | agent | list | agent − list |
|---|---|---|---|---|---|
| Haiku 5.5, closed | exact repeats, share of searches | 32 | 0.000 | 0 | |
| Haiku 5.5, closed | word overlap, as issued | 32 | 0.405 | 0.173 | +0.232 [+0.200, +0.263] 32/0 p=4.66e-10 (n=32) |
| Haiku 5.5, closed | result overlap (BM25 top 10), as issued | 32 | 0.153 | 0.031 | +0.122 [+0.096, +0.151] 32/0 p=4.66e-10 (n=32) |
| Haiku 5.5, closed | distinct papers per query, as issued | 32 | 5.893 | 8.553 | -2.660 [-3.094, -2.253] 0/32 p=4.66e-10 (n=32) |
| Haiku 5.5, closed | word overlap, distinct queries | 32 | 0.405 | 0.173 | +0.232 [+0.200, +0.263] 32/0 p=4.66e-10 (n=32) |
| Haiku 5.5, closed | result overlap (BM25 top 10), distinct queries | 32 | 0.153 | 0.031 | +0.122 [+0.095, +0.151] 32/0 p=4.66e-10 (n=32) |
| Haiku 5.5, closed | distinct papers per query, distinct queries | 32 | 5.893 | 8.553 | -2.660 [-3.098, -2.254] 0/32 p=4.66e-10 (n=32) |
| deepseek-v4.1-flash, closed | exact repeats, share of searches | 32 | 0.074 | 0 | |
| deepseek-v4.1-flash, closed | word overlap, as issued | 32 | 0.532 | 0.245 | +0.287 [+0.249, +0.326] 32/0 p=4.66e-10 (n=32) |
| deepseek-v4.1-flash, closed | result overlap (BM25 top 10), as issued | 32 | 0.224 | 0.046 | +0.177 [+0.142, +0.216] 32/0 p=4.66e-10 (n=32) |
| deepseek-v4.1-flash, closed | distinct papers per query, as issued | 32 | 4.938 | 8.109 | -3.172 [-3.703, -2.652] 0/32 p=4.66e-10 (n=32) |
| deepseek-v4.1-flash, closed | word overlap, distinct queries | 32 | 0.519 | 0.244 | +0.275 [+0.237, +0.314] 32/0 p=4.66e-10 (n=32) |
| deepseek-v4.1-flash, closed | result overlap (BM25 top 10), distinct queries | 32 | 0.203 | 0.046 | +0.157 [+0.126, +0.190] 31/1 p=1.54e-08 (n=32) |
| deepseek-v4.1-flash, closed | distinct papers per query, distinct queries | 32 | 5.081 | 8.130 | -3.049 [-3.570, -2.526] 0/31 p=9.31e-10 (n=32) |
| gpt-6-luna, closed | exact repeats, share of searches | 32 | 0.004 | 0 | |
| gpt-6-luna, closed | word overlap, as issued | 32 | 0.523 | 0.217 | +0.306 [+0.259, +0.353] 32/0 p=4.66e-10 (n=32) |
| gpt-6-luna, closed | result overlap (BM25 top 10), as issued | 32 | 0.223 | 0.046 | +0.177 [+0.143, +0.214] 32/0 p=4.66e-10 (n=32) |
| gpt-6-luna, closed | distinct papers per query, as issued | 32 | 4.863 | 8.156 | -3.293 [-3.746, -2.816] 0/32 p=4.66e-10 (n=32) |
| gpt-6-luna, closed | word overlap, distinct queries | 32 | 0.522 | 0.217 | +0.305 [+0.258, +0.351] 32/0 p=4.66e-10 (n=32) |
| gpt-6-luna, closed | result overlap (BM25 top 10), distinct queries | 32 | 0.220 | 0.046 | +0.175 [+0.141, +0.210] 32/0 p=4.66e-10 (n=32) |
| gpt-6-luna, closed | distinct papers per query, distinct queries | 32 | 4.883 | 8.156 | -3.273 [-3.719, -2.809] 0/32 p=4.66e-10 (n=32) |
| qwen3-32b, closed | exact repeats, share of searches | 32 | 0.544 | 0 | |
| qwen3-32b, closed | word overlap, as issued | 32 | 0.822 | 0.199 | +0.622 [+0.574, +0.670] 32/0 p=4.66e-10 (n=32) |
| qwen3-32b, closed | result overlap (BM25 top 10), as issued | 32 | 0.667 | 0.048 | +0.619 [+0.547, +0.694] 32/0 p=4.66e-10 (n=32) |
| qwen3-32b, closed | distinct papers per query, as issued | 32 | 2.468 | 8.229 | -5.761 [-6.293, -5.213] 0/32 p=4.66e-10 (n=32) |
| qwen3-32b, closed | word overlap, distinct queries | 29 | 0.691 | 0.193 | +0.499 [+0.438, +0.556] 29/0 p=3.73e-09 (n=29) |
| qwen3-32b, closed | result overlap (BM25 top 10), distinct queries | 29 | 0.406 | 0.050 | +0.355 [+0.275, +0.439] 28/1 p=1.12e-07 (n=29) |
| qwen3-32b, closed | distinct papers per query, distinct queries | 29 | 5.168 | 8.795 | -3.627 [-4.285, -2.940] 1/28 p=1.12e-07 (n=29) |
| Sonnet 5.5, closed | exact repeats, share of searches | 32 | 0.000 | 0 | |
| Sonnet 5.5, closed | word overlap, as issued | 32 | 0.255 | 0.167 | +0.088 [+0.068, +0.110] 30/2 p=2.46e-07 (n=32) |
| Sonnet 5.5, closed | result overlap (BM25 top 10), as issued | 32 | 0.056 | 0.032 | +0.024 [+0.015, +0.034] 28/4 p=1.93e-05 (n=32) |
| Sonnet 5.5, closed | distinct papers per query, as issued | 32 | 7.695 | 8.504 | -0.809 [-1.070, -0.559] 4/28 p=1.93e-05 (n=32) |
| Sonnet 5.5, closed | word overlap, distinct queries | 32 | 0.255 | 0.167 | +0.088 [+0.067, +0.110] 30/2 p=2.46e-07 (n=32) |
| Sonnet 5.5, closed | result overlap (BM25 top 10), distinct queries | 32 | 0.056 | 0.032 | +0.024 [+0.015, +0.034] 28/4 p=1.93e-05 (n=32) |
| Sonnet 5.5, closed | distinct papers per query, distinct queries | 32 | 7.695 | 8.504 | -0.809 [-1.070, -0.555] 4/28 p=1.93e-05 (n=32) |
