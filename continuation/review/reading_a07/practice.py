from pathlib import Path
from zipfile import ZipFile,ZipInfo
import io,csv,itertools
D=Path(__file__).resolve().parent
def build(out):
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow('contract gain funded move1 move2 day_denials evening_denials weighted best_known regret'.split())
    for row in itertools.product(('protect','commit','reserve'),range(5),(0,1)):
        w.writerow([*row]+['']*7)
    with ZipFile(out,'w') as z:
        for k in ('first.md','worksheet.csv','update.md'):
            z.writestr(ZipInfo(k,(2027,1,1,0,0,0)),s.getvalue().encode() if k.endswith('csv') else (D/k).read_bytes())
if __name__=='__main__':build(D/'Practice.zip')
