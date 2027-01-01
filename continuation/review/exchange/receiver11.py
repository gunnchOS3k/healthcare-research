"""Private 1.1 point-only wrapper. Same JSON array protocol as receiver.cjs."""
from pathlib import Path
import json, sys, subprocess

NODE=Path(__file__).resolve().parents[2]/"informatics"/"receiver.cjs"

def qualified(obj):
    if isinstance(obj,dict):
        return "comparator" in obj or "_comparator" in obj or any(qualified(x) for x in obj.values())
    return isinstance(obj,list) and any(qualified(x) for x in obj)

def receive(requests):
    if not isinstance(requests,list): raise ValueError("supply a list of local requests")
    out=[{"error":"qualified quantity requires review"} for _ in requests]
    valid=[i for i,r in enumerate(requests) if not qualified(r["wire"])]
    if valid:
        payload=json.dumps([requests[i] for i in valid],allow_nan=False)
        direct=json.loads(subprocess.check_output(["node",str(NODE)],input=payload,text=True))
        if len(direct)!=len(valid): raise ValueError("response count changed")
        for i,r in zip(valid,direct):out[i]=r
    return out

if __name__=="__main__":json.dump(receive(json.load(sys.stdin)),sys.stdout,allow_nan=False)
