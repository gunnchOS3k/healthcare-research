"""Check the independent study packs and the links a learner sees."""
import base64
from html import unescape
from io import BytesIO
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import build
from kits import package


class StudyKits(unittest.TestCase):
    def setUp(self):
        self.cases=build.records("registry/cases.csv")

    def test_catalog_alignment(self):
        projects=build.records("registry/projects.csv")
        papers={r["id"]:r for r in build.records("registry/manuscripts.csv")}
        self.assertEqual([r["id"] for r in sorted(projects,key=lambda r:r["priority"])
                          if r["technical_status"]=="reference"],[c["project"] for c in self.cases])
        self.assertEqual(len({c["draft"] for c in self.cases}),6)
        for c in self.cases:
            paper=papers[c["series_entry"]]
            self.assertIn(c["project"],paper["project_ids"].split("|"))
            self.assertEqual(paper["manuscript_status"],"candidate" if c["draft"]=="QI01" else "working draft")
            for name in c["charts"].split("|"):
                self.assertTrue(build.records("projects/"+c["project"]+"/results/"+name+".csv"))

    def test_pack_contents_and_links(self):
        for case in self.cases:
            prefix=case["project"]+"/"
            for independent in (True,False):
                with ZipFile(BytesIO(base64.b64decode(package(case,independent)))) as z:
                    self.assertIsNone(z.testzip())
                    names=set(z.namelist())
                    self.assertTrue(all(n.startswith(prefix) and "private" not in n for n in names))
                    if independent:
                        self.assertEqual(names,{prefix+k for k in ["START.txt","challenge.md",*case["inputs"].split("|")]})
                    else:
                        for k in ("learn.md","challenge.md","starter.py","answers.md","run.py",
                                  "memo.md",case["draft"]+".md","README.md"):
                            self.assertIn(prefix+k,names)
                    for file in names:
                        if not file.endswith(".md"):
                            continue
                        for link in re.findall(r'\]\(([^)]+)\)',z.read(file).decode()):
                            if not link.startswith("https://"):
                                self.assertIn(prefix+link.split("#")[0],names,file)

    def test_formulas_survive_markdown(self):
        for case in self.cases:
            path=Path("projects")/case["project"]/"learn.md"
            rendered=build.article(path,{})
            code=[unescape(x) for x in re.findall(r"<code>(.*?)</code>",rendered)]
            for token in re.findall(r"`([^`\n]+)`",build.read(path)):
                if "*" in token or "=" in token:
                    self.assertIn(token,code,path)

    def test_word_volume(self):
        with ZipFile(ROOT/"manuscripts"/"Healthcare-research-drafts.docx") as source:
            self.assertIsNone(source.testzip())
            main=ET.fromstring(source.read("word/document.xml"))
            w="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            self.assertEqual({node.get(w+"name") for node in main.iter(w+"bookmarkStart")},
                             {case["draft"] for case in self.cases})
            text="".join(n.text or "" for n in main.iter(w+"t"))
            self.assertEqual(text.count("Abstract")>=6,True)
            self.assertGreaterEqual(len(list(main.iter(w+"tbl"))),12)
            self.assertNotIn("](",text)
            for case in self.cases:
                path=Path("projects")/case["project"]/(case["draft"]+".md")
                self.assertIn(build.read(path).splitlines()[0][2:].replace(" · ",", "),text)
