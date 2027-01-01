"""Check selected correction relationships and bounded source claims offline."""
from fractions import Fraction as F
from pathlib import Path
import csv
import io
import json

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
INDEX = REVIEW / 'citation_paths'


def read(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def at(table,line):
    i = int(line)
    check(2 <= i <= len(table)+1, 'invalid row number')
    return table[i-2]


def check_paths(rows):
    priority=read(INDEX/'priority.csv')
    reading=read(INDEX/'reading.csv')
    leads={r['candidate']:r for r in read(REVIEW/'primary/current.csv')}
    flagged={(r['candidate'],r['pmid']) for r in priority if 'Erratum in' in r['relations']}
    seen={(r['candidate'],r['original_pmid']) for r in rows}
    check(len(rows)==len(seen)==4 and flagged==seen,'recheck priority coverage')
    check(len(reading)==108 and len(set(r['linked'] for r in reading))==107,'reading scope')
    for r in rows:
        k,pmid,notice=r['candidate'],r['original_pmid'],r['notice_pmid']
        lead=leads[k]
        check((lead['pmid'],lead['pilot'])==(r['lead'],r['project']),k+' lead or project')
        p=at(priority,r['priority_line'])
        check([p[c] for c in ['candidate','pmid','doi','path']]==[k,pmid,r['original_doi'],r['route']],k+' priority')
        check((REVIEW/f'reading_{k.lower()}/sources.md').is_file(),k+' sources')
        if r['route']=='reference':
            source=at(reading,r['reading_line'])
            check((source['candidate'],source['seed'],source['linked'],source['rank'])==
                  (k,r['lead'],'MED/'+pmid,p['rank']),k+' wrong reference')
        else:
            check(r['route']=='separate' and not r['reading_line'] and
                  all(x['linked']!='MED/'+pmid for x in reading),k+' wrong path')
        path=INDEX/'metadata'/(r['metadata_batch']+'.json')
        records=[x for x in json.loads(path.read_text())['records'] if x['pmid']==pmid]
        check(len(records)==1 and records[0]['doi']==r['original_doi'],k+' original')
        links=[l for l in records[0]['links'] if l['type']=='Erratum in']
        check(len(links)==1 and links[0]['source']=='MED' and links[0].get('id','')==notice,k+' correction link')
        check('Erratum in '+('MED/'+notice if notice else 'no linked ID') in p['relations'],k+' direction')
        check(r['notice_body']==('inspected' if k=='G18' else 'unavailable'),k+' access status')
        check(r['notice_doi']!=r['original_doi'] and r['decision'],k+' missing interpretation')
    return len(priority)


def calculate(x):
    out=[]
    def add(k,field,value,unit):
        out.append((k,field,str(value),unit))
    a=x['A02']
    grid=a['weeks']*7*24*60//a['interval_minutes']
    obs=a['off']+a['on']
    check((grid,obs)==(a['possible'],a['observed']),'A02 denominators')
    check(round(obs/grid*100,1)==a['observed_pct'] and round(a['on']/obs*100)==a['diversion_pct'],'A02 rounding')
    missing=grid-obs
    add('A02','missing',missing,'ten-minute observations')
    add('A02','observed_diversion',round(100*a['on']/obs,4),'percent')
    ceiling=F((a['on']+missing+a['episodes'])*a['interval_minutes'],60)
    floor=(F(a['mean_hours'])-F(1,20))*a['episodes']
    add('A02','within_window_ceiling',float(ceiling),'hours under common-grid assumptions')
    add('A02','rounded_mean_implied_floor',float(floor),'hours')
    add('A02','minimum_incompatibility',float(floor-ceiling),'hours under common-grid assumptions')
    g=x['G11']
    for unit in ('litres','kilograms'):
        left,right=g['english'][unit],g['german'][unit]
        check(left[0]==right[0],unit+' percentage disagreement')
        add('G11',unit+'_same_reduction',left[0],'percent in both abstracts')
        add('G11',unit+'_z_p_pair_equal',int(left[1:]==right[1:]),'1 yes, 0 no')
    h=x['G14']
    totals={key:h['urinary'][key]+h['surgical'][key] for key in ('events','low_usd','high_usd')}
    for key,value in totals.items():
        add('G14',key,value,'modeled events' if key=='events' else 'projected USD')
    add('G14','high_minus_abstract',totals['high_usd']-h['abstract_high_millions']*1000000,'projected USD')
    check(totals['events']==h['abstract_total'],'check summed counts')
    c=x['G18']
    jurisdictions=c['table_3_atlantic']+c['table_3_territories']
    check(c['table_2']+jurisdictions==c['survey_jurisdictions'],'geography')
    y,n,m=(c['all_medications_'+t] for t in ('yes','no','dash'))
    check(y+n+m==jurisdictions and c['NB_HDR']['all_medications']=='yes','repository alignment')
    add('G18','current_columns',jurisdictions,'jurisdictions in Table 3')
    add('G18','explicit_answers',y+n,'Table 3 repository jurisdictions')
    add('G18','yes_among_explicit',str(F(y,y+n)),'descriptive fraction')
    add('G18','sensitivity_omit_NB',str(F(y-1,y+n-1)),'fraction holding corrected row labels fixed')
    return out


def render():
    count=check_paths(read(HERE/'notices.csv'))
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['candidate','check','value','unit'])
    w.writerows(calculate(json.loads((HERE/'source_cells.json').read_text())))
    return count,out.getvalue()


if __name__ == '__main__':
    count,text=render()
    (HERE/'arithmetic.csv').write_bytes(text.encode('utf-8'))
    print('Checked 4 corrections in',count,'priority paths')
