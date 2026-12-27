"""Run each independent teaching case in its own import context."""
from pathlib import Path
import csv
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    with (root / "registry" / "cases.csv").open(encoding="utf-8") as f:
        projects = ["projects/" + row["project"] for row in csv.DictReader(f)]
    for directory in ["tests", *projects]:
        print(f"\nChecking {directory}", flush=True)
        subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-v"],
                       cwd=root / directory, check=True)
