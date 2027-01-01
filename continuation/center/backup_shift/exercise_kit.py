from zipfile import ZipFile,ZipInfo
import io,csv
from reserve import D,inputs
def table(columns,rows):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(columns.split())
    w.writerows(rows)
    return f.getvalue().encode()
def pack(out):
    weeks,_,plans,scores=inputs()
    entries={'lesson.md':(D/'lesson.md').read_bytes(),
      'hours.csv':table('week paid_h coverage_h requested_blocks',weeks),
      'calendars.csv':table('name week monday tuesday wednesday',[(name,t+1,*seq[3*t:3*t+3]) for name,seq in plans.items() for t in range(13)]),
      'workload.csv':table('week ward_pattern minutes_across_64_quarters',[(w,p,x) for (w,p),x in sorted(scores.items())]),
      'worksheet.csv':table('name date action later_date total_delay train_change reserve_reason',[[name,i]+['']*5 for name in plans for i in range(1,40)])}
    with ZipFile(out,'w') as f:
        for name,body in entries.items():f.writestr(ZipInfo(name,(2027,1,1,0,0,0)),body)
if __name__=='__main__':pack(D/'Practice.zip')
