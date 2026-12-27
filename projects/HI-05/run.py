"""HI-05. Two deliberately separate local writers and readers, FHIR R4 teaching subset."""
import argparse
from copy import deepcopy
import csv
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = "https://example.org/fhir/"
CODES = BASE + "CodeSystem/lab-motion"
UCUM = "http://unitsofmeasure.org"
REASON = "http://terminology.hl7.org/CodeSystem/data-absent-reason"
MEASURE = "mean-absolute-gyro-x"
EXPECTED, RECEIVED = "expected-packets", "received-packets"
UTC = timezone.utc


def require(ok, message):
    if not ok:
        raise ValueError(message)


def instant(raw):
    """Teaching contract limits timestamps to offset-aware whole seconds."""
    require(isinstance(raw, str) and re.fullmatch(
        r"\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:Z|[+-](?:(?:0\d|1[0-3]):[0-5]\d|14:00))", raw),
        "timestamp syntax")
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(UTC)


def source(folder=HERE):
    s = json.loads((folder / "session.json").read_text(encoding="utf-8"))
    require(type(s["minutes"]) is int and 1 <= s["minutes"] <= 999, "duration")
    require(type(s["packets_per_minute"]) is int and 0 < s["packets_per_minute"] <= 2147483647,
            "packet count")
    require(all(re.fullmatch(r"[A-Za-z0-9.-]{1,48}", s[k]) for k in ("session_id","device_id")), "id")
    require(instant(s["recorded_utc"]) >= instant(s["start_utc"]) +
            timedelta(minutes=s["minutes"]), "recorded before session closes")
    rows = []
    with (folder / "windows.csv").open(newline="", encoding="utf8") as f:
        for r in csv.DictReader(f):
            n, expected, received = (int(r[k]) for k in ("end_min","expected_packets","received_packets"))
            raw = r["mean_abs_gyro_dps"]
            speed = None if raw == "" else float(raw)
            require(n == len(rows)+1 and expected == s["packets_per_minute"] and
                    0 <= received <= expected, "input sequence or count")
            require((received == 0 and speed is None) or
                    (received > 0 and speed is not None and math.isfinite(speed) and speed >= 0),
                    "input count and speed conflict")
            rows.append((n,expected,received,speed))
    require(len(rows) == s["minutes"], "missing row")
    return s, rows


def writer_a(s, rows):
    """Build entries in source order. Use UTC and append Provenance."""
    entries = []

    def emit(kind, rid, **data):
        url = BASE + kind + "/" + rid
        entries.append({"fullUrl":url, "resource":dict(resourceType=kind, id=rid, **data)})
        return {"reference":url}

    def coding(code, system=CODES):
        return {"coding":[{"system":system,"code":code}]}

    def z(dt):
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    actor = emit("Device",s["device_id"],status="active",type={"text":"Simulated motion logger"})
    targets = []
    for n, expected, received, value in rows:
        start = instant(s["start_utc"]) + timedelta(minutes=n-1)
        period = {"start":z(start),"end":z(start + timedelta(seconds=59))}
        components = [{"code":coding(EXPECTED),"valueInteger":expected},
                      {"code":coding(RECEIVED),"valueInteger":received}]
        result = ({"dataAbsentReason":coding("unknown", REASON)} if value is None else
                  {"valueQuantity":{"value":value,"unit":"deg/s","system":UCUM,"code":"deg/s"}})
        targets.append(emit("Observation", f'{s["session_id"]}-{n:03}', status="final",
                            code=coding(MEASURE), effectivePeriod=period, device=actor.copy(),
                            component=components, **result))
    emit("Provenance",s["session_id"],target=targets,recorded=z(instant(s["recorded_utc"])),
         agent=[{"who":actor}])
    return {"resourceType":"Bundle","type":"collection","entry":entries}


def writer_b(s, rows):
    """Build a keyed resource inventory in reverse order, with offset timestamps."""
    dev = BASE+"Device/"+s["device_id"]
    zone = timezone(timedelta(hours=-6))
    inventory = {}
    end = datetime.fromisoformat(s["start_utc"].replace("Z","+00:00")).astimezone(zone)
    for index, total, present, reading in rows:
        ident = str(s["session_id"])+"-"+str(index).zfill(3)
        next_time = end + timedelta(seconds=60)
        record = dict(resourceType="Observation", id=ident, status="final",
                      code=dict(coding=[dict(code=MEASURE,system=CODES)]),
                      device=dict(reference=dev), component=[],
                      effectivePeriod=dict(start=end.isoformat(),
                                           end=(next_time-timedelta(seconds=1)).isoformat()))
        for concept, amount in [(RECEIVED,present),(EXPECTED,total)]:
            record["component"].append(dict(code=dict(coding=[dict(code=concept,system=CODES)]),
                                            valueInteger=amount))
        if present:
            record["valueQuantity"] = dict(system=UCUM, code="deg/s", value=reading, unit="deg/s")
        else:
            record["dataAbsentReason"] = dict(coding=[dict(system=REASON,code="unknown")])
        inventory[BASE+"Observation/"+ident] = record
        end = next_time
    log = dict(resourceType="Provenance", id=s["session_id"],
               recorded=instant(s["recorded_utc"]).astimezone(zone).isoformat(),
               target=[dict(reference=url) for url in reversed(inventory)],
               agent=[dict(who=dict(reference=dev))])
    inventory[dev] = dict(resourceType="Device",id=s["device_id"],status="active",
                          type=dict(text="Simulated motion logger"))
    inventory[BASE+"Provenance/"+s["session_id"]] = log
    return dict(resourceType="Bundle",type="collection",
                entry=[dict(fullUrl=key,resource=inventory[key]) for key in reversed(inventory)])


def reader_a(s, bundle):
    """Resolve expected URLs, following references by key. No writer calls."""
    require(set(bundle)=={"resourceType","type","entry"} and bundle["resourceType"]=="Bundle"
            and bundle["type"]=="collection", "collection")
    entries = bundle["entry"]
    resources = {e["fullUrl"]:e["resource"] for e in entries}
    require(len(entries)==len(resources)==s["minutes"]+2, "entry coverage")
    for url, item in resources.items():
        require(url==BASE+item["resourceType"]+"/"+item["id"],"URL mismatch")
    device = BASE+"Device/"+s["device_id"]
    require(resources[device]["status"]=="active","device status")
    p = resources[BASE+"Provenance/"+s["session_id"]]
    require(p["agent"]==[{"who":{"reference":device}}] and
            instant(p["recorded"])==instant(s["recorded_utc"]),"agent or recording time")
    rows = []
    wanted = set()
    for n in range(1,s["minutes"]+1):
        address = BASE+f'Observation/{s["session_id"]}-{n:03}'
        wanted.add(address)
        r = resources[address]
        require(r["device"]=={"reference":device} and r["status"]=="final","device or status")
        require(r["code"]=={"coding":[{"system":CODES,"code":MEASURE}]},"measure")
        start = instant(s["start_utc"]) + timedelta(seconds=60*(n-1))
        period = r["effectivePeriod"]
        require(instant(period["start"])==start and instant(period["end"])==start+timedelta(seconds=59),
                "effective period")
        counts = {}
        for c in r["component"]:
            concept, = c["code"]["coding"]
            require(set(c)=={"code","valueInteger"} and concept["system"]==CODES
                    and type(c["valueInteger"]) is int,"packet type")
            counts[concept["code"]] = c["valueInteger"]
        require(len(counts)==len(r["component"])==2,"duplicate component")
        total, received = counts[EXPECTED], counts[RECEIVED]
        require(total==s["packets_per_minute"] and 0<=received<=total,"packet range")
        result_keys = {k for k in r if k.startswith("value") or k=="dataAbsentReason"}
        if received > 0:
            require(result_keys=={"valueQuantity"},"unexpected result choice")
            q = r["valueQuantity"]
            require(set(q)=={"value","code","unit","system"} and q["system"]==UCUM and
                    q["unit"]==q["code"]=="deg/s","unit")
            value = q["value"]
            require(type(value) in (int,float) and math.isfinite(value) and value>=0,"quantity")
        else:
            require(result_keys=={"dataAbsentReason"} and
                    r["dataAbsentReason"]=={"coding":[{"system":REASON,"code":"unknown"}]},"absence")
            value = None
        rows.append((n,total,received,value))
    require(len(p["target"])==len(wanted) and {t["reference"] for t in p["target"]}==wanted,
            "provenance coverage")
    return rows


def reader_b(s, bundle):
    """Group by type, reconstruct slot from clock, then audit the graph."""
    require(bundle.get("type")=="collection" and bundle.get("resourceType")=="Bundle"
            and len(bundle)==3,"envelope")
    groups = {"Device":[], "Observation":[], "Provenance":[]}
    urls = []
    for entry in bundle["entry"]:
        v = entry["resource"]
        url = entry["fullUrl"]
        require(url==f'{BASE}{v["resourceType"]}/{v["id"]}',"identity")
        groups[v["resourceType"]].append(v)
        urls.append(url)
    require(len(set(urls))==len(urls),"duplicate URL")
    dev, = groups["Device"]
    log, = groups["Provenance"]
    require((dev["id"],dev["status"],log["id"])==(s["device_id"],"active",s["session_id"]),
            "context")
    agent, = log["agent"]
    device_ref = agent["who"]["reference"]
    require(device_ref==BASE+"Device/"+dev["id"] and
            instant(log["recorded"])==instant(s["recorded_utc"]),"lineage")
    recovered = {}
    observed = []
    for v in groups["Observation"]:
        interval = v["effectivePeriod"]
        close = instant(interval["end"])
        opening = instant(interval["start"])
        require((close-opening).total_seconds()==59, "duration")
        minute, residue = divmod((close-instant(s["start_utc"])).total_seconds()+1,60)
        i = int(minute)
        require(residue==0 and 1<=i<=s["minutes"] and i not in recovered and
                v["id"]==s["session_id"]+"-"+str(i).zfill(3),"clock or key")
        observed.append(BASE+"Observation/"+v["id"])
        measure, = v["code"]["coding"]
        require((measure["system"],measure["code"],v["status"],v["device"]["reference"])==
                (CODES, MEASURE,"final",device_ref),"meaning")
        first, second = sorted(v["component"],key=lambda x:x["code"]["coding"][0]["code"])
        for c, key in ((first,EXPECTED),(second,RECEIVED)):
            require(len(c)==2 and c["code"]==dict(coding=[dict(code=key,system=CODES)]) and
                    type(c["valueInteger"]) is int,"packet component")
        received = second["valueInteger"]
        require(0<=received<=first["valueInteger"]==s["packets_per_minute"],"packet bounds")
        selected, = [key for key in v if key=="dataAbsentReason" or key.startswith("value")]
        if selected=="dataAbsentReason":
            absent, = v[selected]["coding"]
            require(received==0 and (absent["system"],absent["code"])==(REASON,"unknown"),
                    "absence reason")
            value = None
        else:
            require(selected=="valueQuantity" and received!=0,"numeric branch")
            magnitude = v[selected]
            value = magnitude["value"]
            require(len(magnitude)==4 and (magnitude["unit"],magnitude["system"],magnitude["code"])==
                    ("deg/s",UCUM,"deg/s"),"quantity units")
            require(type(value) in (float,int) and 0<=value<math.inf,"speed")
        recovered[i] = (i,first["valueInteger"],received,value)
    require(len(recovered)==s["minutes"] and
            sorted(observed)==sorted(t["reference"] for t in log["target"]),"target set")
    return [recovered[i] for i in sorted(recovered)]


def receive(s, payload, reader):
    """Force a real JSON boundary. Reject repeated object names before decoding."""
    def unique(pairs):
        obj = dict(pairs)
        require(len(pairs)==len(obj),"repeated JSON key")
        return obj
    try:
        return reader(s,json.loads(payload,object_pairs_hook=unique))
    except (IndexError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("invalid structure or unresolved key") from exc


def trials(bundle):
    """One change at a time. Preserve benign reorderings as positive controls."""
    for name, expected in [
        ("reverse entries","match"), ("reverse components","match"),
        ("drop missing minute","reject"), ("duplicate entry","reject"),
        ("zero to absent","reject"), ("absent to zero","reject"),
        ("both value and reason","reject"), ("wrong UCUM code","reject"),
        ("wrong UCUM system","reject"), ("missing offset","reject"),
        ("inclusive end too late","reject"), ("wrong device","reject"),
        ("orphan target","reject"), ("wrong agent","reject"), ("late provenance","reject"),
        ("duplicate component","reject"), ("overcount","reject"),
        ("plausible speed edit","mismatch"), ("plausible count edit","mismatch")]:
        x = deepcopy(bundle)
        entries = x["entry"]
        observations = sorted((e["resource"] for e in entries
                               if e["resource"]["resourceType"]=="Observation"),key=lambda v:v["id"])
        log = next(e["resource"] for e in entries if e["resource"]["resourceType"]=="Provenance")
        zero, numeric, empty = observations[0], observations[1], observations[6]
        count = next(c for c in numeric["component"] if c["code"]["coding"][0]["code"]==RECEIVED)
        if name=="reverse entries":
            entries.reverse()
        elif name=="reverse components":
            for r in observations:
                r["component"].reverse()
        elif name=="drop missing minute":
            entries[:] = [e for e in entries if e["resource"] is not empty]
        elif name=="duplicate entry":
            entries.append(entries[0])
        elif name=="zero to absent":
            del zero["valueQuantity"]
            zero["dataAbsentReason"] = empty["dataAbsentReason"]
        elif name=="absent to zero":
            del empty["dataAbsentReason"]
            empty["valueQuantity"] = zero["valueQuantity"]
        elif name=="both value and reason":
            empty["valueQuantity"] = zero["valueQuantity"]
        elif name=="wrong UCUM code":
            numeric["valueQuantity"]["code"] = "rad/s"
        elif name=="wrong UCUM system":
            numeric["valueQuantity"]["system"] = BASE
        elif name=="missing offset":
            numeric["effectivePeriod"]["start"] = "2026-01-01T23:56:00"
        elif name=="inclusive end too late":
            numeric["effectivePeriod"]["end"] = "2026-01-01T23:57:00Z"
        elif name=="wrong device":
            numeric["device"]["reference"] = BASE+"Device/other"
        elif name=="orphan target":
            log["target"].pop()
        elif name=="wrong agent":
            log["agent"][0]["who"]["reference"] = BASE+"Device/other"
        elif name=="late provenance":
            log["recorded"] = "2026-01-02T00:07:11Z"
        elif name=="duplicate component":
            numeric["component"].append(count)
        elif name=="overcount":
            count["valueInteger"] = 61
        elif name=="plausible speed edit":
            numeric["valueQuantity"]["value"] = 14.3
        elif name=="plausible count edit":
            count["valueInteger"] = 58
        yield name,expected,x


def serialize(obj):
    return json.dumps(obj,indent=2,allow_nan=False)+"\n"


def build(folder):
    s, original = source()
    folder.mkdir(parents=True,exist_ok=True)
    comparison, mutations = [], []
    for writer_name, writer in [("A",writer_a),("B",writer_b)]:
        bundle = writer(s,original)
        payload = serialize(bundle)
        (folder / f"bundle-{writer_name}.json").write_text(payload,encoding="utf-8")
        for reader_name, reader in [("A",reader_a),("B",reader_b)]:
            pair = writer_name+reader_name
            recovered = receive(s,payload,reader)
            require(recovered==original,"clean round trip failed")
            for i, total, received, value in recovered:
                resource = next(e["resource"] for e in bundle["entry"]
                                if e["resource"]["id"]==f'{s["session_id"]}-{i:03}')
                period = resource["effectivePeriod"]
                comparison.append(dict(path=pair,minute=i,expected=total,received=received,
                                       speed_dps=value,state="missing" if value is None else
                                       "zero" if value==0 else "positive",start=period["start"],
                                       end=period["end"],device=s["device_id"],matched=True))
            for name, expected, changed in trials(bundle):
                try:
                    actual = "match" if receive(s,serialize(changed),reader)==original else "mismatch"
                except ValueError:
                    actual = "reject"
                mutations.append(dict(path=pair,trial=name,expected=expected,outcome=actual))
    for filename, rows in [("roundtrip",comparison),("mutations",mutations)]:
        with (folder/(filename+".csv")).open("w",encoding="utf8",newline="") as output:
            w = csv.DictWriter(output,fieldnames=list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return comparison, mutations


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"results")
    pairs, changes = build(parser.parse_args().output)
    print(f"Synthetic exchange | {len(pairs)} clean window comparisons")
    for category in ("match","reject","mismatch"):
        print(category, sum(r["outcome"]==category for r in changes))
    require(all(r["expected"]==r["outcome"] for r in changes),"unexpected trial outcome")
