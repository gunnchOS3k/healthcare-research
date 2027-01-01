"""B01. Verifiable short reports from historical fictional gyroscope data only."""
import csv
import hashlib
from itertools import groupby,product
from math import sqrt
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
from receiver import Packet,decode

ROOT=Path(__file__).resolve().parent
WR=ROOT/'../../../projects/WR-01'
UNITS=10**9
QUERY='width threshold k'
CASE='motion loss seed'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(newline='',encoding='utf8') as file:
        return list(csv.DictReader(file))


def write(path, fields, rows):
    with path.open('w',encoding='utf8',newline='') as file:
        writer=csv.writer(file,lineterminator='\n')
        header=fields.split()
        writer.writerow(header)
        for row in rows:
            require(len(row)==len(header), (path,row))
            writer.writerow(row)


def coord(x):
    decimal=x.lstrip('-').split('.')
    require(len(decimal)==2 and len(decimal[1])==9 and all(d.isdigit() for d in decimal),x)
    return int(''.join(decimal))*(-1 if x.startswith('-') else 1)


def magnitude2(v):
    return sum(x*x for x in v)


def features(values):
    kept=[v for v in values if v is not None]
    pairs=[sum((x-y)**2 for x,y in zip(a,b)) for a,b in zip(values,values[1:])
           if a is not None and b is not None]
    return (tuple(i for i,v in enumerate(values) if v is None),len(kept),len(pairs),
            sum(v[0]**2 for v in kept),sum(map(magnitude2,kept)),max(map(magnitude2,kept),default=0),sum(pairs))


def fixtures():
    traces={}
    for row in read(WR/'traces.csv'):
        target=traces.setdefault(row['motion'],[])
        require(len(target)==int(row['sample']) and int(row['ms'])==20*len(target),'sample clock')
        target.append(tuple(coord(row[s]) for s in ('wx','wy','wz')))
    require(len(traces)==3 and all(len(t)==200 for t in traces.values()),'trace cardinality')
    historical={(r['motion'],r['loss'],r['seed']):r for r in read(WR/'results/features.csv')
                if r['channel']=='gyro' and r['frame']=='native'}
    controls={(r['motion'],r['loss'],r['seed']):r for r in read(ROOT/'../signal_gaps/results/WR_controls.csv')}
    require(len(historical)==len(controls)==123,'reference cardinality')
    cases={}
    for r in read(WR/'masks.csv'):
        missing=tuple(map(int,r['missing'].split()))
        require(tuple(sorted(set(missing)))==missing and all(0<=i<200 for i in missing),'missing indices')
        require(len(missing)==(0 if r['loss']=='intact' else 40),'mask length')
        for label,x in traces.items():
            key=(label,r['loss'],r['seed'])
            require(key not in cases, 'duplicate key')
            data=tuple(None if i in missing else v for i,v in enumerate(x))
            _,n,p,x2,e,peak2,step2=features(data)
            for old,adj in ((historical[key],'pairs'),(controls[key],'adjacent')):
                require(int(old['samples'])==n and int(old[adj])==p,key)
                for name,square in [('x_rms',x2/n),('vector_rms',e/n),('peak',peak2),('step_rms',step2/p)]:
                    if name in old:
                        require(abs(float(old[name])-sqrt(square)/UNITS)<=5.1e-8,(key,name))
            cases[key]=data
    require(len(cases)==123,'missing fixture')
    return cases


def flip(values):
    return tuple(v for absent,group in groupby(values,lambda x:x is None)
                 for v in (list(group) if absent else reversed(list(group))))


def classify(v,threshold):
    return None if v is None else int(magnitude2(v)>(UNITS*threshold)**2)


def raw_label(states,k):
    # Direct complete-window enumeration. The short report has no access to this result.
    answer='no'
    for i in range(len(states)-k+1):
        span=states[i:i+k]
        if 0 in span:
            continue
        if None not in span:
            return 'yes'
        answer='open'
    return answer


def describe(bits):
    runs=[(flag,len(list(group))) for flag,group in groupby(bits)]
    high=max((n for flag,n in runs if flag),default=0)
    start=runs[0][1] if runs[0][0] else 0
    end=runs[-1][1] if runs[-1][0] else 0
    return tuple(min(15,n) for n in (high,start,end))


def encode(states,width,threshold):
    packets=[]
    for start in range(0,len(states),width):
        segment=states[start:start+width]
        counts=describe([s==1 for s in segment])+describe([s!=0 for s in segment])
        payload=bytes.fromhex(''.join(format(n,'x') for n in counts))
        packets.append(Packet(start,width,threshold,payload))
    return packets


def route_labels(maxima,k):
    definite=max(lo for lo,hi in maxima)
    possible=[hi for lo,hi in maxima]
    local='yes' if definite>=k else ('open' if max(possible)>=k else 'no')
    caution='open' if local=='no' and any(a+b>=k for a,b in zip(possible,possible[1:])) else local
    return local,caution


def challenge(data,width,threshold):
    # bit 0 refers to packet 0. Reversals are mathematical permutations only.
    packets=[data[i:i+width] for i in range(0,200,width)]
    options=[(block,flip(block)) for block in packets]
    for a,b in options:
        require(features(a)==features(b),'feature drift')
    for bits in product((0,1),repeat=len(packets)):
        order='z'+''.join(map(str,bits))
        states=[classify(v,threshold) for pair,toggle in zip(options,bits) for v in pair[toggle]]
        compact=encode(states,width,threshold)
        code='.'.join(p.payload.hex() for p in compact)
        maxima=tuple((p.payload[0]>>4,p.payload[1]&15) for p in compact)
        for k in (5,10,15):
            reference=raw_label(states,k)
            decoded=decode(compact,threshold,k)
            require(reference==decoded,('decode',order,width,k,threshold))
            local,caution=route_labels(maxima,k)
            require(caution=='open' or caution==reference,'unjustified release')
            yield k,order,reference,local,caution,maxima,code


def compare(data,width,threshold):
    # Witness search is conditional on fixed observed values, gap map and packet signal sums.
    families={k:{'baseline':{},'maxima':{},'edges':{}} for k in (5,10,15)}
    missing={k:{} for k in families}
    original={}
    for k,order,label,local,caution,maxima,code in challenge(data,width,threshold):
        if '1' not in order:
            original[k]=(label,local,caution,code)
        for tag,key in [('baseline',()),('maxima',maxima),('edges',code)]:
            first=families[k][tag].setdefault(key,(order,label,code))
            if first[1]!=label:
                missing[k].setdefault(tag,(*first,order,label,code))
    return original,missing


def practice(out):
    with ZipFile(out, 'w',compression=ZIP_STORED) as z:
        for src,name in [(ROOT/'learn.md','START.md'),(ROOT/'design.md','design.md'),
                         (WR/'traces.csv','traces.csv'),(WR/'masks.csv','masks.csv')]:
            content=src.read_bytes()
            if name=='design.md':
                content=content.replace(b'[Route restrictions](routes.md).',b'Private practice only.')
                content=content.replace(b'[native counts and two magnitudes](../signal_gaps/results/WR_controls.csv)',
                                        b'native counts and two magnitudes')
            entry=ZipInfo(name,(2027,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            z.writestr(entry,content)


def build(out):
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest,path=line.split('  ')
        require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path)
    cases=fixtures()
    originals,collisions={},[]
    out.mkdir(exist_ok=True)
    for width,threshold in product((50,100),(200,150)):
        for case,data in cases.items():
            original,missing=compare(data,width,threshold)
            for k in original:
                key=(width,threshold,k)+case
                flags=tuple(int(tag in missing[k]) for tag in ('baseline','maxima','edges'))
                originals[key]=(*original[k],*flags)
                for tag,values in missing[k].items():
                    collisions.append((*key,tag,*values))
    controls=QUERY+' '+CASE
    write(out/'cases.csv',controls+' reference local cautious payload baseline_conflict maxima_conflict edges_conflict',
          (key+values for key,values in originals.items()))
    write(out/'witness.csv',controls+' report sequence_a answer_a payload_a sequence_b answer_b payload_b',collisions)
    summary=[]
    for width,threshold,k in product((50,100),(200,150),(5,10,15)):
        for subset in ('all','intact','scattered','burst','first10','last10','distinct'):
            seen=set()
            selected=[]
            for key,values in originals.items():
                if key[:3]!=(width,threshold,k):
                    continue
                motion,loss,seed=key[3:]
                if subset=='distinct':
                    identity=(motion,tuple(i for i,v in enumerate(cases[key[3:]]) if v is None))
                    if identity in seen:
                        continue
                    seen.add(identity)
                elif not (subset in ('all',loss) or (subset=='first10' and 6101<=int(seed)<=6110)
                          or (subset=='last10' and 6111<=int(seed)<=6120)):
                    continue
                selected.append(values)
            tally=[sum(v[0]==name for v in selected) for name in ('yes','no','open')]
            errors=[sum(v[0]==a and v[1]==b for v in selected)
                    for a,b in [('yes','no'),('yes','open'),('open','no')]]
            holds=sum(v[0]!='open' and v[2]=='open' for v in selected)
            conflict=[sum(v[j] for v in selected) for j in (4,5,6)]
            summary.append((width,threshold,k,subset,len(selected),*tally,*errors,holds,*conflict))
    write(out/'summary.csv',QUERY+' subset records yes no open local_yes_to_no local_yes_to_open '
          'local_open_to_no cautious_extra_open baseline_conflict maxima_conflict edges_conflict',summary)
    practice(out/'Practice.zip')


if __name__=='__main__':
    build(ROOT/'results')
