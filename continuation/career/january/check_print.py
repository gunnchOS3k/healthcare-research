from pathlib import Path
import tempfile
from pypdf import PdfReader
from print_guide import make,D,LEE,CHC
name='January-fellowships.pdf'
src=D/'output/pdf'/name
with tempfile.TemporaryDirectory() as tmp:
    make(Path(tmp))
    assert (Path(tmp)/name).read_bytes()==src.read_bytes()
pdf=PdfReader(src)
assert len(pdf.pages)==3 and not pdf.metadata.author
for no,page in enumerate(pdf.pages):
    links=[item.get_object()['/A']['/URI'] for item in page['/Annots']]
    assert links==[[CHC,LEE],[CHC],[LEE]][no]
    body=page.extract_text()
    assert all(t in body for t in [['29 JANUARY 2027','11:59 p.m. Eastern','Under 800 words','500 words','18 months'],['10 late cases','50 visits','20% or higher','FICTIONAL'],['under 800 words','real'.upper(),'What did you personally do?']][no])
    assert 'Jordan' not in body and 'Edmund' not in body
print('Three pages, four official links and rebuild verified')
