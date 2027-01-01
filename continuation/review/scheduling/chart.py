from pathlib import Path
import csv,json,sys
D=Path(__file__).resolve().parent
def render():
    with (D/'results/comparisons.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==432 and len({tuple(list(r.values())[:6]) for r in rows})==432
    return (D/'chart_template.html').read_text().replace('/*DATA*/',json.dumps(rows,separators=(',',':')).replace('<',r'\u003c'))
if __name__=='__main__':
    p=D/'chart.html'
    if '--write' in sys.argv:p.write_text(render())
    else:assert p.read_text()==render()
