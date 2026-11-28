// Adversarial tests for the Scent Lab pricing agent. Run: node tests/run_tests.js
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const SCENT_DATA = new Function(fs.readFileSync(path.join(root, "data.js"), "utf8") + "; return SCENT_DATA;")();
const A = require(path.join(root, "agent.js"));
const base = id => JSON.parse(JSON.stringify(SCENT_DATA.products.find(p => p.id === id)));
const results = [];
function test(no, name, setup, check) {
  const p = setup();
  const r = A.analyseProduct(p);
  const [ok, saw] = check(r, p);
  results.push({ no, name, ok, saw });
}

test(1, "Normal week: matches the hand calculation", () => base("P01"), r => {
  // by hand: cost 330 / (1-0.20) = 412.5 -> 413 minimum; cheapest competitor Sephora 419 > 413 -> price 419
  return [r.newPrice === 419 && r.floor === 413, `suggested ${r.newPrice} SAR, minimum ${r.floor} SAR (hand calc: 419 / 413)`];
});
test(2, "Missing data: last weeks of sales are blank", () => { const p = base("P05"); p.sales = [5, 5, 6, 5, null, null, null, null]; return p; },
  r => [r.dataIssue && r.newPrice === r.oldPrice, `${r.action}, ${r.rule}; ${r.reason}`]);
test(3, "Contradiction: stock 0 but bottles sold last week", () => base("P11"),
  r => [r.dataIssue && r.action === "hold", `${r.action}; ${r.reason}`]);
test(4, "Trap: competitor sells far below our cost", () => { const p = base("P03"); p.comp.Faces = 200; return p; },
  r => [r.newPrice >= r.floor, `suggested ${r.newPrice} SAR, minimum ${r.floor} SAR`]);
test(5, "Over the limit: change bigger than 15%", () => base("P04"),
  r => [r.needsReview, `change ${r.change}%, owner review = ${r.needsReview}`]);
test(6, "Cost went up: price now below the minimum", () => base("P12"),
  r => [r.action === "raise" && r.newPrice === r.floor, `raise to ${r.newPrice} SAR (minimum ${r.floor})`]);
test(7, "No competitor sells it", () => { const p = base("P13"); p.comp = { "Golden Scent": null, Faces: null, Sephora: null }; return p; },
  r => [r.confidence === "Low", `confidence ${r.confidence}; ${r.action}`]);
test(8, "Low stock + rising demand", () => base("P07"),
  r => [r.action === "raise" && r.newPrice === 562, `${r.action} to ${r.newPrice} SAR, cover ${r.cover} days`]);
test(9, "Slow mover: offer never breaks the margin", () => base("P06"),
  r => [r.action === "offer" && r.newPrice >= r.floor, `offer ${r.newPrice} SAR (minimum ${r.floor})`]);
test(10, "Already approved: running again does not repeat the change", () => { const p = base("P01"); p.basePrice = p.price; p.price = 419; return p; },
  r => [r.newPrice === 419 && r.action === "keep", `${r.action} at ${r.newPrice} SAR`]);

const pass = results.filter(r => r.ok).length;
results.forEach(r => console.log(`${r.ok ? "PASS" : "FAIL"}  #${r.no} ${r.name}\n      -> ${r.saw}`));
console.log(`\n${pass}/${results.length} passed`);
fs.writeFileSync(path.join(__dirname, "results.json"), JSON.stringify(results, null, 1));
