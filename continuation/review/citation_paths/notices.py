"""Map linked notices and a supplementary topic page without clearing records."""
import json,re,csv,hashlib,sys
from collections import defaultdict,Counter
from enrich import D,DIR,ALLOWED,latest,batches,qtext,url,read_separate
from tight import topics,revised,file_for
from trace import read,save,notice,clean,words,matches,INPUT,take

def relation(row):
    return ' | '.join(str(t.get('type') or 'unknown')+' '+('/'.join([t.get('source',''),str(t.get('id',''))]) if t.get('id') else 'no linked ID') for t in row['links'])
def tag(row):
    terms=' '.join((row['pubTypeList'] or {}).get('pubType',[]))
    ids=' '.join(t.get('type','') for t in row['links'])
    if 'republished' in ids.lower():return 'trace republication'
    if re.search('retract|expression of concern|withdrawn',str(row['title'])+' '+terms+' '+ids,re.I):return 'exclude pending integrity review'
    if notice(str(row['title'])+' '+terms+' '+ids):return 'inspect correction or wording'
    if row['links']:return 'other version or comment link'
    return 'no flag found here'
def capture_metadata():
    inventory={};topics_rows={};sources=defaultdict(set);summaries=[]
    for name,group,query in batches():
        data=latest(name)
        if data['url']!=url(query,len(group)) or set(group)!={x['pmid'] for x in data['records']} or len(data['records'])!=len(group):raise ValueError(name)
        for x in data['records']:
            sources[x['pmid']].add(name)
            inventory[x['pmid']]=x
    for r in topics():
        k=r['id']
        original=latest(k);p=file_for(k);d=json.loads(p.read_text())
        orig=next(t for t in read_separate() if t['id']==k)
        if original['url']!=url(qtext(orig),12) or d['url']!=url(qtext(r),12):raise ValueError(k)
        old={x['pmid'] for x in original['records']};new={x['pmid'] for x in d['records']}
        if len(d['records'])!=min(12,d['hits']):raise ValueError(k)
        summaries.append(dict(candidate=k,corrected=int(original['url']!=d['url']),initial_total=original['hits'],current_total=d['hits'],
            initial_returned=len(old),returned=len(new),common=len(old&new),previous_only=len(old-new),added=len(new-old),
            excluded=sum(tag(t)=='exclude pending integrity review' for t in d['records']),current_url=d['url'],snapshot=str(p.relative_to(D)),retrieved=d['utc']))
        for x in d['records']:
            key=x['pmid']
            if key in inventory and (tag(x),x['doi'],words(x['title']))!=(tag(inventory[key]),inventory[key]['doi'],words(inventory[key]['title'])):
                raise ValueError('different records '+key)
            inventory[key]=x
            sources[key].add(k)
        topics_rows[k]=d['records']
    return inventory,topics_rows,sources,summaries

def create():
    for manifest in ('second.sha256','amended.sha256'):
        for line in (D/manifest).read_text().splitlines():
            h,p=line.split('  ',1)
            if hashlib.sha256((D/p).read_bytes()).hexdigest()!=h:raise ValueError('input '+p)
    index,other,paths,reports=capture_metadata()
    terms={x:y for x,*y in [l.split('|') for l in (D/'concepts.txt').read_text().splitlines()]}
    leads={r['candidate']:r for r in read(INPUT)}
    earlier={r['pmid'] for r in read(D.parent/'screen.csv')}
    queue=[];links=defaultdict(set);ledger=[];history=defaultdict(set);network=defaultdict(set)
    for k,x in leads.items():links[x['pmid']].add(k+' initial lead')
    for rec in read(D/'positions.csv'):
        if rec['linked'].startswith('MED/'):
            m=rec['linked'][4:]
            links[m].add(rec['candidate']+' '+rec['direction'])
            network[m].add(rec['candidate'])
    for x in read(D/'reading.csv'):
        queue.append(dict(candidate=x['candidate'],pmid=x['linked'][4:],path=x['direction'],rank=x['rank'],groups=x['groups']))
    for k,rows in other.items():
        pool=[]
        for i,x in enumerate(rows,1):
            hits=matches(x['title'],terms[k])
            risk=tag(x)=='exclude pending integrity review' or notice(str(x['title']))
            links[x['pmid']].add(k+' separate')
            pool.append(dict(candidate=k,position=i,seed=leads[k]['pmid'],linked='MED/'+x['pmid'],year=clean(x['pubYear']),
                       title=x['title'],groups=len(hits),notice_check=int(risk)))
        for rank,r in enumerate(take(pool),1):
            queue.append(dict(candidate=k,pmid=r['linked'][4:],path='separate',rank=str(rank),groups=str(r['groups'])))
    for q in sorted(queue,key=lambda r:(r['candidate'],r['path'],r['rank'])):
        k=q['candidate'];m=q['pmid'];row=index[m];history[m].add(k)
        ledger.append(dict(**q,title=row['title'],year=row['pubYear'],doi=row['doi'],pmcid=row['pmcid'],
            earlier_title_screen=int(m in earlier),initial_lead=int(m in ALLOWED),indexed_abstract=int(row['has_abstract']),
            signal=tag(row),relations=relation(row),article='https://pubmed.ncbi.nlm.nih.gov/'+m+'/',state='unassessed'))
    watch=[];review=[]
    for m,r in sorted(index.items(),key=lambda z:int(z[0])):
        watch.append(dict(pmid=m,title=r['title'],doi=r['doi'],pmcid=r['pmcid'],year=r['pubYear'],
            record_types=' | '.join((r['pubTypeList'] or {}).get('pubType',[])),indexed_license=r['license'],indexed_abstract=int(r['has_abstract']),
            sources=' '.join(sorted(paths[m])),roles=' | '.join(sorted(links[m])) or 'superseded topic page only',priority_for=' '.join(sorted(history[m])),
            signal=tag(r),relations=relation(r),link='https://pubmed.ncbi.nlm.nih.gov/'+m+'/'))
    for k,r in leads.items():
        group=[q for q in ledger if q['candidate']==k]
        pos=[q for q in read(D/'positions.csv') if q['candidate']==k]
        unique={q['linked'] for q in pos if q['linked'].startswith('MED/')}
        ids={q['pmid'] for q in group}
        linked=[x for x in watch if x['pmid'] in ids]
        review.append(dict(candidate=k,seed=r['pmid'],distance=r['screening_position'],seed_signal=tag(index[r['pmid']]),
            distinct_med=len(unique),unresolved=sum(not q['linked'] for q in pos),separate_search=int(k in other),
            to_read=len(ids),priority=' '.join(sorted(ids)),correction_checks=sum(x['signal'].startswith('inspect') for x in linked),
            assessment='inspect title and methods' if ids else 'broaden or inspect misses',status='hold'))
    return {k+'.csv':save(rows) for k,rows in [('metadata_check',watch),('topic_pages',reports),('priority',ledger),('candidates',review)]}
if __name__=='__main__':
    for filename,payload in create().items():
        if '--write' in sys.argv:(D/filename).write_bytes(payload)
        if (D/filename).read_bytes()!=payload:raise ValueError(filename)
        print(filename,len(read(D/filename)))
