# Report number check (2026-12-08)

`scripts/check_report_numbers.py docs/final/report/main.tex`, then a lookup by hand of everything it could not place.

| test | found on one table line | chance rate for random groups |
|---|---|---|
| estimate with its 95% CI | 24/24 | 0% |
| sentence pairs | 187/216 | 10% |
| report table rows | 10/25 | (rows that combine several tables; checked by hand) |

Checked by hand: the remaining pairs and lone numbers (ranges across models, values derived in the text, model
names such as "5.5"), Tables 4 and 5, the TAR averages, the rule's 95-99% and 0.9-9.9 calls, CLEF, cost and the
recall-estimator error. All matched their source except three, now corrected in the report:
- memory probe: the largest change in recall is .021 (`analysis/robust/robustness.md`), not "no more than .02";
- honoured stops per no-stop episode range from 0 to 0.25 by setting (`analysis/webfp/stopping_ablation.md`), not "on average 0.2";
- CLEF recall .63-.75 holds for every arm except Qwen3-32B's agent (.425).
The CLEF abstract shares (66% of candidates, 71% of gold) come from the build log of job 2041190, recorded in PICKUP.md, not a table.
