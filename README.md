# Scent Lab — Pricing Decision Agent

A BAIS 400 (Decision Support Systems) project. Scent Lab is a **fictional** perfume shop. The agent recommends the selling price, or an offer, for 16 perfumes each week. The owner approves every change.

**Live demo:** open the GitHub Pages link of this repository.

## What the agent does (Simon's four phases)
1. **Sense:** reads sales, stock, costs and competitor prices.
2. **Options:** lists the realistic prices (keep, match the competitor, minimum price, +5%, 10% or 15% offer) with expected 4-week profit for each.
3. **Recommend:** applies the pricing rules in order and explains why.
4. **Act:** drafts the new price. Nothing changes until the owner clicks **Approve**.

## Pricing rules
- First, a data check: if sales weeks are missing or the data contradicts itself, do nothing and ask the owner.
1. Protect the margin: if the cost went up and the price is below the minimum, raise to the minimum.
2. High demand, low stock: under 14 days of stock and sales steady or rising → raise 5%.
3. Slow mover: over 60 days of stock → 10% offer; over 90 days → 15% offer (never below the minimum).
4. Competitor is cheaper: match the cheapest competitor without going below the minimum.
5. Otherwise keep the price.

Minimum price = cost ÷ (1 − minimum margin). Minimum margin: 20% mid-range, 30% luxury. Changes over 15% are flagged for owner review.

## Files
| File | What it is |
|---|---|
| `SKILL.md` | The skill file: role, inputs, rules, output format, escalation |
| `decision_brief.md` | The decision brief |
| `TEST_LOG.md` | 12 adversarial tests, what broke, what changed |
| `index.html`, `style.css`, `app.js` | The website (interface) |
| `store.html` | The Scent Lab store (approved prices go live here) |
| `price_checks.json` | Competitor price checks (19 Nov, 28 Nov 2026) |
| `tests/` | Automatic tests and results |
| `agent.js` | The rules and models (knowledge + model base) |
| `data.js` | The data the website reads (made by `build_data.py`) |
| `data/` | Clean CSV files and `data_dictionary.md` (data package) |
| `build_data.py` | Builds the data files (ETL step) |
| `scripts/weekly-briefing.js` | Writes the weekly report |
| `.github/workflows/weekly-briefing.yml` | Runs the report every Sunday 07:00 Saudi time |
| `reports/` | The weekly reports |

## Data
Sales, stock and costs are **simulated**. Competitor prices are real listed prices from Golden Scent, Faces and Sephora (Saudi Arabia), checked on 19 Nov and 28 Nov 2026. Bottle sizes may differ between sites.

## NOT BUILT
- **Power BI dashboard:** not built. The website's Dashboard tab is the BI view (KPIs, weekly revenue trend, items needing attention).
- **Excel what-if model:** not built. The what-if, scenarios and goal seek are built in JavaScript inside `agent.js` (inputs → calculations → outputs) and run on the website.
- **Live price scraping:** not built. Competitor prices are checked on the sites and saved as dated checks in `price_checks.json`; the agent reads the latest check each time it runs.

Not affiliated with any brand or retailer.
