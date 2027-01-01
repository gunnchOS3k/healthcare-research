"""Local, dimensionless synthetic signal exercises. Python standard library."""
import csv
import cmath
import hashlib
import math
import statistics
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"movement"
SPEEDS = ("usual","fast","slow","vary")
RANGES = ("full","small")
METHODS = ("repeat","hold3","hold5","either3","either5")


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,path = line.split("  ",1)
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError("Source changed "+path)


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def inputs(project):
    directory = SOURCE/project/"inputs"
    data = defaultdict(list)
    for k,j,value in read(directory/"signals.csv"):
        if not k or int(j)!=len(data[k]) or not math.isfinite(float(value)):
            raise ValueError("Bad sample")
        data[k].append(float(value))
    labels = {}
    for k,t,n in read(directory/"labels.csv"):
        if k in labels or k not in data or int(n)!=len(data[k]):
            raise ValueError("Bad label")
        labels[k] = int(t)
    if set(labels)!=set(data):
        raise ValueError("Missing labels")
    return data,labels


def number(x):
    return round(x,6) if isinstance(x,float) else x


def control(name,values):
    source = read(SOURCE/"results"/(name+".csv"))
    if len(source)!=len(values):
        raise ValueError("Count "+name)
    for expected,row in zip(source,values):
        if len(expected)!=len(row):
            raise ValueError("Columns "+name)
        for x,y in zip(expected,row):
            if x!=str(number(y)) and not (isinstance(y,(int,float)) and float(x)==number(y)):
                raise ValueError(f"Pilot mismatch {name} {x} {y}")
    return dict(table=name,rows=len(values),differences=0)


def mean(items):
    return statistics.mean(items) if items else -1


def sample_grid(rate,pattern,gap):
    if rate not in (8,16,40) or pattern not in ("regular","stagger","sparse") or gap not in ("none","start","center","alternate"):
        raise ValueError("Unknown grid")
    actual,nominal = [],[]
    for j in range(4*rate):
        if ((gap=="start" and j<rate) or (gap=="center" and rate<=j<3*rate) or
            (gap=="alternate" and j%2)):
            continue
        slot = j*(80//rate)
        shift = (pattern=="stagger" and j%2==1) or (pattern=="sparse" and j%4==2)
        nominal.append(slot)
        actual.append(slot+int(shift))
    return tuple(actual),tuple(nominal)


def basis(i):
    # Integer phase reduction preserves exact conjugacy of aliased frequency bins.
    i = i%320
    if i>160:
        return basis(320-i).conjugate()
    if i in (0,80,160):
        return {0:1+0j,80:-1j,160:-1+0j}[i]
    return cmath.exp(-2j*math.pi*i/320)


@lru_cache(None)
def waves(times):
    return tuple(tuple(basis(t*bin_id) for t in times) for bin_id in range(1,80))


def project(values,times,last_bin=79):
    if not values or len(values)!=len(times) or not 1<=last_bin<=79:
        raise ValueError("Bad projection")
    avg = statistics.mean(values)
    centered = [v-avg for v in values]
    scores = [round(abs(sum(x*y for x,y in zip(centered,w)))**2,8) for w in waves(tuple(times))[:last_bin]]
    top = max(scores)
    return [i/4 for i,v in enumerate(scores,1) if v==top]


def rhythms():
    data,truth = inputs("WR-02")
    pilot,trace,summary,detail = [],[],[],[]
    for rate,gap in product((8,16,40),("none","start","center","alternate")):
        key = f"{rate}-{gap}"
        actual,slots = sample_grid(rate,"regular",gap)
        errors = []
        for code,y in data.items():
            peak = project([y[t] for t in actual],slots,rate*2-1)[0]
            errors.append(abs(peak-truth[code]))
            trace.append([key,code,truth[code],peak,errors[-1]])
        hits = sum(x<=.25 for x in errors)
        alias = sum(x>rate/(4 if gap=="alternate" else 2) for x in truth.values())
        pilot.append([key,len(data),hits,hits*100/len(data),mean(errors),alias])
    for rate,pattern,gap,clock in product((8,16,40),("regular","stagger","sparse"),
                                           ("none","center","alternate"),("actual","nominal")):
        key = dict(rate_hz=rate,pattern=pattern,gap=gap,clock=clock)
        indices,scheduled = sample_grid(rate,pattern,gap)
        times = indices if clock=="actual" else scheduled
        flags = Counter()
        for code,y in data.items():
            candidates = project([y[i] for i in indices],times)
            known = truth[code]
            hit = any(abs(known-f)<=.25 for f in candidates)
            first = abs(known-candidates[0])
            status = "tie" if len(candidates)>1 else "correct" if hit else "error"
            flags[status]+=1
            flags["inside"]+=status=="tie" and hit
            flags["tie_break"]+=first<=.25
            flags["error_sum"]+=first
            detail.append(dict(**key,trace=code,known_hz=known,retained=len(times),maxima=len(candidates),
                               candidate_hz="|".join(map(str,candidates)),status=status,contains_truth=int(hit),
                               first_error_hz=first))
        summary.append(dict(**key,retained=len(times),traces=len(data),unique_correct=flags["correct"],
                            unique_wrong=flags["error"],tied=flags["tie"],ties_in_tolerance=flags["inside"],
                            lowest_correct=flags["tie_break"],lowest_mae_hz=flags["error_sum"]/len(data)))
    return {"WR-02":summary,"candidates":detail},[control("WR-02",pilot),control("frequency",trace)]


def peak_times(y):
    peaks = []
    for i,value in enumerate(y):
        if value>.5:
            if i==0 or y[i-1]<=.5:
                peaks.append(i)
            elif value>y[peaks[-1]]:
                peaks[-1]=i
    return peaks


def pilot_score(y,method):
    points = peak_times(y)
    if method=="count":
        return max(0,1-abs(len(points)-10)/10)
    spacing = [(b-a)/20 for a,b in zip(points,points[1:])]
    if not spacing:
        return 0
    if method=="pace":
        return max(0,1-mean([abs(x-1) for x in spacing]))
    return max(0,1-statistics.pstdev(spacing)/mean(spacing))


def count_runs(values,gain,width,phase,method):
    if width not in (0,1,2) or phase not in (0,5) or method not in ("split","bridge") or gain<=0:
        raise ValueError("Invalid mask")
    active = False
    lost = count = 0
    for i,v in enumerate(values):
        if phase<=i%10<phase+width:
            lost+=1
            if method=="split" or lost>2:
                active = False
            continue
        high = gain*v>.5
        if high and not active:
            count+=1
        active = high
        lost = 0
    return count


def repetitions():
    data,truth = inputs("WR-03")
    pilot,trace,summary,detail = [],[],[],[]
    for pace,method in product(SPEEDS,("count","pace","relative")):
        values = {k:pilot_score(y,method) for k,y in data.items()}
        key = pace+"-"+method
        rows = [[key,k,truth[k],v,int(v<.95)] for k,v in values.items() if k.split("-")[0]==pace]
        trace.extend(rows)
        wrong = sum(r[-1] for r in rows if r[2]==10)
        detected = sum(r[-1] for r in rows if r[2]==9)
        pilot.append([key,len(rows),wrong,detected,100*(30-wrong+detected)/60,mean([r[3] for r in rows])])
    for gain,width,rule in product((100,80,65),(0,1,2),("split","bridge")):
        results = {k:tuple(count_runs(y,gain/100,width,p,rule) for p in (0,5)) for k,y in data.items()}
        for pace in SPEEDS:
            key = dict(pace=pace,gain_pct=gain,lost_per_ten=width,rule=rule)
            metrics = Counter()
            for code,(a,b) in results.items():
                if code.split("-")[0]!=pace:
                    continue
                target = truth[code]
                pair = ("both" if a==b==target else "one" if target in (a,b) else
                        "same_wrong" if a==b else "different_wrong")
                metrics[pair]+=1
                metrics["both"+str(target)]+=pair=="both"
                metrics["abs"]+=abs(a-b)
                for name,x in (("a",a),("b",b)):
                    metrics[name+"_unresolved"]+=x not in (9,10)
                    metrics[name+"_false"]+=target==10 and x==9
                    metrics[name+"_missed"]+=target==9 and x==10
                detail.append(dict(**key,trace=code,known=target,count_a=a,count_b=b,paired=pair))
            summary.append(dict(**key,trials=60,both_correct=metrics["both"],one_correct=metrics["one"],
                                same_wrong=metrics["same_wrong"],different_wrong=metrics["different_wrong"],
                                identical=metrics["both"]+metrics["same_wrong"],mean_abs_diff=metrics["abs"]/60,
                                both_complete=metrics["both10"],both_omission=metrics["both9"],
                                **{k:metrics[k] for k in ("a_unresolved","a_false","a_missed","b_unresolved","b_false","b_missed")}))
    return {"WR-03":summary,"repeats":detail},[control("WR-03",pilot),control("consistency",trace)]


def pilot_trigger(y,threshold,method):
    high = [v>=threshold for v in y]
    if method=="once":
        return next((i for i,h in enumerate(high) if h),-1)
    if method=="hold":
        return next((i for i in range(2,len(y)) if all(high[i-2:i+1])),-1)
    return next((i for i in range(3,len(y)) if high[i] and not any(high[i-2:i]) and any(high[:i-2])),-1)


def confirmation(y,threshold,deadline,method):
    if not y or threshold<=0 or deadline<0 or deadline%50 or method not in METHODS:
        raise ValueError("Unsupported attempt")
    first = next((i for i,v in enumerate(y) if v>=threshold),-1)
    if first<0:
        return dict(first=-1,deadline=-1,trigger=-1,path="no_attempt",high_samples=0,rises=0)
    stop = min(len(y)-1,first+deadline//50)
    hold = 0 if method=="repeat" else int(method[-1])
    high = rises = quiet = 0
    initial = True
    for j in range(first,stop+1):
        if y[j]<threshold:
            initial = False
            quiet+=1
            continue
        high+=1
        rises+=j==first or quiet>0
        repeat = quiet>=2 and not method.startswith("hold")
        sustained = initial and hold and high>=hold
        if repeat or sustained:
            return dict(first=first,deadline=stop,trigger=j,path="repeat" if repeat else "hold",
                        high_samples=high,rises=rises)
        quiet=0
    return dict(first=first,deadline=stop,trigger=-1,path="expired",high_samples=high,rises=rises)


def gestures():
    data,truth = inputs("WR-04")
    pilot,trace,summary,detail = [],[],[],[]
    for extent,threshold,rule in product(RANGES,(.45,.75),("once","hold","twice")):
        results = {k:pilot_trigger(y,threshold,rule) for k,y in data.items()}
        key = f"{extent}-{threshold}-{rule}"
        rows = [[key,k,truth[k],t] for k,t in results.items() if k.split("-")[0]==extent]
        trace.extend(rows)
        times = [(r[-1]-5)*50 for r in rows if r[2] and r[-1]>=0]
        errors = sum(r[-1]>=0 and not r[2] for r in rows)
        pilot.append([key,60,60,len(times),errors,60-len(times),mean(times),int(bool(times))])
    for threshold,deadline,method in product((.45,.75),(350,500,700),METHODS):
        attempts = {k:confirmation(y,threshold,deadline,method) for k,y in data.items()}
        for size in RANGES:
            key = dict(amplitude=size,threshold=threshold,window_ms=deadline,method=method)
            rows = [dict(**key,trace=k,intent=truth[k],**event) for k,event in attempts.items() if k.split("-")[0]==size]
            detail.extend(rows)
            paths = Counter(r["path"] for r in rows)
            times = [(r["trigger"]-5)*50 for r in rows if r["intent"] and r["trigger"]>=0]
            idle = sum(not r["intent"] and r["trigger"]>=0 for r in rows)
            summary.append(dict(**key,activated=len(times),missed=60-len(times),unintended=idle,idle_clear=60-idle,
                                no_attempt=paths["no_attempt"],expired=paths["expired"],held=paths["hold"],
                                repeated=paths["repeat"],latency_ms=mean(times),
                                intended_high=sum(r["high_samples"] for r in rows if r["intent"]),
                                intended_rises=sum(r["rises"] for r in rows if r["intent"])))
    return {"WR-04":summary,"attempts":detail},[control("WR-04",pilot),control("triggers",trace)]


def chart(records):
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="1090" height="610" viewBox="0 0 1090 610" role="img">',
            '<title>Which candidate frequencies tied for the largest projection?</title>',
            '<desc>Each panel uses 32 readings per trace at nominal 8 Hz and actual selected times. Colored dots identify correct, wrong and tied candidates.</desc>',
            '<rect width="1090" height="610" fill="#ffffff"/>','<g font-family="Arial,sans-serif">']
    def label(x,y,value,size=15,anchor="middle",color="#163650"):
        body.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{value}</text>')
    def line(x,y,dx,dy):
        body.append(f'<path d="M{x} {y}l{dx} {dy}" stroke="#d8e1e7"/>')
    label(28,39,"A single tallest frequency can still be wrong",25,"start")
    label(28,70,"Nominal 8 Hz, no added gaps. Each trace retains 32 values. Projections use actual sample times.",16,"start")
    colors = {"correct":"#067061","error":"#b04318","tie":"#594796"}
    for j,(pattern,title) in enumerate((("regular","Regular"),("stagger","Odd samples shifted"),("sparse","One in four shifted"))):
        x = 82+j*354
        rows = [r for r in records if (r["rate_hz"],r["pattern"],r["gap"],r["clock"])==(8,pattern,"none","actual")]
        label(x+113,115,title,18)
        label(x+113,138,f"{sum(r['status']=='correct' for r in rows)} of 40 uniquely recovered",14)
        for value in range(0,21,5):
            y = 475-15*value
            label(x-23,y+5,value,13)
            line(x-8,y,248,0)
        for i,hz in enumerate((3,5,7,9,13)):
            a=x+i*58
            line(a,175,0,300)
            label(a,497,hz,14)
            dots = Counter((float(v),r["status"]) for r in rows if r["known_hz"]==hz for v in r["candidate_hz"].split("|"))
            for (freq,status),count in sorted(dots.items()):
                body.append(f'<circle cx="{a}" cy="{475-freq*15:.2f}" r="{3+count*.45:.2f}" fill="{colors[status]}"><title>Known {hz} Hz, candidate {freq} Hz, {status} on {count} of 8 traces</title></circle>')
    label(545,530,"Known script rhythm in Hz across columns. Vertical axis shows all maximum-power candidates in Hz.",15)
    for i,(status,caption) in enumerate((("correct","Unique and within tolerance"),("error","Unique and outside tolerance"),("tie","Tied maximum"))):
        a = 104+328*i
        body.append(f'<circle cx="{a}" cy="568" r="6" fill="{colors[status]}"/>')
        label(a+16,573,caption,15,"start")
    body.extend(["</g></svg>",""])
    return "\n".join(body)


def main(out):
    verify()
    tables,checks = {},[]
    for fn in (rhythms,repetitions,gestures):
        d,c = fn()
        tables.update(d)
        checks.extend(c)
    tables["controls"] = checks
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            writer = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows({k:number(v) for k,v in r.items()} for r in rows)
    (out/"frequencies.svg").write_text(chart(tables["candidates"]))


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
