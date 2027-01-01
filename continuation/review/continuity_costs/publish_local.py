"""Generate an offline view and separate input packet. No network access."""
from pathlib import Path
import json,sys
from zipfile import ZipInfo,ZipFile
from run import D,P,verify,read
SPEC={
'EX-02':('Power','Which services can continue?','Path|Energy budget|Objective|Start limit|Cost per start','heat 20 points 4 1',
 'Each block lasts one hour. Read energy in kWh including new starts. Compare the point total with the count of service-hours.',
 'Both bars use a 7 kWh scale. Each service name is a fictional administrative load.','service_hours total_points kWh starts reached idle','continuity'),
'EX-05':('Kits','Who is still waiting?','Opening kits|Delivery|Rule|Reserve kits','0 delay gap 0',
 'Watch each site separately. The reserve is released for the last hour. Second miss counts requests outstanding after two opportunities.',
 'The bars show end-of-hour shortfalls on a 50-kit scale. Age counts elapsed hours from arrival.','peak_gap kit_hours second_miss eligible unused worst_age','issues'),
'FS-03':('Meal service','Does another sweep help?','Rate per minute|Cutoff minute|Setup minutes|Repeat after','1 60 24 30',
 'Change the second sweep. Zero means one batch. Later batches share one line. Minute 180 is noon. Unassigned final orders are late.',
 'All bars use a scale of 100 trays per day. Prepared includes assumed eventual production for unassigned final orders.','final batch unassigned late discarded queue_min','days'),
'FS-04':('Lighting','Which plan survives shorter hours?','Capital limit|Joint fee|Choice rule','6500 0 regret',
 'A fixed set is tested on four paths. Regret measures how much more a plan selected after learning the actual hours could save.',
 'Bars use a 30,000 kWh annual scale. The gross cents and capital costs have different units.','mask capital nominal_kWh min_kWh worst_regret min_cents','paths')}
def item(k,r):
    def bars(maximum,*pairs):return [[label,r[n],maximum] for label,n in pairs]
    if k=='EX-02':return ['Hour '+r['hour'],(r['services'] or 'Idle')+' · '+r['starts']+' starts',bars(7,('Energy','kWh'),('Limit','ceiling'))]
    if k=='EX-05':return ['Hour '+r['hour'],'Central stock {stock} · Oldest age {oldest_age} · Second miss {second_miss}'.format(**r),bars(50,('Site A','gap_A'),('Site B','gap_B'))]
    if k=='FS-03':return ['Day '+r['day'],'Last finish {finish} · Queue {queue_min} minutes · Unassigned {unassigned}'.format(**r),bars(100,('Batched','batch'),('Late','late'),('Discarded','discarded'))]
    return ['Garage ÷{garage} · Entry ÷{entry}'.format(**r),'Fixed set {mask} · Best set {path_best} · Gross {avoided_cents} cents'.format(**r),bars(30000,('Annual kWh','kWh'),('Regret','regret'))]
def make():
    cases={}
    for key,(short,title,names,default,guide,note,fields,trace) in SPEC.items():
        labels=names.split('|')
        rows=read(D/'results'/(key+'.csv'));columns=list(rows[0])[:len(labels)]
        controls=[[a,list(dict.fromkeys(q[b] for q in rows))] for a,b in zip(labels,columns)]
        code=lambda q:'|'.join(q[f] for f in columns)
        data={code(q):dict(totals=[[f.replace('_',' '),q[f]] for f in fields.split()],items=[]) for q in rows}
        for q in read(D/'results'/(trace+'.csv')):data[code(q)]['items'].append(item(key,q))
        assert default.replace(' ','|') in data
        cases[key]=dict(short=short,title=title,controls=controls,start=default.split(),guide=guide,note=note,data=data)
    return (D/'viewer.html').read_text().replace('DATA_HERE',json.dumps(cases,ensure_ascii=False,separators=(',',':')))
def generate(kit,page):
    verify()
    with ZipFile(kit,'x') as z:
        for p in [D/'learn.md',D/'design.md',*sorted(P.glob('*/inputs/*.csv'))]:
            entry=ZipInfo(p.name);entry.create_system=3;entry.external_attr=0o100600<<16
            z.writestr(entry,p.read_bytes())
    with page.open('x') as f:f.write(make())
if __name__=='__main__':generate(*map(Path,sys.argv[1:]))
