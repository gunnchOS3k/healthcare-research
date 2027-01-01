"""Correct the verified duplicate while retaining frozen search strings for audit."""
import csv,io,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def corrected():
    raw=(D/'register.csv').read_text()
    bib=(D/'leads.bib').read_text()
    first=list(csv.DictReader(io.StringIO(raw)))
    duplicate=[r['candidate'] for r in first if len(r['indexed_authors'].rstrip('.').split(', '))!=len(set(r['indexed_authors'].rstrip('.').split(', ')))]
    assert duplicate==['D01']
    r,=[r for r in first if r['candidate']=='D01' and r['pmid']=='34125071' and r['doi']=='10.2196/26242']
    assert r['indexed_authors']=='Okoye SM, Mulcahy JF, Fabius CD, Fabius CD, Burgdorf JG, Wolff JL.'
    assert raw.count('Fabius CD, Fabius CD')==1
    assert bib.count('Fabius, C. D. and Fabius, C. D.')==1
    return {'current.csv':raw.replace('Fabius CD, Fabius CD','Fabius CD'),
            'current.bib':bib.replace('Fabius, C. D. and Fabius, C. D.','Fabius, C. D.')}
if __name__=='__main__':
    for name,result in corrected().items():
        if '--write' in sys.argv:(D/name).write_text(result)
        else:assert result==(D/name).read_text()
