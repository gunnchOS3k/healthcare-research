"""Generate stylized motion of a rotating 5 cm lever. No device measurements."""
import argparse
import csv
from math import pi, sin, cos, exp, degrees
from pathlib import Path
import random


def motion(name,t):
    # Rate in rad/s and its derivative in rad/s^2 about a fixed unit axis.
    if name=="cycle":
        return 3*sin(2*pi*t),6*pi*cos(2*pi*t)
    if name=="pulse":
        pulse=7*exp(-((t-2)/.16)**2)
        return .35+pulse,-2*(t-2)*pulse/.16**2
    return 2*sin(pi*t)+sin(5*pi*t),2*pi*cos(pi*t)+5*pi*cos(5*pi*t)


def inputs():
    axis=(.8,.6,0)
    # Radius along local z. The tangential direction is axis cross z.
    tangent=(.6,-.8,0)
    traces=[]
    for name in ("cycle","pulse","mixed"):
        for s in range(200):
            t=s/50
            rate,alpha=motion(name,t)
            a=[.05*alpha*b+.15*sin(3*pi*t)*u for b,u in zip(tangent,axis)]
            a[2]=-.05*rate**2
            w=[degrees(rate)*u for u in axis]
            fields=dict(zip(("ax","ay","az","wx","wy","wz"),[f"{x:.9f}" for x in a+w]))
            traces.append(dict(motion=name,sample=s,ms=s*20,**fields))
    rotations=[]
    for name,start,m in (
        ("native",0,(1,0,0,0,1,0,0,0,1)),
        ("quarter",0,(0,-1,0,1,0,0,0,0,1)),
        ("tilt",0,(.6,0,.8,0,1,0,-.8,0,.6)),
        ("remount",100,(0,-1,0,1,0,0,0,0,1))):
        rotations.append(dict(frame=name,start=start,**dict(zip("abcdefghi",m))))
    masks=[dict(loss="intact",seed=0,missing="")]
    for seed in range(6101,6121):
        rng=random.Random(seed)
        scores=[rng.random() for _ in range(200)]
        scattered=sorted(range(200),key=scores.__getitem__)[:40]
        left=int(rng.random()*161)
        for name,missing in (("scattered",scattered),("burst",range(left,left+40))):
            masks.append(dict(loss=name,seed=seed,missing=" ".join(map(str,sorted(missing)))))
    return {"traces":traces,"rotations":rotations,"masks":masks}


def write(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for name,rows in inputs().items():
        with (folder/(name+".csv")).open("w",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,rows[0],lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    write(parser.parse_args().output)
