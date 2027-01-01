from pathlib import Path
import json,sys
import model
D=Path(__file__).resolve().parent
def render():
    data={name:model.read(D/path/(name+'.csv')) for path,names in [('results',['paired','policies','contrasts','interaction']),('evaluation',['choices'])] for name in names}
    data['new']=model.read(D/'evaluation/policies.csv')
    return (D/'template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':')))
if __name__=='__main__':Path(sys.argv[1]).write_text(render())
