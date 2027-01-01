"""Single metadata refresh. Copy the retained queries exactly. Keep only digests."""
import datetime,json,subprocess,time,html,hashlib,re,sys
from pathlib import Path
from urllib.parse import urlparse,parse_qs
D=Path(__file__).resolve().parent
if __name__=='__main__':
    new=Path(sys.argv[1]); assert not new.exists()
    out={}
    for old in sorted((D.parent/'triage').glob('*.json')):
        prior=json.loads(old.read_text()); u=prior['url'];addr=urlparse(u);ids=prior['records']
        assert (addr.scheme,addr.netloc,addr.path)==('https','www.ebi.ac.uk','/europepmc/webservices/rest/search')
        q=parse_qs(addr.query)
        assert q==dict(query=['SRC:MED AND ('+' OR '.join('EXT_ID:'+v['pmid'] for v in ids.values())+')'],pageSize=['20'],format=['json'],resultType=['core'])
        assert all(v['pmid'].isdigit() for v in ids.values())
        time.sleep(.5)
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            data=json.loads(subprocess.check_output(['curl','-fsS','--compressed','--max-time','18','--max-filesize','4000000',u]))
            indexed={v['pmid']:v for v in data['resultList']['result']}
        except (KeyError,ValueError,subprocess.CalledProcessError):indexed={}
        for k,v in ids.items():
            cur=indexed.get(v['pmid'])
            r=out[k]=dict(utc=stamp,query_file=old.name,pmid=v['pmid'],status='missing response')
            if not cur:continue
            t=' '.join(html.unescape(re.sub('<[^>]*>',' ',cur.get('abstractText') or '')).split())
            h=hashlib.sha256(t.encode()).hexdigest() if t else ''
            r.update(status='returned',doi=cur.get('doi'),same_doi=cur.get('doi')==v.get('doi'),same_title=cur.get('title')==v['title'],digest=h,same_abstract=h==(v.get('description_digest') or ''),length=len(t),linked_notice=bool(cur.get('commentCorrectionList')),new_license=cur.get('license'))
            if not t:continue
            j=re.search(r'(design|method|approach|we used|we conducted)',t,re.I)
            a=j.start() if j else int(len(t)*.28)
            print(k,t[a:a+200],flush=True)
    with new.open('x') as f:json.dump(out,f,ensure_ascii=False,indent=1)
