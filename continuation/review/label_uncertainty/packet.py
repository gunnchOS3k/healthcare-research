"""Package the fictional day-331 view without post-cutoff labels or flags."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from io import BytesIO
import importlib.util
import argparse

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("label_fixture",HERE/"study.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def packet():
    panel=s.load()
    visible=[dict(day=d,id=i,band=b,event=y if d+45<=331 else "")
             for (d,i),(b,_,y) in sorted(panel.items())]
    counts=[dict(group=key,positives=sum(y for (d,i),(band,_,y) in panel.items()
                                         if d+45>331 and key in ("pooled",band)))
            for key in ("pooled",0,1)]
    buf=BytesIO()
    with ZipFile(buf,"w") as z:
        for name,content in [("learn.md",(HERE/"learn.md").read_bytes()),
                              ("visible.csv",s.encode(visible)),("counts.csv",s.encode(counts))]:
            info=ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100600<<16
            z.writestr(info,content)
    return buf.getvalue()


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--new")
    out=cli.parse_args().new
    if out:
        with open(out,"xb") as f:
            f.write(packet())
    elif (HERE/"Practice.zip").read_bytes()!=packet():
        raise ValueError("packet mismatch")
    print("Three private practice files checked.")
