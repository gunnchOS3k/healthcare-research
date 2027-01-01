"""Post hoc stress test on probability spread under exact count restrictions."""
from rank import D,fmt,load
import sys
def profile(c,worst,best):
    if not best<c<0<worst:raise ValueError('need an interior crossing')
    d=-c/(2*(worst-c))
    return d,[(e, c+2*e*(best-c),c+2*e*(worst-c)) for e in sorted({0,.025,.05,.075,.10,.15,.25,.50,d})]
def calculate():
    p=load(D/'results/bounds.csv')
    curves=[]
    for design in ('same','separate'):
        a,b=[r for r in p if r['objective']=='vs_direct_mean_min' and r['scope']==design and r['percent']=='50']
        assert a['endpoint']=='minimum' and b['endpoint']=='maximum'
        d,rows=profile(float(a['independent']),float(b['vs_direct_mean_min']),float(a['vs_direct_mean_min']))
        for e,l,h in rows:
            curves.append(dict(design=design,spread_pp=100*e,lower_probability=.5-e,upper_probability=.5+e,
                low_sec=l*60,high_sec=h*60,at_switch=int(e==d)))
    return fmt(curves)
def boundaries():
    pat=load(D/'results/patterns.csv')
    rows=[]
    for occ in ('3','6'):
        for endpoint in ('minimum','maximum'):
            group=[r for r in pat if r['occupied']==occ and r['endpoint']==endpoint]
            pairs=sorted((float(r['vs_direct_mean_min']),int(r['draw']),int(r['false_zero'])) for r in group)
            assert len(pairs)==1024
            a,b=pairs[511:513]
            assert a[0]<b[0] and a[2]==int(endpoint=='minimum') and b[2]==int(endpoint=='maximum')
            rows.append(dict(occupancy=occ,endpoint=endpoint,rank512=a[0],draw512=a[1],chosen512=a[2],
                    rank513=b[0],draw513=b[1],chosen513=b[2]))
    return fmt(rows)
if __name__=='__main__':
    other=D/'results/cutoffs.csv'
    if '--write' in sys.argv:other.write_text(boundaries())
    assert other.read_text()==boundaries()
    out=D/'results/probabilities.csv'
    if '--write' in sys.argv:out.write_text(calculate())
    assert out.read_text()==calculate()
