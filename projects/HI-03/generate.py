"""Make two fictional ledgers. No observations from people or devices."""
import argparse
import csv
import math
from pathlib import Path
import random


def inputs():
    rng = random.Random(20303)
    clean, faults = [], []
    for i, device in enumerate("ABCD"):
        for minute in range(1, 13):
            # Separate reserved positions allow interactions without ambiguous edits.
            faults.append(dict(device=device, minute=minute, drift_step_ms=(6, 2, 4, 0)[i],
                               gap=(0, 1, 2, 3, 0, 10)[(minute+i) % 6],
                               copy=("none", "same", "conflict", "none")[(minute+2*i) % 4],
                               unit_edit=("none", "unknown", "none", "flip", "none")[(minute+i) % 5]))
            for j in range(10):
                seq = 10*(minute-1)+j
                jitter = int(31*rng.random())-15
                if device == "C" and minute % 3 == 0:
                    jitter += 120
                v = 0 if j == 0 else 5+i+2*j+minute/10
                rad = device == "B" and minute % 2 == 0
                clean.append(dict(device=device, seq=seq, time_ms=3000+6000*seq+jitter,
                                  value=f"{math.radians(v) if rad else v:.9f}",
                                  unit="rad/s" if rad else "deg/s"))
    return {"clean": clean, "faults": faults}


def write(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for name, rows in inputs().items():
        with (dest / (name+".csv")).open("w",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,rows[0],lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    write(parser.parse_args().output)
