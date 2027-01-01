from compare_g09 import *
def supplement():
    weights,_=matched(read(D/'b25044.csv'),read(R/'tracts.csv'))
    inc,plans=network(weights)
    components=[scores(weights,inc,plans,j,3000)[0] for j in range(81)]
    a_c_b=list(zip(*components))
    diff=limits([a-b for a,c,b in components])
    u_c=limits(a_c_b[1])[-1]
    u_b=limits(a_c_b[2])[-1]
    rows=[['per_site','A_minus_B_outside_C','se','lower_difference','C_upper','B_outside_C_upper','strict','lower_gain_when_strict']]
    for r in read(D/'capacity.csv'):
        k=int(r['per_site'])
        low=min(k-u_b,diff[-2])
        ok=k>=u_c and low>0
        rows.append([k,diff[0],fmt(diff[1]),fmt(diff[-2]),fmt(u_c),fmt(u_b),int(ok),fmt(low) if ok else ''])
    return txt(rows)
if __name__=='__main__':
    verify()
    p=D/'paired.csv'
    if not p.exists():
        with p.open('x') as f:f.write(supplement())
    else:check(p.read_text()==supplement(),'paired.csv')
