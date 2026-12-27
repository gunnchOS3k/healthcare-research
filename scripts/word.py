"""Optional editorial export. Requires python-docx. Writes a new file only."""
import argparse
import csv
from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor

ROOT=Path(__file__).resolve().parents[1]
REMOTE="https://github.com/gunnchOS3k/healthcare-research/blob/main/projects/"
FONT="Times New Roman"
BYLINE="Jordan A. McGee and Edmund Gunn, Jr."
SUBJECTS=["Patient flow and capacity","Capital and operating budgets","Overtime and staff exits",
          "Quality improvement","Wearable data review","Transportation and household vehicles",
          "Demand forecasting across service areas","Shift coverage and overtime",
          "Inventory and supplier delays","Wearable data exchange",
          "Community investment and overlapping service areas","Bay turnaround and payroll",
          "Orientation and signal loss","Checking wearable messages","Broadband and device access",
          "Operating room schedules","Payment timing and risk sharing","Grant budgets and start dates"]


def element(tag, **attrs):
    node=OxmlElement("w:"+tag)
    for k,v in attrs.items():
        node.set(qn("w:"+k),str(v))
    return node


def setup():
    d=Document()
    d.core_properties.author=BYLINE
    d.core_properties.last_modified_by=BYLINE
    d.core_properties.title="Healthcare administration and informatics research drafts"
    d.core_properties.comments="AI-assisted working manuscripts. Bylines proposed. Independent review pending."
    sec=d.sections[0]
    sec.page_width=Inches(8.5)
    sec.page_height=Inches(11)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
    for name,size in (("Normal",12),("Title",18),("Heading 1",17),("Heading 2",15),
                      ("Heading 3",13),("Footer",10),("Header",10),("List Bullet",12)):
        style=d.styles[name]
        style.font.name=FONT
        style.font.size=Pt(size)
        style.font.color.rgb=RGBColor.from_string("000000")
        style.font.bold=name.startswith("Heading") or name=="Title"
        for node in style.element.xpath("./w:rPr/w:rFonts"):
            for k in list(node.attrib):
                if "theme" in k.lower():
                    del node.attrib[k]
        for node in style.element.xpath("./w:pPr/w:pBdr"):
            node.getparent().remove(node)
        pf=style.paragraph_format
        pf.space_after=Pt(4)
        pf.space_before=Pt(8 if name.startswith("Heading") else 0)
        pf.line_spacing=1.04
        pf.widow_control=True
        pf.keep_with_next=name.startswith("Heading") or name=="Title"
    sec.header.paragraphs[0].add_run("HEALTHCARE RESEARCH     /     WORKING DRAFTS")
    p=sec.footer.paragraphs[0]
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Private study copy     /     ")
    p._p.append(element("fldSimple",instr="PAGE"))
    return d


def link(p,text,url=None,anchor=None):
    node=element("hyperlink")
    if url:
        node.set(qn("r:id"),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    else:
        node.set(qn("w:anchor"),anchor)
    run=p.add_run(text)
    run.font.color.rgb=RGBColor.from_string("16584F")
    run.underline=True
    node.append(run._r)
    p._p.append(node)


def rich(p,line,key):
    line=line.replace(" · ",", ").replace("**  ","** ").strip()
    pattern=r'(\[[^\]]+\]\([^)]+\)|\*\*.+?\*\*|`[^`]+`)'
    for part in re.split(pattern,line):
        if part.startswith("**") and part.endswith("**"):
            rich_run=p.add_run(part[2:-2])
            rich_run.bold=True
        elif part.startswith("`") and part.endswith("`"):
            p.add_run(part[1:-1]).italic=True
        elif part.startswith("[") and "](" in part:
            title,url=part[1:-1].split("](",1)
            link(p,title.replace("`",""),url if url.startswith("https://") else REMOTE+key+"/"+url)
        elif part:
            p.add_run(part)


def table(d,lines,key):
    rows=[[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    del rows[1]
    n=len(rows[0])
    assert all(len(row)==n for row in rows)
    t=d.add_table(rows=len(rows),cols=n)
    t.autofit=False
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    b=element("tblBorders")
    for pos in ("top","left","bottom","right","insideH","insideV"):
        b.append(element(pos,val="single",sz=5,color="D9D9D9"))
    t._tbl.tblPr.append(b)
    pads=element("tblCellMar")
    for side in ("top","bottom","left","right"):
        pads.append(element(side,w=62,type="dxa"))
    t._tbl.tblPr.append(pads)
    widths=[min(34,max(9,len(c)*.58,max(len(r[i]) for r in rows[1:])))**.64 for i,c in enumerate(rows[0])]
    if rows[0][0]=="Observation time":widths=[1.12,.88,.82,.8,1.87,1.01]
    if "North exits" in rows[0]:widths=[.59,.75,.75,.71,1.14,1.12,1.27]
    if "Worst held lag, seconds" in rows[0]:widths=[1.28,.8,.78,.81,.86,1.04,.93]
    if rows[0][0]=="Area":widths=[1.18,1.13,1.59,1.43,1.17]
    if rows[0][0]=="Assumed trip":widths=[1.6,.6,1.1,.92,1.18,1.1]
    widths=[Inches(6.5*w/sum(widths)) for w in widths]
    for i,w in enumerate(widths):t.columns[i].width=w
    nums=[all(re.match(r"^[−+$0-9.<>≤≥]",r[j]) for r in rows[1:]) for j in range(n)]
    nums[0]=False
    for i,row in enumerate(rows):
        pr=t.rows[i]._tr.get_or_add_trPr()
        pr.append(element("cantSplit"))
        if i==0:pr.append(element("tblHeader"))
        for j,c in enumerate(t.rows[i].cells):
            c.width=widths[j]
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i==0:c._tc.get_or_add_tcPr().append(element("shd",fill="E3E9EF"))
            p=c.paragraphs[0]
            p.paragraph_format.space_after=Pt(0)
            p.paragraph_format.line_spacing=1
            p.paragraph_format.keep_with_next=(i==0 or ((len(rows)<=5 or key in ("SC-01","RA-02")) and i<len(rows)-1))
            if nums[j]:p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
            run=p.add_run(row[j].replace("**","").replace("`",""))
            run.font.size=Pt(10 if n>=5 else 11)
            run.bold=(i==0)


def paper(d,case,num):
    key=case["project"]
    lines=(ROOT/"projects"/key/(case["draft"]+".md")).read_text(encoding="utf8").splitlines()
    p=d.add_heading(lines[0][2:].replace(" · ",", "),level=1)
    p.paragraph_format.page_break_before=True
    p.paragraph_format.space_before=Pt(0)
    p._p.insert(1,element("bookmarkStart",id=num,name=case["draft"]))
    p._p.append(element("bookmarkEnd",id=num))
    i=1
    while i<len(lines):
        s=lines[i].strip()
        i+=1
        if not s:continue
        if s.startswith("|"):
            lines_table=[s]
            while i<len(lines) and lines[i].startswith("|"):
                lines_table.append(lines[i]);i+=1
            if d.paragraphs[-1].text.startswith("Table "):
                d.paragraphs[-1].paragraph_format.keep_with_next=True
            table(d,lines_table,key)
        elif s.startswith("#"):
            d.add_heading(s.lstrip("# "),level=3 if s.startswith("###") else 2)
        else:
            p=d.add_paragraph(style="List Bullet" if s.startswith("- ") else "Normal")
            rich(p,s[2:] if s.startswith("- ") else s,key)
            if key=="OR-01":
                p.paragraph_format.space_after=Pt(3)
                p.paragraph_format.line_spacing=1.01
            if re.match(r'^\d+\. ',s):
                p.paragraph_format.keep_together=True
                p.paragraph_format.left_indent=Inches(.17)
                p.paragraph_format.first_line_indent=Inches(-.17)
            if d._element.body[-2].getprevious().tag==qn("w:tbl"):
                p.paragraph_format.space_before=Pt(6)


def export(path):
    with (ROOT/"registry"/"cases.csv").open(encoding="utf8") as f:cases=list(csv.DictReader(f))
    d=setup()
    d.add_paragraph("Healthcare administration and informatics",style="Title")
    d.add_paragraph("Eighteen working manuscripts for independent study").runs[0].bold=True
    rich(d.add_paragraph(),"**Proposed authors** "+BYLINE,"")
    d.add_paragraph("Select a title to read the draft. Each project folder includes code, data, a lesson, an independent assignment and a memo.")
    assert len(cases)==len(SUBJECTS)
    for i,(c,topic) in enumerate(zip(cases,SUBJECTS)):
        if i%6==0:
            d.add_heading(["01–06    /    Foundations","07–12    /    Applied decisions",
                           "13–18    /    Measurement and planning"][i//6],level=2)
        p=d.add_paragraph()
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(3)
        p.add_run(c["project"]+"    ").bold=True
        link(p,topic,anchor=c["draft"])
        p.add_run("    /    "+c["draft"])
    d.add_heading("Scope and credit",level=2)
    d.add_paragraph("Fifteen studies use fictional data. PH-01, CP-02 and PH-02 use public survey estimates. Travel and outreach scenarios are hypothetical. QI01 is a focused case under the G20 proposal. The wider reproduction study remains open.")
    d.add_paragraph("These AI-assisted educational drafts await contribution verification, independent review and approval by both proposed authors. No submission or institutional endorsement is claimed. Project links require access to the private repository.")
    for i,c in enumerate(cases,1):paper(d,c,i)
    if path.exists():raise FileExistsError("Choose a new output name to preserve your edits.")
    d.save(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    export(parser.parse_args().destination)
