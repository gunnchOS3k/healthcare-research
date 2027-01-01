"""Private, offline date interpretation. No live availability or personal screening."""
import csv
from datetime import date, time, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
CHECKED = "2027-01-01"
ET = ZoneInfo("America/New_York")
DOMAINS = {"IU": "iuhealth.org", "BE": "www.beaconhealthsystem.org", "RU": "www.rush.edu",
           "CC": "www.cincinnatichildrens.org", "CW": "corewellhealth.org", "FM": "www.froedtert.com",
           "CH": "www.chc1.com", "LH": "jobs.leehealth.org"}


def table(file):
    with (HERE / file).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(file)
    return rows


def require(ok, field):
    if not ok:
        raise ValueError(field)


def keyed(rows, key="id"):
    data = {r[key]: r for r in rows}
    require(len(data) == len(rows), "duplicate " + key)
    return data


def official(r, host):
    u = urlsplit(r["source"])
    require(u.scheme == "https" and u.netloc == host and u.path not in ("", "/"), r["source"])
    require(r["checked_utc"] == CHECKED, "as-of date")


def parse_date(s):
    d = date.fromisoformat(s)
    require(s == d.isoformat(), "date format")
    return d


def at_et(d, clock):
    tm = time.fromisoformat(clock)
    require(clock == tm.strftime("%H:%M"), "time format")
    return datetime.combine(parse_date(d), tm, ET)


def relative(row, stamp):
    """Interpret listed dates only. Keep undated or ambiguous records unresolved."""
    require(stamp.utcoffset() is not None, "zoned instant needed")
    local = stamp.astimezone(ET)
    value = row["deadline"]
    if not value:
        require(not row["time_et"], "time lacks date")
        return {"closed_notice": "closed by program", "previous_open_only": "prior opening only",
                "season_only": "season only"}[row["timing_basis"]]
    require(row["timing_basis"] == "dated", "inconsistent date")
    if row["time_et"]:
        stop = at_et(value, row["time_et"])
        if local.replace(second=0, microsecond=0) == stop:
            return "posted minute"
        return "date ahead" if local < stop else "past date"
    stop = parse_date(value)
    if local.date() == stop:
        return "listed day, cutoff unknown"
    return "date ahead" if local.date() < stop else "past date"


def validate():
    programs, packets, rehearsals = [keyed(table(filename)) for filename in
                                     ("programs.csv", "packet.csv", "practice_map.csv")]
    require(set(programs) == set(packets) == set(rehearsals) == set(DOMAINS), "program coverage")
    date_checked = parse_date(CHECKED)
    registry = keyed(table("../../records/projects.csv"))
    for k, r in programs.items():
        official(r, DOMAINS[k])
        require(r["program"] and r["locator"], "source detail")
        for attr in ("opens", "deadline"):
            if r[attr]:
                parse_date(r[attr])
        if r["opens"] and r["deadline"]:
            require(r["opens"] <= r["deadline"], "dates reversed")
        if r["start"]:
            start = r["start"]
            if len(start) == 7:
                parse_date(start + "-01")  # format check only, never use a guessed day
                require(start > r["deadline"][:7], "start month")
            else:
                require(parse_date(start) > parse_date(r["deadline"]), "start date")
        if r["deadline"]:
            require(r["timing_basis"] == "dated", "dated")
        else:
            require(r["timing_basis"] in ("previous_open_only", "season_only", "closed_notice"), "undated")
        if r["timing_basis"] == "previous_open_only":
            require(parse_date(r["opens"]) < date_checked, "historical opening")
        ref = rehearsals[k]
        require(ref["exercise"] == r["exercise"] and r["exercise"] in registry, k)
        f = (HERE / ref["source"]).resolve()
        require(f.is_file() and f.is_relative_to(HERE.parents[1]) and f.suffix == ".csv", k)
        require(ref["cannot_establish"] and packets[k]["unresolved"], "limits")
        require(bool(packets[k]["letter_count"]) == bool(packets[k]["letter_mix"]), "letter evidence")
    service = keyed(table("service.csv"), "event")
    for r in service.values():
        official(r, {"NCAF": "www.nchl.org", "NAFCAS": "help.liaisonedu.com"}[r["owner"]])
        parse_date(r["date"])
        if r["time_et"]:
            at_et(r["date"], r["time_et"])
    return programs, packets, rehearsals, service


def render():
    programs, packets, exercises, service = validate()
    lines = ["# Eight administrative fellowships and what to check", "",
             "Public information reviewed 1 January 2027 UTC. The labels describe posted dates at review. "
             "They cannot show live vacancies, portal access, admissions decisions or personal eligibility. "
             "An empty field means the reviewed source did not establish the item.", "",
             "[Decision guide](README.md) · [Practice](learn.md) · [Earlier programs](../directory.md)", ""]
    for i, r in programs.items():
        status = relative(r, datetime.fromisoformat(CHECKED + "T12:00:00+00:00"))
        packet, arm = packets[i], exercises[i]
        lines.extend([f'## {r["program"]} · {r["state"]}', "",
                      f'**{status.capitalize()}** · {r["cycle_as_shown"]} · {r["placement"]} · {r["duration"]}.', ""])
        cells = [("Opening", r["opens"]), ("Program deadline", r["deadline"] +
                 (" at " + r["time_et"] + " ET" if r["time_et"] else "")), ("Start", r["start"]),
                 ("Channel", r["channel"]), ("Degree", packet["degree_or_coursework"]),
                 ("Preference", packet["preference_only"]), ("Transcript", packet["transcript"]),
                 ("Letters", (packet["letter_count"] + " total. " + packet["letter_mix"])
                             if packet["letter_count"] else ""),
                 ("Other details", packet["writing_or_other"]), ("Confirm", packet["unresolved"])]
        for header, text in cells:
            if text:
                lines.append(f"- **{header}** · {text}")
        lines.extend(["", f'[Official program page]({r["source"]}) · {r["locator"]}', "",
                      f'**Private rehearsal** · [{arm["exercise"]}]({arm["source"]}) · {arm["skill"]}. '
                      + arm["challenge"], "", f'Outside the scope of the example — {arm["cannot_establish"]}.', ""])
    lines.extend(["## Administrative fellowship application service dates", "",
                  "Times are Eastern where supplied. Site-specific instructions control what must be complete. "
                  "The following records distinguish framework deadlines, application submission and later processing.", "",
                  "| Source and event | Date | Time | Scope |", "| --- | --- | --- | --- |"])
    for r in service.values():
        name = r["owner"] + " " + r["event"].replace("_", " ")
        lines.append(f'| [{name}]({r["source"]}) | {r["date"]} | {r["time_et"] or "Unspecified"} | {r["scope"]} |')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (HERE / "directory.md").write_text(render(), encoding="utf-8")
