"""Portable, script-free comparison using the same inputs as the CSV reports."""
from html import escape
from itertools import product

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lighting choices | FS-04</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:1.2rem;max-width:74rem;background:#f5f7f4;color:#183439;font:1rem/1.5 system-ui,sans-serif}
header{background:#143b40;color:white;padding:clamp(1rem,4vw,3rem);border-radius:.7rem}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.04em;margin:0}
header p{max-width:55rem;margin:.5rem 0}header b{color:#99e4cc;letter-spacing:.07em}
p{max-width:65rem}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));gap:.6rem}
nav a{background:white;border:1px solid #b3cbc5;padding:.7rem;border-radius:.4rem;text-decoration:none}
a{color:#065c5d;font-weight:600}a:hover{text-decoration:underline}h2{margin:0;font-size:1.45rem}
article{border-top:2px solid #8ab2a8;padding-top:1.5rem;margin:2rem 0}
h3{margin-bottom:.5rem}details{margin:.55rem 0;background:#fff;border-radius:.45rem;border:1px solid #c4d5cf}
summary{cursor:pointer;padding:1rem;color:#054d4d;font-weight:650}summary:hover{background:#e4f2ed}
summary:focus-visible,a:focus-visible{outline:3px solid #af590a}details p{padding:0 .9rem}
div{overflow-x:auto}table{border-collapse:collapse;min-width:100%;font-size:.92rem;font-variant-numeric:tabular-nums}
caption{text-align:left;color:#476261;padding:.8rem}td,th{white-space:nowrap;padding:.45rem .75rem;text-align:right;border-bottom:1px solid #dce5e2}
th{background:#e2ece8;color:#19404a}td:first-child,th:first-child{text-align:left}
tr.best{font-weight:bold;background:#d8f2d8}tbody tr:hover{background:#fff4c9}
@media print{body{padding:0}div{overflow:visible}table{font-size:8pt}th,td{padding:.25rem}nav{display:none}}
</style>
<body><header id="index"><b>FS-04 &nbsp; / &nbsp; PRIVATE SIMULATION</b><h1>Lighting choices</h1>
<p>Follow one year of electricity use across five areas. See which upgrades fit a capital limit,
then compare earlier or later starts. Every price, lamp count and hour is fictional.</p></header>
<main><h2 style="margin-top:1.5rem">Choose a capital cap and shared fee</h2>
<p>The fee is paid once when at least two jobs are selected. Compare simultaneous starts and starts one or two quarters apart.
Open a row to see the winner’s budget and every feasible alternative. Scroll tables sideways on narrow screens.</p>"""


def money(cents):
    return "$" + f"{cents//100:,}.{cents%100:02d}"


def price(dollars):
    return "$" + f"{dollars:,}"


def table(caption, columns, rows):
    parts = [f'<div tabindex="0"><table><caption>{escape(caption)}</caption><thead><tr>']
    parts.extend(f'<th scope="col">{escape(t)}</th>' for t in columns)
    parts.append("</tr></thead><tbody>")
    for best, cells in rows:
        parts.append('<tr class="best">' if best else "<tr>")
        parts.extend(f"<td>{escape(str(x))}</td>" for x in cells)
        parts.append("</tr>")
    return "".join(parts) + "</tbody></table></div>"


def balance(r):
    return [f"{r[k]:,}" for k in ("before_kWh", "after_kWh", "saved_kWh")] + [
        money(r[k]) for k in ("before_cents", "after_cents", "avoided_cents")]


def render(tables):
    groups = {}
    for row in tables["ranked"]:
        if row["feasible"]:
            groups.setdefault(tuple(row[x] for x in ("cap", "fee", "spacing", "garage", "entry")), []).append(row)
    ledgers = {}
    for row in tables["areas"]:
        ledgers.setdefault(row["budget"], []).append(row)
    names = {r["id"]: r["area"] for r in tables["areas"]}

    def order(row):
        if not row["sequence"]:
            return "No change"
        return (" → " if row["spacing"] else " + ").join(names[int(x)] for x in row["sequence"].split())

    settings = sorted({key[:2] for key in groups})
    parts = [HEADER, "<nav>"]
    for cap, fee in settings:
        parts.append(f'<a href="#c{cap}f{fee}">{price(cap)} cap · {price(fee)} fee</a>')
    parts.append("""</nav><p><strong>Read the comparisons.</strong> Hours at half apply to the indicated area only.
A plus sign means simultaneous starts. An arrow indicates start order, with the first job live all year.
After four quarters, later starts contribute no savings in this year. Gross charges at 15¢ per kWh exclude capital.
Rank by higher savings, lower capital, then lower sum of area IDs. Tied sequences use ascending numeric IDs at the first differing position.</p>
<p><strong>Commit before knowing hours.</strong> Nominal favors full hours, floor protects the lowest savings,
and regret minimizes the largest gap to the best feasible plan under each hours path. All three hold order fixed.
The known-hours comparisons allow the choice and order to change.</p>""")
    hours = {1: "full", 2: "half"}
    for cap, fee in settings:
        parts.append(f'<article id="c{cap}f{fee}"><h2>{price(cap)} capital cap · {price(fee)} shared fee</h2>')
        parts.append(table("Before hours are known · all energy measures in kWh",
                           ["Spacing", "Rule", "Mask", "Plan", "Capital", "Full hours", "Floor", "Max gap"],
                           [(False, [f"{r['spacing']} qtr", r["rule"], r["mask"], order(r),
                                     price(r["capital"]), f"{r['nominal_kWh']:,}",
                                     f"{r['min_kWh']:,}", f"{r['worst_regret']:,}"])
                            for r in tables["decisions"] if (r["cap"], r["fee"]) == (cap, fee)]))
        for g, e in product((1, 2), repeat=2):
            parts.append(f"<h3>Known hours · garage {hours[g]} · entry {hours[e]}</h3>")
            for spacing in range(3):
                rows = groups[cap, fee, spacing, g, e]
                w = rows[0]
                label = ("Simultaneous", "One quarter apart", "Two quarters apart")[spacing]
                opened = " open" if (cap, fee, g, e, spacing) == (6500, 0, 1, 1, 0) else ""
                parts.append(f"""<details{opened}><summary>{label} · {order(w)} · {w['saved_kWh']:,} kWh saved · {money(w['avoided_cents'])} avoided</summary>
<p>Mask {w['mask']} commits {price(w['base_capital'])} plus {price(w['charged_fee'])} fee.
{price(w['headroom'])} remains. Staging defers {w['deferred_kWh']:,} kWh against the same set live all year.
Count sharing the highest savings = {w['ties']}.</p>""")
                lines = [(False, [r["area"], r["active_quarters"]] + balance(r)) for r in ledgers[w["budget"]]]
                lines.append((True, ["Total", "—"] + balance(w)))
                parts.append(table("Winning plan · active quarters apply to new lamps",
                                   ["Area", "Active", "Before kWh", "After kWh", "Saved kWh",
                                    "Before", "After", "Avoided"], lines))
                parts.append(table(f"{len(rows)} feasible masks · {32-len(rows)} over cap",
                                   ["Rank", "Mask", "Plan", "Capital", "Unspent", "After kWh", "Saved kWh", "Avoided"],
                                   [(r["rank"] == 1, [r["rank"], r["mask"], order(r), price(r["capital"]),
                                                      price(r["headroom"]), f"{r['after_kWh']:,}",
                                                      f"{r['saved_kWh']:,}", money(r["avoided_cents"])])
                                    for r in rows]))
                parts.append("</details>")
        parts.append('<p><a href="#index">Back to capital caps ↑</a></p></article>')
    parts.append("""</main><footer>FS-04 · Synthetic year-one lighting load only. Excludes demand charges,
financing, maintenance and the rest of the building. The companion ranked.csv retains over-cap masks.
The budget field links each comparison to five entries in areas.csv.</footer></body></html>""")
    return "\n".join(parts) + "\n"
