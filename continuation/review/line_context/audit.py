"""Bounded inventory review. Never import code from the source projects."""
import csv
from collections import Counter
from hashlib import sha256
import re
from pathlib import Path
from replay import (ROOT, PROJ, read, same, unique, workforce, exchange, clock,
                    forecast, motion, workflow, qi)

REVIEW=ROOT.parent
SOURCES=REVIEW/'ledger_sources'
EXPECTED={'narrative or cross-reference':45,'other table material':13}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def freeze_check():
    manifest=ROOT/'inputs.sha256'
    same(digest(manifest),'5b559bde7904c8790903bd8804e95034006d76b825e3c83ec34efda41188faa4')
    paths=set()
    for line in manifest.read_text().splitlines():
        expected,name=line.split('  ',1)
        path=(ROOT/name).resolve()
        same(digest(path),expected)
        paths.add(path)
    same(len(paths),68)
    for row in read(REVIEW/'ledger_methods/inputs.csv'):
        path=PROJ.parent/row['source']
        same(path.resolve() in paths,True)
        same(digest(path),row['sha256'])
    return paths


def selection():
    original=read(REVIEW/'number_inventory.csv')
    merged=read(REVIEW/'numeric_review/lines.csv')
    same((len(original),len(merged)),(490,490))
    target={}
    for inv,(r,m) in enumerate(zip(original,merged),2):
        same([str(inv),r['paper'],r['draft'],r['line'],r['tokens_requiring_review']],
             [m[k] for k in 'inventory candidate document line tokens'.split()])
        same((PROJ.parent/r['original_path']).resolve(),(ROOT/m['original']).resolve())
        if m['detail_entries']==m['earlier_checks']=='0' and m['category'] in EXPECTED:
            same([m['review'],m['human']],['methods','open'])
            target[inv]=m
    same(Counter(m['category'] for m in target.values()),Counter(EXPECTED))
    return target


def scope():
    cases={r['project']:set(r['papers'].split('|')) for r in read(REVIEW/'decisions/cases.csv')}
    venues={r['candidate']:r for r in read(REVIEW/'venue_status.csv')}
    same(cases['HW-01'],{'G14','A04'})
    same(cases['DH-01'],{'F01'})
    same('B03' in cases['HI-03'],True)
    same(cases['HI-05']>={'F01','B03'},True)
    same('G20' in cases['HQ-05'] & cases['HA-01'],True)
    same([venues['G20'][k] for k in ('document','role')],['QI01','component'])
    return {
        60:'HW-01 links A04 and G14 in the decision index. A04 is the frozen document for these cohorts.',
        76:'A04 and G14 share HW-01. No replacement price appears in the cohort schema.',
        278:'DH-01 maps to F01. The document fingerprint identifies the local version.',
        305:'DH-01 maps to F01 and HI-03 to B03. Both F01 and B03 also appear under HI-05 in the decision index.',
        468:'The G20 route lists QI01 as component and the HQ-05 case lists G20.',
        487:'HA-01 and HQ-05 both list G20. Only QI01 is named as a component document in this route.'
    }


TOKEN=re.compile(r'−\d\d:\d\d|(?:HW|DH|HQ|HA)-\d\d|G(?:14|20)|B03|HL7|R4|BMI270|'
                 r'(?i:lag7|mean7|weekday4|neighbors3)|[+−]?\d+(?:,\d{3})*(?:\.\d+)?%?|²')
CITE=re.compile(r'\[\d+(?:,\d+)*\]')
ROLES={63:'published sample',65:'band edge or horizon',66:'mixture or contrast',
       77:'software version',125:'inclusive second',126:'UTC offset',127:'intervention',
       143:'speed change',156:'schedule',157:'generator',158:'drift or tolerance',
       159:'gap count',160:'slot index',161:'slot index',162:'clock tolerance',
       167:'residual',178:'history or target',198:'geometry or sampling',199:'kinematic coefficient',
       200:'waveform',201:'waveform',202:'waveform',203:'frame or change index',
       205:'step duration',206:'scale or rank',208:'mask count',284:'schedule',
       285:'absent minute',286:'absent range',287:'packet count',288:'packet count or minute',
       289:'rotation',290:'service seconds',291:'strict delay bound',295:'setting',
       471:'published sample',472:'guideline version',473:'phase week',474:'threshold',
       475:'sensitivity grid',488:'week count'}


def spans(inv,text):
    brackets=list(CITE.finditer(text))
    covered=set()
    for match in TOKEN.finditer(text):
        v=match.group()
        if any(c.start()<match.start()<c.end() for c in brackets):
            role='citation'
        elif v in {'HL7','R4','BMI270'}:
            role='standard or device'
        elif v.lower() in {'lag7','mean7','weekday4','neighbors3'}:
            role='forecast rule'
        elif v[0].isalpha():
            role='identifier'
        elif v=='²':
            role='exponent'
        else:
            role=ROLES[inv]
        covered.update(i for i in range(*match.span()) if text[i].isdigit())
        yield match.start()+1,match.end(),v,role
    same(covered,{i for i,c in enumerate(text) if c.isdigit()})


def source_rows():
    citations=unique([r for r in read(SOURCES/'citations.csv') if r['review']=='methods/README.md'],
                     'draft','reference')
    registered=unique(read(SOURCES/'sources.csv'),'key')
    note=(SOURCES/'methods/README.md').read_text().splitlines()
    rows={}
    for (draft,num),citation in citations.items():
        key=citation['registry_key']
        link=citation['source_link']
        record=registered[key,]
        same(record['link'],link)
        path=PROJ.parent/citation['original']
        same(digest(path),citation['draft_sha256'])
        bib=citation['bibliography_line']
        line=path.read_text().splitlines()[int(bib)-1]
        same(line.startswith(num+'. '),True)
        identifier=record['doi'] if citation['match']=='registered DOI' else link
        same(bool(identifier) and identifier in line,True)
        places=[n for n,t in enumerate(note,1) if f'[{key}]({link})' in t]
        same(len(places),1)
        rows[draft,num]=dict(document=draft,line=citation['cited_lines'],reference=num,
                             bibliography_line=bib,reference_inventory=citation['inventory'],
                             registry_key=key,match=citation['match'],url=link,
                             reading='../ledger_sources/methods/README.md',reading_line=places[0],
                             check='external count plus pointer' if key in {'HQ05Reinke2014','HW01DallOra2015'} else 'pointer only')
    same(len(rows),22)
    return rows


def generate():
    frozen=freeze_check()
    targets=selection()
    checks={}
    for replay in (scope,workforce,exchange,clock,forecast,motion,workflow,qi):
        for inv,result in replay().items():
            same(inv in checks,False)
            checks[inv]=result
    questions={(x['document'],ln):x['question'] for x in read(REVIEW/'numeric_review/routing.csv')
               for ln in x['lines'].split()}
    with (ROOT/'plan.tsv').open() as f:
        plan={int(r['inventory']):r for r in csv.DictReader(f,delimiter='\t')}
    same(set(plan),set(targets))
    same(set(questions),{(m['document'],m['line']) for m in targets.values()})
    refs=source_rows()
    outputs={'lines':[],'anchors':[],'references':[]}
    for inv,m in targets.items():
        doc=ROOT/m['original']
        same(digest(doc),m['sha256'])
        text=doc.read_text().splitlines()[int(m['line'])-1]
        same(text.startswith('|'),m['category']=='other table material')
        first={k:m[k] for k in 'inventory candidate document project line'.split()}
        linked=[]
        anchors=list(spans(inv,text))
        for j,(start,end,v,role) in enumerate(anchors,1):
            link=''
            if role=='citation':
                item=refs.pop((m['document'],v))
                same(item['line'],m['line'])
                link=item['registry_key']
                linked.append(link)
                outputs['references'].append(dict(inventory=inv,column=start,**item))
            outputs['anchors'].append(dict(**first,ordinal=j,start=start,end=end,span=v,
                                           role=role,registry_key=link))
        item=plan[inv]
        paths=[]
        for name in item['evidence'].split(';'):
            path=name if name.startswith('../') or name=='sources.md' else f"../../../projects/{m['project']}/{name}"
            same((ROOT/path).resolve() in frozen or path=='sources.md',True)
            paths.append(path)
        if linked:
            finding='Bibliography and source pointers checked for '+', '.join(linked)+'.'
            if inv in (63,471):
                n={63:'31,627',471:'195'}[inv]
                same([v for _,_,v,r in anchors if r=='published sample'],[n])
                same(f'| {inv} | {n} |' in (ROOT/'sources.md').read_text(),True)
                finding=f'Published denominator {n} matches the separately read primary abstract. '+finding
            checks[inv]=finding
        outputs['lines'].append(dict(**first,category=m['category'],original=m['original'],
                  sha256=m['sha256'],line_sha256=sha256(text.encode()).hexdigest(),
                  previous_tokens=m['tokens'],anchors=len(anchors),scope=item['scope'],
                  question=item['question'],evidence='|'.join(paths),locator=item['locator'],
                  finding=checks[inv],unresolved=item['unresolved'],
                  previous_question=questions[m['document'],m['line']],human='open'))
    same(set(refs),set())
    same(set(checks),set(targets))
    return outputs


def write(dest):
    results=generate()
    dest.mkdir(exist_ok=True)
    for filename,table in results.items():
        with (dest/(filename+'.csv')).open('w',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
    return {k:len(t) for k,t in results.items()}


if __name__=='__main__':
    print(write(ROOT/'results'))
