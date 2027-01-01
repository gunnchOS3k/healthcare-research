"""Independent checks, based only on local inputs and published synthetic outputs."""
import ast
import cmath
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
import json
import math
from pathlib import Path
import random
import re
from statistics import median

ROOT = Path(__file__).resolve().parent
PROJ = ROOT / '../../../projects'


def read(path):
    with path.open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))


def same(actual, expected):
    if actual != expected:
        raise ValueError(f'Observed {actual!r}, expected {expected!r}')


def near(a, b, places=6):
    if not abs(float(a)-float(b)) <= .5 * 10**-places + 1e-11:
        raise ValueError(f'Observed {a}, expected {b} at {places} decimal places')


def unique(rows, *cols):
    out = {tuple(r[c] for c in cols): r for r in rows}
    same(len(out), len(rows))
    return out


def links(p, doc, ln):
    refs = re.findall(r'\]\(([^)]+)\)', (p / (doc+'.md')).read_text().splitlines()[ln-1])
    for ref in refs:
        same((p / ref).is_file(), True)
    return len(refs)


def workforce():
    p = PROJ / 'HW-01'
    data = read(p/'cohorts.csv')
    units = ('North', 'South')
    bands = ('0-4', '5+')
    index = unique(data, 'unit', 'weekly_overtime')
    same(set(index), set(product(units, bands)))
    same(set(data[0]), set('unit weekly_overtime staff voluntary_exits_90d respondents reported_exhaustion'.split()))
    for r in data:
        same(0 <= int(r['reported_exhaustion']) <= int(r['respondents']) <= int(r['staff']), True)
    rates = {key: F(100*int(r['voluntary_exits_90d']), int(r['staff'])) for key,r in index.items()}
    same([rates[u,bands[1]] - rates[u,bands[0]] for u in units], [-1,-1])
    pooled = []
    for b in bands:
        n, e = [sum(int(index[u,b][col]) for u in units) for col in ('staff','voluntary_exits_90d')]
        pooled.append(F(100*e,n))
    pct = range(0,101,10)
    mix = read(p/'results/common_mix.csv')
    grid = read(p/'results/exit_grid.csv')
    same(sorted(int(r['north_pct']) for r in mix), list(pct))
    low = rates['South','0-4']
    slope = (rates['North','0-4']-low)/100
    for r in mix:
        base = low+slope*int(r['north_pct'])
        same([F(r[c]) for c in ('low_exit_pct','high_exit_pct','difference_pp')],[base,base-1,-1])
    keys = 'within_pp north_low_pct north_high_pct'.split()
    same(sorted(tuple(int(r[c]) for c in keys) for r in grid),list(product((-1,0,1),pct,pct)))
    rev = Counter()
    for r in grid:
        d,a,b = (int(r[c]) for c in keys)
        gap = slope*(b-a)+d
        same([F(r[c]) for c in ('low_exit_pct','high_exit_pct','difference_pp')],
             [low+slope*a,low+slope*b+d,gap])
        flip = (d < 0 < gap) or (gap < 0 < d)
        same(r['reversal'], str(flip))
        rev[d] += flip
    for f in ['run.py','test_workforce.py']:
        ast.parse((p/f).read_text(), feature_version=(3,9))
    nlinks = links(p,'A04',60)
    return {
        65: f'4 marginal rows. Low and high pooled exit rates {float(pooled[0]):g}% and {float(pooled[1]):g}%. Both units have a −1 pp contrast. No joint exit, survey or cost fields.',
        66: f'North weight in percent gives low rate {low}+{slope}×weight. All 11 common contrasts −1 pp. Strict opposite signs for {rev[-1]}, {rev[0]}, {rev[1]} of 121 each at −1, 0, +1 pp.',
        77: f'{nlinks} local links resolve. Analysis and test syntax parsed using the Python 3.9 grammar option. Original test lines 21 and 60 cover bytes and missing-response counts.'
    }


def instant(s):
    return datetime.fromisoformat(s.replace('Z','+00:00'))


def exchange():
    p = PROJ/'HI-05'
    meta = json.loads((p/'session.json').read_text())
    source = read(p/'windows.csv')
    same([int(r['end_min']) for r in source],list(range(1,13)))
    start = instant(meta['start_utc'])
    base = 'https://example.org/fhir/'
    system = base+'CodeSystem/lab-motion'
    device = base+'Device/'+meta['device_id']
    periods, comps, ids = {}, {}, {}
    for tag in 'AB':
        b = json.loads((p/f'results/bundle-{tag}.json').read_text(),parse_float=Decimal)
        same((b['resourceType'],b['type']), ('Bundle','collection'))
        by_id = {e['fullUrl']:e['resource'] for e in b['entry']}
        same((len(by_id),len(b['entry'])), (14,14))
        same(all(key.startswith(base) for key in by_id),True)
        ids[tag] = list(by_id)
        same(by_id[device]['resourceType'],'Device')
        prov = by_id[base+'Provenance/'+meta['session_id']]
        same(prov['resourceType'],'Provenance')
        targets = set(by_id)-{device,base+'Provenance/'+meta['session_id']}
        same(sorted(t['reference'] for t in prov['target']),sorted(targets))
        same(prov['agent'][0]['who']['reference'],device)
        same(instant(prov['recorded']),instant(meta['recorded_utc']))
        periods[tag] = []
        comps[tag] = []
        for j,r in enumerate(source):
            ob = by_id[base+f"Observation/{meta['session_id']}-{j+1:03}"]
            same(ob['resourceType'],'Observation')
            same(ob['device']['reference'],device)
            same(ob['code']['coding'][0]['system'],system)
            comp = ob['component']
            same([c['code']['coding'][0]['system'] for c in comp],[system]*2)
            counts = {c['code']['coding'][0]['code']:c['valueInteger'] for c in comp}
            same(counts,{'expected-packets':int(r['expected_packets']),'received-packets':int(r['received_packets'])})
            comps[tag].append(tuple(counts))
            observed = bool(r['mean_abs_gyro_dps'])
            same(('valueQuantity' in ob, 'dataAbsentReason' in ob),(observed,not observed))
            if observed:
                qty=ob['valueQuantity']
                same((qty['value'],qty['unit'],qty['code'],qty['system']),
                     (Decimal(r['mean_abs_gyro_dps']),'deg/s','deg/s','http://unitsofmeasure.org'))
            else:
                same(ob['dataAbsentReason']['coding'][0]['code'],'unknown')
            for k,second in (('start',0),('end',59)):
                val=instant(ob['effectivePeriod'][k])
                same(val,start+timedelta(minutes=j,seconds=second))
                periods[tag].append(val)
        periods[tag].append(instant(prov['recorded']))
        same({t.utcoffset() for t in periods[tag]},{timedelta(hours=0 if tag=='A' else -6)})
    # B reverses its own insertion order. Full reversal of writer A fails.
    same(ids['B'],[ids['A'][-1],ids['A'][0]]+ids['A'][1:-1][::-1])
    same(ids['B']==ids['A'][::-1],False)
    same(comps['A'],[x[::-1] for x in comps['B']])
    same(periods['A'],periods['B'])
    rollover=sum(a.date()!=b.date() for a,b in zip(periods['A'],periods['B']))
    changes=read(p/'results/mutations.csv')
    unique(changes,'path','trial')
    baseline=None
    for path in ['AA','AB','BA','BB']:
        outcomes={r['trial']:r['outcome'] for r in changes if r['path']==path}
        same(outcomes,baseline if baseline else outcomes)
        baseline=outcomes
        same(Counter(outcomes.values()),Counter(match=2,reject=15,mismatch=2))
        same({k for k,v in outcomes.items() if v=='mismatch'},{'plausible speed edit','plausible count edit'})
        same({k for k,v in outcomes.items() if v=='match'},{'reverse entries','reverse components'})
    same(len(changes),76)
    same(all(r['expected']==r['outcome'] for r in changes),True)
    script=(p/'run.py').read_text().splitlines()
    same('observations[1]' in script[266],True)
    edited=[ast.literal_eval(script[line-1].split(' = ')[1]) for line in (307,309)]
    speed=Decimal(str(edited[0])) - Decimal(source[1]['mean_abs_gyro_dps'])
    count=edited[1]-int(source[1]['received_packets'])
    same((speed,count),(Decimal('0.1'),-1))
    return {
        124:'12 observations per local bundle trace to the source, with no profile version proven by the column heading.',
        125:'Each collection has 14 distinct example.org URLs, 12 windows, one device and one provenance targeting all windows. Inclusive second labels are consecutive from +0 to +719.',
        126:f'24 endpoints and recording time are instant-equal between UTC and UTC−06:00. {rollover} date labels differ. Observation order and 12 component pairs reverse. B puts device second. A complete reversal of A would place it last.',
        127:'Four paths × 19 logged edits. Per path, 2 match, 15 reject and 2 mismatch. Sorted observation 2 has 14.2 deg/s and 59 packets. Edit assignments set 14.3 and 58 separately.',
        143:f'Source-relative change +{speed} deg/s or {count} packet. Four recorded paths identify each edited case as a mismatch.',
        144:'Both bundles use deg/s, unknown for the empty slot and the session recording instant. All paths log rejection of the unit-code and late-recording edits.',
        145:'One device and one session shared across both bundles. Readers in the same file share time parsing. No external validator result is inferred.'
    }


def clock():
    p = PROJ/'HI-03'
    clean = read(p/'clean.csv')
    faults = read(p/'faults.csv')
    expected = list(product('ABCD',range(1,13)))
    same([(r['device'],int(r['minute'])) for r in faults],expected)
    same([(r['device'],int(r['seq'])) for r in clean],list(product('ABCD',range(120))))
    rng=random.Random(20303)
    original=defaultdict(dict)
    jitter=[]
    for r in clean:
        device,s=r['device'],int(r['seq'])
        minute,j=divmod(s,10)
        minute+=1
        residual=int(r['time_ms'])-(3000+6000*s)
        nominal=residual-120*int(device=='C' and minute%3==0)
        same(nominal,math.floor(31*rng.random())-15)
        jitter.append(nominal)
        rate=0 if not j else 5+'ABCD'.index(device)+2*j+minute/10
        rad=(device=='B' and minute%2==0)
        same(r['unit'],'rad/s' if rad else 'deg/s')
        near(r['value'],rate*math.pi/180 if rad else rate,9)
        original[device,minute][j]=(residual,r['unit'],float(r['value']))
    audit=read(p/'results/audit.csv')
    rows=unique(audit,'scenario','device','minute','rule')
    same(len(rows),16*48*3)
    drifts=dict(zip('ABCD',[6,2,4,0]))
    edge=Counter()
    for f in faults:
        device,m=f['device'],int(f['minute'])
        same(int(f['drift_step_ms']),drifts[device])
        for state in range(16):
            active=[name for i,name in enumerate(('clock','gap','copy','unit')) if state & 2**i]
            case='+'.join(active) or 'clean'
            key=(case,device,str(m))
            slots=original[device,m]
            retained=set(range(int(f['gap']) if 'gap' in active else 0,10))
            repeated={7} & retained if 'copy' in active and f['copy']!='none' else set()
            conflict=repeated if f['copy']=='conflict' else set()
            changed={8} & retained if 'unit' in active and f['unit_edit']!='none' else set()
            err={j:slots[j][0]+(drifts[device]*(10*m-10+j) if 'clock' in active else 0)
                 for j in retained}
            if state==15:
                edge.update(map(abs,err.values()))
            bad={j for j,x in err.items() if abs(x)>250}
            truth={k for k,v in [('gap',len(retained)<10),('copy',repeated),('unit',changed),('clock',bad)] if v}
            valid=len(retained-(bad|changed|conflict))
            delivered=len(retained)+len(repeated)
            for rule in ['rows','strict','reconcile']:
                r=rows[key+(rule,)]
                same((int(r['delivered']),int(r['valid']),set(r['truth'].split())),(delivered,valid,truth))
                if rule=='rows':
                    flags={'length'} if delivered!=10 else set()
                    credit=delivered
                else:
                    strict=(rule=='strict')
                    wrong={j for j in retained if strict and slots[j][1]=='rad/s'}
                    if changed:
                        if f['unit_edit']=='unknown':
                            wrong.add(8)
                        elif strict:
                            wrong ^= {8}
                    badtime={j for j,x in err.items() if abs(x)>(50 if strict else 250)}
                    flags={k for k,v in [('gap',len(retained)<10),('copy',repeated),
                                          ('unit',wrong),('clock',badtime)] if v}
                    credit=len(retained-(badtime|wrong|(repeated if strict else conflict)))
                same((set(r['alarms'].split()),int(r['credited'])),(flags,credit))
    residual=original['A',1][9][0]+9*6
    same(residual,56)
    same([rows['clock+gap+copy+unit','A','1',r]['credited'] for r in ['rows','strict','reconcile']],
         ['10','6','8'])
    same({int(r['gap']) for r in faults},{0,1,2,3,10})
    same({r['copy'] for r in faults},{'none','same','conflict'})
    same({r['unit_edit'] for r in faults},{'none','unknown','flip'})
    # The values of an altered label and added copy are unobservable in the count ledger.
    script=(p/'run.py').read_text().splitlines()
    same('1 if copy=="conflict" else 0' in script[68],True)
    same('"km/h"' in script[63] and '"rad/s" if u=="deg/s" else "deg/s"' in script[65],True)
    counted=lambda c,x: sum(r[c]==x and r['gap']!='10' for r in faults)
    return {
        156:'480 rows in device then sequence order. Each device has sequence 0–119, 10 per window. All 48 window keys survive in each rule and intervention set.',
        157:f'480 seeded residuals reproduced with range {min(jitter)} to {max(jitter)} ms after subtracting the C shifts. 48 leading zeros and 60 rad/s labels verified against the rate formula.',
        158:f'Drift uses global sequence × 6, 2, 4 or 0. In the full edit set {edge[50]} retained identities land at |50| ms and {edge[250]} at |250| ms.',
        159:f"All five gap sizes present. {sum(r['gap']=='10' for r in faults)} whole windows disappear before repeat or unit edits and still have audit rows.",
        160:f"Full edits retain {counted('copy','same')} identical repeats and {counted('copy','conflict')} conflicts at index 7. The +1 assignment is in code. The ledger records conflict status only.",
        161:f"Full edits retain {counted('unit_edit','unknown')} unknown and {counted('unit_edit','flip')} interchanged labels at index 8. A swapped recognized unit can escape a unit alarm.",
        162:'2,304 audit rows reproduced from residuals and slot sets. Count uses rows, strict removes repeats, both clock tests use inclusive limits, and reconciliation rejects conflicts.',
        167:f'A1 sequence 9 has 57,002 − 57,000 + 9×6 = {residual} ms. Lost 0, repeated 7 and relabeled 8. Delivered 10, valid 8, credited 10 / 6 / 8 for rows / strict / reconciliation.'
    }


def forecast():
    p=PROJ/'AI-01'
    data=read(p/'demand.csv')
    dates=[date.fromisoformat(r['date']) for r in data]
    same(dates,[date(2025,1,6)+timedelta(days=i) for i in range(175)])
    compare=unique(read(p/'results/predictions.csv'),'area','target','model')
    sensitivity=unique(read(p/'results/neighbors.csv'),'group','k')
    same((len(compare),len(sensitivity)),(1792,21))
    pairs=defaultdict(list)
    ties=changed=0
    for area in ('Meadow','Harbor','Central','Market'):
        group='low' if area in ('Meadow','Harbor') else 'high'
        for t in range(63,175):
            # Reverse indices 1..63 to make unavailable dates impossible to read.
            history={t-i:int(data[i][area]) for i in range(t-63,t)}
            span=lambda lag:sum(history[lag+i] for i in range(1,8))
            distance={k:abs(span(k)-span(0)) for k in range(7,57,7)}
            lags=sorted(distance,key=lambda k:(distance[k],k))
            alternate=sorted(distance,key=lambda k:(distance[k],-k))
            forecast=lambda ks:F(sum(history[k] for k in ks),len(ks))
            ties+=distance[lags[2]]==distance[lags[3]]
            changed+=forecast(lags[:3])!=forecast(alternate[:3])
            forecasts={'lag7':history[7],'mean7':F(span(0),7),'weekday4':forecast([7,14,21,28]),
                       'neighbors3':forecast(lags[:3])}
            actual=int(data[t][area])
            for model,value in forecasts.items():
                r=compare[area,dates[t].isoformat(),model]
                same((r['group'],r['origin'],int(r['window']),int(r['actual'])),
                     (group,dates[t-1].isoformat(),1+(t-63)//28,actual))
                same(r['selected_lags'],' '.join(map(str,lags[:3])) if model=='neighbors3' else '')
                near(r['forecast'],value)
            for k in (1,3,5):
                error=forecast(lags[:k])-actual
                for g in ('all',group,area):
                    pairs[g,str(k)].append((actual,error))
    for key,seq in pairs.items():
        r=sensitivity[key]
        same((int(r['days']),int(r['actual'])),(len(seq),sum(a for a,_ in seq)))
        near(r['mae'],sum(abs(e) for _,e in seq)/len(seq))
        near(r['shortfall'],sum(max(0,-e) for _,e in seq))
    return {
        178:f'1,792 predictions match from {dates[63]} to {dates[-1]}. Four 28-day windows across four areas. Lags 1–63 only, earliest input {dates[0]}.',
        179:f'448 ordered lag triples agree. {ties} ties at the third vs fourth cutoff. Choosing longer lags within ties changes {changed} forecasts. MAE and shortage totals agree for all 21 k × group summaries.'
    }


def waveform(name,t):
    if name=='pulse':
        return .35+7*cmath.exp(-((t-2)/.16)**2)
    if name=='cycle':
        return 3*cmath.sin(2*math.pi*t)
    if name=='mixed':
        return 2*cmath.sin(math.pi*t)+cmath.sin(5*math.pi*t)
    raise ValueError(name)


def cross(a,b):
    return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))


def measures(trace,mask):
    kept={i:v for i,v in enumerate(trace) if i not in mask}
    adjacent=[math.dist(x,kept[i-1]) for i,x in kept.items() if i-1 in kept]
    rms=lambda xs: math.sqrt(sum(x*x for x in xs)/len(xs)) if xs else None
    norms=[math.hypot(*x) for x in kept.values()]
    return len(kept),len(adjacent),dict(x_rms=rms([x[0] for x in kept.values()]),
                   vector_rms=rms(norms),peak=max(norms),step_rms=rms(adjacent))


def motion():
    p=PROJ/'WR-01'
    raw=read(p/'traces.csv')
    axis=(.8,.6,0.)
    lever=(0.,0.,.05)
    tangent=cross(axis,lever)
    same(round(math.hypot(*axis),10),1)
    same(sum(a*b for a,b in zip(axis,lever)),0.)
    same(tuple(round(t/.05,10) for t in tangent),(.6,-.8,0.))
    names=('cycle','pulse','mixed')
    same([(r['motion'],int(r['sample'])) for r in raw],list(product(names,range(200))))
    for r in raw:
        i=int(r['sample'])
        t=i/50
        same(int(r['ms']),20*i)
        v=waveform(r['motion'],t+1e-20j)
        rate=v.real
        derivative=v.imag/1e-20
        for a,w,u,s,c in zip('xyz','xyz',axis,tangent,cross(axis,tangent)):
            near(r['a'+a],s*derivative+c*rate**2+u*.15*math.sin(3*math.pi*t),9)
            near(r['w'+w],u*math.degrees(rate),9)
    rot=read(p/'rotations.csv')
    matrices={}
    for r in rot:
        values=[F(r[k]) for k in 'abcdefghi']
        vectors=[tuple(values[i:i+3]) for i in (0,3,6)]
        same(cross(*vectors[:2]),vectors[2])
        for x,y in product(range(3),repeat=2):
            same(sum(a*b for a,b in zip(vectors[x],vectors[y])),int(x==y))
        matrices[r['frame']]=(int(r['start']),vectors)
    same(set(matrices),{'quarter','tilt','native','remount'})
    same(matrices['quarter'],(0,[(0,-1,0),(1,0,0),(0,0,1)]))
    same(matrices['remount'],(100,matrices['quarter'][1]))
    same(matrices['native'],(0,[(1,0,0),(0,1,0),(0,0,1)]))
    same(matrices['tilt'],(0,[(F(3,5),0,F(4,5)),(0,1,0),(F(-4,5),0,F(3,5))]))
    masks=unique(read(p/'masks.csv'),'loss','seed')
    same(set(masks),{('intact','0')} | set(product(['scattered','burst'],map(str,range(6101,6121)))))
    for k,r in masks.items():
        missing=set(map(int,r['missing'].split()))
        same(len(missing),40 if k[0]!='intact' else 0)
        same(missing<=set(range(200)),True)
        if k[0]=='burst':
            same(max(missing)-min(missing),39)
    pulse=[tuple(float(r[k]) for k in ['wx','wy','wz']) for r in raw if r['motion']=='pulse']
    ref=measures(pulse,set())[2]
    spin=[(-y,x,z) for x,y,z in pulse]
    remount=[r for r in read(p/'results/features.csv') if
             (r['motion'],r['channel'],r['frame'],r['loss'])==('pulse','gyro','remount','intact')]
    same(len(remount),1)
    at100=measures(pulse[:100]+spin[100:],set())[2]
    for name,v in at100.items():
        near(remount[0][name],v,7)
    for pos in (99,101):
        alt=measures(pulse[:pos]+spin[pos:],set())[2]
        same(abs(alt['x_rms']-at100['x_rms'])>1e-6,True)
    group=defaultdict(list)
    select=lambda file:[r for r in read(p/'results'/file) if
         (r['motion'],r['channel'],r['frame'])==('pulse','gyro','quarter')]
    feature=unique(select('features.csv'),'loss','seed')
    summary=unique(select('stability.csv'),'loss','feature')
    same((len(feature),len(summary)),(41,12))
    for k,r in masks.items():
        n,pairs,stats=measures(spin,set(map(int,r['missing'].split())))
        out=feature[k]
        same((int(out['samples']),int(out['pairs'])),(n,pairs))
        for name,x in stats.items():
            near(out[name],x,7)
            group[k[0],name].append(abs(x/ref[name]-1)*100)
    for key,series in group.items():
        n=len(series)
        row=summary[key]
        same([int(row[c]) for c in ('trials','defined')],[n,n])
        near(row['median_pct'],median(series),7)
        near(row['p90_pct'],sorted(series)[math.ceil(.9*n)-1],7)
        near(row['worst_pct'],max(series),7)
    return {
        198:'Unit vector perpendicular to the 5 cm radius. Cross product divided by radius gives (0.6, −0.8, 0). Each trace has 200 samples 20 ms apart, final timestamp 3,980 ms.',
        199:'Complex-step derivatives and double cross products reproduce 3,600 components to displayed precision. Pulse gyro features use the stored decimal samples.',
        200:'Cycle frequency 1 Hz. All 200 rows match. Tangential acceleration magnitude at zero is 0.3π m/s².',
        201:'Pulse apex at index 100 gives 7.35 rad/s and z acceleration −2.701125 m/s². All 200 rows match including the Gaussian derivative.',
        202:'Mixed frequencies 0.5 and 2.5 Hz. Initial derivative 7π rad/s². All 200 rows match.',
        203:'All four matrices have orthogonal unit rows and right-handed cross products. Remount uses quarter matrix from index 100. Intact pulse gyro X RMS agrees at 100 and distinguishes both adjacent starts.',
        205:'Pulse gyro quarter turn, 41 sample and adjacency counts and 164 feature values agree. Steps require consecutive original indices.',
        206:'12 pulse gyro quarter-turn summaries agree with intact native references. Rank 18 of 20 for each loss. All selected denominators defined.',
        208:'20 common seed IDs per loss type. Each removes 40 samples. Pulse gyro peak P90 changes 1.4765298% scattered and 92.4067413% burst after a quarter turn.'
    }


def packet_pattern(pattern,shift):
    # Inverse mapping from session clock to the index before rotation.
    counts=[]
    for j in range(60):
        origin=(j-shift)%60
        absent=((pattern in ('burst','mixed') and origin<6) or
                (pattern=='scattered' and origin%10==0))
        partial=((pattern=='partial' and origin%10==0) or
                 (pattern=='mixed' and 30<=origin<36))
        counts.append(0 if absent else 55 if partial else 60)
    return tuple(counts)


def review_log(packets,limit,width,setup):
    held=[n*100 < limit*60 for n in packets]
    # Backlog after the last batch is reduced by one interarrival interval.
    backlog=0
    log=[]
    for end in range(width,61,width):
        ready=end*60
        wait=max(0,backlog-width*60)
        backlog=wait+setup+width*5+25*sum(held[end-width:end])
        for j in range(end-width,end):
            log.append((j+1,packets[j],int(held[j]),ready,ready+wait,
                        ready+backlog,backlog+(end-1-j)*60))
    return log


def workflow():
    p=PROJ/'DH-01'/'results'
    settings='pattern threshold_pct width_min setup_sec'.split()
    summaries=unique(read(p/'summary.csv'),*settings)
    sessions=unique(read(p/'sessions.csv'),*settings,'shift')
    burst=unique(read(p/'burst.csv'),'width_min','minute')
    same((len(summaries),len(sessions),len(burst)),(90,5400,180))
    patterns=('clean','scattered','burst','partial','mixed')
    counts={name:len({packet_pattern(name,s) for s in range(60)}) for name in patterns}
    same(list(counts.values()),[1,10,60,10,60])
    borderline=0
    for name,limit,width,setup in product(patterns,(90,95),(1,2,4),(0,15,45)):
        key=tuple(map(str,(name,limit,width,setup)))
        lags=[]
        holds=[]
        overruns=[]
        for s in range(60):
            packets=packet_pattern(name,s)
            log=review_log(packets,limit,width,setup)
            if (name,s,limit,setup)==('burst',0,95,45):
                for entry in log:
                    row=burst[str(width),str(entry[0])]
                    same(tuple(int(row[c]) for c in 'minute packets held ready_sec start_sec finish_sec lag_sec'.split()),entry)
            lag=[v[-1] for v in log]
            held=[v[-1] for v in log if v[2]]
            end=log[-1][5]-3600
            work=60*5+len(held)*25+60//width*setup
            out=sessions[key+(str(s),)]
            same([int(out[c]) for c in 'held reviews work_sec breaches overrun_sec'.split()],
                 [len(held),60//width,work,sum(h>180 for h in held),end])
            same(out['worst_hold_sec'],str(max(held,default='')))
            near(out['mean_lag_sec'],F(sum(lag),60),4)
            lags.extend(lag)
            holds.extend(held)
            overruns.append(end)
        row=summaries[key]
        same([int(row[c]) for c in 'held reviews work_sec max_overrun_sec'.split()],
             [len(holds)//60,60//width,work,max(overruns)])
        same(row['worst_hold_sec'],str(max(holds,default='')))
        near(row['mean_lag_sec'],F(sum(lags),len(lags)),4)
        if holds:
            near(row['breach_pct'],F(100*sum(v>180 for v in holds),len(holds)),4)
        else:
            same(row['breach_pct'],'')
        borderline+=holds.count(180)
    return {
        284:'5,400 session rows × 60 slots replayed. Every template starts with 3,600 expected packets. Review completes after minute 60 when work remains.',
        285:'Six dispersed empty slots from 1 every 10 minutes. 3,240 packets per session and only 10 unique rotations.',
        286:'Contiguous six-slot absence also yields 3,240 packets. All 180 detailed rows for three widths at the reference setting match.',
        287:'Six slots at 55 leave 3,570 packets. Their completeness lies above 90% and below 95%, so they switch classification.',
        288:'Six empty and six partial slots leave 3,210 packets, with 6 and 12 holds at 90% and 95% respectively.',
        289:'Inverse rotation yields 1, 10, 60, 10, 60 distinct packet schedules for clean, scattered, burst, partial, mixed. All 60 shifts per setting retained.',
        290:'Backlog recursion matches all sessions. Active seconds = 300 + 25 × held + setup × (60 / width), irrespective of idle time.',
        291:f'90 setting summaries agree. {borderline} held-slot entries have exactly 180 s lag and stay outside breaches. Denominator zero yields blank worst lag and breach rate.',
        295:'15 settings at 95% and 45 s setup, including the four-minute burst case with 15 reviews, 1,125 active seconds, 165 s mean lag and 70.8333% over target.'
    }


def qi():
    p=PROJ/'HQ-05'
    source=read(p/'weeks.csv')+read(p/'audit.csv')
    names=('baseline','prompt','revised','followup')
    same([(int(r['week']),r['phase']) for r in source],[(i+1,names[i//4]) for i in range(16)])
    same(['invalid_complete' in r for r in source],[False]*12+[True]*4)
    links_count=links(p,'QI01',68)
    def totals(name,drop=0):
        return tuple(sum(int(r[k]) for r in source if r['phase']==name and int(r['week'])!=drop)
                     for k in ('eligible','complete','total_minutes'))
    def evaluate(r,name,target=95,minutes=1,drop=0,invalid=0,hidden=0):
        n,b,t=totals('baseline',drop)
        d,a,m=totals(name,drop)
        a-=invalid
        mean=F(m,d)+hidden
        change=mean-F(t,n)
        for k,v in [('mean_min',mean),('change_min',change),('complete_pct',F(100*a,d)),('baseline_min',F(t,n))]:
            if k in r:
                near(r[k],v)
        if 'eligible' in r:
            same((int(r['eligible']),int(r['complete'])),(d,a))
        same(r['meets_both'],str(100*a>=target*d and change<=minutes))
    phases=unique(read(p/'results/phases.csv'),'phase')
    for name in names:
        row=phases[name,]
        evaluate(row,name)
        if name!='followup':
            same((row['invalid_complete'],row['audited_pct'],row['audited_meets_both']),('','',''))
    nbad=sum(int(r['invalid_complete']) for r in source[12:])
    follow=phases['followup',]
    same(int(follow['invalid_complete']),nbad)
    d,a,m=totals('followup')
    near(follow['audited_pct'],F(100*(a-nbad),d))
    same(follow['audited_meets_both'],'False')
    thresholds=unique(read(p/'results/thresholds.csv'),'phase','target_pct','allowance_min')
    omissions=unique(read(p/'results/omissions.csv'),'phase','omitted_week')
    audit=unique(read(p/'results/audit_sensitivity.csv'),'phase','reclassified','added_min')
    same((len(thresholds),len(omissions),len(audit)),(36,24,90))
    for i,name in enumerate(names[1:],1):
        for target,minutes in product([90,95,97],(0,F(1,2),1,4)):
            r=thresholds[name,str(target),'0.500000' if minutes==F(1,2) else str(minutes)]
            evaluate(r,name,target,minutes)
        for week in [1,2,3,4]+list(range(4*i+1,4*i+5)):
            r=omissions[name,str(week)]
            same(r['omitted_phase'],source[week-1]['phase'])
            evaluate(r,name,drop=week)
        for invalid,quarters in product(range(6),range(5)):
            r=audit[name,str(invalid),f'{quarters/4:.6f}']
            evaluate(r,name,invalid=invalid,hidden=F(quarters,4))
    check=audit['followup',str(nbad),'0.000000']
    same((follow['audited_pct'],follow['audited_meets_both']),(check['complete_pct'],check['meets_both']))
    return {
        473:'Weeks 1–12 have three ordered four-week phases with no invalid-count column. Weeks 13–16 form the separate follow-up including audit counts.',
        474:f'Revised hits both limits exactly at 114/120 and +1 minute. Follow-up fails after {nbad} exclusions, {a-nbad}/{d} instead of {a}/{d}. No verified baseline.',
        475:f'All 36 threshold, 24 omission and 90 error/time combinations replay with exact ratios. Follow-up at ({nbad}, 0) matches the recorded audit.',
        488:f'{links_count} links resolve. The first table has 12 weeks, the second 4. Phase and sensitivity results were checked separately from linked test code.'
    }
