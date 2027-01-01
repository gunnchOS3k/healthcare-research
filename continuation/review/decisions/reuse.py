"""Content links across projects. No candidate status changes."""
from pathlib import Path
import csv,io,json,hashlib,zipfile
from collections import defaultdict
from itertools import combinations,product
D=Path(__file__).resolve().parent;C=D.parents[1]
def sha(x):return hashlib.sha256(x).hexdigest()
def content(b,ext):
    if ext=='.json':
        json.loads(b);return sha(b)
    assert ext=='.csv'
    rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig'),newline=''),strict=True))
    assert rows and rows[0] and all(len(r)==len(rows[0]) for r in rows)
    return sha(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode())
def assets(initial,manual,labs):
    inventory={}
    def insert(host,group,file,member,b,origin):
        key=(host,group,file,member)
        if key in inventory:
            item=inventory[key]
            if origin not in item['labs'].split('|'):item['labs']+='|'+origin
            assert item['bytes_sha']==sha(b)
            return
        ext=Path(member or file).suffix.lower()
        if ext not in ('.csv','.json'):return
        inventory[key]=dict(project=host,kind=group,file=file,member=member,labs=origin,bytes_sha=sha(b),content_sha=content(b,ext))
    for v in initial:
        with zipfile.ZipFile(C/v['assignment']) as z:
            b=z.read(v['kit_input'])
            assert sha(b)==v['digest']
            insert(v['id'],'assignment',v['assignment'],v['kit_input'],b,'original')
    for lab,x in labs.items():
        k=x['host'];source=C/x['source']
        path=(source/x['table']).resolve()
        role='primary' if manual[k]['lab']==lab else 'supplement'
        b=path.read_bytes()
        if role=='primary':assert sha(b)==manual[k]['sha256']
        insert(k,role,path.relative_to(C).as_posix(),'',b,lab)
        if x.get('packet'):
            path=(source/x['packet']).resolve()
            with zipfile.ZipFile(path) as z:
                assert len(z.namelist())==len(set(z.namelist()))
                for name in z.namelist():insert(k,'practice',path.relative_to(C).as_posix(),name,z.read(name),lab)
    return [dict(ref='File%04d'%i,**r) for i,r in enumerate(sorted(inventory.values(),key=lambda x:tuple(x.values())),1)]
def build(initial,manual,labs,links):
    inv=assets(initial,manual,labs)
    index=defaultdict(lambda:defaultdict(list))
    for item in inv:
        kind='input' if item['member'] else 'result'
        index[item['project']][kind,item['content_sha']].append(item)
    assert set(index)==set(manual) and sum(x['kind']=='primary' for x in inv)==120
    def owned(group):
        result=defaultdict(list)
        for project in sorted(group):
            for k,v in index[project].items():result[k].extend(v)
        return result
    pairs=[];matches=[]
    for a,b in combinations(links,2):
        first,second=set(links[a]),set(links[b])
        left,right=owned(first-second),owned(second-first)
        signals=sorted(left.keys()&right.keys())
        totals=dict(input=0,result=0,assignment_only=0,byte_identical=0)
        for k in signals:
            category,digest=k
            totals[category]+=1
            combos=list(product(left[k],right[k]))
            totals['assignment_only']+=any(x['kind']==y['kind']=='assignment' for x,y in combos)
            totals['byte_identical']+=any(x['bytes_sha']==y['bytes_sha'] for x,y in combos)
            for x,y in combos:
                matches.append(dict(a=a,b=b,kind=category,project_a=x['project'],project_b=y['project'],ref_a=x['ref'],ref_b=y['ref'],
                    identical_bytes=int(x['bytes_sha']==y['bytes_sha']),content_sha=digest))
        pairs.append(dict(a=a,b=b,shared_projects=len(first&second),**totals))
    return inv,pairs,matches
