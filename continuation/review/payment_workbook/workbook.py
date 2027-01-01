"""Build or inspect the local VC-01 supplement using the bundled runtime."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
from copy import deepcopy
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'outputs/01a2b581-2f54-7b63-9dc3-7d74c9c7b6fa/VC-01.xlsx'
RUNTIME = Path(os.environ.get("CODEX_RUNTIME", Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies"))
SKILL = Path(os.environ.get("SPREADSHEET_SKILL", Path.home()/".codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1130.10127/skills/spreadsheets"))
SCOPE = ["--middle","--print-output","Summary","--print-input","Calendar","--print-input","Terms",
         "--supporting-labels","Summary!B13","--supporting-labels","Calendar!B57"]
STYLE = SCOPE + ["--decision-range","Summary!B7:D18","--period-header","Calendar!C5:R5",
                 "--authored-prose","Summary!B44","--authored-prose","Terms!B13:B16"]
for name, col in [('Summary','J'),('Calendar','R'),('Terms','G')]:
    STYLE.extend(["--title",f"{name}!B2:{col}2","--gutter",name+"!A"])
for a in ("Summary!B7:D7","Summary!B26:D26","Summary!F26:J26","Calendar!C5:R5","Calendar!B51:D51","Terms!B7:D7","Terms!F7:G7","Terms!B21:G21"):
    STYLE.extend(["--neutral-header",a])
FORMULAS = ["--business-rule","Terms!D8:D11","Input review distinguishes an empty driver from numeric zero and flags values outside the original grid.",
            "--business-rule","Terms!C18","The source review reports all four controls and all supplied source rows before relying on the comparison.",
            "--business-rule","Terms!G22:G33","Check five required numeric fields and ordered month IDs in each supplied service row."]
for a in ("Summary!C8:D18","Summary!C20:C22","Summary!D20","Summary!B27:B42","Summary!C27:D38","Summary!F27:J42",
          "Calendar!C5:N5","Calendar!C7:N10","Calendar!C38:C41","Calendar!G38:G43","Calendar!K38:K40"):
    FORMULAS.extend(["--direct-link",a])
for a in ("Calendar!C15:N15","Calendar!C20:N20","Calendar!C52:D52","Calendar!C54:D54","Calendar!C55:D55"):
    FORMULAS.extend(["--subtotal",a])

def run(*args):
    subprocess.run([str(v) for v in args],cwd=ROOT,check=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"))

def finish_chart(draft, out):
    """Serialize chart caches absent from the exporter without changing chart links or cell values."""
    from lxml import etree as et
    C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
    A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    X = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with ZipFile(draft) as z:
        part = next(i for i in z.namelist() if i.endswith('/charts/chart1.xml'))
        sales = et.fromstring(z.read('xl/worksheets/sheet1.xml'))
        vals = {c.get('r'): c.findtext(X+'v') for c in sales.iter(X+'c')}
        chart = et.fromstring(z.read(part))
        for axis in chart.iter(C+'catAx'):
            for tag in ('majorGridlines', 'minorGridlines'):
                for g in axis.findall(C+tag):
                    axis.remove(g)
            for label in axis.findall(C+'tickLblPos'):
                label.set('val','low')
        for g in chart.iter(C+'majorGridlines'):
            for elem, key, value in [('ln','w','6350'),('srgbClr','val','F2F2F2'),('prstDash','val','solid')]:
                for tag in g.iter(A+elem):
                    tag.set(key,value)
        for j,series in enumerate(chart.iter(C+'ser')):
            for kind,col in [('str','B'),('num','CD'[j])]:
                ref = series.find('.//'+C+kind+'Ref')
                assert ref.findtext(C+'f') == f"'Summary'!${col}$27:${col}$38"
                cache = ref.find(C+kind+'Cache')
                cache.find(C+'ptCount').set('val','12')
                for point in cache.findall(C+'pt'):
                    cache.remove(point)
                for i in range(12):
                    point = et.SubElement(cache,C+'pt',idx=str(i))
                    et.SubElement(point,C+'v').text = vals[col+str(27+i)]
        changes = {part: chart}
        # Native Excel indentation for contributing entries within each financial subtotal.
        styles = et.fromstring(z.read('xl/styles.xml'))
        xfs = styles.find(X+'cellXfs')
        indented = {}
        for n, rows in [(1,[8,9,11]),(2,[13,14,18,19,26,27,28,29,31,46,47,52,53,55])]:
            name = f'xl/worksheets/sheet{n}.xml'
            sheet = sales if n == 1 else et.fromstring(z.read(name))
            for row in rows:
                label = sheet.find(f'.//{X}c[@r="B{row}"]')
                old = int(label.get('s','0'))
                if old not in indented:
                    item = deepcopy(xfs[old])
                    align = item.find(X+'alignment')
                    if align is None:
                        align = et.SubElement(item,X+'alignment')
                    align.set('indent','1')
                    item.set('applyAlignment','1')
                    indented[old]=str(len(xfs))
                    xfs.append(item)
                label.set('s',indented[old])
            changes[name]=sheet
        xfs.set('count',str(len(xfs)))
        changes['xl/styles.xml']=styles
        with ZipFile(out,'w') as final:
            for info in z.infolist():
                data = (et.tostring(changes[info.filename],encoding="UTF-8",xml_declaration=True)
                        if info.filename in changes else z.read(info.filename))
                final.writestr(info,data)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--build',action='store_true',help="Recreate the output from the original VC-01 tables.")
    p.add_argument('--preview',action='store_true',help="Pause to inspect local previews before the scratch folder closes.")
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='.vc-',dir=ROOT) as tmp:
        scratch=Path(tmp)
        (scratch/'node_modules').symlink_to(RUNTIME/'node/node_modules',target_is_directory=True)
        js=shutil.copyfile(ROOT/'build.mjs',scratch/'build.mjs')
        node=RUNTIME/'node/bin/node'
        py=RUNTIME/'python/bin/python3'
        tools=SKILL/'container_tools'
        if args.build:
            DEST.parent.mkdir(parents=True,exist_ok=True)
            draft = scratch/'VC-01.xlsx'
            run(node,js,'build',draft)
            run(py,'-B',tools/'set_default_font.py',draft,*SCOPE)
            finish_chart(draft,DEST)
        run(py,'-B',tools/'check_style.py',DEST,*STYLE)
        run(py,'-B',tools/'check_formulas.py',DEST,*FORMULAS)
        run(py,'-B',tools/'check_worksheet_order.py',DEST)
        run(py,'-B','-m','unittest','-v','test_workbook')
        run(node,js,'check',DEST,*([scratch] if args.preview else []))
        if args.preview:
            print(scratch,flush=True)
            input('Press Return to close temporary previews.')
if __name__=='__main__':main()
