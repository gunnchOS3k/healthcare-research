"""Three-round simulated panel and exact cents-based sensitivity grid."""
from pathlib import Path
from itertools import product
from zipfile import ZipFile,ZipInfo
import csv,sys,hashlib
D=Path(__file__).resolve().parent
def sources():
    for line in (D/'freeze.sha256').read_text().splitlines():
        sha,f=line.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=sha:raise ValueError(f)
    with (D/'../../center/closeout/results/options.csv').open() as f:
        data=[q for q in csv.DictReader(f) if q['case']=='16-16-60-0-60-60']
    assert len(data)==3 and {int(r['audits_final']) for r in data}=={28}
    return data
def vote(data,deadline,limit,premium):
    if min(deadline,limit,premium)<0:raise ValueError('negative')
    options=[];eligible=[]
    for r in data:
        minutes=int(r['last_min']);days=int(r['extra_days'])
        hours,rem=divmod(int(r['extra_office_min']),days*60)
        assert rem==0
        cost=100*(int(r['cost48'])+int(r['extra_cost']))+(premium*hours*days if hours==10 else 0)
        need=max(0,cost-180000);margin=limit*100-need
        if minutes<=deadline*60:
            eligible.append(max(0,-margin))
            if margin>=0:options.append((cost,minutes,hours))
    choice=min(options) if options else ('','','hold')
    return dict(deadline_h=deadline,advance_limit=limit,premium_cents_h=premium,shift=choice[2],
                total_cents=choice[0],last_min=choice[1],feasible=len(options),additional_cents=min(eligible,default=''))
def page(n,title,text):
    return ("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Closeout vote · """+str(n)+"""</title><style>
body{margin:auto;max-width:680px;background:#f7f6f0;color:#12394a;padding:4vw;font:17px/1.52 system-ui,sans-serif}
header{border-top:6px solid #176251;padding:12px 0;font:700 .9rem system-ui,sans-serif;letter-spacing:1px}
h1{font:normal clamp(28px,6vw,42px)/1.12 Georgia}strong{color:#8d3718}
section{border-left:4px solid #407567;padding:.2rem 1rem;background:white;margin:1rem 0}
@media print{body{font-size:11pt;padding:0}section{break-inside:avoid}}
</style><header>PRIVATE SIMULATION &nbsp; / &nbsp; VOTE """+str(n)+""" OF 3</header><h1>"""+title+'</h1>'+text+'<hr><p>Save the decision, arithmetic, evidence gap and one reversal condition on your own paper. No answer is recorded by this page.</p></html>').encode()
def build(out):
    data=sources()
    out.mkdir()
    with (out/'sensitivity.csv').open('x',newline='') as f:
        cases=[vote(data,d,b,p) for d,b,p in product([72,96,108],[1450,1510,1650],range(0,1501,10))]
        w=csv.DictWriter(f,list(cases[0]),lineterminator='\n');w.writeheader();w.writerows(cases)
    cards=''
    for q in data:
        days=int(q['extra_days']);hours=int(q['extra_office_min'])//(days*60)
        cards+=f"<section><b>{hours} hours per extra day</b><br>{days} extra day(s) · additional spend ${q['extra_cost']} · last audit at minute {q['last_min']} from the original start.</section>"
    first=page(1,'Choose the last office shift','''<p><strong>10 minutes.</strong> Play the finance lead in an academic center exercise. Open the next file only after saving your vote.</p>
<p>At hour 48 the center has spent $2,219. One of 20 new requests was still awaiting placement, nine of 28 cases were unposted and fifteen had been audited. Each option below finishes all 28 audits. No more work arrives. Choose a full shift contract through completion. The extra amounts already include every required day.</p>'''+cards+'''<p>Require all audits by hour <strong>72</strong> from the original start. Beginning cash was $1,800. Receipts arrive later. A temporary advance can cover at most <strong>$1,450</strong>. No premium applies. Select the least costly feasible option, then earlier finish if tied. You may hold if none qualify.</p><p>Report finish time in hours, total cost, required advance and remaining advance capacity. What performance miss remains?</p>''')
    second=page(2,'Amend the vote','''<p><strong>8 minutes.</strong> Keep your first sheet. The deadline moves to hour <strong>108</strong> and the temporary advance limit is now <strong>$1,510</strong>. The ten-hour contract alone adds <strong>$12 per paid hour</strong> on top of the quoted amount, including paid breaks, on each additional day. No premium applies to the earlier two days.</p><p>Calculate the new eligibility and cost for all contracts. Choose again. Find the premium where the ten-hour and four-hour contracts have equal total cost. Who bears any extra delay under your revised plan?</p>''')
    third=page(3,'Defend a hard deadline','''<p><strong>6 minutes.</strong> The board now requires the last audit by hour <strong>96</strong>. Preserve the second vote’s prices and advance limit. Do not invent a fourth shift, presume an exception or use uncollected receipts.</p><p>Recommend a vote in 90 seconds. If no contract qualifies, give the smallest additional advance that would suffice and the equivalent change to the hourly premium if the advance is fixed. Identify the decision owner and the operating fact you would verify before relying on this calculation.</p>''')
    with ZipFile(out/'Three-votes.zip','x') as z:
        for i,content in enumerate([first,second,third],1):
            info=ZipInfo(f'0{i}-Vote.html');info.create_system=3;info.external_attr=0o100600<<16;z.writestr(info,content)
if __name__=='__main__':build(Path(sys.argv[1]))
