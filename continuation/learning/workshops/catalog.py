"""Publish nothing. Produce a local practice shelf, blank log and deterministic expansion."""
from pathlib import Path,PurePosixPath
import csv,io,html,hashlib,os,sys,re,json,zipfile
D=Path(__file__).resolve().parent;C=D.parents[1]
sys.path.insert(0,str(C))
from studio.seminars import cases
def digest(x):return hashlib.sha256(x).hexdigest()
def csvbytes(data):
    s=io.StringIO();w=csv.writer(s,lineterminator='\n')
    w.writerows(data);return s.getvalue().encode()
def priorities(filename):
    return {'start.md':0,'start_here.md':1,'start.txt':2,'instructions.md':3,'lesson.md':4,'learn.md':5,'design.md':6}.get(filename.lower(),10)
def render(rows,local):
    tag='<a class="act" href="Independent-workshops.zip" download>Download all follow-ups ↓</a>' if local else ''
    start='Download the indicated ZIP and extract it into a fresh folder.' if local else 'Open an exercise and follow the instructions in its folder.'
    return (D/'shell.html').read_text().replace('<!--PACKAGE-->',tag).replace('<!--FIRST-->',start).replace('/*CASES*/',json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode()
def landing(files,first):
    chapters=sorted([k for k in files if priorities(k)<10],key=priorities)
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><title>Private workshop · Instructions</title>
<style>body{max-width:810px;background:#fcfcf9;color:#163942;font:17px/1.62 system-ui;margin:auto;padding:26px;overflow-wrap:anywhere}a{color:#12685b;text-underline-offset:3px}h1,h2{line-height:1.18;font-family:Georgia,serif}section{border-top:2px solid #37675d;padding-block:10px}p{white-space:pre-wrap}li{margin:.4em 0}small{font-size:14px}summary{cursor:pointer}table{border-collapse:collapse}td{padding:7px;border:1px solid #cadbd8}div{overflow:auto} @media print{nav,details{display:none}}</style>
<nav><a href="../../index.html">All workshops</a> · <a href="../../rubric.md">Practice rubric</a></nav>''']
    assert chapters[0]==first
    page.append('<p>Begin with '+html.escape(first)+'. Use the original files below to rebuild your chosen exercise. Open any later assessment material only after saving your prediction.</p><details open><summary>Files in this folder</summary><ul>')
    for k in sorted(files,key=priorities):page.append('<li><a href="'+html.escape(k,quote=True)+'">'+html.escape(k)+'</a></li>')
    page.append('</ul></details>')
    for name in chapters:
        page.append('<section><small>'+html.escape(name)+'</small>')
        def fmt(t):
            x=html.escape(t)
            x=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',x)
            x=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',x)
            return x
        tbl=False
        for line in files[name].decode('utf-8-sig').splitlines():
            if line.strip().startswith('|'):
                if not tbl:page.append('<div><table>');tbl=True
                if not re.match(r'^\|[| :\-]+$',line.strip()):
                    page.append('<tr>'+''.join('<td>'+fmt(x.strip())+'</td>' for x in line.strip().strip('|').split('|'))+'</tr>')
                continue
            if tbl:page.append('</table></div>');tbl=False
            if not line.strip():continue
            tag='h1' if line.startswith('# ') else 'h2' if line.startswith('## ') else 'h3' if line.startswith('###') else 'p'
            page.append('<'+tag+'>'+fmt(line.lstrip('# '))+'</'+tag+'>')
        if tbl:page.append('</table></div>')
        page.append('</section>')
    return ('\n'.join(page)+'</html>').encode()
def make():
    with (C/'inputs/handoff/control/projects_120.csv').open(encoding='utf-8-sig') as f:subjects={x['id']:x for x in csv.DictReader(f)}
    labs=sorted(cases(),key=lambda x:(int(subjects[x['host']]['order']),x['id']))
    files={};lookup={};local=[];inline=[]
    data=[['project','exercise','paper','source','packet','packet_sha256','folder','first','members','raw_files']]
    log=[['project','exercise','attempt_date','prediction','unit','hand_check','guided','independent','extension','defense','notes_file','next_question']]
    for x in labs:
        project=x['host'];case=subjects[project];base=C/x['source'];file=(base/x['packet']).resolve()
        rel=file.relative_to(C).as_posix()
        if file not in lookup:
            uid=base.name+('-masked' if x['id']=='BoundaryCount' else '')
            with zipfile.ZipFile(file) as z:
                assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
                extracted={k:z.read(k) for k in z.namelist()}
                for k,payload in extracted.items():
                    path=PurePosixPath(k)
                    assert not path.is_absolute() and '..' not in path.parts and '\\' not in k and not k.startswith('.')
                    assert not re.search(r'(answer|solution|instructor|results?\.|\.html|\.xls|\.svg|\.pdf)',k,re.I),k
                    assert path.suffix in ('.md','.txt','.csv','.json','.sha256','.py'),k
                    if path.suffix=='.py':assert file.name=='Rebuild.zip' and k=='start.py'
                    assert b'/Users/' not in payload and b'/private/tmp/' not in payload
            first=min(extracted,key=priorities)
            assert priorities(first)<10,rel
            root='cases/'+uid+'/'
            assert root+'open.html' not in files,root
            files[root+'open.html']=landing(extracted,first)
            files.update({root+k:v for k,v in extracted.items()})
            lookup[file]=(uid,first,len(extracted),sum(k.endswith(('.json','.csv')) for k in extracted))
        uid,first,qty,raw=lookup[file]
        data.append([project,x['id'],x['papers'],x['source'],rel,digest(file.read_bytes()),uid,first,qty,raw])
        log.append([project,x['id']]+['']*10)
        ref=dict(host=project,title=x['title'],id=x['id'],topic=case['program'],area=case['environment'],paper=x['papers'],start=first,file=uid+'.zip')
        local.append(dict(ref,url=os.path.relpath(file,D),button='Get packet'))
        inline.append(dict(ref,url='cases/'+uid+'/open.html',button='Open'))
    assert len(labs)==139 and set(x['host'] for x in labs)==set(subjects)
    files['attempts.csv']=csvbytes(log);files['index.html']=render(inline,False);files['rubric.md']=(D/'rubric.md').read_bytes()
    files['READ-ME.txt']=b'Open index.html after extracting this entire private folder. Follow the instructions for your exercise. The scoring guide and blank log are optional. Do not record any personal or employer data. No internet connection required.\n'
    files['inventory.sha256']=''.join(f'{digest(v)}  {k}\n' for k,v in sorted(files.items())).encode()
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for k,v in sorted(files.items()):
            info=zipfile.ZipInfo(k,(2027,1,1,0,0,0));info.external_attr=0o100600<<16
            z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return {'attempts.csv':files['attempts.csv'],'index.html':render(local,True),'packets.csv':csvbytes(data),'Independent-workshops.zip':b.getvalue()}
if __name__=='__main__':
    for name,data in make().items():
        if '--write' in sys.argv:(D/name).write_bytes(data)
        else:assert (D/name).read_bytes()==data,name
