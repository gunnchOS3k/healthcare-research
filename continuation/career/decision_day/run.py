"""Offline, deterministic decisions for an invented fellowship rehearsal."""
import csv
import hashlib
import io
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from zipfile import ZipFile,ZipInfo

ROOT=Path(__file__).resolve().parent
CENTER=ROOT/"../../center/intake/evaluation"
WORK=ROOT/"../../review/retention_overlap/results"
COHORT=ROOT/"../../../projects/HW-01/cohorts.csv"
LINES=(4299,4300,4402,4403,4505,4506,4683,4684,4786,4787)
PRICES=(13200,13201,16000,18800,18801,24000)
ROUNDS=((4403,30,15,16000),(4787,30,15,16000),(4787,35,15,16000),(4787,35,20,16000))
DOCS=("START.md","02.md","03.md","04.md","Log.md","Board.md")


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        h,name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h:
            raise ValueError("Input changed "+name)


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def csv_bytes(names,values):
    output=io.StringIO()
    writer=csv.writer(output,lineterminator="\n")
    writer.writerow(names.split())
    for row in values:
        if len(row)!=len(names.split()):
            raise ValueError((names,row))
        writer.writerow([f"{float(v):.8f}" if isinstance(v,F) else v for v in row])
    return output.getvalue().encode()


def intake():
    cohorts=defaultdict(dict)
    for r in rows(CENTER/"streams.csv"):
        seed=int(r["seed"])
        group=(256*(seed//256),r["gate"],r["plan"],int(r["width"]))
        if seed in cohorts[group]:
            raise ValueError("Duplicate stream")
        cohorts[group][seed]=tuple(int(r[k]) for k in ("wait","cost","advance","deadline"))
    result={0:{},256:{}}
    for (first,gate,p,w),group in cohorts.items():
        if set(group)!=set(range(first,first+256)):
            raise ValueError("Incomplete paired streams")
        wait,cost,advance,miss=zip(*group.values())
        result[first][gate,p,w]=(sum(wait),sum(cost),max(advance),sum(miss))
    if not all(len(rep)==12 for rep in result.values()):
        raise ValueError("Incorrect menu")
    return result[0],result[256]


def workforce():
    groups=defaultdict(dict)
    for row in rows(WORK/"calendar.csv"):
        if tuple(row.values())[:6]!=("B","A","D","6","40","40"):
            continue
        week=int(row["week"])
        if week<=52:
            group=groups[row["policy"]]
            if week in group:
                raise ValueError("Duplicate calendar key")
            group[week]=tuple(int(row[k]) for k in ("recruitment_usd","training_usd","internal_h","agency_h"))
    if len(groups)!=4 or any(set(g)!=set(range(1,53)) for g in groups.values()):
        raise ValueError("Incomplete calendar")
    return {rule:tuple(map(sum,zip(*groups[rule].values()))) for rule in ("baseline","stay","reuse","restart")}


def cost(amounts):
    recruit,training,relief,agency=amounts
    return F(2*(recruit+training+agency*30)+relief*25,2)


def schedules(due):
    if due not in (15,20):
        raise ValueError("Unsupported due time")
    for d,r,p in product((None,0,5),(None,0,5,10),(None,*range(5,due-9,5))):
        work=tuple(sorted((start,name) for start,name in zip((d,r,p),"DRP") if start is not None))
        if all(b>=a+10 for (a,_),(b,_) in zip(work,work[1:])):
            yield work


def times(schedule):
    return " ".join(f"{name}@{start}" for start,name in schedule) or "none"


def choose(training,ledger,line,width,due,price):
    if min(line,price)<0 or width not in (30,35,40,45):
        raise ValueError("Invalid terms")
    options=[]
    for schedule in schedules(due):
        active={name for start,name in schedule}
        reserve=line+103*("R" in active)
        rule="reuse" if "P" in active else "restart"
        net=cost(ledger["baseline"])-cost(ledger[rule])-price
        if net.denominator!=1:
            raise ValueError("Non-integer branch")
        for plan in ("hold","base","cart","relief"):
            wait=expense=F(0)
            advance=0
            if plan!="hold":
                if plan=="relief" and "D" not in active:
                    continue
                minutes,usd,advance,late=training["linked",plan,width if plan=="cart" else 45]
                wait,expense=F(minutes,30*256),F(usd,256)
                if late or advance>reserve or wait>45:
                    continue
            count=int(plan!="hold")+int(net>=0)
            options.append((count,int(plan!="hold"),wait,expense,plan,len(schedule),max(0,int(net)),schedule,
                            reserve,advance,rule,int(net)))
    high=max(r[:2] for r in options)
    eligible=[r for r in options if r[:2]==high]
    fastest=min(r[2] for r in eligible)
    finalists=[r for r in eligible if r[2]<=fastest+15]
    pick=min(finalists,key=lambda r:(r[3],r[2],r[4],r[5],-r[6],r[7]))
    count,intake_yes,wait,expense,plan,n,_,schedule,limit,need,branch,net=pick
    return [times(schedule),10*n,limit,plan,wait if intake_yes else "",expense if intake_yes else "",
            need if intake_yes else "",branch,net,int(net>=0),count]


def evaluate(locked,testing,width):
    plan=locked[3]
    if plan=="hold":
        return [""]*5
    minutes,usd,advance,late=testing["linked",plan,width if plan=="cart" else 45]
    delay=F(minutes,30*256)
    return [delay,F(usd,256),advance,late,int(delay<=45 and not late and advance<=locked[2])]


def kit_data(training,testing,ledger):
    bundle={name:(ROOT/"case"/name).read_bytes() for name in DOCS}
    bundle["Margins.csv"]=(COHORT).read_bytes()
    bundle["Workforce.csv"]=csv_bytes("scenario recruiting_usd training_usd relief_hours agency_hours",
                                      ([rule,*costs] for rule,costs in ledger.items()))
    for name,table in [("Intake.csv",training),("04-check.csv",testing)]:
        bundle[name]=csv_bytes("release plan clean_min total_wait_min total_cost_usd peak_advance_usd late_streams",
                          ([gate,p,w,*values] for (gate,p,w),values in sorted(table.items())
                           if (w in (30,35) or p!="cart") and (name=="Intake.csv" or gate=="linked")))
    return bundle


def archive(path,files):
    with ZipFile(path,"x") as packet:
        for name,blob in sorted(files.items()):
            info=ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            packet.writestr(info,blob)


def study(training,testing,ledger):
    keys=list(product(LINES,(30,35,40,45),(15,20),PRICES))
    locked={k:choose(training,ledger,*k) for k in keys}
    return {k:[*k,*selected,*evaluate(selected,testing,k[1])] for k,selected in locked.items()}


def run(out):
    verify()
    training,testing=intake()
    ledger=workforce()
    table=study(training,testing,ledger)
    columns=("opening_line cart_min P_due price_usd schedule analyst_min effective_line intake train_wait_min "
             "train_expense_usd train_advance workforce_branch proposal_net_usd workforce_funded approved "
             "check_wait_min check_expense_usd check_advance check_late check_passed")
    out.mkdir()
    (out/"grid.csv").write_bytes(csv_bytes(columns,table.values()))
    (out/"rounds.csv").write_bytes(csv_bytes(columns,[table[k] for k in ROUNDS]))
    archive(out/"Decision-day.zip",kit_data(training,testing,ledger))


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
