"""FS-02 verification by direct calendars and an independent four-block factorization."""
from collections import Counter, defaultdict
import csv
from itertools import product
from math import prod
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import room_clock

HERE = Path(__file__).resolve().parent
OPS = HERE / "../../operations"
R = HERE / "results"


def rows(path):
    with path.open() as f:
        return [{k:int(v) if v.lstrip("-").isdigit() else v for k,v in row.items()}
                for row in csv.DictReader(f)]


# Endpoint pairs in numeric visit order. A form completion is invariant, release
# is max(form completion, base transport completion plus lag plus route change).
END = ((475,490),(555,505),(525,535),(700,700),(825,785),(875,950),(1025,1015),(1255,1305))
LENGTH = (20,65,15,50,80,15,45,25)
SETTINGS = list(product(("standard","staggered"),(30,45,60)))


def direct(roster, clean, lag, delta):
    """Available start minutes precomputed for the two-day calendar."""
    starts = (420,900) if roster=="standard" else (600,1020)
    windows = [(start+day*1440,start+day*1440+480-clean,crew,day)
               for day in (0,1) for crew,start in enumerate(starts)]
    history = []
    departures = [max(a,b+d+delta) for (a,b),d in zip(END,lag)]
    for depart,i in sorted((v,k+1) for k,v in enumerate(departures)):
        possible = []
        for opening,last,crew,day in windows:
            earliest = max([opening,depart]+[row[-1] for row in history if row[2]==crew])
            if earliest<=last:
                possible.append((earliest,crew,day))
        begin,crew,day = min(possible)
        history.append((i,depart,crew,day,begin,begin+clean))
    return history


def analytical(roster, d):
    """Enumerate four independent groups, never merge schedule states."""
    standard = roster=="standard"

    def finished(block, times):
        if block==0:
            a,b,c = sorted(times)
            if not standard:
                return 1800+6*d
            x = a+d
            y = max(b,x)+d
            return x + y + max(y,c)+d
        if block==1:
            a, = times
            return (a if standard else max(600+3*d,a))+d
        if block==2:
            a,b,c = times
            if not standard:
                # Job 4 can occupy crew 0 beyond 825 only when d=60,
                # in which case it always ends at 840. Crew 1 can take job 7.
                return max(a,840 if d==60 else 0)+b+c+3*d
            x = (a if a<=900-d else 900)+d
            y = max(x,b)+d
            return x+y+max(y,c)+d
        a, = times
        return (1860 if standard and a>1380-d else a)+d

    all_counts = Counter({(0,0,0):1})
    for block,ids in enumerate(((0,1,2),(3,),(4,5,6),(7,))):
        responses = Counter()
        for lag in product(*(range(LENGTH[i]+1) for i in ids)):
            choices = [(END[i][0], END[i][1]+k) for i,k in zip(ids,lag)]
            brief = [max(a,b) for a,b in choices]
            longer = [max(a,b+12) for a,b in choices]
            u,v = finished(block,brief),finished(block,longer)
            overnight = int(v>=1440)-int(u>=1440) if block==3 else 0
            responses[sum(longer)-sum(brief),v-u,overnight] += 1
        new = Counter()
        for (a,b,c),n in all_counts.items():
            for (i,j,k),m in responses.items():
                new[a+i,b+j,c+k] += n*m
        all_counts = new
    return all_counts


class RoomClock(unittest.TestCase):
    def test_12_controls_and_96_room_rows(self):
        pilot = OPS/"FS-02"
        jobs = rows(OPS/"HA-04/discharges.csv")
        self.assertEqual(tuple(j["forms"] for j in jobs),LENGTH)
        self.assertEqual(tuple((j["clear"]+j["forms"],j["clear"]+j["transport"]) for j in jobs),END)
        summary = rows(pilot/"results.csv")
        tracing = rows(pilot/"rooms.csv")
        releases = rows(pilot/"releases.csv")
        self.assertEqual((len(summary),len(tracing),len(releases)),(12,96,8))
        for r in summary:
            roster,d,route = r["roster"],r["clean_min"],r["metres"]
            calendar = direct(roster,d,(0,)*8,0 if route==300 else 12)
            saved = [j for j in tracing if (j["roster"],j["clean_min"],j["metres"])==(roster,d,route)]
            self.assertEqual([tuple(j[k] for k in ("room","depart","crew","shift_day","start","ready"))
                              for j in saved],calendar)
            for i,leave,_,_,_,end in calendar:
                self.assertEqual(releases[i-1]["departure"+str(route)],leave)
            gap = [e[-1]-e[1] for e in calendar]
            self.assertEqual([j["gap"] for j in saved],gap)
            self.assertEqual((sum(gap)/8,max(gap),sum(e[-1]<=1080 for e in calendar),8*d),
                             (float(r["avg_min"]),r["max_min"],r["ready_by_1800"],r["busy_min"]))

    def test_all_histograms_by_independent_block_convolution(self):
        stored = defaultdict(dict)
        for r in rows(R/"distribution.csv"):
            key = r["departure_delta"],r["common_delta"],r["next_day_delta"]
            self.assertEqual(r["gap_delta"],key[1]-key[0])
            bucket = stored[r["roster"],r["clean_min"]]
            self.assertNotIn(key,bucket)
            bucket[key] = r["vectors"]
        self.assertEqual(len(stored),6)
        for setting in SETTINGS:
            self.assertEqual(stored[setting],analytical(*setting),str(setting))

    def test_two_point_lags_by_independent_calendar(self):
        data = room_clock.inputs()
        choices = {j["visit"]:(0,j["forms"]) for j in data}
        for roster,d in SETTINGS:
            expected = Counter()
            for lag in product(*choices.values()):
                a,b = (direct(roster,d,lag,e) for e in (0,12))
                total = lambda rows,k: sum(x[k] for x in rows)
                key = total(b,1)-total(a,1),total(b,5)-total(a,5),total(b,3)-total(a,3)
                expected[key] += 1
            self.assertEqual(expected,{k:v[0] for k,v in room_clock.solve(data,roster,d,choices).items()})

    def test_reported_ranges_and_clock_inversions(self):
        n = prod(x+1 for x in LENGTH)
        self.assertEqual(n,1753030895616)
        distribution = rows(R/"distribution.csv")
        for g in rows(R/"bounds.csv"):
            roster,d = g["roster"],g["clean_min"]
            group = [r for r in distribution if (r["roster"],r["clean_min"])==(roster,d)]
            self.assertEqual(n,sum(r["vectors"] for r in group))
            self.assertEqual(n,g["lag_vectors"])
            for k in ("gap_delta","common_delta"):
                self.assertEqual(min(r[k] for r in group),g[k+"_min"])
                self.assertEqual(max(r[k] for r in group),g[k+"_max"])
            self.assertEqual(g["common_improves"],0)
            self.assertEqual(g["gap_ties"],sum(r["vectors"] for r in group if r["gap_delta"]==0))
            self.assertEqual(g["gap_shorter_ready_later"],sum(r["vectors"] for r in group
                              if r["gap_delta"]<0<r["common_delta"]))
            if roster=="staggered":
                self.assertEqual(n,g["gap_shorter_ready_later"])
            eligible = {30:0,45:7,60:12}[d] if roster=="standard" else 0
            self.assertEqual(g["extra_next_day"],n//26*eligible)

    def test_all_witness_ledgers_and_totals(self):
        traces = rows(R/"witness.csv")
        totals = rows(R/"totals.csv")
        self.assertEqual((len(traces),len(totals)),(576,72))
        pairs = defaultdict(list)
        for total in totals:
            z = [r for r in traces if all(total[k]==r[k] for k in ("roster","clean_min","case","metres"))]
            lag = tuple(r["lag"] for r in sorted(z,key=lambda r:r["room"]))
            expected = direct(total["roster"],total["clean_min"],lag,12 if total["metres"]==900 else 0)
            self.assertEqual([tuple(r[k] for k in ("room","depart","crew","shift_day","start","ready"))
                              for r in z],expected)
            self.assertEqual(total["gap"],total["queue"]+total["clean"])
            self.assertEqual(total["common"],total["gap"]+total["departure_after_clear"])
            self.assertEqual(total["common"],sum(r["ready"]-r["clear"] for r in z))
            self.assertEqual(total["gap"],sum(r["ready"]-r["depart"] for r in z))
            self.assertEqual(total["ready_by_1800"],sum(r["ready"]<=1080 for r in z))
            self.assertEqual(total["next_day"],sum(r["ready"]>=1440 for r in z))
            pairs[total["roster"],total["clean_min"],total["case"]].append((total,lag))
        for (roster,d,case),((a,first),(b,second)) in pairs.items():
            self.assertEqual(first,second)
            g, = [r for r in rows(R/"bounds.csv") if (r["roster"],r["clean_min"])==(roster,d)]
            if case in ("parallel","serial"):
                self.assertEqual(first,(0,)*8 if case=="parallel" else LENGTH)
                for k in ("common","gap"):
                    self.assertEqual(b[k]-a[k],g[case+"_"+k+"_delta"])
            else:
                k = case.split("_")[0]
                self.assertEqual(b[k]-a[k],g[case])

    def test_finish_boundary_and_largest_effect(self):
        fits = direct("standard",60,(0,)*7+(3,),12)[-1]
        misses = direct("standard",60,(0,)*7+(4,),12)[-1]
        self.assertEqual((fits[1],fits[-1],misses[1],misses[-1]),(1320,1380,1321,1920))
        a,b = (direct("standard",60,(0,0,0,0,44,0,10,4),e) for e in (0,12))
        self.assertEqual(sum(i[-1] for i in b)-sum(i[-1] for i in a),694)

    def test_public_aggregate_clocks_are_separate(self):
        # Chartier et al. Baseline measurement and Figure 2, secondary check
        # of indexed component labels only. No timing inputs to the model.
        notice,clean,idle = 13,9,26
        self.assertEqual(notice+clean+idle,48)
        self.assertEqual(48-idle,22)
        self.assertEqual(120-66,54)
        # Hosteins et al. Table 3 Friday, number of beds (not minutes).
        self.assertEqual(12384-9717,2667)

    def test_byte_regeneration(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            dest = Path(tmp)/"results"
            subprocess.run([sys.executable,"-B",str(HERE/"room_clock.py"),str(dest)],check=True)
            self.assertEqual({p.name for p in dest.iterdir()},{p.name for p in R.iterdir()})
            for p in dest.iterdir():
                self.assertEqual(p.read_bytes(),(R/p.name).read_bytes())


if __name__=="__main__":
    unittest.main()
