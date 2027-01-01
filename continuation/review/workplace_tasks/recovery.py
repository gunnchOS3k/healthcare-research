"""Synthetic entry recovery state and time accounting. No interface, voice or text data."""
from itertools import product
from common import numeric,WORK,match,export


def control():
    entries = numeric('EX-03/entries.csv')
    summary,ledger = [],[]
    for uptake,repair in product((100,50,0),(20,60,180)):
        used = missed = fallback = savings = 0
        for m,i,draw,manual,hands,verify,off,mismatch in entries:
            attempted = draw<=uptake
            auto = int(attempted and not off)
            defect = auto*mismatch
            mode = 'manual' if not attempted else 'fallback' if off else 'repair' if defect else 'verified'
            seconds = hands+verify+repair*defect if auto else manual
            ledger.append((uptake,repair,m,i,mode,auto,defect,manual,seconds))
            used += auto
            missed += defect
            fallback += mode=='fallback'
            savings += manual-seconds
        savings -= 14400*int(used>0)
        for fee,conversion in product((0,300),(.5,0)):
            paid = fee if used else 0
            limit = savings/missed+repair if missed else -1
            balance = savings/100*(conversion if savings>0 else 1)-paid
            summary.append((f'{uptake}-{repair}-{fee}-{conversion}',used,missed,savings/60,limit,
                            int(missed>0),paid,balance,fallback))
    return [match(WORK,'EX-03',summary),match(WORK,'replay',ledger)]


def path(policy,access):
    text = access in ('both','text')
    voice = access in ('both','voice')
    if policy=='checkpoint':
        return 'resume' if text else 'held'
    if policy=='restart':
        return 'repeat' if voice else 'manual' if text else 'held'
    raise ValueError('Policy')


def evaluate(entries,uptake,repair,every,policy,access):
    used = mismatches = interruptions = held = outage = 0
    fixed = coefficient2 = baseline = 0
    example = None
    for month,entry,draw,manual,auto,verify,off,error in entries:
        baseline += manual
        if draw>uptake or off:
            outage += draw<=uptake and bool(off)
            fixed += manual
            continue
        used += 1
        fixed += auto+verify
        if not error:
            continue
        mismatches += 1
        if not every or mismatches%every:
            coefficient2 += 2
            continue
        interruptions += 1
        route = path(policy,access)
        extra_fixed = {'resume':8+verify,'repeat':auto+verify,'manual':manual,'held':0}[route]
        half_units = {'resume':2,'repeat':3,'manual':1,'held':1}[route]
        fixed += extra_fixed
        coefficient2 += half_units
        held += route=='held'
        if not example:
            example = (month,entry,route,manual,auto,verify,repair/2,extra_fixed+(half_units-1)*repair/2,
                       auto+verify+extra_fixed+half_units*repair/2,int(route!='held'))
    remaining = baseline-fixed-14400*int(used>0)
    cost = coefficient2/2
    threshold = remaining/cost if not held and cost and remaining>=0 else None
    cash_limit = (remaining-60000)/cost if not held and cost and remaining>=60000 else None
    seconds = remaining-cost*repair if not held else None
    budget = seconds/(200 if seconds>0 else 100)-300 if seconds is not None else None
    return (used,outage,mismatches,interruptions,interruptions-held,held,len(entries)-held,
            remaining if not held else None,cost if not held else None,threshold,cash_limit,
            seconds/60 if seconds is not None else None,budget),example


def run(out):
    entries = numeric('EX-03/entries.csv')
    grid,examples = [],[]
    for key in product((50,100),(20,60,180),(0,2,5),('checkpoint','restart'),('both','text','voice','none')):
        score,example = evaluate(entries,*key)
        grid.append((*key,*score))
        if example:
            examples.append((*key,*example))
    prefix = 'uptake repair_s interrupt_every policy access '
    export(out,'EX-03',prefix+'used outages mismatches interrupted recovered held complete margin_s '
           'repair_units time_limit_s fee_limit_s net_min net_usd',grid)
    export(out,'example',prefix+'month entry route manual_s capture_s verify_s spent_repair_s next_s '
           'elapsed_s committed',examples)
