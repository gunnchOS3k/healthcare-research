"""Follow-up calculation. Translate only the packet grid on existing observations."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
from check import ROOT, classify, fixtures, raw_label, read, write


def scan(data,offset):
    endpoints=[0]+[i for i in range(1,len(data)) if i%50==offset]+[len(data)]
    decisions={raw_label(data[a:b],10) for a,b in zip(endpoints,endpoints[1:])}
    return 'yes' if 'yes' in decisions else 'open' if 'open' in decisions else 'no'


def calculate(path):
    for line in (ROOT/'alignment.sha256').read_text().splitlines():
        digest, filename=line.split('  ')
        if sha256((ROOT/filename).read_bytes()).hexdigest()!=digest:
            raise ValueError(filename)
    original={(r['motion'],r['loss'],r['seed']):r for r in read(ROOT/'results/cases.csv')
              if (r['width'],r['threshold'],r['k'])==('50','200','10')}
    data={key:tuple(classify(v,200) for v in data) for key,data in fixtures().items()}
    output=[]
    for offset in range(50):
        freq=Counter()
        for key,values in data.items():
            result=scan(values,offset)
            if not offset and result!=original[key]['local']:
                raise ValueError(('origin',key))
            freq[original[key]['reference'],result]+=1
        if any(a!=b and (a,b) not in {('yes','no'),('yes','open'),('open','no')}
               for a,b in freq):
            raise ValueError('unexpected direction')
        output.append((offset, *(sum(n for (a,b),n in freq.items() if b==name)
                                 for name in ('yes','no','open')),
                       freq['yes','no'],freq['yes','open'],freq['open','no']))
    write(path,'offset local_yes local_no local_open yes_to_no yes_to_open open_to_no',output)


if __name__=='__main__':
    calculate(ROOT/'results/alignment.csv')
