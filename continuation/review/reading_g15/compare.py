"""G15. Exact counts and hypothetical opportunity limits. No individual data."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations
import csv, io, json, hashlib
D=Path(__file__).resolve().parent

def load():
    for s in (D/'inputs.sha256').read_text().splitlines():
        sig,rel=s.split()
        if hashlib.sha256((D/rel).read_bytes()).hexdigest()!=sig: raise ValueError(rel)
    rows=list(csv.reader((D/'wards.csv').read_text().splitlines()))[1:]
    data=[tuple(map(int,r)) for r in rows]
    sets=json.loads((D/'checks.json').read_text())
    if sorted(r[0] for r in data)!=list(range(1,9)) or any(not 0<a<n for _,n,a,_ in data):raise ValueError('ward entries')
    totals=sets['dc']
    if sum(r[1] for r in data)!=totals['assigned']:raise ValueError('assigned count')
    missing=totals['patients']-totals['assigned']
    extra=totals['active']-sum(r[2] for r in data)
    if not 0<=extra<=missing: raise ValueError('unassigned')
    return sorted(data,key=lambda r:r[-1],reverse=True),extra,missing-extra,sets

def limits(h,l,c):
    hn,ha=h;ln,la=l
    if not (0<ha<=hn and 0<la<=ln and 0<=c<=100):raise ValueError
    oh=max(ha,(hn*c+99)//100)
    ol=max(la,(ln*c+99)//100)
    return Q(ha,hn)-Q(la,ol),Q(ha,oh)-Q(la,ln),oh,ol

def adverse(h,l,yes,no):
    hn,ha=h;ln,la=l
    return Q(ha,hn+no)-Q(la+yes,ln+yes),Q(ha+yes,hn+yes)-Q(la,ln+no)

def pct(q):return f'{float(100*q):.6f}'
def table(t):
    s=io.StringIO()
    csv.writer(s,lineterminator='\n').writerows(t)
    return s.getvalue()

def build():
    data,yes,no,sets=load()
    pairs=[['higher_income_ward','lower_income_ward','activation_gap_pp','assignment_min_pp','assignment_max_pp','first_strict_floor_pct','prior_floor_pct','min_h_opportunity','min_l_opportunity','prior_min_gap_pp','prior_max_gap_pp']]
    curves=[['higher_income_ward','lower_income_ward','floor_pct','min_h','min_l','min_gap_pp','max_gap_pp','strict_sign']]
    for (i,hn,ha,_),(j,ln,la,_) in combinations(data,2):
        h,l=(hn,ha),(ln,la)
        d=Q(ha,hn)-Q(la,ln)
        low,high=adverse(h,l,yes,no)
        first=None
        for c in range(101):
            a,b,u,v=limits(h,l,c)
            sign=int(a>0)-int(b<0)
            if sign and first is None:first=c
            curves.append([i,j,c,u,v,pct(a),pct(b),sign])
        if first is None:raise ValueError('no strict crude difference')
        a,b,u,v=limits(h,l,first-1)
        pairs.append([i,j,pct(d),pct(low),pct(high),first,first-1,u,v,pct(a),pct(b)])
    c=sets['chicago'];e=sets['email']
    if not (c['patients']==c['active']+c['inactive'] and c['inactive']==c['no_information']+c['remaining_inactive'] and c['active']==c['early']+c['late']):raise ValueError('Chicago margins')
    if not (e['randomized']==e['intervention']+e['standard'] and e['intervention']==e['invalid']+e['bounced']+e['remaining']):raise ValueError('trial margins')
    rates=[['source','measure','numerator','denominator','percent']]
    for source,key,num,den in [
        ('DC','unassigned_active',yes,yes+no),
        ('Chicago','missing_all',c['no_information'],c['patients']),
        ('Chicago','missing_inactive',c['no_information'],c['inactive']),
        ('Chicago','active_all',c['active'],c['patients']),
        ('Chicago','active_omit_unknown',c['active'],c['patients']-c['no_information']),
        ('trial','delivery_failures_assigned',e['invalid']+e['bounced'],e['intervention']),
        ('trial','remaining_assigned',e['remaining'],e['intervention']),
        ('trial','remaining_all',e['remaining'],e['randomized'])]:
        rates.append([source,key,num,den,pct(Q(num,den))])
    return {k+'.csv':table(t) for k,t in [('pairs',pairs),('curves',curves),('denominators',rates)]}

if __name__=='__main__':
    for k,v in build().items():(D/k).write_text(v)
