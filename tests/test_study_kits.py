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
from kits import package, study_set


class StudyKits(unittest.TestCase):
    def setUp(self):
        self.cases=build.records("registry/cases.csv")

    def test_catalog_alignment(self):
        projects=build.records("registry/projects.csv")
        papers={r["id"]:r for r in build.records("registry/manuscripts.csv")}
        self.assertEqual([r["id"] for r in sorted(projects,key=lambda r:int(r["priority"] or 999))
                          if r["technical_status"]=="reference"],[c["project"] for c in self.cases])
        self.assertEqual(len({c["draft"] for c in self.cases}),18)
        for c in self.cases:
            paper=papers[c["series_entry"]]
            self.assertEqual(paper["proposed_authors"], "Jordan A. McGee and Edmund Gunn, Jr.")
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

    def test_practice_sets_contain_only_prompts_inputs_and_blank_records(self):
        for i in range(0,len(self.cases),6):
            cases=self.cases[i:i+6]
            prefix=f"Healthcare-{i+1:02d}-{i+6:02d}/"
            expected={prefix+"START.txt",prefix+"My-attempt.md"}
            with ZipFile(BytesIO(base64.b64decode(study_set(cases,i)))) as z:
                for c in cases:
                    for name in ["challenge.md","START.txt",*c["inputs"].split("|")]:
                        path=prefix+c["project"]+"/"+name
                        expected.add(path)
                        if name!="START.txt":
                            self.assertEqual(z.read(path),(ROOT/"projects"/c["project"]/name).read_bytes())
                self.assertIsNone(z.testzip())
                self.assertEqual(set(z.namelist()),expected)

    def test_optional_teaching_materials(self):
        for key,extra in (("WR-01",["features.ipynb","limits.md"]),("RA-02",["Grant-budget.xlsx"]),
                          ("VC-01",["starter.csv"]),("PH-02",["extract.py"])):
            case=next(c for c in self.cases if c["project"]==key)
            with ZipFile(BytesIO(base64.b64decode(package(case)))) as z:
                for name in extra:
                    self.assertEqual(z.read(key+"/"+name),(ROOT/"projects"/key/name).read_bytes())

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
            self.assertGreaterEqual(text.count("Abstract"),len(self.cases))
            byline="Jordan A. McGee and Edmund Gunn, Jr."
            self.assertEqual(text.count(byline),1+len(self.cases))
            metadata=ET.fromstring(source.read("docProps/core.xml"))
            self.assertEqual(metadata.findtext("{http://purl.org/dc/elements/1.1/}creator"),byline)
            self.assertGreaterEqual(len(list(main.iter(w+"tbl"))),18)
            self.assertNotIn("](",text)
            for case in self.cases:
                path=Path("projects")/case["project"]/(case["draft"]+".md")
                self.assertEqual(build.read(path).count("**Proposed authors** "+byline),1,path)
                self.assertIn(build.read(path).splitlines()[0][2:].replace(" · ",", "),text)
