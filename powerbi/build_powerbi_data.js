// Builds the star-schema CSV files for the Power BI dashboard. Run: node powerbi/build_powerbi_data.js
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const D = new Function(fs.readFileSync(path.join(root, "data.js"), "utf8") + ";return SCENT_DATA")();
const A = require(path.join(root, "agent.js"));
const checks = JSON.parse(fs.readFileSync(path.join(root, "price_checks.json"), "utf8")).checks;
const latest = checks[checks.length - 1];
const csv = (file, rows) => {
  const cols = Object.keys(rows[0]);
  const esc = v => (v == null ? "" : /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : v);
  fs.writeFileSync(path.join(__dirname, file), [cols.join(","), ...rows.map(r => cols.map(c => esc(r[c])).join(","))].join("\n") + "\n");
};

// Dimension: products
csv("dim_product.csv", D.products.map(p => ({ product_id: p.id, perfume: p.name, brand: p.brand, gender: p.gender, tier: p.tier, current_price: p.price, stock_on_hand: p.stock, unit_cost: p.cost })));

// Dimension: weeks
csv("dim_week.csv", D.weeks.map((w, i) => ({ week_start: w, week_number: i + 1, period: i >= 4 ? "Last 4 weeks" : "Previous 4 weeks" })));

// Fact: weekly sales (grain = one perfume in one week)
const sales = [];
D.products.forEach(p => p.sales.forEach((u, i) => sales.push({ week_start: D.weeks[i], product_id: p.id, units_sold: u, unit_price: p.price, revenue: u * p.price, unit_cost: p.cost, gross_profit: u * (p.price - p.cost) })));
csv("fact_sales.csv", sales);

// Fact: competitor prices (grain = one perfume at one competitor in one price check)
const comp = [];
checks.forEach(c => D.products.forEach(p => ["Golden Scent", "Faces", "Sephora"].forEach(k => {
  const v = c.prices[p.id][k];
  comp.push({ check_date: c.date, product_id: p.id, competitor: k, competitor_price: v, our_price: p.price, gap_pct: v == null ? null : Math.round((p.price - v) / v * 1000) / 10 });
})));
csv("fact_competitor_price.csv", comp);

// Agent output (the prescriptive layer shown on the dashboard)
const P = D.products.map(p => Object.assign({}, p, { basePrice: p.price, compRef: p.comp, comp: Object.assign({}, p.comp, latest.prices[p.id]) }));
csv("agent_recommendations.csv", A.runAgent(P).map(r => ({ product_id: r.id, today_price: r.oldPrice, suggested_price: r.newPrice, change_pct: r.change, action: r.dataIssue ? "hold" : r.action, rule: r.rule, confidence: r.confidence, owner_review: r.needsReview ? "Yes" : "No", days_of_stock: r.cover, minimum_price: r.floor })));
console.log("Power BI files written to", __dirname);
