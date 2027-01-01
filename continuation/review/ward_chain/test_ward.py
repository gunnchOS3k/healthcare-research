"""Independent integer-clock, room timeline and factorial tests."""
import itertools
import tempfile
import unittest
from pathlib import Path

import ward as w


def table(name):
    return w.read(w.HERE/'results'/name)


def scenario(row):
    return (int(row['early']),row['roster'],int(row['metres']),int(row['reserve']),
            int(row['cut_pct']),int(row['clean_min']))


def minute_clock(data,key):
    """No event heap. Scan each minute, searching continuous roster blocks directly."""
    n,name,route,reserve,cut,duration = key
    initial,requests = data
    cost = 12 if route==900 else 0
    log = {}
    for v,(rm,clear,f,t) in initial.items():
        longest = max(f,t+cost)
        log[v] = [rm,0,0,clear,clear+((longest+1)//2 if cut else longest)]
    pending = {v:x for v,x in requests.items() if v.startswith('L') or int(v[1:])<=n}
    starts = (420,900) if name=='standard' else (600,1020)
    blocked_until = [0,0]
    waiting = []
    for now in range(6000):
        for v in sorted(v for v,x in log.items() if x[4]==now):
            work = duration if v in initial else 45
            for first in range(now,now+4320):
                options = [k for k in (0,1) if first>=blocked_until[k]
                           and (first-starts[k])%1440<=480-work]
                if options:
                    crew = options[0]
                    blocked_until[crew] = first+work
                    log[v].extend([crew,(first-starts[crew])//1440,first,first+work])
                    break
            else:
                raise AssertionError('Unexpected crew backlog')
        waiting.extend(v for v,x in pending.items() if x[0]==now)
        if waiting:
            busy = {x[0] for x in log.values() if len(x)==5 or x[8]>now}
            free = sorted(set(range(1,9))-busy)
            waiting.sort(key=lambda v:(pending[v][0],v))
            if now==1140 and reserve:
                waiting.sort(key=lambda v:v not in ('L17','L18'))
            while waiting and len(free)>(reserve if now<1140 else 0):
                v = waiting.pop(0)
                arrived,stay,f,t = pending.pop(v)
                log[v] = [free.pop(0),arrived,now,now+stay,now+stay+max(f,t+cost)]
        if not pending and all(len(x)==9 and x[8]<=now for x in log.values()):
            return {v:w.Episode(v,*x) for v,x in log.items()}
    raise AssertionError('Drain exceeded independent check horizon')


class Ward(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = w.inputs()
        cls.old = w.validate(cls.data)
        cls.summary = {scenario(x):x for x in table('comparison.csv')}

    def test_oracle(self):
        keys = list(itertools.product((0,9,16),('standard','staggered'),(300,900),(0,2)))
        for context in keys:
            for action in w.ACTIONS:
                k = (*context,*action)
                self.assertEqual(minute_clock(self.data,k),w.simulate(self.data,*k))

    def test_task_overlap(self):
        self.assertEqual(w.tasks(50,50,300,50,50),(25,25))
        self.assertEqual(w.tasks(15,25,300,50,50),(8,13))
        self.assertEqual(w.tasks(15,25,900,50,50),(8,19))
        for f,t in itertools.product(range(11),repeat=2):
            for m in (300,900):
                a,b = w.tasks(f,t,m,0,0)
                c,d = w.tasks(f,t,m,50,50)
                # Union counts minutes of simultaneous tasks once.
                x = set(range(a))|set(range(b))
                y = set(range(c))|set(range(d))
                self.assertEqual(len(x-y),a+b-c-d-(min(a,b)-min(c,d)))

    def test_room_reuse_and_deadline(self):
        log = self.old[9,'standard',300,2].copy()
        self.assertEqual(log['E01'].ready,log['E04'].placed)
        log['E04'] = log['E04']._replace(placed=log['E04'].placed-1)
        with self.assertRaisesRegex(ArithmeticError,'Resource overlap'):
            w.audit(log,'standard',2,45)
        self.assertEqual(w.assign(855,[0,0],'standard',45)[-1],900)
        self.assertEqual(w.assign(856,[0,0],'standard',45)[-1],945)
        self.assertEqual(w.assign(1336,[0,0],'standard',45)[-1],1905)
        stamp = log['L17']._replace(placed=1440)
        self.assertEqual(w.totals({'L17':stamp}).board,0)
        self.assertEqual(w.totals({'L17':stamp._replace(placed=1441)})[:2],(1,1))

    def test_full_timelines(self):
        # Recount statuses in one-minute cells. 0 vacant, 1 occupied, 2 turnover.
        grid = {}
        for x in table('episodes.csv'):
            key = scenario(x)
            grid.setdefault(key,{})[x['visit']] = w.Episode(x['visit'],*(
                int(x[f]) for f in w.Episode._fields[1:]))
        self.assertEqual(len(grid),544)
        pieces = {}
        for x in table('headstarts.csv'):
            pieces[scenario(x),x['visit']] = x
        self.assertEqual(len(pieces),544*8)
        for key,log in grid.items():
            old = self.old[key[:4]]
            end = max(max(x.ready for x in log.values()),max(x.ready for x in old.values()),1441)
            rooms = {i:bytearray(end) for i in range(1,9)}
            working = [bytearray(end),bytearray(end)]
            waiting = bytearray(end)
            for v,x in log.items():
                room = rooms[x.room]
                self.assertFalse(any(room[x.placed:x.ready]))
                room[x.placed:x.departure] = bytes([1])*(x.departure-x.placed)
                room[x.departure:x.ready] = bytes([2])*(x.ready-x.departure)
                crew = working[x.crew]
                self.assertFalse(any(crew[x.start:x.ready]))
                crew[x.start:x.ready] = bytes([1])*(x.ready-x.start)
                for i in range(x.arrival,x.placed):
                    waiting[i] += 1
                if v not in self.data[0]:
                    self.assertEqual(x.ready-x.start,45)
                    self.assertEqual(x.departure-x.clear,old[v].departure-old[v].clear)
            summary = self.summary[key]
            self.assertEqual((sum(waiting),waiting[1440],sum(waiting[1440:])),
                tuple(int(summary[f]) for f in ('wait_min','board','night_min')))
            self.assertEqual(sum(map(sum,working)),8*key[-1]+(len(log)-8)*45)
            self.assertEqual(int(summary['turnover_usd']),
                             520*(max(x.shift_day for x in log.values())+1)+5*len(log))
            for v in self.data[0]:
                x = pieces[key,v]
                a,b = log[v].ready,old[v].ready
                rm = rooms[log[v].room]
                counts = [0]*4
                for i in range(a,b):
                    if rm[i]:
                        counts[rm[i]-1] += 1
                    else:
                        counts[2+bool(waiting[i])] += 1
                        if waiting[i]:
                            self.assertTrue(key[3]==2 and i<1140)
                self.assertEqual(counts,[int(x[f]) for f in w.Chain._fields[8:12]])
                self.assertEqual(sum(counts),int(x['ready_earlier_min']))
            for f in w.Chain._fields:
                self.assertEqual(sum(int(pieces[key,v][f]) for v in self.data[0]),int(summary[f]))

    def test_factorial(self):
        self.assertEqual(len(self.summary),544)
        contrasts = table('interaction.csv')
        self.assertEqual(len(contrasts),136)
        for x in contrasts:
            base = int(x['early']),x['roster'],int(x['metres']),int(x['reserve'])
            for field in w.Totals._fields:
                a,b,c,d = [int(self.summary[(*base,*k)][field]) for k in w.ACTIONS]
                self.assertEqual((c-d)-(a-b),int(x['interaction_'+field]))
        contrasts = table('reservation.csv')
        self.assertEqual(len(contrasts),272)
        for x in contrasts:
            pair = [self.summary[scenario(dict(x,reserve=r))] for r in (0,2)]
            for field in w.Totals._fields:
                self.assertEqual(int(x['held_minus_pool_'+field]),int(pair[1][field])-int(pair[0][field]))

    def test_worked_case(self):
        x = self.summary[9,'standard',300,2,50,30]
        self.assertEqual(tuple(int(x[f]) for f in w.Chain._fields),
                         (335,105,230,120,541,891,894,3,320,260,32,282,314))
        self.assertEqual(int(x['wait_saved_min']),1104)
        self.assertEqual(int(x['board_reduction']),1)

    def test_reject_invalid(self):
        for bad in [(17,'standard',300,2,50,30),(9,'standard',300,1,50,30)]:
            with self.assertRaises(ValueError):
                w.simulate(self.data,*bad)
        with self.assertRaises(ValueError):
            w.assign(400,[0,0],'standard',481)
        with self.assertRaises(ValueError):
            w.tasks(1,-1,300,0,0)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=w.HERE) as tmp:
            dest = Path(tmp)/'new'
            w.run(dest)
            self.assertEqual(len(list(dest.iterdir())),5)
            for path in dest.iterdir():
                self.assertEqual(path.read_bytes(),(w.HERE/'results'/path.name).read_bytes())
            with self.assertRaises(FileExistsError):
                w.run(dest)
