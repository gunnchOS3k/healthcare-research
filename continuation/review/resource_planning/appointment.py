"""OR-03. Fictional standby scheduling without actual communication."""
import itertools
import math
import statistics as st

LEADS = (0,24,36,48,60,72,120,168)
DAYS = {'weekday':{0,1,2,3,4},'sun_thu':{6,0,1,2,3}}
QUERIES = list(itertools.product((10,20,35),(24,48,96),(0,6),('instant','weekday','sun_thu')))


def appointment(day,i):
    if day not in range(1,61) or i not in range(1,41):
        raise ValueError('Unknown booking')
    week,d = divmod(day-1,5)
    return (7*week+d)*1440+540+(i-1)*12


def block(at,calendar):
    if calendar not in DAYS:
        raise ValueError('Unknown roster')
    d = at//1440
    while True:
        start = max(at,1440*d+540)
        if d%7 in DAYS[calendar] and start+15<=1440*d+1020:
            return start,start+15
        d += 1


def simulate(days,risk,notice,lag,calendar,lead):
    if risk not in (10,20,35) or lag not in (0,6) or lead not in LEADS:
        raise ValueError('Unexpected setting')
    free = -8*1440
    results,queue = [],[]
    for day in range(1,61):
        missing = unreachable = replies = too_late = desk_miss = excess = replacements = 0
        for i in range(1,41):
            draw,channel,window = days[day][i]
            if draw>risk:
                continue
            missing += 1
            unreachable += 1-channel
            if not channel or not 0<lead<=window:
                continue
            replies += 1
            slot = appointment(day,i)
            received = slot-60*(lead-lag)
            due = slot-60*notice
            if calendar=='instant':
                start = end = received
            else:
                start,end = block(max(received,free),calendar)
                free = end
            if received>due:
                too_late += 1
                status = 'reply_late'
            elif end>due:
                desk_miss += 1
                status = 'review_late'
            elif replacements==3:
                excess += 1
                status = 'above_cap'
            else:
                replacements += 1
                status = 'replaced'
            queue.append((day,i,slot,received,due,start,end,status))
        no_reply = missing-unreachable-replies
        empty = missing-replacements
        if empty!=unreachable+no_reply+too_late+desk_miss+excess:
            raise ArithmeticError('Booking balance')
        results.append((missing,unreachable,no_reply,replies,too_late,desk_miss,excess,replacements,empty))
    return results,queue


def original(days,read,check):
    daily = {(r['setting'],int(r['day'])):r for r in read('booking_days.csv')}
    summary = {r['setting']:r for r in read('OR-03.csv')}
    controls = []
    for risk,notice,lead in itertools.product((10,20,35),(24,48,96),(0,24,48,72,168)):
        tag = f'{risk}-{notice}-{lead}'
        rows,_ = simulate(days,risk,notice,0,'instant',lead)
        metrics = []
        for d,row in enumerate(rows,1):
            values = [row[i] for i in (8,0,1,3,7)]
            check(daily.pop((tag,d)),2,values)
            metrics.append(values)
        means = [st.mean(col) for col in zip(*metrics)]
        diff = [-x[7] for x in rows]
        avg = st.mean(diff)
        width = 1.96*st.stdev(diff)/math.sqrt(60)
        check(summary.pop(tag),1,[*means,avg,avg-width,avg+width])
        controls.append((tag,*means))
    if daily or summary:
        raise ValueError('Unused historical appointments')
    return controls


def experiment(days):
    summary,daily,traces = [],[],[]
    for risk,notice,lag,calendar in QUERIES:
        group = []
        for lead in LEADS:
            key = risk,notice,lag,calendar,lead
            rows,queue = simulate(days,*key)
            counts = [sum(x) for x in zip(*rows)]
            totals = [sum(r[-1] for r in rows[k::5]) for k in (0,4)]
            busy = sum(x[6]-x[5] for x in queue)
            group.append((*key,*counts,counts[-1]/60,*totals,busy))
            daily.extend((*key,d,*row) for d,row in enumerate(rows,1))
            if (risk,notice,lag)==(20,48,0) and lead in (48,60,72):
                traces.extend((*key,*row) for row in queue)
        winner = min(group,key=lambda x:(x[13],x[4]))
        summary.extend((*row,int(row==winner)) for row in group)
    return summary,daily,traces
