"""Explicit, read-only DOI metadata check. Retain relationship fields and locators."""
from pathlib import Path
import json,sys,datetime,subprocess,hashlib
D=Path(__file__).resolve().parent
items={'A02':'10.1016/j.annemergmed.2007.09.019','G14':'10.1016/j.ajic.2012.07.005',
       'G11':'10.1055/a-2919-2878','G18':'10.1503/cmaj.260830'}
if __name__=='__main__' and sys.argv[1:]==['--fetch']:
 for k,doi in items.items():
    path=D/(k+'.json')
    if path.exists():continue
    u='https://api.crossref.org/works/'+doi
    x=subprocess.run(['curl','--disable','--proto','=https','--fail','--silent','--show-error','--max-time','20',u],capture_output=True,check=True)
    v=json.loads(x.stdout)['message']
    if v['DOI'].lower()!=doi.lower():raise ValueError('identity')
    out=dict(url=u,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),digest=hashlib.sha256(x.stdout).hexdigest(),
             fields={n:v.get(n) for n in ('DOI','title','volume','issue','page','published','update-to','relation')})
    with path.open('x') as f:f.write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    print(k,str(v.get('update-to'))[:150],flush=True)
