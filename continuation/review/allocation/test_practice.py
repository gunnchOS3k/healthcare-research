"""Independent input-only packet reconstruction and isolation checks."""
import csv
import hashlib
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile,ZipInfo

HERE = Path(__file__).resolve().parent
PACKAGE = HERE/"Practice.zip"
SCHEMA = {
    "HF-05/inputs/districts.csv":"district,capacity,visit_usd,staff_h,setup_h",
    "HS-01/inputs/phases.csv":"phase,name,capital_kusd,annual_kusd",
    "HS-04/inputs/calendar.csv":"provider,zone,day,start,end",
    "HS-04/inputs/partners.csv":"provider,usd",
}


class PracticePacket(unittest.TestCase):
    def test_only_prompts_and_original_csv(self):
        with ZipFile(PACKAGE) as z:
            self.assertEqual(z.namelist(),sorted([*SCHEMA,"START_HERE.md"]))
            self.assertEqual(z.comment,b"")
            self.assertIsNone(z.testzip())
            text = z.read("START_HERE.md").decode("utf-8")
            self.assertEqual(text,(HERE/"practice_schema.md").read_text())
            for token in ("answers.md","results/","../","http://","https://","<script","!["):
                self.assertNotIn(token,text)
            for name,header in SCHEMA.items():
                self.assertIn(name,text)
                data = list(csv.reader(z.read(name).decode("utf-8").splitlines()))
                self.assertEqual(data[0],header.split(","))
                self.assertTrue(all(len(r)==len(data[0]) for r in data))
                for field in data[0]:
                    self.assertIn(field,text)
                source = HERE.parents[1]/"planning"/name
                self.assertEqual(z.read(name),source.read_bytes())
            for info in z.infolist():
                self.assertEqual(info.comment+info.extra,b"")

    def test_independent_rebuild_from_frozen_sources(self):
        # The source catalog, not the packet builder, determines the independent file list.
        raw = {}
        for row in (HERE/"freeze.sha256").read_text().splitlines():
            checksum,path = row.split("  ",1)
            if "/inputs/" in path:
                source = (HERE/path).resolve()
                data = source.read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(),checksum)
                raw[source.relative_to(HERE.parents[1]/"planning").as_posix()] = data
        self.assertEqual(set(raw),set(SCHEMA))
        raw["START_HERE.md"] = (HERE/"practice_schema.md").read_bytes()
        data = BytesIO()
        with ZipFile(data,"w") as regenerated:
            for name in sorted(raw):
                record = ZipInfo(name,date_time=(2027,1,1,0,0,0))
                record.create_system = 3
                record.external_attr = 0o100644<<16
                regenerated.writestr(record,raw[name])
        self.assertEqual(data.getvalue(),PACKAGE.read_bytes())

    def test_isolated_builder_and_changed_input(self):
        # Run with only raw inputs and instructions. The analysis files are absent.
        with TemporaryDirectory(dir=HERE) as folder:
            base = Path(folder)
            runner = base/"review"/"allocation"
            runner.mkdir(parents=True)
            for name in ("practice.py","practice_schema.md"):
                shutil.copyfile(HERE/name,runner/name)
            (runner/"freeze.sha256").write_text("".join(row+"\n" for row in
                    (HERE/"freeze.sha256").read_text().splitlines() if "/inputs/" in row))
            for name in SCHEMA:
                dest = base/"planning"/name
                dest.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(HERE.parents[1]/"planning"/name,dest)
            command = [sys.executable,"-B",str(runner/"practice.py")]
            subprocess.run(command,check=True,cwd=base,capture_output=True)
            self.assertEqual((runner/"Practice.zip").read_bytes(),PACKAGE.read_bytes())
            changed = base/"planning"/"HS-01/inputs/phases.csv"
            changed.write_bytes(changed.read_bytes()+b"\n")
            failed = subprocess.run(command+["new.zip"],cwd=base,capture_output=True)
            self.assertNotEqual(failed.returncode,0)
            self.assertIn(b"Changed practice input",failed.stderr)
            self.assertFalse((base/"new.zip").exists())


if __name__=="__main__":
    unittest.main()
