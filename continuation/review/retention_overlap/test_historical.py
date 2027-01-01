"""Additional control audit after the exploratory calculation. No new endpoints."""
import hashlib
import unittest
from fractions import Fraction as F
from itertools import product
import run


class EarlierHW01(unittest.TestCase):
    def test_prior_grids(self):
        for line in (run.ROOT/"additional.sha256").read_text().splitlines():
            sha,path=line.split("  ",1)
            self.assertEqual(hashlib.sha256((run.ROOT/path).read_bytes()).hexdigest(),sha)
        ref=run.COHORT.parent
        rows={(u,b):tuple(map(int,counts)) for u,b,*counts in run.read(run.COHORT)}
        for band in ("0-4","5+"):
            rows["Pooled",band]=tuple(a+b for a,b in zip(rows["North",band],rows["South",band]))
        def pct(k,n):
            return F(100*k,n)
        def mix(w,b):
            return sum(p*F(rows[u,b][1],rows[u,b][0]) for u,p in (("North",w),("South",100-w)))
        basic,detail=[],[]
        for (u,b),(n,e,r,y) in rows.items():
            val=[pct(e,n),pct(r,n),pct(y,r),pct(y,n),pct(y+n-r,n)]
            summary=[str(round(float(v),4)) for v in val]
            summary.insert(1,str(float(mix(50,b))) if u=="Pooled" else "")
            basic.append([u,b,n,*summary])
            x=[run.display(v,6) for v in val]
            detail.append([u,b,n,e,x[0],r,y,n-r,*x[1:]])
        common,grid,missing,odds=[],[],[],[]
        for w in range(0,101,10):
            low,high=mix(w,"0-4"),mix(w,"5+")
            common.append([w,*[run.display(t,6) for t in (low,high,high-low)]])
        for delta,a,b in product((-1,0,1),range(0,101,10),range(0,101,10)):
            first,second=mix(a,"0-4"),mix(b,"0-4")+delta
            grid.append([delta,a,b,*[run.display(v,6) for v in (first,second,second-first)],delta*(second-first)<0])
        n1,_,r1,y1=rows["Pooled","0-4"]
        n2,_,r2,y2=rows["Pooled","5+"]
        for x in range(n1-r1+1):
            margins=[(y2+k)*n1-(y1+x)*n2 for k in range(n2-r2+1)]
            missing.append([x,run.display(pct(x+y1,n1),6),margins.index(0) if 0 in margins else "",
                            sum(t<0 for t in margins),margins.count(0),sum(t>0 for t in margins)])
        for low,high,delta in product((1,.5,2),(1,.5,2),(0,-5,5)):
            stats=[]
            for b,m in (("0-4",low),("5+",high)):
                rates=[]
                for u in ("North","South"):
                    n,e,r,y=rows[u,b]
                    p=F(y,r)+F(delta if b=="5+" else 0,100)
                    o=F(m)*p/(1-p)
                    rates.append(100*(r*p+(n-r)*o/(1+o))/n)
                stats.append(sum(rates)/2)
            lo,hi=stats
            a,b=mix(50,"0-4"),mix(50,"5+")
            odds.append([f"low odds x{low} high x{high} shift {delta} pp",
                         *[round(float(v),6) for v in (hi-lo,lo,hi,b-a,a,b)]])
        audit=[run.compare(ref/"results.csv",basic)]
        for name,table in zip(("cohorts_summary","common_mix","exit_grid","response_grid"),(detail,common,grid,missing)):
            audit.append(run.compare(ref/"results"/(name+".csv"),table))
        audit.append(run.compare(run.ROOT/"../../extensions/people/results/HW-01.csv",odds))
        self.assertEqual(sum(r[1] for r in audit),489)
