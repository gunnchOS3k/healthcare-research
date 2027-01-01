"""Sharp contrast bounds with an internal-transfer budget."""
from fractions import Fraction as F
from math import gcd
from controls import check


def counts(row):
    n,e,u=map(int,(row['start'],row['confirmed_exit'],row['unknown']))
    check(n>0 and min(e,u)>=0 and e+u<=n,'Invalid workforce cells')
    return n,e,u


def mismatches(x,r):
    return [k for k in ('role','months','event') if x[k]!=r[k]]


def window(x,r,k,verified):
    check(not mismatches(x,r),'Incompatible comparison')
    n,e,u=counts(x)
    m,f,v=counts(r)
    check(type(k) is int and k>=0 and type(verified) is int and 0<=verified<=u,'Invalid scenario')
    # Use all beneficial confirmed transfers on the side whose retention is maximized.
    base_x=n-e-u
    base_r=m-f-v
    lower_x=base_x+verified
    lower_r=base_r
    upper_x=n-e+min(k,e)
    upper_r=m-f+min(k,f)
    minimum=F(lower_r,m)-F(upper_x,n)
    maximum=F(upper_r,m)-F(lower_x,n)
    # The smallest strictly greater reference count is floor(n * upper_r / m)+1.
    needed=max(0,1+n*upper_r//m-base_x)
    # At equal rates both retained counts must be multiples of the reduced sample sizes.
    g=gcd(n,m)
    step_x=n//g
    step_r=m//g
    a=max((lower_x+step_x-1)//step_x,(base_r+step_r-1)//step_r)
    target_x=a*step_x
    target_r=a*step_r
    least_transfers=max(0,target_x-(n-e))+max(0,target_r-(m-f))
    tie=int(a<=g and least_transfers<=k)
    fmt=lambda rate:f'{float(100*rate):.4f}'
    row=dict(cohort=r['id'],transfer_cap=k,verified_x=verified,
             order='lower' if maximum<0 else 'higher' if minimum>0 else 'unresolved',
             gap_low_pp=fmt(minimum),gap_high_pp=fmt(maximum),equal_possible=tie,
             min_x_verified=needed if needed<=u else 'impossible',
             x_min_pct=fmt(F(lower_x,n)),cohort_max_pct=fmt(F(upper_r,m)))
    proof=dict(cohort=r['id'],transfer_cap=k,verified_x=verified,
               low_cohort=lower_r,low_x=upper_x,low_cohort_transfers=0,low_x_transfers=min(k,e),
               high_cohort=upper_r,high_x=lower_x,high_cohort_transfers=min(k,f),high_x_transfers=0,
               cohort_n=m,x_n=n)
    return row,proof


def compare(cohorts):
    x,*rest=cohorts
    result,proof,eligibility=[],[],[]
    for r in rest:
        gaps=mismatches(x,r)
        eligibility.append(dict(reference=x['id'],cohort=r['id'],role=r['role'],months=r['months'],
                                event=r['event'],mismatch=' '.join(gaps) or 'none',
                                action='hold' if gaps else 'compare'))
        if gaps:
            continue
        for k in range(counts(r)[1]+1):
            for verified in range(counts(x)[2]+1):
                row,witness=window(x,r,k,verified)
                result.append(row)
                proof.append(witness)
    return dict(retention=result,witnesses=proof,alignment=eligibility)
