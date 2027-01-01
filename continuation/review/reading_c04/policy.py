"""Offline commands are labels only. No ID, time of onset or group in a decision."""
from collections import defaultdict


def evidence(values,cut,ms):
    hits=''.join('1' if x>=cut else '0' for x in values)
    start=hits.find('1')
    if start<0:
        return ''
    limit=start+ms//50+1
    if len(hits)<limit:
        raise ValueError('short observation')
    return hits[start:limit]


def counts(observed):
    frequencies=defaultdict(lambda:[0,0])
    for word,label in observed:
        frequencies[word][label]+=1
    return {k:tuple(v) for k,v in frequencies.items()}


def decide(word,policy,table):
    if not word:
        return 'suppress',None
    end=50*(len(word)-1)
    if policy=='either5':
        hold=4 if word.startswith('11111') else None
        repeated=word.find('001')
        choices=[t for t in [hold,repeated+2 if repeated>=0 else None] if t is not None]
        return ('auto',50*min(choices)) if choices else ('suppress',end)
    if policy=='ask_all':
        return 'ask',0
    required={'support1':1,'support3':3}[policy]
    idle,positive=table.get(word,(0,0))
    if positive>=required and not idle:
        return 'auto',end
    if idle and not positive:
        return 'suppress',end
    return 'ask',end
