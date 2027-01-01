"""Deterministic synthetic replay. No human data or external dependencies."""
import argparse
import cmath
import csv
import hashlib
import math
import statistics as st
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def read(folder):
    label={}
    with (folder/'labels.csv').open() as f:
        for key,v,n in list(csv.reader(f))[1:]:
            if not key or key in label or int(n)<=0:
                raise ValueError('Invalid trace labels')
            label[key]=(int(v),int(n))
    data={k:[] for k in label}
    with (folder/'signals.csv').open() as f:
        for k,t,y in list(csv.reader(f))[1:]:
            if k not in data or len(data[k])!=int(t) or not math.isfinite(float(y)):
                raise ValueError('Invalid timestamp or sample')
            data[k].append(float(y))
    if any(len(y)!=label[k][1] for k,y in data.items()):
        raise ValueError('Missing samples')
    return [(k,label[k][0],y) for k,y in data.items()]


def spectrum(y,rate,gap):
    seq=[(j/rate,value) for j,value in enumerate(y[::80//rate]) if
         gap=='none' or (gap=='start' and j>=rate) or
         (gap=='center' and not rate<=j<3*rate) or (gap=='alternate' and j%2==0)]
    avg=st.mean(v for t,v in seq)
    def power(bin_number):
        return round(abs(sum((v-avg)*cmath.exp(-2j*math.pi*t*bin_number/4) for t,v in seq))**2,8)
    return max(range(1,2*rate),key=power)/4


def peaks(y,minimum=0):
    result=[]
    start=None
    for i,v in enumerate(y+[0]):
        if v>.5 and start is None:
            start=i
        elif v<=.5 and start is not None:
            peak=max(range(start,i),key=y.__getitem__)
            if not result or peak-result[-1]>=minimum:
                result.append(peak)
            start=None
    return result


def consistency(y,how):
    p=peaks(y)
    dt=[(b-a)/20 for a,b in zip(p,p[1:])]
    if how=='count':
        return max(0,1-abs(len(p)-10)/10)
    if not dt:
        return 0
    if how=='pace':
        return max(0,1-st.mean(abs(x-1) for x in dt))
    return max(0,1-st.pstdev(dt)/st.mean(dt))


def trigger(y,threshold,how):
    entered=False
    high=quiet=0
    for t,v in enumerate(y):
        if v<threshold:
            quiet+=1
            high=0
            continue
        high+=1
        if how=='once' or (how=='hold' and high>=3) or (how=='twice' and entered and quiet>=2):
            return t
        entered=True
        quiet=0
    return None


def write(path,names,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(names.split())
        for row in rows:
            w.writerow([round(v,6) if isinstance(v,float) else v for v in row])


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    waves,bouts,commands,tasks=[read(ROOT/f'WR-0{i}'/'inputs') for i in range(2,6)]
    assert list(map(len,[waves,bouts,commands,tasks]))==[40,240,240,8]
    chart=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 455" font-family="sans-serif">',
           '<title>Signals recovered within one quarter Hz</title><rect width="680" height="455" fill="white"/>',
           '<text x="20" y="29">Synthetic frequency recovery · 40 traces per setting</text>']
    scores, log=[],[]
    for rate,gap in product([8,16,40],['none','start','center','alternate']):
        code=f'{rate}-{gap}'
        errors=[]
        aliases=0
        for k,f,y in waves:
            found=spectrum(y,rate,gap)
            errors.append(abs(found-f))
            aliases+=int(f>rate/(4 if gap=='alternate' else 2))
            log.append([code,k,f,found,errors[-1]])
        ok=sum(x<=.25 for x in errors)
        scores.append([code,len(errors),ok,100*ok/len(errors),st.mean(errors),aliases])
        h=32+len(scores)*33
        chart.extend([f'<text x="20" y="{h}">{code}</text>',
                      f'<rect x="160" y="{h-14}" width="{ok*10}" height="16" fill="#156764"/>',
                      f'<text x="586" y="{h}">{ok}/40</text>'])
    (out/'recovery.svg').write_text('\n'.join(chart+['</svg>\n']))
    write(out/'WR-02.csv','setting traces recovered within_pct mae_hz alias_count',scores)
    write(out/'frequency.csv','setting trace known_hz estimated_hz error_hz',log)
    scores, log=[],[]
    for pace,how in product(['usual','fast','slow','vary'],['count','pace','relative']):
        code=pace+'-'+how
        test=[(k,v,consistency(y,how)) for k,v,y in bouts if k.startswith(pace)]
        false=sum(int(v==10 and s<.95) for k,v,s in test)
        detected=sum(int(v==9 and s<.95) for k,v,s in test)
        scores.append([code,len(test),false,detected,100*(30-false+detected)/60,st.mean(x[2] for x in test)])
        log.extend([[code,k,v,s,int(s<.95)] for k,v,s in test])
    write(out/'WR-03.csv','setting trials complete_flagged drops_detected correct_pct mean_score',scores)
    write(out/'consistency.csv','setting trace known score flagged',log)
    scores,log=[],[]
    for extent,threshold,how in product(['full','small'],[.45,.75],['once','hold','twice']):
        code=f'{extent}-{threshold}-{how}'
        test=[(k,v,trigger(y,threshold,how)) for k,v,y in commands if k.startswith(extent)]
        latency=[(t-5)*50 for k,v,t in test if v and t is not None]
        wrong=sum(int(not v and t is not None) for k,v,t in test)
        scores.append([code,60,60,len(latency),wrong,60-len(latency),st.mean(latency) if latency else -1,int(bool(latency))])
        log.extend([[code,k,v,-1 if t is None else t] for k,v,t in test])
    write(out/'WR-04.csv','setting commands idle activated unintended missed latency_ms evaluable',scores)
    write(out/'triggers.csv','setting trace intent trigger_sample',log)
    scores,log=[],[]
    for mode,pause,seconds in product(['fixed','vary'],[0,20],[.25,.55,1.1]):
        code=f'{mode}-{pause}-{seconds}'
        counts={}
        for k,truth,y in tasks:
            if k.startswith(f'{mode}-{pause}-'):
                events=peaks(y,round(seconds*20))
                counts[k[-1]]=(truth,len(events))
                log.extend([[code,k,t] for t in events])
        a,x=counts['A']
        b,y=counts['B']
        scores.append([code,a,b,x,y,abs(a-x)+abs(b-y),int((a-b)*(x-y)<0),int(x==y)])
    write(out/'WR-05.csv','setting actual_A actual_B counted_A counted_B abs_error reversal tied',scores)
    write(out/'peaks.csv','setting trace accepted_sample',log)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
