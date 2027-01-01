"""Sharp logical limits for the synthetic two-way table. Standard library."""
from fractions import Fraction
from pathlib import Path
import csv,sys
D=Path(__file__).resolve().parent
def read():
    with (D.parents[3]/'projects/HW-01/cohorts.csv').open() as f:
        return [(a+' '+b,*map(int,c)) for a,b,*c in list(csv.reader(f))[1:]]
def frame(rows):
    labels=[r[0] for r in rows]
    if not rows or len(set(labels))!=len(labels):raise ValueError('invalid strata')
    for _,n,e,r,y in rows:
        if not (0<=e<=y<=r<=n and e<=r-y):raise ValueError('insufficient margins')
    n,e,r,y=map(sum,zip(*(row[1:] for row in rows)))
    if not(0<y<=y+n-r<n and e>0):raise ValueError('empty group')
    return n,e,y,y+n-r
def diff(n,e,k,j):
    if not 0<k<n or not (0<=j<=min(k,e) and 0<=e-j<=n-k):raise ValueError('infeasible')
    return 100*(Fraction(j,k)-Fraction(e-j,n-k))
def band(t,q,s):
    n,e,a,b=t
    if not 0<=s<=q<=e:raise ValueError('invalid count')
    lo=diff(n,e,b,s);hi=diff(n,e,a,s+e-q)
    sign='negative' if hi<0 else 'positive' if lo>0 else 'unresolved'
    return lo,hi,sign
def witness(rows,k,j):
    n,e,a,b=frame(rows)
    if not a<=k<=b or not 0<=j<=e:raise ValueError('outside range')
    u=k-a
    for label,N,E,R,Y in rows:
        add=min(u,N-R);u-=add
        yes=min(j,E);j-=yes
        yield label,N,E,R,Y,add,Y+add,yes,E-yes
    assert u==j==0
def write(p,name,header,content):
    with (p/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split())
        for row in content:w.writerow([f'{float(x):.8f}' if isinstance(x,Fraction) else x for x in row])
def run(out):
    rows=read();t=frame(rows);n,e,a,b=t
    assert len(rows)==4 and t==(1000,65,271,496)
    out.mkdir(exist_ok=True)
    write(out,'exits','classified_exits affirmative_exits min_pp max_pp direction',
          ((q,s,*band(t,q,s)) for q in range(e+1) for s in range(q+1)))
    write(out,'totals','affirmative min_pp max_pp',
          ((k,diff(n,e,k,0),diff(n,e,k,e)) for k in range(a,b+1)))
    pivot=n*24//e
    write(out,'witness','total_yes stratum staff exits responses initial_yes added_yes all_yes exit_yes exit_no pooled_difference_pp',
          ((k,*r,diff(n,e,k,24)) for k in (pivot,pivot+1) for r in witness(rows,k,24)))
if __name__=='__main__':run(Path(sys.argv[1]))
