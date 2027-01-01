"""HP-04 accounting exercise. Money in cents internally. No payment advice."""
import argparse
from records import inputs, require


def fmt(cents):
    if cents is None:
        return 'undefined'
    whole, part = divmod(abs(cents),100)
    return ('-' if cents<0 else '') + f'{whole}.{part:02}'


def minimum(needed, units):
    if needed <= 0:
        return 0
    return (needed+units-1)//units if units else None


def settle(months, demand_pct, denial_pct, support_usd, period_months):
    params = (demand_pct,denial_pct,support_usd,period_months)
    require(all(type(i) is int for i in (*months,*params)), 'Integer controls required')
    require(len(months)==6 and min(months)>=0, 'Need six nonnegative months')
    require(demand_pct>=0 and 0<=denial_pct<=100 and support_usd>=0
            and period_months in (1,3,6), 'Control out of range')
    keys = dict(demand_pct=demand_pct, denial_pct=denial_pct,
                support_usd=support_usd, period_months=period_months)
    visits = [v*demand_pct//100 for v in months]
    paid = [n*(100-denial_pct)//100 for n in visits]
    charges = [240000+1200*v for v in visits]
    floors, required_support, balances, trace, impossible = [], [], [], [], []
    for start in range(0,6,period_months):
        stop = start+period_months
        cost = sum(charges[start:stop])
        count = sum(paid[start:stop])
        net_cost = cost-100*support_usd*period_months
        need = minimum(net_cost, count)
        if need is None:
            impossible.append(str(start+1))
        need_fixed = minimum(cost-4500*count, period_months)
        balance = 4500*count-net_cost
        floors.append(need)
        required_support.append(need_fixed)
        balances.append(balance)
        trace.append(dict(**keys, first_month=start+1,last_month=stop,visits=sum(visits[start:stop]),
                          paid=count,cost_usd=fmt(cost),residual_usd=fmt(net_cost),
                          floor_usd=fmt(need),net_at_45_usd=fmt(balance),
                          min_support_at_45_usd=fmt(need_fixed)))
    summary = dict(**keys, floor_usd=fmt(None if impossible else max(floors)),
                   impossible_periods=len(impossible),uncovered_at_45=sum(n<0 for n in balances),
                   shortfall_at_45_usd=fmt(sum(max(0,-n) for n in balances)),
                   net_at_45_usd=fmt(sum(balances)), min_support_at_45_usd=fmt(max(required_support)),
                   visits=sum(visits),paid=sum(paid),cost_usd=fmt(sum(charges)))
    return summary, trace


def main():
    ap=argparse.ArgumentParser(description='Fictional HP-04 settlement calculation. USD only.')
    ap.add_argument('--demand',type=int,default=100,help='nonnegative percent of original demand')
    ap.add_argument('--denial',type=int,default=20,help='unpaid percent from 0 to 100')
    ap.add_argument('--support',type=int,default=0,help='whole USD paid monthly for availability')
    ap.add_argument('--period',type=int,choices=[1,3,6],default=3,help='months per settlement')
    a=ap.parse_args()
    try:
        summary, details=settle([int(r['visits']) for r in inputs()[2]], a.demand,a.denial,a.support,a.period)
    except ValueError as exc:
        ap.error(str(exc))
    print('Fictional example in USD. No tariff or coverage interpretation.')
    for name, value in summary.items():
        print(name, value)
    print('period | paid | cost | residual | fee floor | balance at 45')
    for row in details:
        print('{first_month}-{last_month} | {paid} | {cost_usd} | {residual_usd} | {floor_usd} | {net_at_45_usd}'.format(**row))


if __name__=='__main__':
    main()
