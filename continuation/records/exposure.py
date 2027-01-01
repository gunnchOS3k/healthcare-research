"""Initial evidence capture only. Read once from the pre-existing public checkout."""
from pathlib import Path
import csv,hashlib,subprocess
here=Path(__file__).resolve().parent
root=here.parents[2]/'repos/healthcare-research'
git=lambda *a:subprocess.check_output(['git',*a],cwd=root)
records=list(csv.DictReader((here.parent/'inputs/handoff/control/draft_inventory_18.csv').open(encoding='utf-8-sig')))
target='9597141ce32c8f0aab545a1689c85c310b323ff9'
with (here/'prior_versions.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['revision','authored_time_not_publication','object','prior_path','url','observed_2026_12_27','byline_in_bytes','digest','bytes'])
    for line in git('log','--format=%H %aI',target).decode().splitlines():
        rev,t=line.split()
        fs=set(git('ls-tree','-r','--name-only',rev).decode().splitlines())
        for p,k in [(r['path'],r['document_id']) for r in records]+[('index.html','studio and downloadable contents'),('manuscripts/Healthcare-research-drafts.docx','Word'),('registry/projects.csv','projects'),('registry/manuscripts.csv','paper titles'),('registry/sources.csv','references')]:
            if p not in fs:continue
            b=git('show',rev+':'+p)
            who='not found in plain text'
            if p.endswith('.docx'):
                import io,zipfile
                text=zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml')
            else:text=b
            if b'Jordan A. McGee' in text and b'Edmund Gunn, Jr.' in text:who='Jordan A. McGee then Edmund Gunn, Jr.' if text.index(b'Jordan A. McGee')<text.index(b'Edmund Gunn, Jr.') else 'inspect context'
            w.writerow([rev,t,k,p,'https://github.com/gunnchOS3k/healthcare-research/blob/'+rev+'/'+p,'Public remote on date checked. Earlier visibility and downloads unknown.',who,hashlib.sha256(b).hexdigest(),len(b)])
