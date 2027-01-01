"""Alternative checks on each row without importing the experiment or calculator."""
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from itertools import combinations
from records import HOME, inputs, read, require


def read_result(name):
    return read(HOME/'results'/(name+'.csv'))


def equal(row, **values):
    for name, expected in values.items():
        require(row[name]==str(expected), f'{row} differs at {name}, expected {expected}')


def unique(rows, fields, size):
    require(len(rows)==len({tuple(r[k] for k in fields) for r in rows})==size, 'Table keys')


def distances(itineraries):
    rows = read_result('travel')
    unique(rows,['route','last_day','service','town_offset'],84)
    base = {r['id']:(int(r['km_one_way']),int(r['same_week_returns'])) for r in itineraries}
    for r in rows:
        km, n = base[r['route']]
        d = int(r['last_day'])
        days = {1:[0],2:[0,d],3:[0,1,d]}[n]
        require(d in ((0,) if n==1 else (2,6,7)) and r['service'] in
                (('same',) if n==1 else ('same','split')) and
                int(r['town_offset']) in (-1,0,1),'Date or measurement')
        # An arbitrary known Saturday supplies a weekday calendar, independent of route data.
        dates = [date(2000,1,1)+timedelta(days=i) for i in days]
        spans = dict(grouped=0, fixed=0, all_sites=0)
        for count in range(1,n+1):
            for seq in combinations(dates,count):
                if (max(seq)-min(seq)).days>6:
                    continue
                spans['all_sites']=count
                if count>1 and r['service']=='split' and dates[-1] in seq:
                    continue
                spans['grouped']=count
                if len({s.isocalendar()[:2] for s in seq})==1:
                    spans['fixed']=count
        # Symmetric legs make the single-trip and multiple-trip tests equivalent
        # to the threshold on total kilometres of the best subset.
        flags = {k:int(v*2*km>=200) for k,v in spans.items()}
        town = km + int(r['town_offset'])
        wa = int(town>=101)
        equal(r,nsw_screen=flags['grouped'],wa_screen=wa,difference=flags['grouped']-wa,
              matched_km=spans['grouped']*km*2,calendar_miss=flags['grouped']-flags['fixed'],
              pooled_extra=flags['all_sites']-flags['grouped'],residence_km=km,
              town_km=town,total_km=2*km*n)
    return len(rows)


def evidence():
    codes = {'treatment_checked':'T','service_checked':'S','channel_checked':'C','promotion_reviewed':'P'}
    original = dict(r1='TSC',r2='TC',r3='S',r4='TSC',r5='CP',r6='TSCP')
    rewrites = {'none':set(),'replace':{'r4','r5','r6'},'add':{'r1','r2','r3'}}
    fields = ['jurisdiction','copy_edit','channel','match']
    summaries, detail = read_result('reviews'),read_result('questions')
    unique(summaries,fields,36)
    unique(detail,fields+['case','question'],576)
    key=lambda r:tuple(r[k] for k in fields)
    by_setting = defaultdict(dict)
    for r in detail:
        by_setting[key(r)][r['case'],codes[r['question']]]=r
    for row in summaries:
        region, edit, medium, policy = key(row)
        require(region in ('US','UK') and medium in ('email','sms') and
                policy in ('id','version','reset'), 'Unknown control')
        visible_count = concealed = extra = false = incomplete = total = 0
        block = by_setting[key(row)]
        for case, letters in original.items():
            revised = case in rewrites[edit]
            changed = medium=='sms'
            required = set('TC' if region=='US' else 'SC')
            if case in ('r4','r5','r6') or edit=='add':
                required.add('P')
            available = set(letters)
            current = available - (set('TSP') if revised else set()) - (set('C') if changed else set())
            shown = available if policy=='id' else (set() if policy=='reset' and (revised or changed) else current)
            missed, reference = required - shown, required - current
            visible_count += len(missed)
            concealed += len(reference - missed)
            extra += len(missed - reference)
            false += int(bool(reference) and not missed)
            incomplete += int(bool(missed))
            total += len(required)
            for c in required:
                equal(block[case,c],previous=int(c in available),text_changed=int(revised),
                      channel_changed=int(changed),reference_gap=int(c in reference),
                      visible_gap=int(c in missed),hidden=int(c in (reference-missed)),
                      extra=int(c in (missed-reference)))
        equal(row,gaps=visible_count,hidden=concealed,extra=extra,falsely_complete=false,
              incomplete=incomplete,questions=total)
    return len(summaries),len(detail)


def least(deficits, quantities):
    if any(d>0 and not q for d,q in zip(deficits,quantities)):
        return None
    def covers(value):
        return all(value*q>=d for d,q in zip(deficits,quantities))
    low, high = -1, max([0,*deficits])
    while high-low>1:
        trial = (low+high)//2
        if covers(trial):
            high = trial
        else:
            low = trial
    require(covers(high) and (high==0 or not covers(high-1)), 'Non-minimal fee')
    return high


def money(cents):
    return 'undefined' if cents is None else f'{Decimal(cents)/100:.2f}'


def bills(months):
    fields = ['demand_pct','denial_pct','support_usd','period_months']
    summary, detail = read_result('fees'), read_result('periods')
    unique(summary,fields,108)
    unique(detail,fields+['first_month'],324)
    key=lambda r:tuple(int(r[f]) for f in fields)
    periods={(key(r),int(r['first_month'])):r for r in detail}
    for r in summary:
        multiplier, loss, grant, size = key(r)
        require(multiplier in (50,100,150) and loss in (0,20,35,100) and
                grant in (0,1200,2400) and size in (1,3,6), 'Unexpected parameters')
        counts, charges, paid = [[0]*(6//size) for _ in range(3)]
        for m in months:
            k = (int(m['month'])-1)//size
            n = int(Decimal(m['visits'])*multiplier/100)
            counts[k] += n
            charges[k] += 1200*(n+200)
            paid[k] += n - (n*loss+99)//100
        residual = [c-grant*size*100 for c in charges]
        deficits = [c-4500*p for c,p in zip(charges,paid)]
        balances = [grant*size*100-d for d in deficits]
        for k,n in enumerate(counts):
            equal(periods[key(r),k*size+1],last_month=(k+1)*size,visits=n,paid=paid[k],
                  cost_usd=money(charges[k]),residual_usd=money(residual[k]),
                  floor_usd=money(least([residual[k]],[paid[k]])),net_at_45_usd=money(balances[k]),
                  min_support_at_45_usd=money(least([deficits[k]],[size])))
        equal(r,floor_usd=money(least(residual,paid)),
              impossible_periods=sum(d>0 and not p for d,p in zip(residual,paid)),
              uncovered_at_45=sum(n<0 for n in balances),
              shortfall_at_45_usd=money(-sum(n for n in balances if n<0)),
              net_at_45_usd=money(sum(balances)),
              min_support_at_45_usd=money(least(deficits,[size]*len(deficits))),
              visits=sum(counts),paid=sum(paid),cost_usd=money(sum(charges)))
    return len(summary),len(detail)


if __name__=='__main__':
    routes, _, schedule=inputs()
    print('Calendar and subset checks',distances(routes))
    print('Manual evidence map by setting and item', evidence())
    print('Integer threshold searches by setting and settlement', bills(schedule))
