"""Public MED bibliographic requests only. No personal information, abstracts or research notes retained."""
import time,json,hashlib,subprocess,csv,re,sys
from urllib.parse import urlencode
from trace import D,read
from collect import now,ALLOWED
DIR=D/'metadata'
def qtext(topic):
    def term(x):
        if not re.fullmatch(r'[a-zA-Z" ]+',x) or len(x)>90:raise ValueError('unexpected public terms')
        return '('+' OR '.join('TITLE_ABS:'+z for z in x.split(' OR '))+')'
    return 'SRC:MED AND '+' AND '.join(term(topic[x]) for x in ['first','second','third'])
def idset():
    known={x['linked'][4:] for x in read(D/'positions.csv') if x['linked'].startswith('MED/')}
    for q in read_separate():
        s=latest(q['id'])
        known.update(str(x['pmid']) for x in s.get('records',[]) if x.get('pmid'))
    ids=sorted(known|ALLOWED,key=int)
    if any(not re.fullmatch(r'[1-9][0-9]{0,8}',k) for k in ids) or len(ids)>1800:raise ValueError('public IDs')
    return ids
def read_separate():
    with (D/'separate.tsv').open() as f:return list(csv.DictReader(f,delimiter='\t'))
def batches():
    ids=idset()
    for i in range(0,len(ids),40):
        group=ids[i:i+40]
        yield 'batch'+str(i//40).zfill(2),group,'SRC:MED AND ('+' OR '.join('EXT_ID:'+z for z in group)+')'
def latest(key):
    p=DIR/(key+'.json');alt=DIR/(key+'-retry.json')
    return json.loads((alt if alt.exists() else p).read_text())
def url(q,n):return 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode(dict(query=q,resultType='core',format='json',pageSize=n))
def collect(key,q,n):
    if not re.fullmatch(r'[A-G][0-9]{2}|batch[0-9]{2}',key):raise ValueError('key')
    p=DIR/(key+'.json')
    if p.exists():
        if 'records' in latest(key) or '--retry' not in sys.argv:return
        p=DIR/(key+'-retry.json')
        if p.exists():return
    link=url(q,n)
    record=dict(start=now(),url=link)
    x=subprocess.run(['curl','--disable','--proto','=https','--silent','--show-error','--max-time','30','--write-out','%{http_code}',link],capture_output=True)
    payload=x.stdout[:-3]
    record.update(code=x.stdout[-3:].decode(),exit=x.returncode,utc=now(),bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())
    if not x.returncode and record['code']=='200':
        try:
            body=json.loads(payload)
            found=[]
            for item in body['resultList']['result']:
                if item['source']!='MED' or not re.fullmatch('[1-9][0-9]{0,8}',str(item['pmid'])):raise ValueError('source')
                row={k:item.get(k) for k in ('pmid','pmcid','doi','title','pubYear','pubTypeList','license','isOpenAccess')}
                rel=(item.get('commentCorrectionList') or {}).get('commentCorrection',[])
                row['links']=[{k:v for k,v in y.items() if k in ('id','source','type','refType','pmid','commentCorrectionType','pmcid','doi')} for y in rel]
                row['link_keys']=sorted({k for y in rel for k in y})
                row['has_abstract']=bool(item.get('abstractText'))
                found.append(row)
            record.update(hits=body['hitCount'],records=found)
        except (KeyError,TypeError,ValueError,AttributeError) as e:record['error']=type(e).__name__
    with p.open('x') as f:json.dump(record,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
    print(key,record['code'],record.get('error'),record.get('hits'),len(record.get('records',[])),flush=True)
    if record['code']=='429':raise SystemExit('Rate limited')
    time.sleep(.65)
if __name__=='__main__':
    if sys.argv[1:] not in (['--fetch'],['--retry']):raise SystemExit('Use stored metadata for offline work.')
    DIR.mkdir(exist_ok=True)
    for r in read_separate():collect(r['id'],qtext(r),12)
    for key,ids,q in batches():collect(key,q,len(ids))
