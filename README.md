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

## Project checklist → where the evidence is
| Step | Evidence in this folder |
|---|---|
| 1. Pick the decision | `decision_brief.md` |
| 2. Prepare the data | `data/` (one clean CSV per subject), `data/data_dictionary.md` (grain + columns), `price_checks.json`, Power BI: `powerbi/` (star-schema data, `POWERBI_GUIDE.md`, dashboard picture `powerbi/dashboard.png`; the live report "Scent Lab Dashboard" is in the owner's Power BI workspace). Synthetic data declared below |
| 3. Write the rules | `SKILL.md` (role, inputs, decision logic in numbers, output format, escalation) |
| 4. Build the agent | the website (`index.html`, `app.js`, `agent.js`): recommendation, reasoning, numbers used, confidence, what to check |
| 5. Add what-if | `models/scent_lab_whatif_model.xlsx` (Inputs, Data, Calculations, Outputs sheets + saved Scenarios + Goal Seek), the same what-if live on the website's What-if tab |
| 6. Automate | Level 1: `.github/workflows/weekly-briefing.yml` writes `reports/` every Sunday 07:00. Level 2: every price waits for owner approval on the website |
| 7. Test and hand over | `TEST_LOG.md` (12 tests), `tests/`, `user_guide.md` (incl. "When not to trust me" and the owner feedback form) |

## Other files
| File | What it is |
|---|---|
| `store.html` | The Scent Lab store (approved prices go live here) |
| `data.js`, `build_data.py` | The data the website reads, and the script that builds it (ETL) |
| `models/build_whatif_model.py`, `models/saved_scenarios.json` | Builds the Excel model; the saved scenario answers |
| `powerbi/build_powerbi_data.js` | Builds the Power BI tables |
| `scripts/weekly-briefing.js`, `reports/` | The weekly briefing and its reports |

## Data
Sales, stock and costs are **simulated**. Competitor prices are real listed prices from Golden Scent, Faces and Sephora (Saudi Arabia), checked on 19 Nov and 28 Nov 2026. Bottle sizes may differ between sites.

## Limits
- **Live price scraping:** not built. Competitor prices are checked on the sites and saved as dated checks in `price_checks.json`; the agent reads the latest check each time it runs.
- **Level 3 (acting without approval):** not used. Every price change needs the owner's approval.

Not affiliated with any brand or retailer.
