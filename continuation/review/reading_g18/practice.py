from pathlib import Path
from zipfile import ZipFile,ZipInfo
import csv,io
D=Path(__file__).resolve().parent

def practice(dest):
    data=(D/'../../preparedness/OR-05/inputs/requests.csv').read_bytes()
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow('path request origin local_start vehicle_ready reported_end arrival staffed sent service_start service_end wait failed'.split())
    for p in ('local','physical','mapped','no_gap','no_gap_check'):
        for r in list(csv.reader(data.decode().splitlines()))[1:]:
            writer.writerow([p,*r[:2]]+['']*10)
    with ZipFile(dest,'w') as z:
        for name,raw in [('first.md',(D/'first.md').read_bytes()),('requests.csv',data),('worksheet.csv',stream.getvalue().encode())]:
            z.writestr(ZipInfo(name,(2027,1,1,0,0,0)),raw)
if __name__=='__main__':practice(D/'Practice.zip')
