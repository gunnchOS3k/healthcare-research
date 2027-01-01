from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo
D=Path(__file__).resolve().parent
def pack():
    data=BytesIO()
    with ZipFile(data,'w') as z:
        for name in ['START.md','wards.csv','checks.json','sources.md']:
            raw=(D/name).read_bytes()
            if name=='sources.md':
                raw=raw.decode().replace('[candidate record](../dossiers/G15.md)','candidate record').replace('[earlier selection exercise](../adoption/README.md)','earlier selection exercise').encode()
            z.writestr(ZipInfo(name,(2027,1,1,0,0,0)),raw)
    return data.getvalue()
if __name__=='__main__':(D/'Practice.zip').write_bytes(pack())
