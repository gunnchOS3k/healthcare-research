"""Package only the exercise, specification, original parameters and blank record forms."""
import io,zipfile,re
from model import P,D
def package():
    guide=(D/'learn.md').read_text()
    task=guide[:guide.index('For a first attempt')]+'Start with rebuild.md. Keep a dated copy of your work before comparing with any answer material.\n\n'+guide[guide.index('## 1'):guide.index('[After an attempt')].rstrip()+'\n'
    design=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',(D/'design.md').read_text())
    data={'START.md':task,'design.md':design,'rebuild.md':(D/'rebuild.md').read_text(),
          'inputs.json':(P/'inputs.json').read_text(),
          'ledger.csv':'day,incoming,demand,served,lost,closing,position,ordered,blocked,open_units,committed_usd,holding_cents\n',
          'selection.csv':'cap,copy_pct,persist_pct,lot,target,pooled,both,date_fixed\n',
          'scores.csv':'cap,copy_pct,persist_pct,lot,target,rule,policy,n,units,unfilled,passes,lower_pct,mean_holding_usd,mean_committed_usd\n',
          'attempt.csv':'date,stage,tool_and_version,files,expected,observed,first_mismatch,explanation,assistance,open_question\n'}
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:
        for k,v in data.items():z.writestr(zipfile.ZipInfo(k,(2027,1,1,0,0,0)),v.encode())
    return f.getvalue()
if __name__=='__main__':(D/'practice.zip').write_bytes(package())
