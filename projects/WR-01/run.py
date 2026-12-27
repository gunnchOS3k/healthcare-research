"""WR-01. Matched synthetic three-axis motion under rotating axes and missing packets."""
import argparse
import csv
from collections import defaultdict
from math import sqrt, fsum, isfinite, ceil
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parent
CHANNELS=("accel","gyro")
FEATURES=("x_rms","vector_rms","peak","step_rms")


def read(folder, name, columns):
    with (folder/(name+".csv")).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=columns.split():
            raise ValueError("Unexpected header in "+name)
        for r in reader:
            if None in r or None in r.values():
                raise ValueError("Missing or extra fields")
            yield r


def dot(x,y):
    return fsum(a*b for a,b in zip(x,y))


def rotation(values):
    if len(values)!=9 or not all(map(isfinite,values)):
        raise ValueError("Require a finite 3 by 3 matrix")
    m=[tuple(values[j:j+3]) for j in (0,3,6)]
    a,b,c,d,e,f,g,h,i=values
    det=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
    if (abs(det-1)>1e-9 or
        any(abs(dot(m[j],m[k])-(j==k))>1e-9 for j in range(3) for k in range(3))):
        raise ValueError("Require orthonormal rows and determinant +1")
    return m


def load(folder):
    traces=defaultdict(dict)
    frames={}
    masks={}
    for r in read(folder,"traces","motion sample ms ax ay az wx wy wz"):
        name=r["motion"]
        s=int(r["sample"])
        values=tuple(float(r[k]) for k in "ax ay az wx wy wz".split())
        if (s in traces[name] or s*20!=int(r["ms"]) or not all(map(isfinite,values))):
            raise ValueError("Invalid index, time or vector")
        traces[name][s]=dict(accel=values[:3],gyro=values[3:])
    if (set(traces)!={"cycle","pulse","mixed"} or
        any(set(trace)!=set(range(200)) for trace in traces.values())):
        raise ValueError("Need all three 200-sample traces")
    for r in read(folder,"rotations","frame start a b c d e f g h i"):
        name,start=r["frame"],int(r["start"])
        if name in frames or not 0<=start<200:
            raise ValueError("Invalid frame schedule")
        frames[name]=(start,rotation([float(r[k]) for k in "abcdefghi"]))
    if (set(frames)!={"native","quarter","tilt","remount"} or
        frames["native"]!=(0,[(1,0,0),(0,1,0),(0,0,1)])):
        raise ValueError("Missing frame or invalid native basis")
    for r in read(folder,"masks","loss seed missing"):
        key=r["loss"],int(r["seed"])
        ids=[int(s) for s in r["missing"].split()]
        n=0 if key==("intact",0) else 40
        if (key in masks or len(ids)!=n or len(set(ids))!=n or
            not set(ids)<=set(range(200)) or
            (key[0]=="burst" and max(ids)-min(ids)!=39)):
            raise ValueError("Invalid mask")
        masks[key]=set(ids)
    if set(masks)!={("intact",0)}|{(a,i) for a in ("scattered","burst") for i in range(6101,6121)}:
        raise ValueError("Expected one intact trace and 20 matched mask pairs")
    return traces,frames,masks


def transform(series,frame):
    start,matrix=frame
    return {s:tuple(dot(row,v) for row in matrix) if s>=start else v for s,v in series.items()}


def measure(series,missing):
    kept={s:v for s,v in series.items() if s not in missing}
    if not kept:
        raise ValueError("No retained samples")
    squares=[dot(v,v) for v in kept.values()]
    jumps=[]
    for s,v in kept.items():
        if s-1 in kept:
            d=tuple(b-a for a,b in zip(kept[s-1],v))
            jumps.append(dot(d,d))
    features=dict(x_rms=sqrt(fsum(v[0]**2 for v in kept.values())/len(kept)),
                  vector_rms=sqrt(fsum(squares)/len(kept)),peak=sqrt(max(squares)),
                  step_rms=sqrt(fsum(jumps)/len(jumps)) if jumps else None)
    return len(kept),len(jumps),features


def change(value, reference):
    if reference in (None,0) or value is None:
        return None
    return 100*abs(value-reference)/abs(reference)


def analyze(inputs):
    traces,frames,masks=inputs
    records,comparisons,summary=[],[],[]
    groups=defaultdict(list)
    for name,trace in traces.items():
        for channel in CHANNELS:
            data={s:v[channel] for s,v in trace.items()}
            reference=measure(data,set())[2]
            for frame,spec in frames.items():
                rotated=transform(data,spec)
                for (loss,seed),missing in masks.items():
                    n,pairs,values=measure(rotated,missing)
                    labels=dict(motion=name,channel=channel,frame=frame,loss=loss,seed=seed)
                    records.append(dict(**labels,samples=n,pairs=pairs,**values))
                    for f,value in values.items():
                        error=change(value,reference[f])
                        comparisons.append(dict(**labels,feature=f,reference=reference[f],
                                                observed=value,error_pct=error))
                        groups[name,channel,frame,loss,f].append(error)
    for (name,channel,frame,loss,f),errors in groups.items():
        valid=sorted(x for x in errors if x is not None)
        summary.append(dict(motion=name,channel=channel,frame=frame,loss=loss,feature=f,
                            trials=len(errors),defined=len(valid),
                            median_pct=median(valid) if valid else None,
                            p90_pct=valid[ceil(.90*len(valid))-1] if valid else None,
                            worst_pct=max(valid) if valid else None))
    return dict(features=records,comparisons=comparisons,stability=summary)


def save(folder,tables):
    folder.mkdir(parents=True,exist_ok=True)
    for name,rows in tables.items():
        with (folder/(name+".csv")).open("w",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,rows[0],lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k:f"{v:.7f}" if isinstance(v,float) else v for k,v in r.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,default=ROOT/"results")
    args=parser.parse_args()
    tables=analyze(load(args.input))
    save(args.output,tables)
    print("Pulse, gyro, quarter turn, burst loss. Median / worst absolute percentage change")
    for r in tables["stability"]:
        if (r["motion"],r["channel"],r["frame"],r["loss"])==("pulse","gyro","quarter","burst"):
            print(r["feature"],r["median_pct"],r["worst_pct"])
