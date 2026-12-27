"""Run each independent teaching case in its own import context."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    for directory in ("tests", "projects/HA-01", "projects/HF-01"):
        print(f"\nChecking {directory}", flush=True)
        subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-v"],
                       cwd=root / directory, check=True)
