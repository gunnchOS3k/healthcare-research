"""Use local, previously retrieved XML and JSON. Store only public bibliographic fields."""
import csv, hashlib, io, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parent
REG=D.parents[2]/'registry/sources.csv'
DOIS={'monks':'10.1080/17477778.2018.1442155','nasem':'10.17226/26894','tomlin':'10.1287/mnsc.1060.0515'}
PUB='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='
CROSS='https://api.crossref.org/works/'
def pids():
    regs=csv.DictReader(REG.read_text().splitlines())
    return sorted({r['pmid'] for r in regs if r['pmid']}|{'24953788'})
def sources():
    return {'biblio32.xml':PUB+','.join(pids()),**{k+'.json':CROSS+v for k,v in DOIS.items()}}
def pubmed(node):
    a=node.find('MedlineCitation/Article')
    m=node.findtext('MedlineCitation/PMID')
    ids={x.get('IdType'):x.text for x in node.findall('PubmedData/ArticleIdList/ArticleId')}
    if ids.get('pubmed')!=m:raise ValueError('wrong primary PMID')
    issue=a.find('Journal/JournalIssue')
    dates=['-'.join(q.findtext(d) for d in ('Year','Month','Day')) for q in a.findall("ArticleDate[@DateType='Electronic']")]
    if len(dates)>1:raise ValueError('multiple article dates')
    page=a.findtext('Pagination/MedlinePgn','')
    eid=a.findtext("ELocationID[@EIdType='pii']",'')
    return dict(provider='PubMed',pmid=m,pmcid=ids.get('pmc',''),doi=ids.get('doi',''),
        issue_year=issue.findtext('PubDate/Year'),electronic=''.join(dates),volume=issue.findtext('Volume',''),
        issue=issue.findtext('Issue',''),location=page or eid,kind='pagination' if page else 'electronic identifier',
        source='https://pubmed.ncbi.nlm.nih.gov/'+m+'/')
def crossref(a,doi):
    if a['DOI'].lower()!=doi.lower():raise ValueError('wrong DOI')
    when=a.get('published-online',{}).get('date-parts',[[]])[0]
    return dict(provider='Crossref',pmid='',pmcid='',doi=a['DOI'],issue_year=str(a['published-print']['date-parts'][0][0]),
        electronic='-'.join(str(i).zfill(2) for i in when),volume=a.get('volume',''),issue=a.get('issue',''),
        location=a.get('page',''),kind='pagination' if 'page' in a else 'book',source=CROSS+doi)
def table(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()
def collect(folder):
    items=sorted([pubmed(n) for n in ET.parse(folder/'biblio32.xml').findall('PubmedArticle')],key=lambda a:a['pmid'])
    if [r['pmid'] for r in items]!=pids():raise ValueError('incomplete response')
    for key,doi in DOIS.items():
        items.append(crossref(json.loads((folder/(key+'.json')).read_bytes())['message'],doi))
    return table(items)
if __name__=='__main__':
    if len(sys.argv)==1:
        for name,url in sources().items():print(name,url)
    else:
        folder=Path(sys.argv[1])
        data=collect(folder)
        if '--save' in sys.argv:
            day=sys.argv[sys.argv.index('--save')+1]
            probe=table([dict(retrieved_utc_day=day,filename=f,sha256=hashlib.sha256((folder/f).read_bytes()).hexdigest(),source=url) for f,url in sources().items()])
            for name,content in [('snapshot.csv',data),('requests.csv',probe)]:
                with (D/name).open('x') as f:f.write(content)
        elif data!=(D/'snapshot.csv').read_text():raise ValueError('compare the new dates and identifiers separately')
