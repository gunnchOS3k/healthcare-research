from pathlib import Path
import csv,json,subprocess,time,xml.etree.ElementTree as ET,datetime
D=Path(__file__).resolve().parent
ids={r['pmid'] for r in csv.DictReader((D.parents[1]/'registry/sources.csv').open()) if r['pmid']}
for line in (D/'choices.txt').read_text().splitlines():
    k,i,why=line.split(' ',2)
    items=json.loads(sorted((D/'metadata').glob(k+'*.json'))[-1].read_text())['records']
    ids.add(items[int(i)]['pmid'])
out=D/'checks';out.mkdir(exist_ok=True)
for j in range(0,len(ids),12):
    group=sorted(ids)[j:j+12];url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(group)
    r=subprocess.run(['curl','-fsSL','--max-time','24','--retry','1',url],capture_output=True)
    data={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'lookup':url,'records':{}}
    if r.returncode:data['error']=r.stderr.decode()[:180]
    else:
        for cite in ET.fromstring(r.stdout).findall('PubmedArticle/MedlineCitation'):
            data['records'][cite.findtext('PMID')]={'title':''.join(cite.find('Article/ArticleTitle').itertext()),'types':[x.text for x in cite.findall('Article/PublicationTypeList/PublicationType')],'links':[[x.get('RefType'),x.findtext('PMID')] for x in cite.findall('CommentsCorrectionsList/CommentsCorrections')]}
    (out/(str(j)+'.json')).write_text(json.dumps(data,indent=1));print(j,len(data['records']),data.get('error',''),flush=True);time.sleep(.6)
