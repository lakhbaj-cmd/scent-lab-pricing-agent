# Scent Lab Pricing Agent — User Guide

## What the agent does for you
Every week the agent checks competitor prices, reads your sales, stock and costs, and suggests a price or offer for each of your 16 perfumes, with the reason. **You only approve or reject.** Nothing changes in the store until you approve.

Website: https://lakhbaj-cmd.github.io/scent-lab-pricing-agent/

## Your weekly routine (about 5 minutes)
1. **Read the weekly briefing.** Every Sunday at 7:00 the agent writes a short report: revenue, low stock, slow movers and competitor changes. You'll find it on the **Weekly briefing** tab, or in `reports/latest.md`.
2. **Open the Agent tab.** The agent has already checked competitor prices and reviewed every perfume.
3. **Approve or reject each suggestion.** Read the reason first. If a suggestion has no warnings, you can use **Approve all without warnings**.
4. **Check the store.** Click **Open the store**. The prices you approved are now live.
5. **Ask what-if questions when you need to.** Use the **What-if** tab on the website, or the Excel model `models/scent_lab_whatif_model.xlsx`. Both give the same answers.

Saw a new competitor price yourself? Type it in **Products → Update a competitor price**, and the agent runs again by itself.

## How to read a suggestion
| Label | What it means | What you do |
|---|---|---|
| Raise | Cost went up, or stock is low and sales are rising | Approve if you can't restock soon |
| Lower | A competitor is cheaper | Check the competitor price is still real |
| Offer | Not selling (more than 60 days of stock) | Approve to clear stock |
| Keep | No change needed | Nothing |
| Check data | The data doesn't make sense | Fix the data first |
| Owner review | Change bigger than 15% | Read the reasoning carefully |
| Confidence High / Medium / Low | 3 / 1–2 / no competitor prices | Be careful when Low |

## When not to trust me
- **Old competitor prices.** I only know the last price check, and a sale can end tomorrow.
- **Different bottle sizes.** Competitor prices are each site's starting price, so the size may differ from ours.
- **Simulated data.** Sales, stock and costs here are simulated, not from a real shop.
- **Forecast guesses.** I assume +1% price = −1.2% sales, and that being dearer than the cheapest site loses sales.
- **Things I don't know.** Brand rules, supplier deals, events, customer complaints.
- **Big changes.** If I say "Owner review" or confidence is Low, check it yourself.

I never change a price by myself. You always decide.

## Owner feedback form
After one week of use, give each point a score from 1 (bad) to 5 (great).

| Question | Score (1–5) | Comment |
|---|---|---|
| The suggestions made sense for my shop | | |
| The reasons were clear | | |
| It saved me time compared with checking prices by hand | | |
| I trusted the numbers it used | | |
| The what-if answers helped me plan | | |
| The weekly briefing was useful | | |
| The website was easy to use | | |

1. Which suggestion did you reject, and why?
2. Is there a rule you use that the agent is missing?
3. What would make you use this every week?
