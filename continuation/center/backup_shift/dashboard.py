from reserve import D,read
import json
def render(path):
    source={key:read(D/(key+'.csv')) for key in ('summary','detail')}
    data=json.dumps(source,separators=(',',':')).replace('<','\\u003c')
    path.write_text((D/'board.html').read_text().replace('/*ROSTERS*/',data))
if __name__=='__main__':render(D/'index.html')
