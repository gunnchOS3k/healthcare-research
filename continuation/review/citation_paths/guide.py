from trace import read,D,INPUT
from collections import Counter
import sys
def render():
    seeds={x['candidate']:x for x in read(INPUT)}
    queue=read(D/'priority.csv')
    pages={x['candidate']:x for x in read(D/'topic_pages.csv')}
    topics=[line.split('|') for line in (D/'questions.psv').read_text().splitlines()]
    if list(seeds)!=[k for k,m,q in topics]:raise ValueError('order')
    out=['# Questions for a second reader','',
         'Private title triage • 1 January 2027 UTC • [Method and limits](README.md) · [Reading list](priority.csv) · [Record flags](metadata_check.csv)','',
         'These are prompts for appraisal. They are based on titles and do not assert a result or a completed review. Where both directions have a first choice, the citing route is shown first. The original lead can be weak or excluded. Record reviewers and any decisions separately. Web links open public records only when selected.','']
    out+=[' · '.join('['+a+'](#'+a.lower()+')' for a,b,c in topics[i:i+10])+'\n' for i in range(0,50,10)]
    for k,m,q in topics:
        a=[x for x in queue if x['candidate']==k]
        if bool(a)!=bool(m) or (a and a[0]['pmid']!=m):raise ValueError(k)
        out+=['## '+k,'',q,'']
        if k in pages:
            t=pages[k]
            suffix=' A corrected phrase query supersedes the first topic page.' if t['corrected']=='1' else ''
            out+=['The service returned '+t['returned']+' of '+t['current_total']+' indexed results in the supplementary topic search.'+suffix,'']
        if not a:out+=['No priority record passed the current rule. Revisit the term choices, scope and publication status.','']
        for x in a:
            label={'reference':'Cited by the lead','citation':'Cites the lead','separate':'Topic search'}[x['path']]
            t=(x['title'] or '').replace('[','(').replace(']',')')
            flag=x['signal'] if x['signal']!='no flag found here' else 'check original and later notices'
            if x['earlier_title_screen']=='1':flag+=' · also in earlier screen'
            out.append('- ['+t+']('+x['article']+') '+label+' · '+x['pmid']+' · '+flag)
        out+=['','[Original lead and limits](../reading_'+k.lower()+'/README.md) · [Return to method](README.md)','']
    return ('\n'.join(out).rstrip()+'\n').encode()
if __name__=='__main__':
    p=D/'guide.md'
    if '--write' in sys.argv:p.write_bytes(render())
    if p.read_bytes()!=render():raise ValueError('guide')
