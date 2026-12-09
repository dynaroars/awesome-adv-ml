import os
import datetime
import gzip
import html
import json
import re
import zoneinfo

from common import CSV_DIR, JSON_DIR, RAW, norm_title, read_csv, read_json, virtual_track, write_json

PRESENTATIONS = JSON_DIR / "presentations.json"
SESSIONS = JSON_DIR / "sessions.json"

ACCEPTANCE = CSV_DIR / "acceptance.csv"
ACCEPTED = CSV_DIR / "accepted.csv"


def ident(venue, year, title):
    return f"{venue}/{year}/{norm_title(title)}"


def day(text):
    return datetime.date.fromisoformat(text) if text else None


def notifications():
    out = {}
    for r in read_csv(ACCEPTANCE) if ACCEPTANCE.exists() else []:
        if r["notified"]:
            out.setdefault((r["venue"], int(r["year"])), []).append((day(r["notified"]), r["cycle"], r["source_url"]))
    return {k: sorted(v) for k, v in out.items()}


def seen_dates():
    return {ident(r["venue"], int(r["year"]), r["title"]): day(r["fetched"])
            for r in (read_csv(ACCEPTED) if ACCEPTED.exists() else []) if r.get("fetched")}


def resolve(venue, year, row, cycles, seen=None, today=None, issue=""):
    if row and row.get("accepted"):
        return {"date": day(row["accepted"]), "approx": False, "cycle": "", "source": row.get("accepted_source", "")}
    if not cycles:
        return None
    named = [c for c in cycles if issue and c[1] and c[1].lower() == issue.lower()]
    if named:
        d, cycle, src = named[0]
        return {"date": d, "approx": False, "cycle": cycle, "source": src}
    if len(cycles) == 1:
        d, cycle, src = cycles[0]
        return {"date": d, "approx": False, "cycle": cycle, "source": src}
    limit = seen or today or datetime.date.today()
    past = [c for c in cycles if c[0] <= limit] or cycles[:1]
    d, cycle, src = past[-1]
    return {"date": d, "approx": True, "cycle": cycle, "source": src}


def accepted(papers, today=None):
    cyc, seen = notifications(), seen_dates()
    out = {}
    for p in papers:
        k = ident(p["venue"], p["year"], p["title"])
        w = resolve(p["venue"], p["year"], None, cyc.get((p["venue"], p["year"])), seen.get(k), today, p.get("issue", ""))
        out[p["key"]] = w["date"].isoformat() if w else ""
    return out


def sched(v, y):
    f = RAW / "virtual" / f"{v}-{y}.json.gz"
    return json.loads(gzip.open(f).read()).get("results", []) if f.exists() else []


def kind(t):
    t = t.lower()
    if "oral" in t or "talk" in t or "top-5%" in t or "long presentation" in t:
        return "oral"
    if "spotlight" in t or "top-25%" in t:
        return "spotlight"
    if "highlight" in t:
        return "highlight"
    return ""


RK = {"": 0, "highlight": 1, "spotlight": 1, "oral": 2}


def presentations(papers):
    """ident -> oral / spotlight / highlight, from the conference schedules in raw/ (not in git). Every type found is
    kept in data/json/presentations.json, so a clone without raw/ builds the same pages."""
    out = {}
    for v, y in {(p["venue"], p["year"]) for p in papers}:
        for r in sched(v, y):
            if not r.get("name"):
                continue
            x = "" if (v, y) == ("icml", 2021) and kind(r.get("decision") or "") == "spotlight" else kind(r.get("decision") or "")
            e = f"{r.get('event_type') or ''} {r.get('eventtype') or ''}".lower()
            if "oral" in e:
                x = "oral"
            elif v == "eccv" and r.get("eventtype") == "Spotlight" and not x:
                x = "spotlight"
            k = ident(v, y, r["name"])
            if RK[x] > RK[out.get(k, "")]:
                out[k] = x
    for y in sorted({p["year"] for p in papers if p["venue"] == "cvpr"}):
        for k, x in cvpr_pres(y).items():
            if RK[x] > RK[out.get(k, "")]:
                out[k] = x
    kept = read_json(PRESENTATIONS, {})
    for k, x in kept.items():
        if RK[x] > RK[out.get(k, "")]:
            out[k] = x
    found = {k: x for k, x in sorted(out.items()) if x}
    if found != kept:
        tmp = PRESENTATIONS.with_suffix(f".{os.getpid()}.tmp")
        write_json(tmp, found)
        os.replace(tmp, PRESENTATIONS)
    return out


def cvpr_pres(y):
    rd = lambda k: gzip.open(f).read().decode("utf-8", "replace") if (f := RAW / f"cvpr/{k}-{y}.html.gz").exists() else ""
    t = lambda s: html.unescape(re.sub(r"<[^>]+>|\s+", " ", s)).strip()
    out = {}
    for r in rd("accepted").split("<tr>"):
        m = re.search(r"<strong>(.*?)</strong>", r, re.S)
        if m and 'title="Highlight"' in r:
            out[ident("cvpr", y, t(m.group(1)))] = "highlight"
    for k, x in (("highlights", "highlight"), ("orals", "oral")):
        for m in re.finditer(rf'href="/virtual/{y}/(?:poster|oral)/\d+">([^<]+)<', rd(k)):
            out[ident("cvpr", y, t(m.group(1)))] = x
    return out


# Where and when (the maintainer's request of 2026-12-04, as in awesome-nnv's digest): city, room, poster number and
# session time in the city's local time, for the papers of conferences not over yet. The feeds write times at US
# Pacific; multi-site years name the city at the start of the session name.
CITY = {"Sydney": ("AU", "Australia/Sydney"), "Atlanta": ("US", "America/New_York"), "Paris": ("FR", "Europe/Paris"),
        "San Diego": ("US", "America/Los_Angeles"), "Mexico City": ("MX", "America/Mexico_City"), "Kigali": ("RW", "Africa/Kigali"),
        "Vienna": ("AT", "Europe/Vienna"), "Singapore": ("SG", "Asia/Singapore"), "Rio de Janeiro": ("BR", "America/Sao_Paulo"),
        "Baltimore": ("US", "America/New_York"), "Honolulu": ("US", "Pacific/Honolulu"), "Vancouver": ("CA", "America/Vancouver"),
        "Seoul": ("KR", "Asia/Seoul"), "New Orleans": ("US", "America/Chicago"), "Seattle": ("US", "America/Los_Angeles"),
        "Nashville": ("US", "America/Chicago"), "Denver": ("US", "America/Denver"), "Milan": ("IT", "Europe/Rome"),
        "Malmö": ("SE", "Europe/Stockholm"), "Virtual": ("", "UTC")}
HOST = {("iclr", 2023): "Kigali", ("iclr", 2024): "Vienna", ("iclr", 2025): "Singapore", ("iclr", 2026): "Rio de Janeiro",
        ("icml", 2022): "Baltimore", ("icml", 2023): "Honolulu", ("icml", 2024): "Vienna", ("icml", 2025): "Vancouver",
        ("icml", 2026): "Seoul", ("neurips", 2022): "New Orleans", ("neurips", 2023): "New Orleans",
        ("neurips", 2024): "Vancouver", ("neurips", 2025): "San Diego", ("cvpr", 2023): "Vancouver", ("cvpr", 2024): "Seattle",
        ("cvpr", 2025): "Nashville", ("cvpr", 2026): "Denver", ("iccv", 2023): "Paris", ("iccv", 2025): "Honolulu",
        ("eccv", 2024): "Milan", ("eccv", 2026): "Malmö"}
EV = {"Poster": "Poster", "Oral": "Oral", "Spotlight": "Spotlight talk"}


def sites(venue, year, now):
    """ident -> sessions of a venue-year, or None when it has no schedule or is over (its last session ended before now)."""
    al = sched(venue, year)
    hs = sum(1 for r in al if r.get("sourceurl")) > len(al) / 2
    rs = [r for r in al if r.get("eventtype") in EV and r.get("starttime") and r.get("name")
          and virtual_track(r["name"], r.get("sourceurl"), r.get("event_type"), hs) == "main"]
    if not rs or max(datetime.datetime.fromisoformat(r.get("endtime") or r["starttime"]) for r in rs) < now:
        return None
    dc = HOST.get((venue, year), "Virtual")
    cy = lambda r: next((c for c in CITY if (r.get("session") or "").startswith(c + " ")), "")  # noqa: E731
    room = {r["room_name"]: cy(r) for r in rs if cy(r) and r.get("room_name")}
    by = {}
    for r in rs:
        by.setdefault(ident(venue, year, r["name"]), {})[r["id"]] = r
    out = {}
    for k, v in by.items():
        home = next((cy(r) for r in v.values() if cy(r)), "") or dc
        w = []
        for r in sorted(v.values(), key=lambda r: (r["eventtype"] != "Poster", r["starttime"])):
            c = cy(r) or room.get(r.get("room_name")) or home
            z = zoneinfo.ZoneInfo(CITY[c][1])
            a = datetime.datetime.fromisoformat(r["starttime"]).astimezone(z)
            b = datetime.datetime.fromisoformat(r["endtime"]).astimezone(z) if r.get("endtime") else None
            w.append({"at": a.astimezone(datetime.timezone.utc).isoformat(), "city": c, "flag": CITY[c][0], "kind": EV[r["eventtype"]],
                      "pos": re.sub(r"#\s+", "#", re.sub(r"^Poster\s*", "", r.get("poster_position") or "")),
                      "room": re.sub(r"\s+-\s+", "–", re.sub(r"\s+", " ", r.get("room_name") or "")).strip(),
                      "when": a.strftime("%a %-d %b, %H:%M") + (b.strftime("–%H:%M") if b else ""),
                      "zone": f"{c} time" if CITY[c][0] else "UTC"})
        out[k] = w
    return out


def sessions(papers, now=None):
    """ident -> where and when, for papers of conferences not over yet. What the schedules in raw/ give for every attack
    paper in topics.csv is kept in data/json/sessions.json (per venue-year), so every variant writes the same file and a
    clone without raw/ builds the same pages."""
    from common import TOPICS
    now = now or datetime.datetime.now(datetime.timezone.utc)
    attack = {ident(r["venue"], int(r["year"]), r["title"]) for r in read_csv(TOPICS) if r["decision"] == "yes"}
    kept, found = read_json(SESSIONS, {}), {}
    for v, y in sorted({(p["venue"], p["year"]) for p in papers}):
        vy = f"{v}/{y}"
        s = sites(v, y, now)
        if s is None and vy in kept and not sched(v, y):
            s = kept[vy] if max(e["at"] for w in kept[vy].values() for e in w) >= now.isoformat()[:10] else None
        if s:
            found[vy] = {k: w for k, w in sorted(s.items()) if k in attack}
    if found != kept:
        tmp = SESSIONS.with_suffix(f".{os.getpid()}.tmp")
        write_json(tmp, found)
        os.replace(tmp, SESSIONS)
    return {k: w for s in found.values() for k, w in s.items()}
