# Scent Lab Pricing Agent — Decision Brief

## The business
Scent Lab is a small perfume shop in Saudi Arabia that sells 16 well-known perfumes (6 women, 5 men, 5 unisex). It is a **fictional** shop made for this project; the owner is me. It competes online with Golden Scent, Faces and Sephora, which sell the same bottles.

## The decision
**What price, or offer, should each perfume have this week?**
- **Who decides:** the shop owner.
- **How often:** every week, on Sunday.
- **How it is done today:** the owner checks competitor websites by hand and decides from memory. This is slow, and it is easy to miss a competitor sale or a cost increase, or to give an offer that breaks the margin.

## Decision variables and principle of choice
- **Variables:** the selling price of each perfume; the offer % on slow movers (10% or 15%).
- **Principle of choice:** stay competitive with Golden Scent, Faces and Sephora, while never going below the minimum margin of 20% (mid-range) and 30% (luxury).

## Decision type
**Semistructured.** There are clear rules (margin, stock, competitor prices), but some cases need judgement, like a competitor sale that may end soon or a very big price drop. So the agent recommends and the owner approves.
- **Level 1 (Report):** every Sunday at 07:00 a scheduled job writes a weekly briefing. It changes nothing.
- **Level 2 (Recommend):** the agent suggests a price for each perfume with the reason; the owner clicks Approve or Reject.

## Decision rules (checked in order)
0. **Data check:** missing sales weeks, or stock 0 with sales recorded → no change, ask the owner.
1. **Protect the margin:** cost went up and price is below the minimum → raise to the minimum.
2. **High demand, low stock:** under 14 days of stock and sales steady or rising → raise 5%.
3. **Slow mover:** over 60 days of stock → 10% offer; over 90 days → 15%. Never below the minimum.
4. **Competitor is cheaper:** match the cheapest, never below the minimum.
5. **Otherwise:** keep the price.

Minimum price = Cost ÷ (1 − Minimum margin). Example: Sauvage costs 400 SAR → 400 ÷ 0.80 = 500 SAR.

## Guardrails
- Never below the minimum price. Never change a price without approval.
- Any change over 15% is flagged "Owner review".
- Data contradicts itself or is missing → stop and ask, don't guess.
- If a change lowers expected profit, the agent says so.
- Every approval and rejection is saved in the decision log.

## Data sources
Sales, stock and costs are **simulated** (Scent Lab is not a real shop). Competitor prices are **real**, checked on 19 Nov and 28 Nov 2026 (the starting price each site lists, so bottle sizes may differ).

| File | Holds | One row = | Real / simulated |
|---|---|---|---|
| products.csv | name, brand, tier, price, stock | one perfume | Simulated |
| sales_weekly.csv | bottles sold per week, 8 weeks | one perfume in one week | Simulated |
| costs.csv | supplier cost now and before | one perfume | Simulated |
| competitor_prices.csv / price_checks.json | Golden Scent, Faces, Sephora prices | one perfume at one competitor (per check) | Real |

## What-if questions
| Question | Type | Example |
|---|---|---|
| A competitor drops its prices | What-if | Golden Scent −10% |
| Supplier costs go up | What-if | +15% |
| Demand rises for a season | Scenario | Ramadan +40%, Eid +50%, National Day +30% |
| I change my minimum margin | What-if | Mid-range 20% → 15% |
| What price reaches a profit target? | Goal seek | 4-week profit target for one perfume |

Every answer shows worst (demand −20%), most likely, and best (+20%) case.

The what-if model is in `models/scent_lab_whatif_model.xlsx` (Inputs → Data → Calculations → Outputs, plus saved Scenarios and Goal Seek). The same what-if runs live on the website's What-if tab, with the same numbers.

Website: https://lakhbaj-cmd.github.io/scent-lab-pricing-agent/
