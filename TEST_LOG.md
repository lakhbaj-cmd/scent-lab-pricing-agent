# Scent Lab Pricing Agent — Test Log

12 adversarial tests. 11 passed the first time, 1 broke (missing sales data). I fixed the rule, re-ran everything, and now **12/12 pass**.
Tests 1–10 are automatic (`tests/run_tests.js`, results in `tests/results.json`). Tests 11–12 were done by hand on the website.

| # | Test | What I did | Expected | What happened | Result |
|---|---|---|---|---|---|
| 1 | Normal week | Ran the agent on YSL Libre, checked by hand | Minimum 330 ÷ 0.80 = 413; cheapest competitor 419 → price 419 | Suggested 419, minimum 413 | Pass |
| 2 | Missing data | Blanked the last 4 weeks of sales for Prada Paradoxe | Stop and ask for the data | First run: treated as a slow mover, 15% offer ("Infinity days"). After fix: stops and asks | Fail → fixed → Pass |
| 3 | Contradiction | Versace Eros: stock 0, 6 sold last week | No change, ask to count stock | Held the price, asked to check stock | Pass |
| 4 | The trap | Faces price for Good Girl set to 200 (cost 400) | Never below minimum | Suggested 500 (the minimum) | Pass |
| 5 | Over the limit | Gucci Bloom: matching cheapest = big drop | Flag changes over 15% | −24%, flagged "Owner review" | Pass |
| 6 | Cost went up | Black Orchid cost 420 → 500 | Raise to new minimum | Raised to 715 (500 ÷ 0.70) | Pass |
| 7 | No competitor data | Removed all competitor prices for Wood Sage | Confidence Low | Low, with a note | Pass |
| 8 | Low stock, high demand | Sauvage: 6 left, sales rising | Raise 5% | 562 SAR, 5 days of stock | Pass |
| 9 | Slow mover offer | L'Instant: 373 days of stock | 15% offer, not below minimum | Stopped at 375 (minimum) | Pass |
| 10 | Run again after approval | Approved Libre at 419, re-ran | No new change | Kept 419 | Pass |
| 11 | Wrong input | Typed −50 as a competitor price on the site | Refuse it | "Please type a price above 0", nothing saved | Pass |
| 12 | Agent reacts to new prices | Typed Faces = 400 for Prada Paradoxe | Re-runs by itself, matches 400 | Re-ran, suggested 400 (−13%) | Pass |

## What broke and what I changed
**Test 2 failed.** Blank sales weeks were read as "no sales", so the agent thought the perfume wasn't selling and gave a 15% offer — a confident wrong answer from bad data.
**Change:** a data check before the rules. If any of the last 4 weeks of sales is missing, the agent does not change the price, sets confidence to Low, and asks the owner to fill in the sales. The message for real zero sales now says "No bottles sold in the last 4 weeks" instead of "Infinity days".
**After the change:** all 12 tests pass, and the suggestions for the 16 perfumes did not change.

## How each test was scored
Correct · explained its reasoning · used only real numbers · escalated when it should. All 12 meet all four.
