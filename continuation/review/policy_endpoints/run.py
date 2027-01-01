"""Deterministic educational comparisons with prior controls."""
import argparse
import csv
from itertools import product
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from calculator import settle
from records import HOME, FILES, PREV, inputs, replay, require


def journey(row, last_day, service, town_offset):
    n = int(row['same_week_returns'])
    km = int(row['km_one_way'])
    require(n in (1,2,3) and km > 0 and km+town_offset > 0,'Invalid route')
    require((n==1 and last_day==0 and service=='same') or
            (n>1 and last_day>=n-1 and service in ('same','split')), 'Invalid date or service')
    days = [*range(n-1), last_day]
    groups = ['A']*(n-1) + ['B' if service=='split' else 'A']
    trips = list(zip(days,groups))
    # Day 0 is Saturday. A calendar shortcut incorrectly restarts on day 2.
    rolling = max(sum(day <= t < day+7 and label==s for t,s in trips) for day,label in trips)
    calendar = max(sum((day+5)//7 == (t+5)//7 and label==s for t,s in trips) for day,label in trips)
    pooled = max(sum(day <= t < day+7 for t in days) for day in days)

    def screen(count):
        return int(km>=100 or (count>=2 and count*km*2>=200))
    east = screen(rolling)
    west = int(km+town_offset>100)
    return dict(route=row['id'],last_day=last_day,service=service,town_offset=town_offset,
                nsw_screen=east,wa_screen=west,difference=east-west,
                matched_km=rolling*km*2,calendar_miss=east-screen(calendar),
                pooled_extra=screen(pooled)-east,residence_km=km,town_km=km+town_offset,
                total_km=2*n*km)


def travels(rows):
    for r in rows:
        if r['same_week_returns']=='1':
            scenarios = [(0,'same')]
        else:
            scenarios = list(product((2,6,7),('same','split')))
        for (d,group),off in product(scenarios,(0,-1,1)):
            yield journey(r,d,group,off)


def audit_messages(rows, area, edit, medium, match):
    require(area in ('US','UK') and edit in ('none','add','replace') and
            medium in ('email','sms') and match in ('id','version','reset'), 'Bad review setting')
    key = dict(jurisdiction=area,copy_edit=edit,channel=medium,match=match)
    detail = []
    incomplete, falsely_complete = 0, 0
    primary = 'treatment_checked' if area=='US' else 'service_checked'
    for row in rows:
        require(row['notice'] in ('date','offer'), 'Unknown purpose')
        old_offer = row['notice']=='offer'
        new_offer = old_offer or edit=='add'
        rewrite = edit==('replace' if old_offer else 'add')
        transport = medium=='sms'
        fields = [primary, 'channel_checked']
        if new_offer:
            fields.append('promotion_reviewed')
        visible, actual = [], []
        for check in fields:
            require(row[check] in ('0','1'), 'Missing review signal')
            present = row[check]=='1'
            affected = transport if check=='channel_checked' else rewrite
            reference = int(not present or affected)
            invalidate = {'id':False, 'version':affected, 'reset':(transport or rewrite)}[match]
            missing = int(not present or invalidate)
            visible.append(missing)
            actual.append(reference)
            detail.append(dict(**key,case=row['id'],question=check,previous=int(present),
                               text_changed=int(rewrite),channel_changed=int(transport),
                               reference_gap=reference,visible_gap=missing,
                               hidden=int(missing<reference),extra=int(missing>reference)))
        incomplete += int(any(visible))
        falsely_complete += int(not any(visible) and any(actual))
    def count(field):
        return sum(r[field] for r in detail)
    return dict(**key,gaps=count('visible_gap'),hidden=count('hidden'),extra=count('extra'),
                falsely_complete=falsely_complete,incomplete=incomplete,questions=len(detail)), detail


def tables():
    trips, messages, volumes = inputs()
    checks = replay(trips, messages, volumes)
    reviews, questions, fees, periods = [], [], [], []
    for controls in product(('US','UK'),('none','add','replace'),('email','sms'),('id','version','reset')):
        summary, detail = audit_messages(messages, *controls)
        reviews.append(summary)
        questions.extend(detail)
    months = [int(r['visits']) for r in volumes]
    for controls in product((100,50,150),(20,0,35,100),(0,1200,2400),(6,3,1)):
        summary, detail = settle(months,*controls)
        fees.append(summary)
        periods.extend(detail)
    return dict(controls=checks,travel=list(travels(trips)),reviews=reviews,questions=questions,
                fees=fees,periods=periods)


def build(folder):
    data = tables()
    folder.mkdir(parents=True, exist_ok=False)
    for name, rows in data.items():
        with (folder/(name+'.csv')).open('w',newline='',encoding='utf-8') as stream:
            writer = csv.DictWriter(stream,fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    with ZipFile(folder/'practice.zip','w') as z:
        for code, file in FILES.items():
            info = ZipInfo(code+'/'+file,date_time=(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,(PREV/code/'inputs'/file).read_bytes())
    return data


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description='Rebuild in an unused directory')
    parser.add_argument('--new',type=Path,default=HOME/'results')
    for name, rows in build(parser.parse_args().new).items():
        print(name,len(rows),'x',len(rows[0]))
