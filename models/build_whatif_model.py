"""Builds models/scent_lab_whatif_model.xlsx — the Excel what-if model for the Scent Lab pricing agent.
Sheets: Inputs (blue cells you change) -> Data -> Calculations (formulas only) -> Outputs -> Scenarios (saved answers) -> Goal Seek.
The formulas follow the same rules as agent.js. Run: python3 models/build_whatif_model.py"""
import json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "data.js"), encoding="utf-8").read()
DATA = json.loads(js[js.index("{"): js.rindex("}") + 1])
CHECKS = json.load(open(os.path.join(ROOT, "price_checks.json"), encoding="utf-8"))["checks"]
LATEST = CHECKS[-1]
PRODUCTS = DATA["products"]
N = len(PRODUCTS)
FIRST, LAST = 6, 6 + N - 1          # product rows on Data / Calculations

PLUM, INK, CREAM = "6B2D5C", "231A24", "FAF7F4"
BLUE_IN = PatternFill("solid", fgColor="DCE9F7")
HEAD = PatternFill("solid", fgColor=PLUM)
SOFT = PatternFill("solid", fgColor="F1EAE3")
WHITE_B = Font(bold=True, color="FFFFFF")
TITLE = Font(bold=True, size=16, color=PLUM)
BOLD = Font(bold=True)
NOTE = Font(italic=True, color="6F6470")
thin = Side(style="thin", color="E2D7CC")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

def name(n, ref):
    wb.defined_names[n] = DefinedName(n, attr_text=ref)

def header(ws, row, labels, widths=None):
    for i, t in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=t)
        c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, Alignment(wrap_text=True, vertical="center"), BOX
    ws.row_dimensions[row].height = 32
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w

# ---------------- Inputs ----------------
ws = wb.active; ws.title = "Inputs"
ws["A1"] = "Scent Lab what-if model — Inputs"; ws["A1"].font = TITLE
ws["A2"] = "Change only the blue cells. Every other sheet updates by itself. Same rules as the website (agent.js)."; ws["A2"].font = NOTE
ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 16; ws.column_dimensions["C"].width = 70
settings = [
    ("margin_mid", "Minimum margin · mid-range", 0.20, "0%", "Rule 1 and the minimum price"),
    ("margin_lux", "Minimum margin · luxury", 0.30, "0%", "Rule 1 and the minimum price"),
    ("raise_pct", "Raise when demand high + stock low", 0.05, "0%", "Rule 2"),
    ("offer_small", "Slow-mover offer", 0.10, "0%", "Rule 3, over 60 days of stock"),
    ("offer_big", "Very slow-mover offer", 0.15, "0%", "Rule 3, over 90 days of stock"),
    ("slow_days", "Slow mover = more than (days of stock)", 60, "0", "Rule 3"),
    ("very_slow_days", "Very slow = more than (days of stock)", 90, "0", "Rule 3"),
    ("low_cover_days", "Low stock = fewer than (days of stock)", 14, "0", "Rule 2"),
    ("review_limit", "Owner review if change is bigger than", 0.15, "0%", "Guardrail"),
    ("elasticity", "Price sensitivity (+1% price = −x% sales)", 1.2, "0.0", "Assumption for the forecast"),
    ("comp_sens", "Competitor sensitivity", 3, "0.0", "Assumption: being above the cheapest site loses sales"),
]
ws["A4"] = "Agent settings"; ws["A4"].font = BOLD
r = 5
for key, label, val, fmt, note in settings:
    ws.cell(row=r, column=1, value=label)
    c = ws.cell(row=r, column=2, value=val); c.fill, c.number_format, c.border = BLUE_IN, fmt, BOX
    ws.cell(row=r, column=3, value=note).font = NOTE
    name(key, f"Inputs!$B${r}"); r += 1
r += 1
ws.cell(row=r, column=1, value="Scenario (what-if)").font = BOLD; r += 1
scen = [
    ("comp_name", "Competitor that changes price", "None", "@", "None, Golden Scent, Faces, Sephora or All"),
    ("comp_drop", "Competitor price drop", 0, "0%", "e.g. 10%"),
    ("cost_up", "Supplier cost increase", 0, "0%", "e.g. 15%"),
    ("demand_change", "Demand change (season)", 0, "0%", "e.g. Ramadan +40%, Eid +50%, National Day +30%"),
    ("spread", "Worst / best case spread", 0.20, "0%", "Worst = demand −20%, best = +20%"),
]
for key, label, val, fmt, note in scen:
    ws.cell(row=r, column=1, value=label)
    c = ws.cell(row=r, column=2, value=val); c.fill, c.number_format, c.border = BLUE_IN, fmt, BOX
    ws.cell(row=r, column=3, value=note).font = NOTE
    name(key, f"Inputs!$B${r}")
    if key == "comp_name":
        dv = DataValidation(type="list", formula1='"None,Golden Scent,Faces,Sephora,All"', allow_blank=False)
        ws.add_data_validation(dv); dv.add(c)
    r += 1
r += 1
ws.cell(row=r, column=1, value=f"Competitor prices: price check of {LATEST['date']} (price_checks.json). Sales, stock and costs are simulated.").font = NOTE

# ---------------- Data ----------------
wd = wb.create_sheet("Data")
wd["A1"] = "Data — one row = one perfume (sales: one perfume in one week)"; wd["A1"].font = TITLE
wd["A2"] = "From data/products.csv, data/costs.csv, data/sales_weekly.csv and price_checks.json. Blank competitor = not sold / not comparable."; wd["A2"].font = NOTE
weeks = DATA["weeks"]
cols = ["ID", "Perfume", "Brand", "Tier", "Price (SAR)", "Stock", "Cost (SAR)"] + [f"Sales {w}" for w in weeks] + ["Golden Scent", "Faces", "Sephora"]
header(wd, 5, cols, [6, 34, 22, 9, 11, 8, 11] + [11] * 8 + [13, 10, 10])
for i, p in enumerate(PRODUCTS):
    row = FIRST + i
    comp = LATEST["prices"][p["id"]]
    vals = [p["id"], p["name"], p["brand"], p["tier"], p["price"], p["stock"], p["cost"]] + p["sales"] + [comp["Golden Scent"], comp["Faces"], comp["Sephora"]]
    for j, v in enumerate(vals, 1):
        c = wd.cell(row=row, column=j, value=v); c.border = BOX

# Data columns: A id B name C brand D tier E price F stock G cost H..O sales(8) P GS Q Faces R Seph
# ---------------- Calculations ----------------
wc = wb.create_sheet("Calculations")
wc["A1"] = "Calculations — formulas only, no typed numbers"; wc["A1"].font = TITLE
wc["A2"] = "Each column is one step of the agent: sense (avg sales, days of stock), the minimum price, the rule, the new price, then the 4-week profit forecast."; wc["A2"].font = NOTE
ccols = ["ID", "Perfume", "Tier", "Price", "Stock", "Cost (scenario)", "Avg sales/wk (last 4)", "Avg sales/wk (previous 4)", "Sold last week",
         "Golden Scent", "Faces", "Sephora", "Cheapest competitor", "# competitors", "Cheapest before scenario", "Days of stock",
         "Min margin", "Minimum price", "Rule used", "Suggested price", "Action", "Change %", "Owner review",
         "Comp. factor (ref)", "Comp. factor (today's price)", "Comp. factor (suggested)", "Stock-limited?",
         "Profit 4 wks · keep · worst", "Profit 4 wks · keep · likely", "Profit 4 wks · keep · best",
         "Profit 4 wks · agent · worst", "Profit 4 wks · agent · likely", "Profit 4 wks · agent · best"]
header(wc, 5, ccols, [6, 30, 9, 9, 8, 11, 11, 11, 9, 11, 9, 9, 11, 10, 11, 10, 9, 10, 30, 11, 9, 9, 13, 10, 10, 10, 10] + [13] * 6)

def comp_cell(col_data, comp):
    return (f'=IF(Data!{col_data}{{r}}="","",ROUND(Data!{col_data}{{r}}*IF(OR(comp_name="All",comp_name="{comp}"),1-comp_drop,1),2))')

for i in range(N):
    r = FIRST + i
    f = {
        "A": f"=Data!A{r}", "B": f"=Data!B{r}", "C": f"=Data!D{r}", "D": f"=Data!E{r}", "E": f"=Data!F{r}",
        "F": f"=ROUND(Data!G{r}*(1+cost_up),2)",
        "G": f"=AVERAGE(Data!L{r}:O{r})*(1+demand_change)",
        "H": f"=AVERAGE(Data!H{r}:K{r})",
        "I": f"=Data!O{r}*(1+demand_change)",
        "J": comp_cell("P", "Golden Scent").format(r=r),
        "K": comp_cell("Q", "Faces").format(r=r),
        "L": comp_cell("R", "Sephora").format(r=r),
        "M": f'=IF(COUNT(J{r}:L{r})=0,"",MIN(J{r}:L{r}))',
        "N": f"=COUNT(J{r}:L{r})",
        "O": f'=IF(COUNT(Data!P{r}:R{r})=0,"",MIN(Data!P{r}:R{r}))',
        "P": f"=IF(G{r}>0,E{r}/(G{r}/7),99999)",
        "Q": f'=IF(C{r}="Luxury",margin_lux,margin_mid)',
        "R": f"=ROUNDUP(F{r}/(1-Q{r})-0.0000001,0)",
        "S": (f'=IF(AND(E{r}=0,I{r}>0),"Data check",IF(D{r}<R{r},"Rule 1 · Protect the margin",'
              f'IF(AND(P{r}<low_cover_days,G{r}>0,G{r}>=H{r}),"Rule 2 · High demand, low stock",'
              f'IF(P{r}>slow_days,"Rule 3 · Slow mover offer",IF(AND(N{r}>0,M{r}<D{r}),"Rule 4 · Competitor is cheaper","No rule · keep")))))'),
        "T": (f'=IF(LEFT(S{r},4)="Data",D{r},IF(LEFT(S{r},6)="Rule 1",R{r},IF(LEFT(S{r},6)="Rule 2",ROUND(D{r}*(1+raise_pct),0),'
              f'IF(LEFT(S{r},6)="Rule 3",MIN(D{r},MAX(R{r},ROUND(D{r}*(1-IF(P{r}>very_slow_days,offer_big,offer_small)),0))),'
              f'IF(LEFT(S{r},6)="Rule 4",MIN(D{r},MAX(R{r},ROUNDDOWN(M{r},0))),D{r})))))'),
        "U": f'=IF(LEFT(S{r},4)="Data","Hold",IF(T{r}>D{r},"Raise",IF(T{r}<D{r},IF(LEFT(S{r},6)="Rule 3","Offer","Lower"),"Keep")))',
        "V": f"=(T{r}-D{r})/D{r}",
        "W": f'=IF(OR(LEFT(S{r},4)="Data",ABS(V{r})>review_limit+0.005),"Owner review","")',
        "X": f'=IF(O{r}="",1,MAX(0.25,1-comp_sens*MAX(0,(D{r}-O{r})/O{r})))',
        "Y": f'=IF(M{r}="",1,MAX(0.25,1-comp_sens*MAX(0,(D{r}-M{r})/M{r})))',
        "Z": f'=IF(M{r}="",1,MAX(0.25,1-comp_sens*MAX(0,(T{r}-M{r})/M{r})))',
        "AA": f"=OR(P{r}<low_cover_days,E{r}=0)",
    }
    bands = [("AB", "1-spread", "keep"), ("AC", "1", "keep"), ("AD", "1+spread", "keep"),
             ("AE", "1-spread", "agent"), ("AF", "1", "agent"), ("AG", "1+spread", "agent")]
    for col, fac, who in bands:
        if who == "keep":
            units = f"MAX(0,$G{r}*({fac})*$Y{r}/$X{r})*4"
            f[col] = f"=IF($AA{r},MIN($E{r},{units}),{units})*($D{r}-$F{r})"
        else:
            units = f"MAX(0,$G{r}*({fac})*(1-elasticity*($T{r}-$D{r})/$D{r})*$Z{r}/$X{r})*4"
            f[col] = f"=IF($AA{r},MIN($E{r},{units}),{units})*($T{r}-$F{r})"
    for col, formula in f.items():
        c = wc[f"{col}{r}"]; c.value = formula; c.border = BOX
    for col in ["G", "H", "I", "P"]: wc[f"{col}{r}"].number_format = "0.0"
    for col in ["Q", "V"]: wc[f"{col}{r}"].number_format = "0%"
    for col in ["X", "Y", "Z"]: wc[f"{col}{r}"].number_format = "0.00"
    for col in ["AB", "AC", "AD", "AE", "AF", "AG"]: wc[f"{col}{r}"].number_format = "#,##0"
wc.freeze_panes = "C6"

# ---------------- Outputs ----------------
wo = wb.create_sheet("Outputs")
wo["A1"] = "Outputs — the answer to your what-if question"; wo["A1"].font = TITLE
wo["A2"] = "Expected profit for the next 4 weeks, keeping today's prices vs following the agent, in a worst, most likely and best case."; wo["A2"].font = NOTE
wo.column_dimensions["A"].width = 34
for col in "BCD": wo.column_dimensions[col].width = 18
header(wo, 4, ["", "Worst case", "Most likely", "Best case"])
rows = [("Keep today's prices (SAR)", ["AB", "AC", "AD"]), ("Follow the agent (SAR)", ["AE", "AF", "AG"])]
for k, (lab, cs) in enumerate(rows):
    rr = 5 + k
    wo.cell(row=rr, column=1, value=lab).font = BOLD
    for j, col in enumerate(cs):
        c = wo.cell(row=rr, column=2 + j, value=f"=ROUND(SUM(Calculations!{col}{FIRST}:{col}{LAST}),0)"); c.number_format = "#,##0"; c.border = BOX
wo.cell(row=7, column=1, value="Difference (SAR)").font = BOLD
for j, col in enumerate("BCD"):
    c = wo.cell(row=7, column=2 + j, value=f"={col}6-{col}5"); c.number_format = "+#,##0;-#,##0;0"; c.border = BOX; c.fill = SOFT
wo["A9"] = "Price changes suggested"; wo["B9"] = f'=COUNTIF(Calculations!U{FIRST}:U{LAST},"Raise")+COUNTIF(Calculations!U{FIRST}:U{LAST},"Lower")+COUNTIF(Calculations!U{FIRST}:U{LAST},"Offer")'
wo["A10"] = "Flagged for owner review"; wo["B10"] = f'=COUNTIF(Calculations!W{FIRST}:W{LAST},"Owner review")'
wo["A11"] = "Held because of a data problem"; wo["B11"] = f'=COUNTIF(Calculations!U{FIRST}:U{LAST},"Hold")'
header(wo, 13, ["Perfume", "Today (SAR)", "Suggested (SAR)", "Action", "Rule", "Owner review"])
wo.column_dimensions["E"].width = 32; wo.column_dimensions["F"].width = 14
for i in range(N):
    rr, src = 14 + i, FIRST + i
    for j, col in enumerate(["B", "D", "T", "U", "S", "W"]):
        c = wo.cell(row=rr, column=1 + j, value=f"=Calculations!{col}{src}"); c.border = BOX

# ---------------- Scenarios (saved answers) ----------------
wsn = wb.create_sheet("Scenarios")
wsn["A1"] = "Saved scenario answers"; wsn["A1"].font = TITLE
wsn["A2"] = "Each row was run through this model (set the Inputs, read the Outputs). Profit = next 4 weeks, SAR."; wsn["A2"].font = NOTE
header(wsn, 4, ["Question", "Inputs changed", "Worst · keep", "Worst · agent", "Likely · keep", "Likely · agent", "Best · keep", "Best · agent", "What the agent changes"],
       [34, 34, 12, 12, 12, 12, 12, 12, 60])
SCEN_INPUTS = {
    "Normal week (no change)": "none",
    "Golden Scent drops prices 10%": "Competitor = Golden Scent, drop = 10%",
    "All competitors drop prices 10%": "Competitor = All, drop = 10%",
    "Supplier costs go up 15%": "Cost increase = 15%",
    "Ramadan: demand +40%": "Demand change = 40%",
    "Mid-range minimum margin 15%": "Minimum margin · mid-range = 15%",
}
presets = json.load(open(os.environ["PRESETS"])) if os.environ.get("PRESETS") else []
names = {p["id"]: p["name"] for p in PRODUCTS}
for k, s in enumerate(presets):
    rr = 5 + k
    b = s["bands"]
    changed = ", ".join(f"{names[c.split()[0]]} → {c.split()[1]}" for c in s["changed"]) or "Same advice as a normal week"
    vals = [s["name"], SCEN_INPUTS.get(s["name"], ""), b["worst"]["before"], b["worst"]["after"], b["likely"]["before"], b["likely"]["after"], b["best"]["before"], b["best"]["after"], changed]
    for j, v in enumerate(vals, 1):
        c = wsn.cell(row=rr, column=j, value=v); c.border = BOX
        if 3 <= j <= 8: c.number_format = "#,##0"
        if j == 9: c.alignment = Alignment(wrap_text=True, vertical="top")

# ---------------- Goal Seek ----------------
wg = wb.create_sheet("Goal Seek")
wg["A1"] = "Goal seek — what price reaches my profit target?"; wg["A1"].font = TITLE
wg["A2"] = "Pick a perfume, then Data → What-If Analysis → Goal Seek: Set cell B12 to your target, By changing cell B5."; wg["A2"].font = NOTE
wg.column_dimensions["A"].width = 40; wg.column_dimensions["B"].width = 16
wg["A4"] = "Perfume ID (P01–P16)"; wg["B4"] = "P01"
wg["A5"] = "Test price (SAR) — Goal Seek changes this"; wg["B5"] = 419
for cell in ("B4", "B5"): wg[cell].fill = BLUE_IN; wg[cell].border = BOX
dv2 = DataValidation(type="list", formula1='"' + ",".join(p["id"] for p in PRODUCTS) + '"'); wg.add_data_validation(dv2); dv2.add(wg["B4"])
rng = lambda col: f"Calculations!${col}${FIRST}:${col}${LAST}"
look = lambda col: f"INDEX({rng(col)},MATCH($B$4,{rng('A')},0))"
helpers = [("Perfume", look("B")), ("Today's price", look("D")), ("Cost", look("F")), ("Minimum price", look("R")),
           ("Avg sales / week", look("G")), ("Cheapest competitor", look("M"))]
for k, (lab, fx) in enumerate(helpers):
    wg.cell(row=6 + k - 0, column=1, value=lab); wg.cell(row=6 + k, column=2, value="=" + fx)
# B6 name, B7 price, B8 cost, B9 min, B10 avg, B11 cheapest
cf = lambda p: f'IF($B$11="",1,MAX(0.25,1-comp_sens*MAX(0,({p}-$B$11)/$B$11)))'
xref = look("X"); capped = look("AA")
units = f"MAX(0,$B$10*(1-elasticity*($B$5-$B$7)/$B$7)*{cf('$B$5')}/{xref})*4"
wg["A12"] = "Expected profit next 4 weeks (SAR)"; wg["A12"].font = BOLD
wg["B12"] = f"=ROUND(IF({capped},MIN({look('E')},{units}),{units})*($B$5-$B$8),0)"; wg["B12"].number_format = "#,##0"; wg["B12"].fill = SOFT
wg["A13"] = "Below the minimum price?"; wg["B13"] = '=IF($B$5<$B$9,"Yes — not allowed","No")'

out = os.path.join(ROOT, "models", "scent_lab_whatif_model.xlsx")
wb.save(out)
print("saved", out)
