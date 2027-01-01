"""Optional check in the private Git working copy. Offline test suite uses the same stored digests."""
from make import REV,C,D,rows,require
import io,hashlib,subprocess
def check():
    pins=rows('review/packets/sources.csv')
    m={x['file']:x['sha256'] for x in pins}
    require(all(p['revision']==REV and p['sha256']==m[p['file']] for p in pins),'mixed versions')
    data=subprocess.check_output(['git','cat-file','--batch'],cwd=C.parent,input=''.join(REV+':continuation/'+p+'\n' for p in m).encode())
    s=io.BytesIO(data)
    for f,h in m.items():
        hdr=s.readline().strip().split()
        if len(hdr)!=3 or hdr[1]!=b'blob':raise ValueError(f)
        body=s.read(int(hdr[2]))
        require(hashlib.sha256(body).hexdigest()==h and s.read(1)==b'\n',f)
    require(s.read()==b'','unexpected extra response')
    print(REV,len(m),'distinct files,',len(pins),'candidate links to files. Every stored digest matched the historical source.')
if __name__=='__main__':check()
