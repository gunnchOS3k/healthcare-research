"""Offline, read-only print and download view. Render only the generated Markdown subset."""
import re,html,json,sys,base64
import make as m
D=m.D
def inline(s):
    def markup(hit):
        a,b,c,d=hit.groups()
        if a:
            p=(D/'forms'/b).resolve()
            m.require(p.is_file() and p.is_relative_to(m.C),'unsafe path')
            url='#'+p.stem if p.parent==D/'forms' else m.os.path.relpath(p,D)
            return f'<a href="{html.escape(url)}">{a}</a>'
        if c:return '<strong>'+c+'</strong>'
        return '<code>'+d+'</code>'
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|`([^`]+)`',markup,html.escape(s))
def render(text,row):
    chunks=text.strip().split('\n\n')
    m.require(chunks[1]=='**'+row['question']+'**','wrong title')
    built=[];step=0
    for t in chunks[3:]:
        if t.startswith('## '):
            if step:built.append('</section>')
            step+=1
            built.append(f'<section><h2>{inline(t[3:])}</h2>')
        elif t.startswith('### '):built.append('<h3>'+inline(t[4:])+'</h3>')
        elif t.endswith('____________________'):
            built.append('<p class="response">'+inline(t[:-20].strip())+'</p>')
        else:built.append('<p>'+inline(t)+'</p>')
    m.require(step==5,'section count')
    return ''.join(built)+'</section>'
def build():
    rows=m.rows('review/packets/index.csv')
    for r in rows:
        r['encoded']=base64.b64encode((D/r['worksheet']).read_bytes()).decode('ascii')
        r['html']=render((D/r['worksheet']).read_text(),r)
    return (D/'shell.in').read_text().replace('/*SHEETS*/',json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
if __name__=='__main__':
    page=build()
    if '--write' in sys.argv:(D/'index.html').write_text(page)
    m.require((D/'index.html').read_text()==page,'changed page')
