"""Audit pooled tags without interpreting evidence or making classifications."""
from itertools import product
from prior import check


def prompts(row):
    tokens=set(row['wording'].lower().split())
    result=['count']
    if tokens & {'exactly','disorder'}:
        result.append('accuracy')
    if 'disorder' in tokens:
        result.append('purpose')
    check(row['audience'] in ('team','self'),'Unsupported audience')
    if row['audience']=='team':
        result.append('audience')
    return result


def study(claims):
    counts,inventory,items=[],[],[]
    ids=[r['id'] for r in claims]
    for match,lost,absent in product(('row','wording','screen','collection'),(0,1),['none',*ids]):
        key=dict(match=match,lost_accuracy=lost,absent=absent)
        audit=[]
        for row in claims:
            def comparable(r):
                if match=='collection':
                    return True
                field='id' if match=='row' else match
                return r[field]==row[field]
            need=prompts(row)
            missing,borrowed=[],[]
            for topic in need:
                providers=[r['id'] for r in claims if r['id']!=absent and comparable(r)
                           and not (lost and topic=='accuracy') and topic in r['proof'].split()]
                own=row['id'] in providers
                if not providers:
                    missing.append(topic)
                elif not own:
                    borrowed.append(topic)
                items.append(dict(**key,id=row['id'],topic=topic,candidate_source_ids=' '.join(providers) or 'none',
                                  own_tag=int(own),borrowed=int(bool(providers) and not own),
                                  unresolved=int(not providers)))
            audit.append(dict(**key,**row,checklist=' '.join(need),missing=' '.join(missing) or 'none',
                              borrowed=' '.join(borrowed) or 'none',questions=len(need),gaps=len(missing),
                              concealed=len(borrowed),appears_complete=int(not missing),
                              newly_complete=int(not missing and bool(borrowed))))
        inventory.extend(audit)
        counts.append(dict(**key,questions=sum(x['questions'] for x in audit),incomplete=sum(x['gaps']>0 for x in audit),
                           gaps=sum(x['gaps'] for x in audit),concealed=sum(x['concealed'] for x in audit),
                           newly_complete=sum(x['newly_complete'] for x in audit)))
    return dict(claims=counts,inventory=inventory,checklist=items)
