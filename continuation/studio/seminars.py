"""Supplementary comparisons reuse the evidence files. IDs stay separate from the 120."""
from pathlib import Path
from decimal import Decimal
import csv
ROOT=Path(__file__).resolve().parents[1]
def cases(attach=True,companions=True):
    out=[]
    def add(code,host,paper,source,file,title,question,controls,a,b,metric,answer,objection,key,expected,encoded=False,folder='results',basis='Synthetic exercise',switch=None,show=None,combine=False):
        base=ROOT/source
        table=folder+'/'+file+'.csv'
        with (base/table).open(encoding='utf-8-sig') as stream:
            head,*rows=csv.reader(stream)
        if combine:
            for r in [head]+rows:r[:2]=['/'.join(r[:2])]
        if encoded:
            rows=[r[0].split('-')+r[1:] for r in rows]
        if switch:
            j=head.index(switch)
            for r in [head]+rows:r.insert(len(controls)-1,r.pop(j))
        n=len(controls)
        fields=head[(1 if encoded else n):]
        if show:
            keep=show.split()
            rows=[v[:n]+[v[n+fields.index(col)] for col in keep] for v in rows]
            fields=keep
        keys=[v[:n] for v in rows]
        assert all(len(r)==n+len(fields) for r in rows)
        assert len(rows)==len(set(map(tuple,keys)))==expected
        i,j=(keys.index(q.split() if isinstance(q,str) else q) for q in (a,b))
        assert sum(s!=t for s,t in zip(keys[i],keys[j]))==1
        col=n+fields.index(metric)
        assert Decimal(rows[j][col])-Decimal(rows[i][col])==Decimal(answer)
        d=dict(start=i,finish=j,field=metric,kind='number',answer=answer)
        out.append(dict(id=code,num='Linked',host=host,env='Decision practice',kind='Follow-up analysis',
            title=title,question=question,evidence=basis,papers=paper,source=source,table=table,
            rows=rows,names=controls,labs=fields,lesson=(base/'design.md').read_text(),
            board=(base/'README.md').read_text(),key='## Defend the comparison\n'+key,drill=d,objection=objection))
        return out[-1]
    add('Inspections','HQ-05','G20','review/checklist','curve',
        'How much does a clean sample tell us?',
        'Start at ten inspections. Compare with 73. Can the team reliably find one wrong entry in an hour at six minutes per form?',
        ['forms checked'],'10','73','alarm_pct','71.245561',
        'Ten reviews turned up no mistakes. Why hold the decision?',
        'Subtract 23.885426 from 95.130987 to get 71.245561 percentage points. At 73 inspections, even one error is only an alarm. The chance of finding all three is 24.54%. At six minutes each, 73 reviews require 438 minutes before setup. The allowance is only 60. For a second check put three errors in the last week and try three inspections.',117)
    add('Coverage','HW-03','G14','review/workforce','pairs',
        'When does a staffing investment break even?',
        'Choose posts EH. Would a $16,000 program recover its cost by week 52? Raise the cost to $24,000.',
        ['avoided openings','program cost USD'],'EH 16000','EH 24000','net_final_usd','-8000',
        'Two avoided openings always pay for the program. Why ask which two?',
        'At $16,000, EH ends week 52 down $3,800 and just breaks even at week 57. The higher price reduces the final net by $8,000. Test AB with the lower price. Counting each opening in isolation overstates the savings by $1,400 because relief is shared. The example assumes prevention. It supplies no probability of prevention.',30)
    add('Contracts','HF-01','A05','review/finance/thresholds','penalties',
        'Can the budget support a different choice?',
        'Fix capital at $90,000 and the conversion floor at 0.35. Increase the annual limit from $30,000 to $35,000. Which decision depends on a common conversion assumption?',
        ['capital USD','annual limit USD','conversion floor fraction'],'90000 30000 0.35','90000 35000 0.35','excess_usd','38591.01',
        'Why would a larger spending limit expose the organization to a larger mistake?',
        'At $30,000 both approaches select purchase. At $35,000 the shared assumption selects subscription. Separate conversion ranges favor staying manual. Applying the shared decision under separate conversion increases worst-case loss by $113,143.32 minus $74,552.31, or $38,591.01. This is a modeled opportunity loss, with no frequency or realized payment attached.',16)
    add('Opening','HA-01','A02','review/flow/validation','levels',
        'Which resource matters when the shift begins?',
        'Use demand 1.25, mixture, duration 0.8 and zero retimed arrivals. Compare no occupied bays with six. Negative minutes favor an extra bay over an extra intake desk.',
        ['demand multiplier','stay shape','duration multiplier','arrivals moved to opening','occupied bays'],'1.25 mixture 0.8 0 0','1.25 mixture 0.8 0 6','mean_min','-3.1323122235197217',
        'The average favors a bay in both cases. Why distinguish them?',
        'The daily mean contrast changes by about −3.13 minutes per visit. The starting interval spans −3 minutes, the prespecified decision boundary. At six occupied bays the upper end is −3.77, beyond that boundary. Try moving six arrivals to opening with no occupied bays. The interval is inside the teaching band. These are simulated days under assumed demand. Real opening occupancy and staff cost still need evidence.',24)
    add('Relief','HA-03','G02|G13','center/capacity','scenarios',
        'When should the relief coordinator start?',
        'Set 16 early requests, desk duty first, 30 minutes on the desk and zero outage. Move the same relief block from 16 to 19. Check waiting and academic work together.',
        ['early requests','start hour','desk duty','desk minutes','outage minutes'],'16 16 first 30 0','16 19 first 30 0','wait_min','-3960',
        'If waiting falls, why would the research office object?',
        'Total waiting falls from 15,105 to 11,145 minutes, a reduction of 3,960 minutes or 66 hours across requests. The hour-48 audit gap rises from 12 to 15. Compare a common 48-hour cutoff before discussing money. The two paths run for different numbers of paid days. Ask the office which unfinished work can safely wait before recommending either timing.',48,True)
    add('Tracts','PH-02','D01','review/access/robust','decisions',
        'What does one change to the shortlist buy?',
        'In Marion, use width 1/4, nested bounds, X and ten tracts. Compare the largest joint counts (X_count) with the smallest worst-case loss (minimax).',
        ['region','margin fraction','bounds model','objective','tracts selected','selection rule'],'Marion 1/4 nested X 10 X_count','Marion 1/4 nested X 10 minimax','max_regret','-68',
        'Why select a list with a smaller estimated total?',
        'A single replacement takes the point estimate from 2,473 to 2,472 households while reducing worst-case opportunity loss from 792 to 724. The change is −68. Test northwest Indiana (NW), then cap100. X measures a household gap under stated assumptions. These limits are scenarios. They cannot tell us whether an individual would use a service or benefit from outreach.',768,folder='tables',basis='Public ACS household estimates and hypothetical limits')
    add('Source','HI-05','B02','review/source_match','cases',
        'A message arrived intact. Is its content right?',
        'Select original, visits and clean. Compare with flipped active. Inspect the original fields before making a decision.',
        ['case series','source stream','trial'],'original visits clean',['original','visits','flipped active'],'changed_fields','1',
        'The receiver returned a normal record. Why check the source?',
        'One mapped field differs out of 14 compared. A valid Boolean can still be the wrong one. Now try drop active. The receiver holds the request before comparison. Zero fields checked does not establish agreement. Separate the 78 holds from the 24 projections. Nine projections differ. These fixtures cannot yield a real-world error rate.',102)
    add('Payroll','HF-01','A05','review/finance/realization','choices',
        'Can released minutes cancel paid overtime?',
        'Use exact shift and role matching, 60-minute blocks, both offers aligned, $90,000 capital and $35,000 annual authority. Change only the purchase pattern to crossed.',
        ['matching rule','block minutes','subscription pattern','purchase pattern','capital USD','annual limit USD'],'exact 60 aligned aligned 90000 35000','exact 60 aligned crossed 90000 35000','purchase_usd','-54118.45',
        'The annual hours are unchanged. Why would the choice change?',
        'Purchase value moves from $12,100.51 to −$42,017.94, a change of −$54,118.45. Subscription still yields $11,756.79 in the model, so the choice changes. Cross both patterns to see why keeping the manual process can be preferable. Check actual paid blocks, eligibility and cancellation rules before valuing any freed time.',96)
    add('Capacity','AI-01','B05','review/forecast_holdout','totals',
        'Who absorbs the shortfall?',
        'Set shift, lag7low, 100 percent and all days. Compare weekday4 with neighbors3. How does placement change under the same ticket budget?',
        ['demand path','reporting feed','budget percent','period','allocation rule'],'shift lag7low 100 all weekday4','shift lag7low 100 all neighbors3','avoidable_per_path','-33.375',
        'If the combined shortage falls, why withhold an endorsement?',
        'The mean placement shortfall per path falls from 394.625 to 361.25 units. The smaller services incur 35.0625 more and larger services 68.4375 fewer. The sum is −33.375. Compare frozen too. The generator uses the frozen schedule as its starting point. Check the distribution and baseline before interpreting that advantage.',240,folder='tables')
    add('Interruptions','DH-01','F01','review/workflow_timing','summary',
        'Can the reviewer meet both deadlines?',
        'Use two-minute batches, 120-second competing tasks, review priority and 30-second checkpoints. Change restart time from five to fifteen seconds.',
        ['batch minutes','other task seconds','priority','checkpoint seconds','restart seconds'],'2 120 review 30 5','2 120 review 30 15','passing_phases','-10',
        'No reviewed item is late, so why count interruptions?',
        'Passing offsets fall from 60 to 50. The longer restart leads to 18 late competing tasks, even though all review deadlines still pass. Read the maximum competing duration, 375 seconds, against the 360-second allowance. These are hypothetical workflow deadlines. This is not a clinical monitoring rule.',48)
    add('Transit','PH-01','D02','review/transport_bound','settings',
        'Can a single appointment absorb a delay?',
        'Use bounded, idle limit 90, grid 15, omitted return 0, both days. Change possible late start from zero to five minutes. Both walking connections are unverified.',
        ['test','maximum late start min','idle limit min','start grid min','omitted return row','day'],'bounded 0 90 15 0 both','bounded 5 90 15 0 both','distinct_starts','-1',
        'Why not give the caller the one appointment that fits?',
        'The only listed quarter-hour start is minute 660, or 11 am. It disappears when the plan must allow five extra minutes. Empty first and last start fields mean no option. The route is unverified in both cases, so never use the modeled time for actual travel.',258,folder='tables',basis='Historical timetable and hypothetical transfer limits')
    add('Rosters','HW-02','G03','review/relief_roster','totals',
        'Does earlier relief help both departments?',
        'Choose second period, late wave and cycle service. Compare the aggregate roster with the group roster. Keep the same funded minutes.',
        ['seven-day period','arrival wave','service profile','selection rule'],'second late cycle aggregate','second late cycle group','deferred','-48',
        'Should the team adopt a change if overall deferrals fall?',
        'Deferrals fall from 2,255 to 2,207 task-hours as West improves by 118 and East worsens by 70. Work still unfinished at closing increases from 635 to 655 minutes. Both weeks cost the same in the model. Explain why fewer deferrals can coexist with more unfinished work, and why the example cannot certify a safe roster.',24)
    add('Suppliers','SC-01','G01','review/supply_joint','summary',
        'Can splitting the order protect the service?',
        'Use zero copying across suppliers. Compare no retention of old delay flags with 0.9. A negative days mean favors the split on shortage days.',
        ['supplier copying','flag retention'],'0 0','0 0.9','days_mean','0.4708333333333333',
        'If the overall fill rate exceeds 98 percent, why examine individual paths?',
        'Split minus single moves from −0.9475 to about −0.477 shortage days. The reduction shrinks by 0.471 days. With independent delays 400 of 1,200 split paths miss the fill target even though their pooled rate exceeds it. Purchase commitments match. Holding costs can differ. Set copying to one to see why a common disruption can erase the gain.',9)
    add('Overflow','OR-01','G05','review/overflow','totals',
        'Does one overflow transfer change the schedule?',
        'Set ten minutes of cleaning and 15 minutes of buffer. Compare one bed with one extra transfer per day (once). Inspect overtime before deciding.',
        ['cleaning minutes','buffer minutes','bed access'],'10 15 one','10 15 once','unresolved','-223',
        'Does every deferred booking remain unresolved?',
        'The extra option reduces unresolved bookings from 414 to 191, a difference of −223 among the same 1,995 original bookings. Room overtime increases from 4,324 to 5,522 minutes. A retried booking can be deferred more than once. Set once_reserved to check the effect of blocking a midday interval. No emergency arrivals are modeled.',60)
    add('Cash','VC-01','G04','review/payment_timing','extremes',
        'Can positive monthly balances conceal a cash gap?',
        'Choose linked, lag 2, outside 100, settlement month 13 and day 5. Change receipt policy from late to early. Inspect the daily minimum and monthly minimum together.',
        ['plan','lag months','outside percent','settlement month','settlement day','receipt policy'],'linked 2 100 13 5 late','linked 2 100 13 5 early','negative_days','-120',
        'The month-end balance is positive throughout. Why ask for a daily ledger?',
        'The earlier receipt schedule eliminates 120 negative closes. The lowest daily balance rises from −9,703.80 to 3,496.20 even though the worst monthly close remains 3,496.20. Only one ten-batch priority set removes all negative days in the primary case. The example assumes full collection. Earlier processing may not be available.',74,folder='tables',switch='policy')
    add('Exits','HW-01','A04','review/workforce/linkage','exits',
        'Can an extra total settle a workforce question?',
        'Classify all 65 departures in the fictional table. Compare 32 with 33 affirmative classifications. Which lower bound changes sign?',
        ['classified departures','affirmative among classified'],'65 32','65 33','min_pp','0.40002560',
        'If we know the count among departures, what can still be missing?',
        'The lower bound rises by 0.4000256 percentage points. At 32 the difference can still go either way. At 33 it is strictly positive. The total across all staff still ranges from 271 to 496. No individual link or causal effect has been measured.',2211)
    add('Reserves','EX-01','A01','review/shift_budget','decisions',
        'Will a reserve that covered past overtime be enough?',
        'Set usual demand, 15-minute reset and no allowed breach. Try $1,417 and $1,418. Compare blank results with an observed later shortfall.',
        ['demand','reset minutes','overruns allowed','reserve USD'],'usual 15 0 1418','usual 15 0 2106','later_excess_days','-1',
        'Why question the smallest amount that covered every observed day?',
        'The first reserve admits no plan. The second permits a reset worker but day 22 exceeds the reserve by $101.73. For the guided comparison use $1,418 and $2,106 to check how a larger reserve changes the number of later excess days. Unavailable values must never count as zero.',140)
    add('Motion','WR-01','C01','review/signal_gaps','WR_summary',
        'Can observed motion bound what was missed?',
        'Use pulse and burst. Compare the generator limit with a limit drawn from the visible samples. Check the number of confident wrong decisions.',
        ['motion','gap pattern','slope bound'],'pulse burst generator','pulse burst visible','wrong_definite','14',
        'A tighter bound yields fewer inconclusive decisions. Why distrust it?',
        'Among 161 possible pulse gaps the visible-slope assumption creates 14 wrong definite decisions. The generator bound leaves 26 unresolved and no wrong definite decisions for this fixture. Require a justified physical limit for new signals. This example cannot validate a device.',12)
    add('Messages','HI-03','B03','review/signal_gaps','HI_summary',
        'How much can a partial source check miss?',
        'Compare verify_4 with verify_8. Each deliberately changed history differs at one retained slot.',
        ['checking rule'],'verify_4','verify_8','false_release','-8640',
        'If eight messages passed the receiver, why inspect the source?',
        'Verifying all eight positions eliminates 8,640 false releases still present after checking four. The total of 17,280 discrepancies is constructed by placing one change at every retained position in 2,160 views. It does not estimate a real-world failure rate.',8)
    add('Grants','RA-02','G13','review/grant_calendar','decisions',
        'Can two reviewer constraints change the award list?',
        'Set budget 130000, monthly hours 84, files late none. Compare absence alone with joint absence and recusal.',
        ['internal budget USD','hours per month','files late','review availability'],'130000 84 none absence','130000 84 none joint','feasible_plans','-24',
        'If the calendar can adjust to either restriction, why change the grant selection?',
        'There are 136 feasible selections with the absence alone and 112 when combined. BCEG loses feasibility and ACDF becomes preferred. Check the four internal costs and reviewer availability before promising a fixed assignment. The exercise cannot certify the Excel workbook.',576)
    add('Catchments','CP-02','G09','review/benefit_overlap','primary',
        'Can two sites count the same households?',
        'At a budget of 90,000 and 3,000 slots per site compare B+C with A+C. Contrast the simple sum and the unique assignment.',
        ['candidate sites'],'B+C','A+C','distinct','43',
        'If the simple totals agree, why consider the more expensive pair?',
        'Both simple totals are 4,707. B+C can accommodate only 4,664 distinct household units under the assumptions. A+C reaches 4,707. Losing 43 slots at A changes the tie-break. These are hypothetical assignments. No real participation or benefit has been established.',15,folder='tables',basis='Public counts and fictional sites')
    from studio.round_two import extend
    extend(add)
    if attach:
        from studio.packets import bind
        bind(out,companions)
    assert len(set(x['id'] for x in out))==len(out)
    return out
