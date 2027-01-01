"""R3 closed-channel reader. Stdin receives pin, then one raw JSON request array per line."""
import calendar
from datetime import datetime
from decimal import Decimal
import json
import re
import sys

BASE = 'https://example.org/fhir/'
LAB = BASE+'CodeSystem/lab-motion'
ABSENCE = 'http://terminology.hl7.org/CodeSystem/data-absent-reason'
UNIT = 'http://unitsofmeasure.org'
CLOCK = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.0+)?(Z|[+-][0-9]{2}:[0-9]{2})$')


def require(ok,message):
    if not ok:
        raise ValueError(message)


def pairs(items):
    out = {}
    for key,value in items:
        require(key not in out,'repeated member')
        out[key] = value
    return out


def unsupported(_):
    raise ValueError('nonfinite number')


def load(raw):
    return json.loads(raw,object_pairs_hook=pairs,parse_float=Decimal,parse_constant=unsupported)


def exact(record,keys):
    require(type(record) is dict and record.keys()==set(keys.split()),'expected '+keys)
    return tuple(record[k] for k in keys.split())


def array(items,count):
    require(type(items) is list and len(items)==count,'list cardinality')
    return items


def clock(text):
    require(type(text) is str,'clock type')
    match = CLOCK.fullmatch(text)
    require(match is not None,'whole seconds and explicit offset required')
    local,zone = match.groups()
    offset = 0
    if zone!='Z':
        hh,mm = map(int,zone[1:].split(':'))
        require(mm<60 and hh*60+mm<=840,'offset limit')
        offset = (hh*60+mm)*(60 if zone[0]=='+' else -60)
    value = datetime.strptime(local,'%Y-%m-%dT%H:%M:%S')
    return calendar.timegm(value.timetuple())-offset


def span(period):
    a,b = exact(period,'start end')
    return clock(a),clock(b)


def code(obj,system=LAB):
    seq, = exact(obj,'coding')
    coding, = array(seq,1)
    sysname,name = exact(coding,'system code')
    require(system==sysname and type(name) is str,'coding system or code')
    return name


def amount(q,unit,extra=False):
    if extra and type(q) is dict and 'comparator' in q:
        require(q['comparator'] in ('<','<=','>','>='),'extension bound')
        q = {k:v for k,v in q.items() if k!='comparator'}
    system,c,u,x = exact(q,'system code unit value')
    require(system==UNIT and c==u==unit,'quantity unit')
    require(type(x) in (int,Decimal) and 0<=x<2**53,'quantity domain')
    require(Decimal(repr(float(x)))==x,'inexact transport value')
    return x


def link(obj):
    path, = exact(obj,'reference')
    require(type(path) is str,'reference text')
    return path


def resources(wire):
    what,kind,entries = exact(wire,'resourceType type entry')
    require(what=='Bundle' and kind=='collection' and type(entries) is list,'collection envelope')
    grouped = {}
    for item in entries:
        address,obj = exact(item,'fullUrl resource')
        require(type(obj) is dict,'resource object')
        typ,rid = obj['resourceType'],obj['id']
        require(type(typ) is str and type(rid) is str and re.fullmatch('[a-zA-Z0-9.-]{1,64}',rid),'identifier')
        require(address==BASE+typ+'/'+rid,'identity mismatch')
        bucket = grouped.setdefault(typ,{})
        require(address not in bucket,'repeated URL')
        bucket[address] = {k:v for k,v in obj.items() if k not in ('resourceType','id')}
    return grouped


def encounters(resources_by_type):
    people,visits = exact(resources_by_type,'Patient Encounter')
    require(len(people)==2 and len(visits)==3,'collection size')
    rows = {}
    for url,payload in people.items():
        flag, = exact(payload,'active')
        require(type(flag) is bool,'Boolean required')
        rows[url[len(BASE):]] = dict(active=flag)
    for url,payload in visits.items():
        state,subject,period,length,category = exact(payload,'status subject period length class')
        require(state=='finished' and category=={'system':'http://terminology.hl7.org/CodeSystem/v3-ActCode',
                'code':'AMB'},'finished ambulatory encounter')
        who = link(subject)
        require(who in people,'unresolved person')
        start,end = span(period)
        n = amount(length,'min')
        require(n>0 and n==int(n) and end-start==n*60,'elapsed minutes')
        rows[url[len(BASE):]] = dict(patient=who.rsplit('/',1)[1],start=start,end=end,minutes=int(n))
    return rows


def observation(payload,device,start,capacity):
    extras = ' extension' if 'extension' in payload else ''
    absent = 'dataAbsentReason' in payload
    measurement = 'dataAbsentReason' if absent else 'valueQuantity'
    state,feature,logger,period,components,value,*additional = exact(payload,
        'status code device effectivePeriod component '+measurement+extras)
    require(state=='final' and code(feature)=='mean-absolute-gyro-x','measurement identity')
    require(link(logger)==device and span(period)==(start,start+59),'logger or time slot')
    if additional:
        item, = array(additional[0],1)
        name,quantity = exact(item,'url valueQuantity')
        require(name=='https://example.org/local/test','unrecognized extension')
        amount(quantity,'deg/s',True)
    fields = {}
    for obj in array(components,2):
        key,count = exact(obj,'code valueInteger')
        require(type(count) is int,'packet integer')
        fields[code(key)] = count
    expected,received = exact(fields,'expected-packets received-packets')
    require(expected==capacity and 0<=received<=capacity,'volume')
    require((received==0)==absent,'presence')
    if absent:
        require(code(value,ABSENCE)=='unknown','missing reason')
    return dict(expected=expected,received=received,speed=None if absent else float(amount(value,'deg/s')))


def motion(resources_by_type,config):
    devices,groups,records = exact(resources_by_type,'Device Provenance Observation')
    device = BASE+'Device/'+config['device_id']
    session = config['session_id']
    require(len(devices)==len(groups)==1 and len(records)==config['minutes'],'inventory')
    state,description = exact(devices[device],'status type')
    require(state=='active' and description=={'text':'Simulated motion logger'},'logger')
    agents,targets,recorded = exact(groups[BASE+'Provenance/'+session],'agent target recorded')
    agent, = array(agents,1)
    who, = exact(agent,'who')
    require(link(who)==device and clock(recorded)==clock(config['recorded_utc']),'provenance')
    require({link(t) for t in array(targets,len(records))}==records.keys(),'targets')
    start = clock(config['start_utc'])
    rows = {}
    for path,o in records.items():
        stem,number = path.rsplit('-',1)
        require(stem==BASE+'Observation/'+session and re.fullmatch('[0-9]{3}',number),'observation ID')
        minute = int(number)
        require(1<=minute<=config['minutes'],'minute index')
        rows[str(minute)] = observation(o,device,start+60*(minute-1),config['packets_per_minute'])
    return rows


def respond(request,pin):
    wire,config = exact(request,'wire session')
    grouped = resources(wire)
    if config is None:
        return encounters(grouped)
    require(config==pin and all(type(config[k]) is type(pin[k]) for k in pin),'configuration differs')
    return motion(grouped,config)


def batch(raw,pin):
    batch = load(raw)
    require(type(batch) is list,'list expected')
    answers = []
    for req in batch:
        try:
            result = {'rows':respond(req,pin)}
        except (ValueError,TypeError,KeyError,OverflowError) as problem:
            result = {'error':str(problem)}
        answers.append(result)
    return answers


if __name__=='__main__':
    pin = load(sys.stdin.readline())
    for line in sys.stdin:
        try:
            replies = batch(line,pin)
        except ValueError as problem:
            replies = [{'error':'batch held: '+str(problem)}]
        print(json.dumps(replies,allow_nan=False,separators=(',',':')))
