# Scent Lab — Power BI dashboard (the "eyes" of the agent)

**The one question this dashboard answers:** *How is Scent Lab doing, and which prices need my attention this week?*

The dashboard is descriptive (what happened). The agent adds the prescriptive part (what to do), shown in the last table from `agent_recommendations.csv`.

## The data (star schema)

| Table | Type | One row = |
|---|---|---|
| `fact_sales` | Fact | one perfume sold in one week |
| `fact_competitor_price` | Fact | one perfume at one competitor in one price check |
| `dim_product` | Dimension | one perfume |
| `dim_week` | Dimension | one week |
| `agent_recommendations` | Agent output | one perfume's suggestion this week |

All five are in **`scent_lab_powerbi_data.xlsx`**, one sheet each. The same tables are also saved as CSV files. To rebuild them, run `node powerbi/build_powerbi_data.js`.

**Relationships** (all one-to-many, single direction):
- `dim_product[product_id]` → `fact_sales[product_id]`
- `dim_product[product_id]` → `fact_competitor_price[product_id]`
- `dim_product[product_id]` → `agent_recommendations[product_id]`
- `dim_week[week_start]` → `fact_sales[week_start]`

## Measures (DAX)

```
Revenue = SUM(fact_sales[revenue])
Gross Profit = SUM(fact_sales[gross_profit])
Margin % = DIVIDE([Gross Profit], [Revenue])
Revenue Last 4 Weeks = CALCULATE([Revenue], dim_week[period] = "Last 4 weeks")
Revenue Previous 4 Weeks = CALCULATE([Revenue], dim_week[period] = "Previous 4 weeks")
Revenue Change % = DIVIDE([Revenue Last 4 Weeks] - [Revenue Previous 4 Weeks], [Revenue Previous 4 Weeks])
Suggestions Waiting = CALCULATE(COUNTROWS(agent_recommendations), agent_recommendations[action] <> "keep")
Owner Reviews = CALCULATE(COUNTROWS(agent_recommendations), agent_recommendations[owner_review] = "Yes")
```

## The one page

Title: **How is Scent Lab doing, and which prices need my attention this week?**

1. **4 KPI cards:** Revenue Last 4 Weeks, Revenue Change %, Margin %, Suggestions Waiting.
2. **Line chart:** Revenue by `dim_week[week_start]`. This is the trend over time.
3. **Bar chart:** Revenue by `dim_product[perfume]`, sorted high to low.
4. **Table "Competitor watch":** perfume, competitor, competitor_price, our_price, gap_pct. Filter `check_date` to the latest check.
5. **Table "Agent's suggestions":** perfume, today_price, suggested_price, action, rule, confidence, owner_review.
6. **Slicers:** `dim_product[gender]` and `dim_product[tier]`.

Drill-down example: if revenue falls, click the falling week on the line chart. The bar chart then shows which perfume dropped. After that, check its stock and its competitor gap.

## How to build it (about 15 minutes)

**Power BI Desktop (Windows):**
1. Go to **Get data → Excel**, choose `scent_lab_powerbi_data.xlsx`, tick all 5 tables, then **Load**.
2. In **Model view**, check the 4 relationships above. Drag a line between the columns if one is missing.
3. Go to **Home → New measure** and paste each measure above.
4. Build the page with the visuals listed above.
5. Save it. (Done: built in Power BI on the web, report "Scent Lab Dashboard" on model "Scent Lab Model". Picture of the page: `powerbi/dashboard.png`.)

![Scent Lab dashboard](dashboard.png)

**No Windows? Use Power BI on the web** at app.powerbi.com, signed in with your university Microsoft account:
1. Go to **My workspace → New → Upload a file** and upload `scent_lab_powerbi_data.xlsx`.
2. Open the semantic model, then **Open data model**. Check the relationships and add the measures.
3. **Create report**, then build the same page and save it.
