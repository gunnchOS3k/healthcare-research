from pathlib import Path
from collections import Counter
import csv,sys
D=Path(__file__).resolve().parent
def compare(cap):
    if cap not in [0,100,400,800]:raise ValueError('count outside design')
    diffs=Counter((100+a)-(100+b) for a in range(cap+1) for b in range(cap+1))
    return [cap,min(diffs)/10,max(diffs)/10,sum(y for x,y in diffs.items() if x>0),diffs[0],sum(y for x,y in diffs.items() if x<0)]
def write(dest):
    with dest.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['cap','lower_pp','upper_pp','a_above','equal','b_above'])
        w.writerows(compare(t) for t in (800,400,100))
if __name__=='__main__':write(Path(sys.argv[1]) if len(sys.argv)>1 else D/'identification.csv')
