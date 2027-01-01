"""Case-specific reading drills. Keep answers outside the independent practice export."""
from pathlib import Path
from learning.codes import sentinel,legend
from learning.reading_pairs import PAIRS, NOTES, lookup
from decimal import Decimal as N,InvalidOperation
from functools import lru_cache
D=Path(__file__).resolve().parent
@lru_cache(None)
def questions():
    out={}
    for line in (D/'questions.txt').read_text().splitlines():
        left,q=line.split(' | ')
        k,m=left.split()
        assert k not in out
        out[k]=(m,q)
    if set(out) != set(PAIRS):
        raise ValueError("Reading questions and contrasts differ")
    return out
def supplement(k,names,measures,rows,files):
    measure,question=questions()[k]
    n=len(names);m=n+measures.index(measure)
    pair=PAIRS[k]
    a,b=lookup(pair,names,rows)
    x,y=rows[a],rows[b];first=x[m];second=y[m]
    for value in (first,second):
        if sentinel(k,measure,value) or value in ('','NA','undefined'):
            raise ValueError(f'{k} has no reading for {measure}')
    def controls(r):return ' · '.join(f'{s.replace("_"," ")} = {v}' for s,v in zip(names,r))
    changed=f'{pair.factor} from {pair.before} to {pair.after}'
    feedback=(' '+NOTES[k]) if k in NOTES else ''
    try:
        diff=N(second)-N(first)
        if not diff.is_finite() or not diff:
            raise ValueError(f'{k} has no finite change')
        outcome=f'{second} − ({first}) = {diff:f}'
        task='Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.'
        expected=str(diff)
        kind='number'
    except InvalidOperation:
        if first == second:
            raise ValueError(f'{k} has no status change')
        outcome=first+' → '+second
        task='Read the exact second status and give a reason for the transition. A category has no arithmetic distance.'
        expected=second
        kind='label'
    inputs=', '.join(f for f in sorted(files) if f not in ('START.txt','challenge.md'))
    guide=f"""
## First practice session · read a comparison
Open Experiment. Select {controls(x)}. Choose Keep for comparison. Find {measure.replace('_',' ')}. Write down the reading and what one row represents.
Select {controls(y)}. Read the labels as printed, keeping any numeric codes as text. Both cases use {pair.fixed}. The reading represents {pair.unit}.

1. Identify the change in {pair.factor}. Give both values and the units or categories. Which features stay fixed?
2. What happened to {measure}? {task}
3. {question}

## If you get stuck
Use All settings to check lines {a+2} and {b+2}, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect {inputs}. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice."""
    key=f"""
## Comparison check
1. Change {changed}. Keep {pair.fixed}.
2. {measure} on lines {a+2} and {b+2} — {outcome}. Interpret as {pair.unit}.{feedback}
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer."""
    board=f"""
## Evidence to put on the board
Read {measure} from lines {a+2} and {b+2} of comparison.csv. The values are {first} and {second}. Change {changed}. Read as {pair.unit}. This is a practice contrast.

## Cost, distribution and next measurement
{question}
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision."""
    if legend(k):
        guide+='\n\n## Reading the export\nIn '+', '.join(legend(k))+', the value −1 is a status code. '+next(iter(legend(k).values()))+'. Leave it out of arithmetic and state how many cases you excluded.'
    return guide,key,board,dict(field=measure,start=a,finish=b,answer=expected,kind=kind)
