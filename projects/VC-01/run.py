"""Deterministic payment timing exercise. All dollars and rules are invented."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPENING = 30000
LAGS = (0, 1, 3)
SHARES = (0, 50, 100)
OUTSIDE = (80, 100, 120)


def read_months(path=HERE / "months.csv"):
    with path.open(encoding="utf-8", newline="") as f:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]
    if [r["month"] for r in rows] != list(range(1, 13)):
        raise ValueError("Months must run from 1 to 12 in order.")
    for r in rows:
        if min(r.values()) < 0 or r["members"] < 1 or r["process_pct"] > 100:
            raise ValueError("Check nonnegative counts, positive membership and process percentages.")
    return rows


def scenario(rows, plan, lag, share, scale):
    """All calculations before export use integer cents. Share and scale are percentages."""
    if plan not in ("visit", "linked") or lag not in range(4) or not 0 <= share <= 100 or scale < 0:
        raise ValueError("Invalid terms for the 16-month calendar.")
    if plan == "visit" and (share != 0 or scale != 100 or lag != 1):
        raise ValueError("The comparator always has a one-month lag and no risk settlement.")
    key = dict(plan=plan, lag=lag, share_pct=share, outside_pct=scale)
    spending = sum(r["outside_dollars"] for r in rows) * scale
    benchmark = sum(r["members"] for r in rows) * 1000
    # Half cents, if encountered in a sensitivity run, round away from zero.
    raw = (benchmark - spending) * share
    adjustment = (1 if raw >= 0 else -1) * ((abs(raw) + 50) // 100)
    cash = OPENING * 100
    earned = expense = 0
    arrivals = [0] * 17
    ledger = []
    for m in range(1, 17):
        ordinary = cost = 0
        if m <= 12:
            r = rows[m - 1]
            ordinary = (14000 * r["visits"] if plan == "visit" else
                        14 * r["members"] * (104 if r["process_pct"] >= 90 else 96))
            cost = 600000 + 7500 * r["visits"]
            arrivals[m + lag] += ordinary
        adj_earned = adjustment if m == 12 else 0
        adj_paid = adjustment if m == 13 + lag else 0
        cash += arrivals[m] + adj_paid - cost
        earned += ordinary + adj_earned
        expense += cost
        pending = earned - expense - cash + OPENING * 100
        ledger.append(dict(**key, month=m, ordinary=ordinary/100, adj_earned=adj_earned/100,
             cost=cost/100, ordinary_paid=arrivals[m]/100, adj_paid=adj_paid/100,
             net_earned=(ordinary+adj_earned-cost)/100, pending=pending/100, closing=cash/100))
    if pending or earned <= 0:
        raise ValueError("Check unpaid amounts or nonpositive revenue denominator.")
    trough = min(ledger, key=lambda r: r["closing"])
    summary = dict(**key, ordinary=(earned-adjustment)/100, adjustment=adjustment/100,
              revenue=earned/100, cost=expense/100, margin=(earned-expense)/100,
              margin_pct=round(100*(earned-expense)/earned, 6), close12=ledger[11]["closing"],
              pending12=ledger[11]["pending"], low_month=trough["month"],
              low_cash=trough["closing"], close16=cash/100)
    return summary, ledger


def analyze(rows):
    terms = [("visit", 1, 0, 100)] + [("linked", lag, share, scale)
              for lag in LAGS for share in SHARES for scale in OUTSIDE]
    summaries, cash = [], []
    for term in terms:
        s, ledger = scenario(rows, *term)
        summaries.append(s)
        cash.extend(ledger)
    return dict(summary=summaries, cash=cash)


def workbook(rows):
    """Human-editable formula template. Save as XLSX or ODS after importing CSV."""
    yield ["month","members","visits","process_pct","outside_dollars","cost","visit_earned",
           "linked_base","linked_adj","visit_paid","linked_base_paid","linked_adj_paid",
           "visit_cash","linked_cash","visit_margin","linked_margin","visit_pending",
           "linked_pending","linked_lag","share_pct","outside_pct","opening_cash"]
    for m in range(1, 17):
        n = m + 1
        raw = [rows[m-1][k] for k in ("members","visits","process_pct","outside_dollars")] if m <= 12 else [0]*4
        yield [m] + raw + [
            f"=IF(A{n}<=12,6000+75*C{n},0)", f"=140*C{n}",
            f"=ROUND(14*B{n}*IF(D{n}>=90,1.04,0.96),2)",
            f"=IF(A{n}=12,ROUND((10*SUM($B$2:$B$13)-SUM($E$2:$E$13)*$U$2/100)*$T$2/100,2),0)",
            f"=SUMIF($A$2:$A$17,A{n}-1,$G$2:$G$17)",
            f"=SUMIF($A$2:$A$17,A{n}-$S$2,$H$2:$H$17)",
            f"=IF(A{n}=13+$S$2,$I$13,0)",
            f"=ROUND($V$2+SUM($J$2:J{n})-SUM($F$2:F{n}),2)",
            f"=ROUND($V$2+SUM($K$2:L{n})-SUM($F$2:F{n}),2)",
            f"=G{n}-F{n}", f"=ROUND(H{n}+I{n}-F{n},2)",
            f"=SUM($G$2:G{n})-SUM($J$2:J{n})",
            f"=ROUND(SUM($H$2:I{n})-SUM($K$2:L{n}),2)"
        ] + ([3,50,100,OPENING] if m == 1 else [""]*4)


def export(output, tables):
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output / (name+".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    export(args.output, analyze(read_months()))
