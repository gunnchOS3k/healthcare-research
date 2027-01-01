"""Build four private case rounds using the actual numerical audit files."""
from pathlib import Path
import json,csv,sys,io,zipfile,hashlib
D=Path(__file__).resolve().parent
R=D.parents[1]/'review'
def get(case,file,**kw):
    p=R/('reading_'+case)/file
    data=list(csv.DictReader(p.read_text().splitlines()))
    hit,=[v for v in data if all(v[k]==str(x) for k,x in kw.items())]
    return hit
def data():
    fixed,rule=[get('a02','scores.csv',regime='usual_short',rule=k) for k in ('fixed','both')]
    waiting=float(fixed['mean_min'])-float(rule['mean_min'])
    n=int(fixed['draws'])
    def short(q):return f'{float(q):.6f}'
    survey=get('d02','inputs.csv',check='ride_weighted')
    hit,total=int(survey['numerator']),int(survey['numerator'])+int(survey['complement'])
    raw=get('d02','inputs.csv',check='availability_raw')
    weights=get('d02','inputs.csv',check='availability_weighted')
    base=get('e05','results/counts.csv',attribute='unplanned')
    m,t=int(base['count']),int(base['denominator'])
    single,double=[get('e05','results/paired.csv',verifiers=j,notice_min=4) for j in [1,2]]
    def endpoints(x):return (int(x['initial_timely']),int(x['delayed_timely']))
    a,b=endpoints(single);c,d=endpoints(double)
    one,two=[get('g05','results/endpoints.csv',sample='original',pairing='linked',beds=1,method=k,buffer=15) for k in ['handoff','immediate']]
    difference=int(one['cancelled'])-int(two['cancelled'])
    over=int(two['overtime'])-int(one['overtime'])
    assert difference==32 and over==82 and (a,b,c,d)==(21,0,13,24)
    return [
    dict(id='A02',area='Capacity',title='Should a shorter average wait change the staffing plan?',
      kind='Synthetic day experiment',source='reading_a02/README.md',prompt='An operations director hears that real-time counts saved several minutes for every visitor. Check the claim before recommending a change.',
      facts=[['Fresh request draws',f'{n:,}'],['Opening states per draw','6'],['Fixed mean wait',short(fixed['mean_min'])+' min'],['Two signals',short(rule['mean_min'])+' min'],['Change in share waiting over an hour','+'+short(rule['change_over_60_pp'])+' points']],
      context='The same arrivals feed every state and both options. The policy switches to a desk only for an opening rush with no occupied bays. Each draw averages its six states. The displayed means are rounded.',
      questions=[['Reduction in mean wait, in seconds to one decimal',round(60*waiting,1),1,'Subtract the two mean waits in minutes, then multiply by 60.'],['Number of independent draw positions',n,0,'Six replays share one draw. Count the draw positions once.']],
      choices=['Adopt the switch for all settings.','Keep testing with the longer-wait measure visible.','Count each state as an independent day.'],choice=1,
      reason='A modest average decrease coincides with a larger daily share over one hour. The settings reuse each draw. Other demand and duration settings erased the mean benefit.',
      extension='Explain why a policy selected after seeing a whole day cannot guide a manager at opening.'),
    dict(id='D02',area='Transport',title='Can one rounded survey percentage identify the denominator?',
      kind='Published aggregate check',source='reading_d02/README.md',prompt='The team wants to use a convenient percentage from an individual survey to estimate rides for households. Decide how far the arithmetic supports that step.',
      facts=[['Primary weighted cells',weights['numerator']+' and '+weights['complement']],['Primary raw counts',raw['numerator']+' and '+raw['complement']],['Secondary weighted cells',str(hit)+' and '+survey['complement']],['Secondary figure in Table 1',survey['reported_pct']+'%']],
      context='Within each pair, divide the first entry by the sum. The primary weighted and raw calculations both give 22.1% to one decimal. Treat the secondary weighted entries as rounded whole cells in a common partition for this diagnostic.',
      questions=[['Secondary percentage from the two displayed cells, one decimal',round(100*hit/total,1),1,'Divide the first weighted entry by the sum of both entries and multiply by 100.'],['Largest possible percentage under nearest-unit cell rounding, two decimals',round(100*(hit+.5)/total,2),2,'For the upper bound add 0.5 to the first cell and subtract 0.5 from its complement. The sum stays fixed.']],
      choices=['Flag the denominator and retain the study as context.','Use the percentage for every household with no vehicle.','Replace the printed percentage in the original report.'],choice=0,
      reason='The simple rounding interval misses the displayed 34.8%. Different weighting, sample restrictions or versions remain possible. Individual transport need and household vehicle availability differ.',
      extension='Which item wording, weighted denominator and timing records would let you reproduce the figure?'),
    dict(id='E05',area='Downtime',title='Did waiting four minutes improve recovery?',
      kind='Published count plus a separate simulation',source='reading_e05/README.md',prompt='A director wants one restart rule for every staffing level. First check an event count, then compare two independent staffing decisions in the exercise.',
      facts=[['Published unplanned reports',f'{m} of {t}'],['Simulated paired settings per staff level','24'],['One verifier, passes now → delayed',f'{a} → {b}'],['Two verifiers, passes now → delayed',f'{c} → {d}']],
      context='The simulated pass requires six current reviews by minute 24. In the delayed route the start moves four minutes later. Each comparison uses the same settings. The report count above is a source check and does not enter the simulation.',
      questions=[['Published share unplanned, percent to one decimal',round(100*m/t,1),1,'Use all reports as the denominator.'],['Change with two verifiers minus change with one, in passing settings',(d-c)-(b-a),0,'For each staff level subtract immediate from delayed. Subtract the one-verifier change from the two-verifier change.']],
      choices=['Require a four-minute hold regardless of staffing.','Apply the event percentage as the probability of recovery.','Test earlier verification and count unresolved items.'],choice=2,
      reason='The two changes have opposite signs. Their difference can exceed 24 because it compares changes, not unique scenarios. Earlier checking removes the apparent two-person advantage and exceptions remain.',
      extension='Describe the difference between technical availability, permission to resume and completed reconciliation.'),
    dict(id='G05',area='Operating rooms',title='Which clock changes the cancellation count?',
      kind='Synthetic blocked-transfer comparison',source='reading_g05/README.md',prompt='A planner claims that starting recovery earlier both prevented cancellations and reduced overtime. Check the operating list before accepting either part.',
      facts=[['Bookings under each rule',one['scheduled']],['Cancellations, handoff → immediate',one['cancelled']+' → '+two['cancelled']],['Overtime, handoff → immediate',one['overtime']+' → '+two['overtime']+' min'],['Shared setting','One recovery bed · 15-minute buffer']],
      context='One clock begins at handoff. The other permits recovery during a blocked transfer. The book of scheduled cases is fixed. Cases finishing under the two rules can differ.',
      questions=[['Reduction in cancellations per 100 original bookings, two decimals',round(100*difference/int(one['scheduled']),2),2,'Use cancelled cases avoided divided by all originally scheduled bookings.'],['Change in total overtime in minutes, immediate minus handoff',over,0,'Subtract the handoff total from the immediate total. Keep the sign.']],
      choices=['Report the cancellations alone.','Show both totals and verify in-room resource assumptions.','Call the change a time saving for each completed case.'],choice=1,
      reason='More cases finish but overtime increases. The changed completion set prevents a simple per-person interpretation. Resource and staffing assumptions are unverified.',
      extension='Explain why a percentage-point change in idle capacity differs from a relative decrease in idle minutes.')]
def build():
    items=data()
    view=json.dumps(items,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    lesson=['# Four questions for the committee\n','Work on a private copy. Record the source class, a hand calculation, one alternative explanation and a recommendation. Then answer the oral question. No personal details or real decisions.']
    for i,c in enumerate(items,1):
        lesson+=['## '+str(i)+' · '+c['id']+' · '+c['title'],c['kind']+'\n',c['prompt']]+['- '+a+' — '+b for a,b in c['facts']]+[c['context']]+[str(j)+'. '+v[0] for j,v in enumerate(c['questions'],1)]+['Choose a response.']+['- '+v for v in c['choices']]+[c['extension']]
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:
        for name,txt in [('START.md','\n\n'.join(lesson)+'\n'),('attempt.csv','case,denominator,first_number,second_number,decision,reason,open_issue,recheck\n')]:
            z.writestr(zipfile.ZipInfo(name,(2027,1,1,0,0,0)),txt.encode())
    return {'index.html':(D/'shell.html').read_text().replace('/*CASES*/',view).encode(),'First-attempt.zip':f.getvalue()}
if __name__=='__main__':
    for k,v in build().items():
        if '--write' in sys.argv:(D/k).write_bytes(v)
        else:assert (D/k).read_bytes()==v
