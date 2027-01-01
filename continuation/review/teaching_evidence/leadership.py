"""Contrast visible terms, unassigned quantities and quantities matched to roles."""
from itertools import product
import re
from common import PILOT,data,read,control,export
from scripts import examples

KEYS = 'choice order phase rubric'


def replay():
    codes = {r['code']:r for r in read(PILOT/'features.csv')}
    summary,details = [],[]
    for link,style,cut,gate in product((0,1),(0,2,4),(4,5,6),(0,1)):
        k = f'linked {link} style {style} threshold {cut} gate {gate}'
        records = {}
        for s in data('HE-04/responses.csv'):
            identifier = s['code']
            e,original,revised,c = list(map(int,list(codes[identifier].values())[1:]))
            trade = original or link*revised
            carry = link*c
            support = int(e+trade+carry==2+link)
            points = style*int('|' in s['first'])
            total = (e+trade+carry)*2+points
            passed = int(total>=cut and (not gate or support))
            details.append((k,identifier,e,trade,carry,points,support,total,passed))
            records[identifier] = (total,passed,support)
        a,b = records['A'],records['C']
        summary.append((k,a[0]-b[0],sum(p for _,p,_ in records.values()),b[1],1-a[1],
                        sum(p>s for _,p,s in records.values()),sum(s>p for _,p,s in records.values())))
    return [control('HE-04',summary),control('scores',details)]


def check_segment(text,expected,rubric):
    segment = text.lower()
    if any(label not in segment for label in expected):
        return False
    if rubric=='mentions':
        return True
    if rubric=='values':
        return sorted(map(int,re.findall(r'\d+',segment)))==sorted(expected.values())
    if rubric!='roles':
        raise ValueError('Unknown check')
    return all(re.search(re.escape(label)+r'\s+'+str(qty)+r'\b',segment) for label,qty in expected.items())


def mark(response,phase,rubric):
    _,gap,initial,_ = response['first'].split('.')
    tests = [(gap,{'evening gap':6}),(initial,{'evening gain':4,'daytime cost':5})]
    if phase=='linked':
        _,update,duration,_ = response['update'].split('.')
        tests.extend(((update,{'evening gain':3,'daytime cost':5}),(duration,{'funded days':1})))
    return [int(check_segment(text,labels,rubric)) for text,labels in tests]


def run(out):
    cases,log = [],[]
    scripts = {s['id']:s for s in data('HE-04/stimuli.csv')}
    for k in product(('hold','trial'),('gain','cost'),('first','linked'),('mentions','values','roles')):
        choice,order,phase,rubric = k
        expected,passes,bad,missed = 0,0,0,0
        excerpts = set()
        for code,action,opening,defect,_,_ in examples():
            if (choice,order)!=(action,opening):
                continue
            response = scripts[code]
            tests = mark(response,phase,rubric)
            visible = response['first']+(' '+response['update'] if phase=='linked' else '')
            excerpts.add(visible)
            valid = int(defect=='clean' or phase=='first' and defect in ('old_gain','updated_swap','duration'))
            passed = int(all(tests))
            expected += valid
            passes += passed
            bad += passed>valid
            missed += passed<valid
            log.append((*k,code,defect,len(visible.split()),valid,passed,*tests,*(['']*(4-len(tests)))))
        cases.append((*k,6,len(excerpts),expected,6-expected,passes,bad,missed))
    export(out,'HE-04',KEYS+' scripts unique_excerpts supported unsupported passes unsupported_passes missed_supported',cases)
    export(out,'ratings',KEYS+' id edit words supported passed gap initial revised funding',log)
