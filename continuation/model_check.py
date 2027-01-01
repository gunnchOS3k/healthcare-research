"""Exhaust all declared cells. Refuse invalid domains, nonfinite and constant primary outputs."""
import sys,math,itertools,importlib,csv
from pathlib import Path
D=Path(__file__).resolve().parent
def load(module):
    records={}
    def add(key,axes,metrics,model,expected,rule,worked,advice):
        assert key not in records,key
        fields=metrics.split('|')
        assert len(fields)==len(expected) and all(fields) and len(set(fields))==len(fields),key
        assert all(2<=len(set(x))==len(x) for x in axes.values()),key
        def apply(*args):
            if len(args)!=len(axes) or any(a not in opts for a,opts in zip(args,axes.values())):raise ValueError(key+' invalid input')
            vals=model(*args)
            assert len(vals)==len(fields) and all(math.isfinite(a) for a in vals),(key,args,vals)
            return tuple(round(float(x),7) for x in vals)
        table=[list(c)+list(apply(*c)) for c in itertools.product(*axes.values())]
        assert len({r[len(axes)] for r in table})>1,(key,'constant primary')
        assert all(math.isclose(a,b,abs_tol=1e-6,rel_tol=1e-7) for a,b in zip(expected,table[0][len(axes):])),(key,expected,table[0])
        assert any(not math.isclose(a,b+1) for a,b in zip(expected,table[0][len(axes):])),key
        try:apply(*([None]*len(axes)))
        except ValueError: pass
        else:raise AssertionError(key)
        records[key]=dict(axes=axes,measures=fields,table=table,rule=rule,worked=worked,advice=advice,expected=expected)
    importlib.import_module('models.'+module).register(add)
    return records
if __name__=='__main__':
    for m in sys.argv[1:] or ['admin','flow','digital','equity']:
        d=load(m);print(m,len(d),sum(len(v['table']) for v in d.values()),'cells checked')
