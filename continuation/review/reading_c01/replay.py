"""A local translation-only exercise. Inputs are frozen fictional traces and printed aggregates."""
from chart import draw
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import (ceil, cos, degrees, erf, exp, floor, fsum, hypot, pi,
                  radians, sin, sqrt)
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[2]/'projects/WR-01'
AXIS = (.8,.6,0.)
TANGENT = (.6,-.8,0.)
RADIUS = (0.,0.,1.)
MOTIONS = ('cycle','pulse','mixed')
DT = 1/50
METRICS = ('x_rms','vector_rms','peak','step_rms')
CORRECTIONS = ('unchanged','position','oracle','sampled','late','rounded','wide')
EPS = 5.1e-8


def require(condition, note):
    if not condition:
        raise ValueError(note)


def records(file):
    with (HERE/file).open(newline='') as handle:
        return list(csv.DictReader(handle))


def save(path, rows):
    with path.open('x', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:(f'{v:.9f}' if abs(v)>=5e-10 else '0.000000000')
                             if isinstance(v,float) else v for k,v in row.items()})


def verify():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, name = line.split('  ',1)
        require(sha256((HERE/name).read_bytes()).hexdigest()==digest, name)


def dot(a,b):
    return fsum(v*w for v,w in zip(a,b))


def sub(a,b):
    return tuple(v-w for v,w in zip(a,b))


def add(a,b):
    return tuple(v+w for v,w in zip(a,b))


def body(tan, radial, axial=0.):
    return tuple(tan*t+radial*r+axial*a for t,r,a in zip(TANGENT,RADIUS,AXIS))


def angular(name,t):
    """Unwrapped angle, signed rate, angular acceleration. Initial angle arbitrary."""
    if name=='pulse':
        z = (t-2)/.16
        pulse = 7*exp(-z*z)
        return .35*t + .56*sqrt(pi)*erf(z), .35+pulse, -12.5*z*pulse
    require(name in ('cycle','mixed'), 'motion')
    harmonics = ((3,2*pi),) if name=='cycle' else ((2,pi),(1,5*pi))
    return (sum(-a*cos(f*t)/f for a,f in harmonics),
            sum(a*sin(f*t) for a,f in harmonics),sum(a*f*cos(f*t) for a,f in harmonics))


def load_reference():
    raw, reference = {}, []
    for row in records(OLD/'traces.csv'):
        name, i = row['motion'],int(row['sample'])
        require((name,i) not in raw and int(row['ms'])==i*20, 'sample clock')
        t = i/50
        angle,w,alpha = angular(name,t)
        predicted = body(.05*alpha,-.05*w*w,.15*sin(3*pi*t))
        gyro = tuple(degrees(w)*a for a in AXIS)
        actual = [tuple(float(row[c+k]) for k in 'xyz') for c in 'aw']
        error = [max(map(abs,sub(x,y))) for x,y in zip(actual,(predicted,gyro))]
        require(max(error)<=5.1e-10,'native sample')
        raw[name,i] = actual
        reference.append(dict(motion=name,sample=i,t_s=t,angle_rad=angle,rate_rad_s=w,
            alpha_rad_s2=alpha,reference_ax=predicted[0],reference_ay=predicted[1],
            reference_az=predicted[2]))
    require(set(raw)==set(product(MOTIONS,range(200))),'source grid')
    return raw, reference


def features(values,missing):
    keep = [j for j in range(len(values)) if j not in missing]
    pairs = [j for j in keep if j and j-1 not in missing]
    require(keep and pairs, 'support')
    return dict(samples=len(keep), pairs=len(pairs),
        x_rms=sqrt(fsum(values[j][0]**2 for j in keep)/len(keep)),
        vector_rms=sqrt(fsum(hypot(*values[j])**2 for j in keep)/len(keep)),
        peak=max(hypot(*values[j]) for j in keep),
        step_rms=sqrt(fsum(hypot(*sub(values[j],values[j-1]))**2 for j in pairs)/len(pairs)))


def historical(raw):
    controls = {}
    rotations = records(OLD/'rotations.csv')
    masks = records(OLD/'masks.csv')
    for name,channel,frame in product(MOTIONS,('accel','gyro'),rotations):
        matrix = [tuple(float(frame[k]) for k in letters) for letters in ('abc','def','ghi')]
        aligned = []
        for i in range(200):
            v = raw[name,i][int(channel=='gyro')]
            aligned.append(v if i<int(frame['start']) else tuple(dot(r,v) for r in matrix))
        for mask in masks:
            code = (name,channel,frame['frame'],mask['loss'],mask['seed'])
            controls[code] = features(aligned,set(map(int,mask['missing'].split())))
    require(len(controls)==984,'historical grid')
    changes, by = {},defaultdict(list)
    for key, f in controls.items():
        initial = controls[(*key[:2],'native','intact','0')]
        for metric in METRICS:
            x,y = f[metric],initial[metric]
            pct = abs(x/y-1)*100
            changes[(*key,metric)] = dict(reference=y,observed=x,error_pct=pct)
            by[(*key[:4],metric)].append(pct)
    stability = {k:dict(trials=len(v),defined=len(v),median_pct=median(v),
                    p90_pct=sorted(v)[ceil(.9*len(v))-1],worst_pct=max(v)) for k,v in by.items()}
    cols = ('motion','channel','frame','loss')
    out = []
    for title,data,keys in [('features',controls,cols+('seed',)),
            ('comparisons',changes,cols+('seed','feature')),('stability',stability,cols+('feature',))]:
        counts = Counter()
        for r in records(OLD/'results'/(title+'.csv')):
            key = tuple(r[k] for k in keys)
            fields = data.pop(key)
            require(all(abs(float(r[f])-v)<=EPS for f,v in fields.items()), (title,key))
            counts[key[:2]] += 1
        require(not data, 'missing historical key')
        for (motion,channel),count in sorted(counts.items()):
            out.append(dict(table=title,motion=motion,channel=channel,rows=count,
                            numeric_cells=count*len(fields)))
    return out


def benchmark():
    table = []
    for r in records('bench.csv'):
        f, angle, radius, tang, radial = [float(v) for k,v in r.items() if k!='source']
        coefficient = radius/1000*(2*pi*f)**2
        for angular_factor, radial_factor in product((1,2), (2,1)):
            theta = radians(angle/angular_factor)
            # Invert both printed rounding bands into possible displayed degrees.
            lower = max(angle-.5, degrees((tang-.5)/coefficient)*angular_factor,
                        degrees(sqrt((radial-.5)*radial_factor/coefficient))*angular_factor)
            upper = min(angle+.5, degrees((tang+.5)/coefficient)*angular_factor,
                        degrees(sqrt((radial+.5)*radial_factor/coefficient))*angular_factor)
            at = coefficient*theta
            ar = coefficient*theta**2/radial_factor
            table.append(dict(frequency_hz=int(f),angle_as='peak' if angular_factor==1 else 'span',
                radial_as='harmonic' if radial_factor==2 else 'maximum',
                tangential_m_s2=at,radial_m_s2=ar,tangential_minus_print=at-tang,
                radial_minus_print=ar-radial,both_at_print=int(max(abs(at-tang),abs(ar-radial))<=.5),
                common_angle_exists=int(lower<=upper),printed_angle_lower_deg=lower if lower<=upper else '',
                printed_angle_upper_deg=upper if lower<=upper else ''))
    values = {r['case']:float(r['counts_per_m_s2']) for r in records('sensitivity.csv')}
    scales = []
    for name in ('low','mean','high'):
        s = values[name]
        ratio = s/values['mean']
        scales.append(dict(case=name,counts_per_m_s2=s,scale_difference_pct=(ratio-1)*100,
                       equivalent_fixed_offset_mm=(ratio-1)*50))
    return dict(bench=table,gain=scales)


def displacement(offset_mm, ticks, sample):
    """Position (exact rational millimetres), velocity (m/s), acceleration (m/s²)."""
    require(ticks in (0,10,20,40), 'duration')
    if not ticks:
        return F(offset_mm),0.,0.
    u = min(F(1),max(F(0),F(sample-100,ticks)+F(1,2)))
    z = offset_mm*(10*u**3 - 15*u**4 + 6*u**5)
    v = 30*u**2*(1-u)**2*offset_mm*50/ticks/1000
    a = 60*u*(1-u)*(1-2*u)*offset_mm*2500/ticks**2/1000
    return z,float(v),float(a)


def round_position(mm):
    return (1 if mm>=0 else -1)*floor(10*abs(mm)+F(1,2))/10000


def slope(w,i):
    if i==0:
        return (-3*w[0]+4*w[1]-w[2])/(2*DT)
    if i==len(w)-1:
        return (3*w[-1]-4*w[-2]+w[-3])/(2*DT)
    return (w[i+1]-w[i-1])/(2*DT)


def correction(method, i, route, rates, w, alpha):
    if method=='unchanged':
        return (0.,0.,0.)
    z,v,a = route[i]
    if method in ('position','oracle'):
        if method=='position':
            v=a=0.
        d = float(z)/1000
    else:
        require(method in CORRECTIONS, 'correction')
        span = 2 if method=='wide' else 1
        def at(j):
            p = route[max(0,min(len(route)-1,j-int(method=='late')))][0]
            return round_position(p) if method in ('rounded','wide') else float(p)/1000
        l,d,r = (at(i+j) for j in (-span,0,span))
        h = span*DT
        v,a = (r-l)/(2*h),(r+l-2*d)/h**2
        w,alpha = rates[i],slope(rates,i)
    return body(d*alpha+2*v*w, a-d*w**2)


def profile(raw, name, offset, ticks):
    rates = [radians(dot(raw[name,i][1],AXIS)) for i in range(200)]
    route = [displacement(offset,ticks,i) for i in range(200)]
    trace = []
    for i,(mm,v,a) in enumerate(route):
        ref = raw[name,i][0]
        theta,w,alpha = angular(name,i/50)
        d = float(mm)/1000
        observed = add(ref,body(alpha*d+2*w*v,a-d*w*w))
        estimates = {m:sub(observed,correction(m,i,route,rates,w,alpha)) for m in CORRECTIONS}
        trace.append((ref,observed,estimates))
    return trace, route


def screen(peak_error, trace_error):
    return int(peak_error<=5 and trace_error<=5)


def sensitivity(raw):
    detail, worked, summary = [], [], []
    placements = [(d,0) for d in (-5,0,5)]+list(product((-5,5),(10,20,40)))
    for name,(offset,ticks) in product(MOTIONS,placements):
        trace, route = profile(raw,name,offset,ticks)
        baseline = [hypot(*ref) for ref,_,_ in trace]
        rms = sqrt(fsum(x*x for x in baseline)/len(trace))
        for method in CORRECTIONS:
            estimates = [hypot(*results[method]) for _,_,results in trace]
            error = [hypot(*sub(results[method],ref)) for ref,_,results in trace]
            peak_error = 100*abs(max(estimates)/max(baseline)-1)
            trace_error = 100*sqrt(fsum(x*x for x in error)/len(trace))/rms
            detail.append(dict(motion=name,offset_mm=offset,slide_ms=20*ticks,method=method,
                ref_peak_m_s2=max(baseline),est_peak_m_s2=max(estimates),
                max_vector_error_m_s2=max(error),peak_error_pct=peak_error,
                normalized_rms_error_pct=trace_error,both_within_5=screen(peak_error,trace_error),
                misleading_peak=int(peak_error<=5<trace_error)))
        if (name,offset,ticks)==('pulse',5,10):
            for i,(ref,observed,results) in enumerate(trace):
                d,v,a = route[i]
                _,w,alpha = angular(name,i/50)
                worked.append(dict(sample=i,time_s=i/50,offset_mm=float(d),velocity_m_s=v,
                    relative_accel_m_s2=a,rate_rad_s=w,alpha_rad_s2=alpha,
                    tangent_position_m_s2=float(d)*alpha/1000,tangent_cross_m_s2=2*w*v,
                    radial_position_m_s2=-float(d)*w**2/1000,
                    ref_norm_m_s2=hypot(*ref),measured_model_norm_m_s2=hypot(*observed),
                    **{m+'_error_m_s2':hypot(*sub(x,ref)) for m,x in results.items()}))
    for group,method in product(('fixed','slide'),CORRECTIONS):
        items = [r for r in detail if r['method']==method and bool(r['slide_ms'])==(group=='slide')]
        summary.append(dict(case=group,method=method,cases=len(items),
            pass_both=sum(r['both_within_5'] for r in items),
            peak_only_misleading=sum(r['misleading_peak'] for r in items),
            worst_peak_pct=max(r['peak_error_pct'] for r in items),
            worst_trace_pct=max(r['normalized_rms_error_pct'] for r in items)))
    return dict(decisions=detail,pulse=worked,summary=summary)


def run(dest):
    verify()
    raw,reference = load_reference()
    tables = dict(controls=historical(raw),reference=reference,**benchmark(),**sensitivity(raw))
    dest = Path(dest).resolve()
    require(HERE in dest.parents,'use a fresh local name')
    dest.mkdir()
    for name,table in tables.items():
        save(dest/(name+'.csv'),table)
    draw(dest/"pulse.svg", tables["pulse"])


if __name__ == '__main__':
    run(sys.argv[1])
