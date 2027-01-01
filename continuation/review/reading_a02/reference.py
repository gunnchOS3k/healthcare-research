"""Published aggregate diagnostics only. No external data enter the local queue model."""
from training import D,write_bytes
import csv,sys,decimal
def read(p):return list(csv.DictReader((D/p).read_text().splitlines()))
def reconstruct():
    rows=[]
    for r in read('external.csv'):
        count=int(r['reported_positions_per_site'])
        step=int(r['step_minutes'])
        perday=24*60//step
        assert perday*step==1440 and count%perday==0
        inferred=count//perday
        rows.append(dict(pmid=r['pmid'],months=r['stated_months'],positions_per_day=perday,days_implied=inferred,
            check_against_365=perday*365 if r['stated_months']=='12' else '',
            sites_times_positions=count*int(r['sites'])))
    diagnostics=[]
    for item in read('validation.csv'):
        x,y,d=[decimal.Decimal(item[k]) for k in ('observed','simulated','scenario_sd')]
        diagnostics.append(dict(measure=item['outcome'],difference=y-x,unit='percentage points' if item['unit']=='pct' else item['unit'],
          relative_pct=round(100*(y-x)/x,4),outside_one_scenario_sd=int(abs(y-x)>d)))
    return {'clocks.csv':write_bytes(rows),'gaps.csv':write_bytes(diagnostics)}
if __name__=='__main__':
    for name,value in reconstruct().items():
        if '--write' in sys.argv:(D/name).write_bytes(value)
        else:assert (D/name).read_bytes()==value
