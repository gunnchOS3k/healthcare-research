"""Check text, separation and deterministic PDF rendering in a disposable directory."""
import tempfile,sys,os
from pathlib import Path
import print_cases as p
from pypdf import PdfReader
source=p.D
with tempfile.TemporaryDirectory() as tmp:
    p.D=Path(tmp)
    p.learner();p.key()
    for f,n in [('Four-decisions.pdf',4),('Facilitator-key.pdf',2)]:
        assert (p.D/f).read_bytes()==(source/f).read_bytes()
        q=PdfReader(source/f)
        assert len(q.pages)==n and not q.metadata.author
        pages=[x.extract_text() for x in q.pages]
        if n==4:
            for t,label in zip(pages,['PE-02','SC-01','PH-02','EX-03']):
                assert label in t and 'DEFEND YOUR ANSWER' in t and 'INSTRUCTOR' not in t
                assert not any(k in t for k in ('+29.92','+0.10','Inspect, Undo','The dashboard subtracts'))
        else:
            assert all(k in pages[0] for k in ['272','281','24 over the two days'])
            assert all(k in pages[1] for k in ['+29.92','+0.10','-1.17','Inspect, Undo, Set Gold, Review, Save, Finish'])
        print(f,n,'pages, content and exact reproducibility checked')
