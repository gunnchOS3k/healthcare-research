"""Nonhuman tabular check, original controls and separate synthetic simulations."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from math import pi,sin,cos,sqrt,fsum,hypot
from pathlib import Path
from zipfile import ZipFile,ZipInfo
import argparse
import csv

from illustrate import draw
from factors import matrix,apply,transpose,inverse,components,transfer

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[2]/'projects/WR-01'
GAPS = {'intact':set(),'front':set(range(40)),'center':set(range(80,120)),'spread':set(range(0,200,5))}
DURATIONS = {'slow':1.6,'fast':.4}


def check():
    for row in (ROOT/'freeze.sha256').read_text().splitlines():
        expected,path = row.split('  ')
        if sha256((ROOT/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('Changed input '+path)


def read(file):
    with file.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def write(out,name,fields,rows):
    with (out/(name+'.csv')).open('x',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        header = fields.split()
        writer.writerow(header)
        for r in rows:
            if len(r)!=len(header):
                raise ValueError(name+' width')
            writer.writerow(0.0 if isinstance(v,float) and abs(v)<5e-11 else
                            round(v,10) if isinstance(v,float) else v for v in r)


def load():
    motions = defaultdict(list)
    for r in read(BASE/'traces.csv'):
        w = motions[r['motion']]
        if int(r['sample'])!=len(w) or int(r['ms'])!=len(w)*20:
            raise ValueError('unexpected sample')
        w.append(tuple(float(r[k]) for k in ('wx','wy','wz')))
    if len(motions)!=3 or any(len(v)!=200 for v in motions.values()):
        raise ValueError('motion count')
    matrices = {(int(r['system']),int(r['calibration'])):matrix(r)
                for r in read(ROOT/'inputs/coefficients.csv')}
    if set(matrices)!=set(product((1,2,3),(1,2))):
        raise ValueError('matrix count')
    return motions,matrices


def benchmark(out,matrices):
    # Complete calculations before looking up published reference numbers.
    calculated = [(s,n,method,components(c,method)) for (s,n),c in matrices.items()
                  for method in ('polar','linear','log')]
    summaries = {(int(r['system']),int(r['calibration'])):r for r in read(ROOT/'targets.csv')}
    rows = []
    for s,n,method,estimates in calculated:
        for quantity,v in estimates.items():
            goal = float(summaries[s,n][quantity])
            rows.append((s,n,method,quantity,goal,v,v-goal,int(abs(v-goal)<=1e-5)))
    write(out,'benchmark','system calibration method quantity printed_mrad computed_mrad difference_mrad within_tolerance',rows)


def rms(values):
    return sqrt(fsum(v*v for v in values)/len(values))


def features(series,missing):
    kept = {i:v for i,v in enumerate(series) if i not in missing}
    speed = [hypot(*v) for v in kept.values()]
    steps = [hypot(*(x-y for x,y in zip(v,kept[i-1]))) for i,v in kept.items() if i-1 in kept]
    return len(kept),len(steps),rms([v[0] for v in kept.values()]),rms(speed),max(speed),rms(steps)


def replay(out,motions):
    frames = {}
    for r in read(BASE/'rotations.csv'):
        data = [float(r[k]) for k in 'abcdefghi']
        frames[r['frame']] = (int(r['start']),[data[:3],data[3:6],data[6:]])
    masks = {(r['loss'],r['seed']):set(map(int,r['missing'].split())) for r in read(BASE/'masks.csv')}
    original = {(r['motion'],r['frame'],r['loss'],r['seed']):r for r in read(BASE/'results/features.csv')
                if r['channel']=='gyro'}
    summary = {(r['motion'],r['loss'],r['seed']):r for r in read(ROOT.parent/'signal_gaps/results/WR_controls.csv')}
    results = []
    for (motion,w),(frame,(start,axes)) in product(motions.items(),frames.items()):
        transformed = [apply(axes,v) if i>=start else v for i,v in enumerate(w)]
        for (gap,seed),missing in masks.items():
            k = motion,frame,gap,seed
            r = original[k]
            n,pairs,x,mag,peak,step = features(transformed,missing)
            largest = max(abs(a-float(r[f])) for a,f in zip((x,mag,peak,step),('x_rms','vector_rms','peak','step_rms')))
            if largest>5.1e-8 or (n,pairs)!=(int(r['samples']),int(r['pairs'])):
                raise ValueError(k)
            native = ''
            if frame=='native':
                ref = summary[motion,gap,seed]
                native = max(abs(mag-float(ref['vector_rms'])),abs(peak-float(ref['peak'])))
                if native>1e-7 or (n,pairs)!=(int(ref['samples']),int(ref['adjacent'])):
                    raise ValueError(k)
            results.append((*k,n,pairs,x,mag,peak,step,largest,native))
    if len(results)!=len(original) or sum(r[-1]!='' for r in results)!=len(summary):
        raise ValueError('missing reference')
    write(out,'controls','motion frame gap seed samples pairs x_rms vector_rms peak step_rms max_original_diff max_native_diff',results)


def state(mode,t):
    a,rate = 0.,0.
    if mode=='static':
        a = pi/2
    elif mode in DURATIONS:
        duration = DURATIONS[mode]
        u = max(0.,min(1.,(t-2)/duration+.5))
        a = pi/4*(1-cos(pi*u))
        rate = 45*pi*sin(pi*u)/duration if 0<u<1 else 0.
    elif mode!='aligned':
        raise ValueError(mode)
    return ((cos(a),sin(a),0.),(-sin(a),cos(a),0.),(0.,0.,1.)),rate


def add(v,d):
    return v[0],v[1],v[2]+d


def outcome(body,mode,rule,k,raw,instrument_bound):
    mount,estimated,errors = [],[],[]
    for i,omega in enumerate(body):
        u,rate = state(mode,i/50)
        ideal = add(apply(u,omega),rate)
        sensor = apply(raw,ideal)
        corrected = apply(k,sensor)
        fixed = add(corrected,-rate if rule=='tracked' else 0)
        recovered = apply(transpose(u),fixed)
        check = hypot(*(a-b for a,b in zip(corrected,ideal)))
        if check>instrument_bound*hypot(*ideal)+1e-9:
            raise ArithmeticError('transfer bound')
        mount.append(hypot(*(omega if rule=='tracked' else ideal)))
        estimated.append(hypot(*recovered))
        errors.append(hypot(*(a-b for a,b in zip(recovered,omega))))
    truth = [hypot(*v) for v in body]
    target = max(truth)
    for gap,missing in GAPS.items():
        keep = sorted(set(range(len(body)))-missing)
        reference,physical,observed = ([x[i] for i in keep] for x in (truth,mount,estimated))
        ideal_peak = max(physical)
        peak = max(observed)
        true_kept = max(reference)
        loss = true_kept-target
        slip = ideal_peak-true_kept
        calibration = peak-ideal_peak
        if abs(loss+slip+calibration-(peak-target))>1e-9:
            raise ArithmeticError('peak decomposition')
        yield (gap,len(keep),target,true_kept,peak,peak-target,loss,slip,calibration,rms(reference),
               rms(observed),rms([errors[i] for i in keep]),int(target>200),int(peak>200),int((target>200)!=(peak>200)))


def simulate(out,motions,matrices):
    limits,records = [],[]
    for s in (1,2,3):
        c = matrices[s,2]
        modes = list(transfer(matrices[s,1],c))
        limits.extend((s,rule,*rest) for rule,k,*rest in modes)
        modes.append(('tracked',c,*modes[-1][2:]))
        for (motion,w),mode,(rule,k,low,high,mag,bound) in product(motions.items(),
                ('aligned','static','slow','fast'),modes):
            records.extend((motion,s,mode,rule,*r) for r in outcome(w,mode,rule,k,inverse(c),bound))
    write(out,'transfer','system correction min_stretch max_stretch worst_magnitude_fraction worst_vector_fraction',limits)
    write(out,'C01','motion system mount correction gap kept true_peak retained_peak estimated_peak peak_error loss_term mount_term calibration_term retained_rms estimated_rms vector_rmse true_above reported_above wrong_side',records)


def twins(out,matrices):
    comparisons = []
    for s,(mode,duration) in product((1,2,3),DURATIONS.items()):
        raw = inverse(matrices[s,2])
        one,two,diffs = [],[],[]
        for n in range(200):
            a = state(mode,n/50)[1]
            # A half-cosine velocity centered at 2 seconds. Its integral is exactly 90 degrees.
            delta = abs(n-100)/50
            b = 90*pi/(2*duration)*cos(delta*pi/duration) if 2*delta<duration else 0.
            x,y = (apply(raw,(0.,0.,z)) for z in (a,b))
            one.append(a)
            two.append(b)
            diffs.append(hypot(*(l-r for l,r in zip(x,y))))
        for gap,missing in GAPS.items():
            keep = sorted(set(range(200))-missing)
            comparisons.append((s,mode,gap,len(keep),max(diffs),max(diffs[i] for i in keep),0.,
                                max(two),max(two[i] for i in keep),max(one[i] for i in keep)))
    write(out,'twins','system mount gap kept max_full_difference max_retained_difference still_body_peak turning_body_peak retained_turning_body_peak retained_still_mount_peak',comparisons)


def archive(out):
    files = [BASE/k for k in ('traces.csv','masks.csv','rotations.csv')]+[ROOT/'inputs'/p for p in ('coefficients.csv','credit.txt')]
    with ZipFile(out/'inputs.zip','x') as z:
        for p in files:
            item = ZipInfo(p.name,(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644<<16
            z.writestr(item,p.read_bytes())


def run(out):
    check()
    motions,matrices = load()
    out.mkdir(parents=True,exist_ok=False)
    replay(out,motions)
    benchmark(out,matrices)
    simulate(out,motions,matrices)
    twins(out,matrices)
    archive(out)
    draw(out,motions,state)


if __name__=='__main__':
    arg = argparse.ArgumentParser()
    arg.add_argument('--output',type=Path,default=ROOT/'results')
    run(arg.parse_args().output)
