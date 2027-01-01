"""Raw synthetic fixtures with ground truth labels."""
import argparse
import csv
import math
import random
from pathlib import Path


def waves():
    g=random.Random(72002)
    for f in (3,5,7,9,13):
        for i in range(8):
            yield f'w{f}-{i}',f,[math.sin(2*math.pi*(j*f/80+i/8))+g.uniform(-.1,.1) for j in range(320)]


def pulse(n,g):
    a=g.uniform(.8,1.2)
    return [a*math.sin(math.pi*(i+.5)/n)+g.uniform(-.04,.04) for i in range(n)]


def bouts():
    g=random.Random(72003)
    for speed, durations in [('usual',[20]),('slow',[30]),('fast',[12]),('vary',[12,28])]:
        for trial in range(60):
            omitted=g.randrange(10) if trial>=30 else -1
            y=[]
            for j in range(10):
                n=durations[j%len(durations)]
                y.extend(pulse(n,g) if j!=omitted else [g.uniform(-.04,.04) for _ in range(n)])
            yield f'{speed}-{trial}',9 if omitted>=0 else 10,y


def commands():
    g=random.Random(72004)
    for mode in ['full','small']:
        for i in range(120):
            intent=i<60
            y=[g.uniform(-.03,.03) for _ in range(40)]
            start=5 if intent else g.randrange(4,15)
            duration=g.randint(2,6) if intent else g.randint(1,3)
            peak=g.uniform(.75,1.05) if mode=='full' or not intent else g.uniform(.42,.72)
            for t in range(start,start+duration):
                y[t]+=peak
            if g.random() < (.8 if intent else .1):
                for t in range(start+10,start+13):
                    y[t]+=peak
            yield f'{mode}-{i}',int(intent),y


def tasks():
    g=random.Random(72005)
    for mode in ['fixed','vary']:
        for pause in [0,20]:
            for task in ['A','B']:
                spans=[20] if task=='A' else [10]
                if mode=='vary':
                    spans=[10,30] if task=='A' else [8,12]
                y=[]
                count=0
                for seg in range(2):
                    if seg and pause and task=='B':
                        y.extend(g.uniform(-.04,.04) for _ in range(400))
                    target=400 if pause and task=='B' else 600
                    x=0
                    while x<target:
                        n=spans[count%len(spans)]
                        y.extend(pulse(n,g))
                        count+=1
                        x+=n
                assert len(y)==1200
                yield f'{mode}-{pause}-{task}',count,y


def save(folder):
    for j,gen in enumerate([waves,bouts,commands,tasks],2):
        base=folder/f'WR-0{j}'/'inputs'
        base.mkdir(parents=True,exist_ok=True)
        with (base/'signals.csv').open('w',newline='') as f, (base/'labels.csv').open('w',newline='') as b:
            signal=csv.writer(f,lineterminator='\n')
            label=csv.writer(b,lineterminator='\n')
            signal.writerow(['trace','sample','value'])
            label.writerow(['trace','truth','samples'])
            for key,truth,series in gen():
                label.writerow([key,truth,len(series)])
                signal.writerows([key,t,round(y,6)] for t,y in enumerate(series))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
