"""Make a deterministic, solutions-free practice archive."""
from controls import HERE,PREV
from zipfile import ZipFile,ZipInfo,ZIP_STORED


def write(folder,tables):
    files={'lesson.md':(HERE/'lesson.md').read_bytes(),
           'design.md':(HERE/'design.md').read_text().replace('[readiness](../../readiness/protocol.md)','readiness').encode()}
    for key,name in [('HS-03','teams'),('HW-04','roster'),('DH-04','network')]:
        files[name+'.csv']=(PREV/key/'inputs'/(name+'.csv')).read_bytes()
    for key,rows in tables.items():
        if key!='controls':
            files['blank/'+key+'.csv']=(','.join(rows[0])+'\n').encode()
    with ZipFile(folder/'practice.zip','w',compression=ZIP_STORED) as out:
        for name,data in files.items():
            item=ZipInfo(name,date_time=(2027,1,1,0,0,0))
            item.external_attr=0o600<<16
            out.writestr(item,data)
