import argparse
import collections
import datetime
import json
import math
import re
import shutil
import sys

import charts
import dates
import graph
from common import (AREA_KEYS, AREA_NAME, AREAS, CANDIDATES, COUNTRY_NAME, CSV_DIR, FIELD_OF, FIELDS, FIRST_YEAR_OF,
                    FORMAL_OF, FRONTEND, GROUP_PAGES, GROUPS_CSV, HIDDEN, JSON_DIR, LABEL_MIN, LAST_YEAR, PAGE_FIRST,
                    PEOPLE_JSON, RESEARCHER_PAGES, RESEARCHR_COVERAGE, ROBOTICS_COVERAGE, ROSTER, SCORED_FIELDS,
                    TOPIC_AREA, TOPIC_LIST, TOPIC_NAME, TOPICS, TRACK_MIN, TRACKED_CSV, VENUE_KEYS, VENUE_NAME, VENUES,
                    VIRTUAL_COVERAGE, WORK, YEARS, assign_ids, conference_month, country_of, dblp_name, display_title,
                    held, load_attack_data, norm_name, read_csv, read_json, shares_coauthor, slugify, split_list,
                    write_json)

CONTENT = FRONTEND / "generated"
DATA = FRONTEND / "data"
SEL = list(AREA_KEYS)
GROUP = {}
TOPICS_SEL = list(TOPIC_LIST)
FIELD_NAME = {f["key"]: f["name"] for f in FIELDS}
HUES = 8
SHAPES = ["circle", "square", "diamond", "triangle"]
ALIASES = set()
APPROVED_PHOTOS = None


def is_formal(p):
    f = FORMAL_OF[p["area"]]
    return p["topic"] == f or f in p["tags"]


def assign_marks(out, groups, papers):
    labelled = [g for g in out if len(g["members"]) >= LABEL_MIN or groups[g["slug"]].get("legend") == "yes"]
    labelled.sort(key=lambda g: (-len(g["members"]), -g["score"], g["name"]))
    members = {g["slug"]: {m["slug"] for m in g["members"]} for g in labelled}
    shared = collections.Counter()
    for p in papers:
        present = [s for s, ms in members.items() if ms & set(p["slugs"])]
        for a in present:
            for b in present:
                if a != b:
                    shared[(a, b)] += 1
    by_hue, marks = collections.defaultdict(list), {}
    for k, g in enumerate(labelled):
        shape = SHAPES[min(k // HUES, len(SHAPES) - 1)]
        taken = {hue for hue, sh in marks.values() if sh == shape}
        free = [h for h in range(1, HUES + 1) if h not in taken] or list(range(1, HUES + 1))
        hue = min(free, key=lambda h: (sum(shared[(g["slug"], o)] for o in by_hue[h]), h))
        by_hue[hue].append(g["slug"])
        marks[g["slug"]] = (hue, shape)
    order = {g["slug"]: k for k, g in enumerate(labelled)}
    for g in out:
        g["color"] = g["slug"] if g["slug"] in marks else "other"
        g["hue"], g["shape"] = marks.get(g["slug"], (0, "circle"))
        g["filled"] = len(g["members"]) >= LABEL_MIN
        g["legend_order"] = order.get(g["slug"])


def warn(warnings, text):
    warnings.append(text)
    print(f"warning: {text}", file=sys.stderr)


def load_topics(warnings):
    out = {}
    for r in read_csv(TOPICS):
        if r["decision"] != "yes":
            continue
        if r["area"] not in AREA_KEYS:
            warn(warnings, f"topics.csv: {r['key']} has no valid area ({r['area']!r})")
            continue
        if TOPIC_AREA.get(r["topic"]) != r["area"]:
            warn(warnings, f"topics.csv: {r['key']} has no valid {r['area']} topic ({r['topic']!r})")
            continue
        tags = []
        for t in split_list(r["tags"]):
            t = FORMAL_OF[r["area"]] if t == "formal" else t
            if TOPIC_AREA.get(t) != r["area"]:
                warn(warnings, f"topics.csv: {r['key']} has a tag {t!r} that is not a {r['area']} topic")
            elif t != r["topic"] and t not in tags:
                tags.append(t)
        out[r["key"]] = {"area": r["area"], "topic": r["topic"], "tags": tags}
    return out


def paper_url(p):
    return f"https://doi.org/{p['doi']}" if p.get("doi") else f"https://dblp.org/rec/{p['key']}"


def load_people(warnings, shared):
    dblp = read_json(PEOPLE_JSON, {})
    groups = {g["slug"]: {**g, "name": re.sub(r"\s*\([^()]*\)$", "", g["name"])} for g in read_csv(GROUPS_CSV)}
    people, by_pid, by_name = [], {}, {}
    ALIASES.clear()
    for r in read_csv(ROSTER):
        if r["approved"] != "yes":
            continue
        if r["group"] not in groups:
            warn(warnings, f"roster.csv: {r['slug']} is in an unknown group {r['group']!r}")
        pids = split_list(r["dblp_pids"])
        if not pids:
            warn(warnings, f"roster.csv: {r['slug']} has no DBLP pid")
        for pid in pids:
            by_pid[pid] = r["slug"]
        for name in [r["name"], *(dblp_name(dblp.get(pid, {}).get("name", "")) for pid in pids)]:
            n = norm_name(name)
            if n and len(shared.get(n, set()) - set(pids)) == 0:
                by_name[n] = r["slug"]
        for name in split_list(r["aliases"]):
            by_name[norm_name(name)] = r["slug"]
            ALIASES.add(norm_name(name))
        people.append(r)
    return people, groups, by_pid, by_name, dblp


def match_papers(raw_papers, topics, by_pid, by_name, co, cites, ax):
    pids = collections.defaultdict(list)
    for k, v in by_pid.items():
        pids[v].append(k)
    out = []
    for p in raw_papers:
        t = topics.get(p["key"])
        if not t:
            continue
        authors = []
        for a in p["authors"]:
            slug = by_pid.get(a["pid"]) if a.get("pid") else by_name.get(norm_name(a["name"]))
            if slug and not a.get("pid") and norm_name(a["name"]) not in ALIASES and not shares_coauthor(pids[slug], p, a, co):
                slug = None
            authors.append({"name": a["name"], "slug": slug or "", "inst": a.get("inst") or []})
        out.append({**p, **t, "authors": authors, "url": p.get("url") or paper_url(p),
                    "citations": cites[p["key"]]["citations"] if p["key"] in cites else None,
                    "arxiv": cites.get(p["key"], {}).get("arxiv", "") or ax.get(p["key"], ""),
                    "by_name": [a["slug"] for a, src in zip(authors, p["authors"]) if a["slug"] and not src.get("pid")],
                    "source": p.get("source", "dblp.org"),
                    "slugs": list(dict.fromkeys(a["slug"] for a in authors if a["slug"]))})
    assign_ids(out)
    for p in out:
        p["date"] = conference_month(p["venue"], p["year"])
    out.sort(key=lambda p: p["title"].lower())
    out.sort(key=lambda p: (p["date"], -VENUE_KEYS.index(p["venue"])), reverse=True)
    return out


def counts(papers):
    return {"papers": len(papers), "citations": sum(p["citations"] or 0 for p in papers),
            "venues": {v: n for v, n in collections.Counter(p["venue"] for p in papers).items()},
            "fields": {f["key"]: sum(1 for p in papers if FIELD_OF[p["venue"]] == f["key"]) for f in FIELDS},
            "areas": {a: sum(1 for p in papers if p["area"] == a) for a in SEL},
            "topics": {t["key"]: sum(1 for p in papers if p["topic"] == t["key"]) for t in TOPICS_SEL},
            "formal": sum(1 for p in papers if is_formal(p)),
            "formal_of": {a: {"n": sum(1 for p in papers if p["area"] == a and is_formal(p)),
                              "primary": sum(1 for p in papers if p["area"] == a and p["topic"] == FORMAL_OF[a]),
                              "cites": sum(p["citations"] or 0 for p in papers if p["area"] == a and is_formal(p))} for a in SEL},
            "years": {str(y): sum(1 for p in papers if p["year"] == y) for y in YEARS}}


def share(p):
    return 1 / max(len(p["authors"]), 1)


def score_fields(papers, members):
    out = {f: 0.0 for f in SCORED_FIELDS}
    for p in papers:
        f = FIELD_OF[p["venue"]]
        if f in out:
            out[f] += share(p) * sum(1 for s in p["slugs"] if s in members)
    return {f: round(v, 3) for f, v in out.items()}


def geomean(values):
    return round(math.prod(v + 1 for v in values) ** (1 / len(values)), 3)


def paper_entry(p, names):
    return {"id": p["id"], "key": p["key"], "date": p["date"], "venue": p["venue"], "venue_name": VENUE_NAME[p["venue"]], "year": p["year"],
            "field": FIELD_OF[p["venue"]], "title": display_title(p["title"]), "url": p["url"], "citations": p["citations"],
            "arxiv": p["arxiv"], "source": p["source"], "unofficial": bool(p.get("unofficial")), "issue": p.get("issue", ""),
            "area": p["area"], "area_name": AREA_NAME[p["area"]],
            "topic": p["topic"], "topic_name": TOPIC_NAME[p["topic"]], "tags": [{"key": t, "name": TOPIC_NAME[t]} for t in p["tags"]],
            "authors": [{"name": names.get(a["slug"], a["name"]), "slug": a["slug"], "group": GROUP.get(a["slug"], "")} for a in p["authors"]], "pres": p.get("pres", ""),
            "where": [{k: w[k] for k in ("at", "city", "flag", "kind", "pos", "room", "when", "zone")} for w in p.get("where", [])]}


def aw(ps):
    c = collections.Counter(p.get("pres", "") for p in ps)
    return {"oral": c["oral"], "spotlight": c["spotlight"], "highlight": c["highlight"],
            "awards": c["oral"] + c["spotlight"] + c["highlight"]}


def aw_rank(xs):
    ky = lambda x: (x["awards"], x["oral"], x["spotlight"], x["highlight"])
    ys = [x for x in xs if x["awards"]]
    for k, x in enumerate(sorted(xs, key=lambda x: tuple(-v for v in ky(x)) + (x["name"],))):
        x["award_rank"] = k
        x["award_place"] = 1 + sum(1 for y in ys if ky(y) > ky(x)) if x["awards"] else 0
        x["award_tied"] = sum(1 for y in ys if ky(y) == ky(x)) > 1 if x["awards"] else False
        x["award_of"] = len(ys)


def institution(r, info, prof=None, site=None, signed=""):
    prof = prof or {}
    dblp = info.get("primary", "") or signed
    fallback = prof.get("institution") or (site or {}).get("institution") or dblp
    local = r["institution"] or fallback
    local_short = r["institution_short"] or local.split(",")[0]
    if "current post" in r["to_confirm"] or not r["institution"]:
        public, public_short = fallback, fallback.split(",")[0]
    else:
        public, public_short = r["institution"], r["institution_short"] or r["institution"]

    def country(name):
        if country_of(name) and re.search(r"universit|college|institut|school|academy|polytechn|école|ecole", name, re.I):
            return country_of(name)
        if prof.get("institution") and name == prof["institution"] and prof.get("country"):
            return prof["country"]
        return country_of(name) or prof.get("country", "") or country_of(dblp) or next(
            (c for c in map(country_of, info.get("affiliations", [])) if c), "")

    return {"institution": public, "institution_short": public_short,
            "institution_local": local, "institution_local_short": local_short,
            "country": country(public), "country_local": country(local)}


def build_researchers(people, groups, papers, dblp_people):
    by_slug = collections.defaultdict(list)
    for p in papers:
        for s in p["slugs"]:
            by_slug[s].append(p)
    names = {r["slug"]: r["name"] for r in people}
    links = read_json(JSON_DIR / "profiles.json", {})
    printed = read_json(JSON_DIR / "site_affiliations.json", {})
    out = []
    for r in people:
        mine = by_slug.get(r["slug"], [])
        sf = score_fields(mine, {r["slug"]})
        co = collections.Counter(s for p in mine for s in p["slugs"] if s != r["slug"])
        g = groups.get(r["group"], {})
        pids = split_list(r["dblp_pids"])
        info = dblp_people.get(pids[0], {}) if pids else {}
        signed = next((a["inst"][0] for p in sorted(mine, key=lambda p: p["date"], reverse=True)
                       for a in p["authors"] if a["slug"] == r["slug"] and a.get("inst")), "")
        out.append({
            "slug": r["slug"], "name": r["name"], "group": r["group"], "group_name": g.get("name", r["group"]),
            "role": r["role"], **institution(r, info, links.get(r["slug"]), printed.get(r["slug"]), signed),
            "homepage": r["homepage"] or info.get("homepage", "") or links.get(r["slug"], {}).get("homepage", ""),
            "orcid": info.get("orcid", ""),
            "openreview": links.get(r["slug"], {}).get("openreview", ""), "scholar": links.get(r["slug"], {}).get("scholar", ""),
            "photo": photo_of(r["slug"]),
            "dblp": [f"https://dblp.org/pid/{p}.html" for p in pids], "to_confirm": r["to_confirm"],
            **counts(mine), "score_fields": sf, "score": round(sum(sf.values()), 3),
            "first_author": sum(1 for p in mine if p["authors"] and p["authors"][0]["slug"] == r["slug"]),
            "last_author": sum(1 for p in mine if len(p["authors"]) > 1 and p["authors"][-1]["slug"] == r["slug"]),
            "formal_last": {a: sum(1 for p in mine if len(p["authors"]) > 1 and p["authors"][-1]["slug"] == r["slug"]
                                   and p["area"] == a and is_formal(p)) for a in SEL},
            "coauthors": [{"slug": s, "name": names[s], "papers": n} for s, n in co.most_common()],
            "_mine": mine,
        })
    inherit_institutions(out)
    for r in out:
        recent = [p for p in by_slug.get(r["slug"], []) if p["recent"]]
        r["recent_papers"] = len(recent)
        r["recent_score"] = round(sum(score_fields(recent, {r["slug"]}).values()), 3)
        f = [p for p in by_slug.get(r["slug"], []) if p["five"]]
        r["five_papers"] = len(f)
        r["five_score"] = round(sum(score_fields(f, {r["slug"]}).values()), 3)
        r.update(aw(by_slug.get(r["slug"], [])))
    aw_rank(out)
    for k, r in enumerate(sorted(out, key=lambda r: (-r["recent_papers"], -r["recent_score"], -r["score"],
                                                    -r["papers"], r["name"]))):
        r["recent_rank"] = k
    for k, r in enumerate(sorted(out, key=lambda r: (-r["recent_papers"], -r["recent_score"], -r["papers"], -r["score"],
                                                    -(r.get("citations") or 0), r["name"]))):
        r["member_rank"] = k
    for r in out:
        r["institution_name"] = institution_name(r["institution"])
        r["institution_local_name"] = institution_name(r["institution_local"])
        r["group_label"] = group_label(r["group_name"], r["institution"], r["institution_short"])
        r["group_label_local"] = group_label(r["group_name"], r["institution_local"], r["institution_local_short"])
    out.sort(key=lambda r: (-r["score"], -r["papers"], r["name"]))
    return out, names


SHORT_NAMES = {"UMD": r"maryland", "UIUC": r"illinois at urbana|illinois urbana|urbana-champaign|\buiuc\b|siebel school", "TUM": r"technical university of munich|"
               r"technische universität münchen", "CMU": r"carnegie mellon", "MIT": r"massachusetts institute of technology",
               "SMU": r"singapore management", "UCSD": r"san diego", "SFU": r"simon fraser", "USC": r"southern california",
               "WashU": r"washington university", "JHU": r"johns hopkins|whiting school", "UCI": r"irvine", "UT Austin": r"texas at austin",
               "Penn": r"university of pennsylvania", "Penn State": r"pennsylvania state|penn state",
               "UW-Madison": r"wisconsin", "ISTA": r"institute of science and technology austria|ist austria",
               "CMU/NASA": r"carnegie mellon|nasa", "Imperial": r"imperial college", "Tübingen": r"tübingen|tuebingen"}


def group_label(name, *institutions):
    m = re.match(r"^(.*\S)\s*\(([^()]+)\)$", name)
    if not m:
        return name
    short = m.group(2)
    for inst in institutions:
        if not inst:
            continue
        if short.lower() in inst.lower() or (short in SHORT_NAMES and re.search(SHORT_NAMES[short], inst, re.I)):
            return m.group(1)
    return name


FULL_NAMES = {"Technische Universität München": "Technical University of Munich",
              "Institute of Software": "Institute of Software, Chinese Academy of Sciences",
              "Universität Köln": "University of Cologne", "Technische Universität Dortmund": "TU Dortmund University",
              "Universität Konstanz": "University of Konstanz", "Universität St. Gallen": "University of St. Gallen",
              "Università degli Studi di Verona": "University of Verona", "nanjing university": "Nanjing University",
              "saarland university": "Saarland University", "university Jean Jaurès": "University of Toulouse Jean Jaurès",
              "Rheinland-Pfälzische Technische Universität": "RPTU Kaiserslautern-Landau",
              "UIUC": "University of Illinois Urbana-Champaign", "UMD": "University of Maryland",
              "CMU": "Carnegie Mellon University", "MIT": "Massachusetts Institute of Technology",
              "UCSB": "University of California, Santa Barbara", "UCLA": "University of California, Los Angeles",
              "UC Berkeley": "University of California, Berkeley", "UCSD": "University of California San Diego",
              "UT Austin": "University of Texas at Austin", "UW Madison": "University of Wisconsin–Madison",
              "NYU": "New York University", "LSE": "London School of Economics and Political Science",
              "KAIST": "Korea Advanced Institute of Science and Technology", "Oxford": "University of Oxford",
              "EPFL": "École Polytechnique Fédérale de Lausanne", "TU Delft": "Delft University of Technology",
              "TU Wien": "Vienna University of Technology", "IST Austria": "Institute of Science and Technology Austria",
              "ISTA": "Institute of Science and Technology Austria", "Technion": "Technion – Israel Institute of Technology",
              "CISPA": "CISPA Helmholtz Center for Information Security", "DeepMind": "Google DeepMind",
              "Deepmind": "Google DeepMind", "ANITI": "Artificial and Natural Intelligence Toulouse Institute",
              "IRIT": "Institut de Recherche en Informatique de Toulouse",
              "LAAS-CNRS": "Laboratoire d'Analyse et d'Architecture des Systèmes (CNRS)",
              "LAAS / CNRS": "Laboratoire d'Analyse et d'Architecture des Systèmes (CNRS)",
              "ETHZ - ETH Zurich": "ETH Zurich", "CNRS": "French National Centre for Scientific Research", "VMWare": "VMware", "GMU": "George Mason University",
              "ECNU": "East China Normal University", "SMU": "Singapore Management University",
              "TUM": "Technical University of Munich", "JHU": "Johns Hopkins University", "HUJI": "Hebrew University of Jerusalem",
              "USC": "University of Southern California", "SFU": "Simon Fraser University", "NUS": "National University of Singapore",
              "PKU": "Peking University", "UCI": "University of California, Irvine", "WashU": "Washington University in St. Louis",
              "Siebel School of Computing and Data Science": "University of Illinois Urbana-Champaign",
              "Whiting School of Engineering": "Johns Hopkins University",
              "Software Engineering Institute": "Software Engineering Institute, Carnegie Mellon University",
              "Tsinghua Univiersity": "Tsinghua University", "university Paul Sabatier": "Université Paul Sabatier",
              "Karlsruhe Institute of Technologie": "Karlsruhe Institute of Technology",
              "CISPA Helmholtz Center for Infomation Security": "CISPA Helmholtz Center for Information Security",
              "CISPA Helmholtz Center": "CISPA Helmholtz Center for Information Security",
              "Technical University Munich": "Technical University of Munich", "Universität Kassel": "University of Kassel",
              "University of Tuebingen": "University of Tübingen", "University of Wisconsin-Madison": "University of Wisconsin–Madison",
              "MPI for Informatics": "Max Planck Institute for Informatics",
              "Lawrence Livermore National Lab": "Lawrence Livermore National Laboratory",
              "University of Illinois Urbana Champaign": "University of Illinois Urbana-Champaign",
              "University of Illinois at Urbana-Champaign": "University of Illinois Urbana-Champaign",
              "University of California Berkeley": "University of California, Berkeley",
              "Singapore Management University (SMU)": "Singapore Management University",
              "The Chinese University of Hong Kong": "Chinese University of Hong Kong",
              "Technische Universität Wien": "Vienna University of Technology",
              "University of Illinois, Urbana Champaign": "University of Illinois Urbana-Champaign",
              "University of Illinois, Urbana-Champaign": "University of Illinois Urbana-Champaign",
              "University of Wisconsin, Madison": "University of Wisconsin–Madison",
              "Washington University, Saint Louis": "Washington University in St. Louis",
              "Washington University, St. Louis": "Washington University in St. Louis",
              "University of Maryland College Park": "University of Maryland, College Park",
              "The University of Melbourne": "University of Melbourne", "The Hebrew University of Jerusalem":
              "Hebrew University of Jerusalem", "The Pennsylvania State University": "Pennsylvania State University"}
CAMPUS = {"University of California", "University of Illinois", "University of Wisconsin", "University of Texas",
          "University of Massachusetts", "Washington University", "University of Colorado"}
UNIT = re.compile(r"^(?:the\s+)?(?:department|dept\.?|school of|faculty|division|chair|group|laboratory for|lab of)\b", re.I)
ORG = re.compile(r"universit|institut|college|eth\b|epfl|technion|kaist|cnrs|inria|deepmind|google|microsoft|ibm|"
                 r"amazon|nvidia|meta|research|center|centre|laborator|academy|school of economics", re.I)


def institution_name(full):
    parts = [p.strip(' "\'“”') for p in (full or "").split(",") if p.strip(' "\'“”')]
    parts = list(dict.fromkeys(parts))
    if not parts:
        return ""
    keep = [p for p in parts if not UNIT.match(p)] or parts
    i = next((k for k, p in enumerate(keep) if ORG.search(p)), 0)
    name = keep[i]
    after = keep[i + 1] if i + 1 < len(keep) else ""
    if name in CAMPUS and after and len(after) > 3 and not country_of(after) == after:
        name = f"{name}, {after}" if not re.fullmatch(r"[A-Z]{2}|USA|United States", after) else name
    elif re.match(r"institute of|state key lab", name, re.I) and "universit" not in name.lower() and ORG.search(after):
        name = f"{name}, {after}"
    elif name == "University of London" and i > 0:
        name = f"{keep[i - 1]}, {name}"
    name = re.sub(r"\bUniv\.\s*", "University ", name)
    name = re.sub(r"\s+\([A-Za-z][A-Za-z&.-]{1,11}\)$", "", name)
    return FULL_NAMES.get(name, name)


def inherit_institutions(researchers):
    by_slug = {r["slug"]: r for r in researchers}
    for r in researchers:
        for public, short, country in (("institution", "institution_short", "country"),
                                       ("institution_local", "institution_local_short", "country_local")):
            if r[public]:
                continue
            options = [(by_slug[c["slug"]], c["papers"]) for c in r["coauthors"]
                       if c["slug"] in by_slug and by_slug[c["slug"]][public]]
            if not options:
                continue
            boss, _ = max(options, key=lambda o: (o[0]["group"] == r["group"], o[1], o[0]["last_author"]))
            r.update({public: boss[public], short: boss[short], country: boss[country]})
            r[f"{public}_via"] = boss["name"]


def photo_of(slug):
    global APPROVED_PHOTOS
    if APPROVED_PHOTOS is None:
        APPROVED_PHOTOS = {r["key"] for r in read_csv(CSV_DIR / "images.csv") if r["kind"] == "person"}
    f = FRONTEND / "static" / "img" / "people" / f"{slug}.jpg"
    return f"img/people/{slug}.jpg" if slug in APPROVED_PHOTOS and f.exists() else ""


def logo_of(slug):
    for ext in ("svg", "png", "jpg"):
        if (FRONTEND / "static" / "img" / "groups" / f"{slug}.{ext}").exists():
            return f"img/groups/{slug}.{ext}"
    return ""


RECENT_YEAR = LAST_YEAR
_T = datetime.date.today()
RECENT_FROM = f"{_T.year - 1}-{_T.month:02d}-01"
FIVE_FROM = f"{_T.year - 5}-{_T.month:02d}-01"


def group_home(g, members):
    named = [r for r in members if r["institution_name"]]
    if g.get("institution"):
        hit = next((r for r in named if r["institution_name"] == g["institution"]), None)
        return g["institution"], hit["country"] if hit else country_of(g["institution"])
    for r in named:
        if group_label(g["name"], r["institution_name"], r["institution"]) != g["name"]:
            return r["institution_name"], r["country"]
    live = [r for r in named if r.get("recent_papers")] or named
    count = collections.Counter(r["institution_name"] for r in live)
    best = max(live, key=lambda r: count[r["institution_name"]], default=None)
    return (best["institution_name"], best["country"]) if best else ("", "")


def build_groups(groups, researchers, papers, names):
    out = []
    for slug, g in groups.items():
        members = [r for r in researchers if r["group"] == slug]
        ids = {r["slug"] for r in members}
        mine = [p for p in papers if ids & set(p["slugs"])]
        sf = score_fields(mine, ids)
        where = collections.Counter(r["country"] for r in members if r["country"]).most_common(1)
        home, home_country = group_home(g, members)
        country = home_country or (where[0][0] if where else "")
        recent = [p for p in mine if p["recent"]]
        sf_recent = score_fields(recent, ids)
        f = [p for p in mine if p["five"]]
        out.append({"recent_score": geomean(sf_recent.values()), "recent_papers": len(recent),
                    "five_score": geomean(score_fields(f, ids).values()), "five_papers": len(f),
                    "recent_score_fields": sf_recent, **aw(mine),
                    "country": country, "country_name": COUNTRY_NAME.get(country, country),
                    "institution": home, "institution_country": home_country,
                    "label": group_label(g["name"], home),
                    "slug": slug, "name": g["name"], "tools": split_list(g["tools"]), "url": g["url"],
                    "description": g["description"],
                    "topic": g.get("topic", ""), "topic_source": g.get("topic_source", ""),
                    "members": [{"slug": r["slug"], "name": r["name"], "institution_short": r["institution_short"],
                                 "papers": r["papers"], "score": r["score"]} for r in members],
                    "institutions": list(dict.fromkeys(r["institution_name"] for r in members if r["institution_name"])),
                    **counts(mine), "score_fields": sf, "score": geomean(sf.values()),
                    "logo": logo_of(slug), "_mine": mine})
    out = [g for g in out if g["members"]]
    aw_rank(out)
    out.sort(key=lambda g: (-g["recent_papers"], -g["recent_score"], -g["score"], -g["papers"], g["name"]))
    assign_marks(out, groups, papers)
    return out


LEADING_MIN = 2


def top(items, key, n=10):
    ranked = [i for i in sorted(items, key=lambda i: (-key(i), -i["score"], i["name"])) if key(i) >= LEADING_MIN]
    cut = key(ranked[n - 1]) if len(ranked) >= n else 0
    return [i for k, i in enumerate(ranked) if k < n or (key(i) == cut and cut > LEADING_MIN)]


def group_pie(a, mine, groups):
    lead = formal_top(groups, a["area"], 8) if a["key"] in FORMAL_OF.values() else top(groups, topic_count(a["key"]))
    ids = {g["slug"]: {m["slug"] for m in g["members"]} for g in lead}
    rest = sum(1 for p in mine if not any(ids[g["slug"]] & set(p["slugs"]) for g in lead))
    rows = [(f"g{k}", g["name"], sum(1 for p in mine if ids[g["slug"]] & set(p["slugs"])), f"../../groups/{g['slug']}/") for k, g in enumerate(lead)]
    return charts.pie(f"{a['name']}: attack papers of the leading groups", rows + [("rest", "Other groups", rest, "../")], r=140)


def topic_count(t):
    return (lambda x: x["formal_of"][TOPIC_AREA[t]]["n"]) if t in FORMAL_OF.values() else (lambda x: x["topics"][t])


def formal_top(items, area, n=30):
    f = lambda i: i["formal_of"][area]
    ky = lambda i: (-f(i)["primary"], -f(i)["n"], -i.get("formal_last", {}).get(area, 0), -f(i)["cites"], i["name"])
    return sorted((i for i in items if f(i)["n"]), key=ky)[:n]


def build_topics(papers, researchers, groups, names, p_ix):
    out = []
    for a in TOPICS_SEL:
        formal = a["key"] in FORMAL_OF.values()
        n = topic_count(a["key"])
        mine = [p for p in papers if p["topic"] == a["key"]]
        tagged = [p for p in papers if a["key"] in p["tags"]]
        pick = (lambda xs: formal_top(xs, a["area"])) if formal else (lambda xs: top(xs, n))
        out.append({**a, "area_name": AREA_NAME[a["area"]], **counts(mine), "tagged": len(tagged), "total": len(mine) + len(tagged),
                    "chart": year_chart(f"{a['name']}: attack papers per year by field", mine + tagged, 342),
                    "tracked": sum(1 for p in mine if p["slugs"]),
                    "researchers": [{"slug": r["slug"], "name": r["name"], "papers": n(r),
                                     "group": r["group"], "group_name": r["group_name"]} for r in pick(researchers)],
                    "group_pie": group_pie(a, mine + tagged if formal else mine, groups),
                    "groups": [{"slug": g["slug"], "name": g["name"], "papers": n(g)} for g in pick(groups)],
                    "paper_idx": [p_ix[p["key"]] for p in mine + tagged]})
    return out


def build_venues(papers, researchers, coverage, names, p_ix):
    out = []
    for v in VENUES:
        mine = [p for p in papers if p["venue"] == v["key"]]
        cov = coverage.get(v["key"], {})
        totals = {str(y): cov.get(str(y), {}).get("papers", 0) for y in YEARS}
        out.append({"key": v["key"], "name": v["name"], "full_name": v["full_name"], "field": FIELD_OF[v["key"]],
                    "field_name": FIELD_NAME[FIELD_OF[v["key"]]], **counts(mine), "all_years": totals,
                    "all_papers": sum(totals.values()),
                    "share": round(100 * len(mine) / max(sum(totals.values()), 1), 2),
                    "missing": [y for y in YEARS if not totals[str(y)] and held(v["key"], y) and y <= LAST_YEAR],
                    "not_held": [y for y in YEARS if not held(v["key"], y)],
                    "researchers": [{"slug": r["slug"], "name": r["name"], "group": r["group"], "papers": r["venues"].get(v["key"], 0)}
                                    for r in top(researchers, lambda r: r["venues"].get(v["key"], 0))],
                    "paper_idx": [p_ix[p["key"]] for p in mine]})
    return out


SMALL = 20
PAT = {"ml": " pat-hash", "ai": " pat-stripe"}
ALL = []


def big_fields(papers):
    n = collections.Counter(FIELD_OF[p["venue"]] for p in (ALL or papers))
    big = sorted((f for f in FIELDS if n[f["key"]] >= SMALL), key=lambda f: -n[f["key"]])
    return big, [f for f in sorted(FIELDS, key=lambda f: -n[f["key"]]) if f not in big]


def field_series(papers, present_only=False):
    big, rest = big_fields(papers)
    cnt = lambda ks: [sum(1 for p in papers if p["year"] == y and FIELD_OF[p["venue"]] in ks) for y in YEARS]
    s = [(f"ar-{f['key']}{PAT.get(f['key'], '')}", f["name"], cnt({f["key"]})) for f in big]
    if rest:
        s.append(("ar-other", f"Other ({', '.join(f['name'] for f in rest)})", cnt({f["key"] for f in rest})))
    return [x for x in s if sum(x[2])] if present_only else s


def field_charts(papers, venues):
    big, rest = big_fields(papers)
    out = []
    for f in big:
        vs = sorted((v for v in venues if v["field"] == f["key"] and v["papers"]), key=lambda v: -v["papers"])
        s = [(f"vs{i}", v["name"], [v["years"].get(str(y), 0) for y in YEARS]) for i, v in enumerate(vs)]
        out.append({"key": f["key"], "name": f["full_name"], "short": f["name"], "papers": sum(v["papers"] for v in vs),
                    "chart": charts.stacked_columns(f"{f['full_name']}: attack papers per year", YEARS, s)})
    if rest:
        s = [(f"vs{i}", f["name"], [sum(1 for p in papers if p["year"] == y and FIELD_OF[p["venue"]] == f["key"])
                                    for y in YEARS]) for i, f in enumerate(rest)]
        out.append({"key": "other", "name": "Other fields", "short": ", ".join(f["name"] for f in rest),
                    "papers": sum(sum(x[2]) for x in s),
                    "chart": charts.stacked_columns("Other fields: attack papers per year", YEARS, [x for x in s if sum(x[2])])})
    return out


def year_chart(label, papers, h=180):
    return charts.stacked_columns(label, YEARS, field_series(papers), plot_h=h)


def topic_pie(name, papers, up):
    return charts.pie(f"{name}: attack papers per area", [(a, AREA_NAME[a], sum(1 for p in papers if p["area"] == a)) for a in SEL],
                      link="?areas={key}")


def topic_trends(papers):
    years = [y for y in YEARS if y <= LAST_YEAR]
    series = [(f"hue{AREA_KEYS.index(a) + 1} solid", AREA_NAME[a], [sum(1 for p in papers if p["year"] == y and p["area"] == a) for y in years], a)
              for a in SEL]
    return charts.multi_lines("attack papers per year by area", years, series)


def overview(papers):
    pie = charts.pie("attack papers per area", [(a, AREA_NAME[a], sum(1 for p in papers if p["area"] == a)) for a in SEL],
                     link="?areas={key}")
    return {"years": charts.stacked_columns("attack papers per year by field", YEARS, field_series(papers), plot_h=342),
            "topics": pie, "topic_trends": topic_trends(papers)}


def write_stubs(section, items):
    folder = CONTENT / section
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.md"):
        if not old.name.startswith("_index."):
            old.unlink()
    for key, title in items:
        stub = f"---\ntitle: {json.dumps(title, ensure_ascii=False)}\nkey: {json.dumps(key)}\n---\n"
        (folder / f"{key}.md").write_text(stub, encoding="utf-8")


def candidates(shown, hidden, count):
    rows = []
    for r in read_csv(CANDIDATES)[:400]:
        if r["status"] != "undecided" and slugify(r["name"]) in shown:
            continue
        rows.append({**r, "attack_papers": int(r["attack_papers"]), "last_author": int(r["last_author"]),
                     "first_author": int(r["first_author"]), "titles": r["titles"].split(" | ")})
    listed = {slugify(r["name"]) for r in rows}
    for r in hidden:
        if r["slug"] in listed:
            continue
        pids = split_list(r["dblp_pids"])
        rows.append({"status": f"on the roster, below {TRACK_MIN} papers", "pid": pids[0] if pids else "",
                     "name": r["name"], "group": r["group"], "attack_papers": count[r["slug"]], "last_author": 0,
                     "first_author": 0, "first_year": "", "last_year": "", "venues": "", "affiliation": r["institution"],
                     "homepage": r["homepage"], "titles": []})
    return rows


def with_pages(rows, n, extra):
    by = lambda *ks: sorted((r for r in rows if r.get("papers")), key=lambda r: tuple(-(r.get(k) or 0) for k in ks))
    keep = {r["slug"] for r in by("five_score", "score", "papers")[:n]}
    keep |= {r["slug"] for r in by("recent_papers", "recent_score")[:PAGE_FIRST] if r.get("recent_papers")}
    keep |= {r["slug"] for r in rows if r["slug"] in extra}
    return keep


def area_pages(researchers, group_list, papers, pinned):
    gp = with_pages(group_list, GROUP_PAGES, set())
    rp = with_pages(researchers, RESEARCHER_PAGES, pinned)
    by_g = collections.defaultdict(list)
    for r in researchers:
        by_g[r["group"]].append(r["slug"])
    for a in AREA_KEYS:
        ap = [p for p in papers if p["area"] == a]
        if not ap:
            continue
        r_rows = []
        by_s = collections.defaultdict(list)
        for p in ap:
            for s in p["slugs"]:
                by_s[s].append(p)
        for r in researchers:
            m = by_s.get(r["slug"])
            if not m:
                continue
            f = [p for p in m if p["five"]]
            rc = [p for p in m if p["recent"]]
            r_rows.append({"slug": r["slug"], "papers": len(m), "score": round(sum(score_fields(m, {r["slug"]}).values()), 3),
                           "five_score": round(sum(score_fields(f, {r["slug"]}).values()), 3),
                           "recent_papers": len(rc), "recent_score": round(sum(score_fields(rc, {r["slug"]}).values()), 3)})
        rp |= with_pages(r_rows, RESEARCHER_PAGES, pinned)
        g_rows = []
        for g in group_list:
            ids = set(by_g[g["slug"]])
            m = [p for p in ap if ids & set(p["slugs"])]
            if not m:
                continue
            f = [p for p in m if p["five"]]
            rc = [p for p in m if p["recent"]]
            g_rows.append({"slug": g["slug"], "papers": len(m), "score": geomean(score_fields(m, ids).values()),
                           "five_score": geomean(score_fields(f, ids).values()),
                           "recent_papers": len(rc), "recent_score": geomean(score_fields(rc, ids).values())})
        gp |= with_pages(g_rows, GROUP_PAGES, set())
    for g in group_list:
        g["page"] = g["slug"] in gp
    for r in researchers:
        r["page"] = r["slug"] in rp
    return gp, rp


def who_tip(r, loc):
    inst = r["institution_local_name"] if loc else r["institution_name"]
    cc = r["country_local"] if loc else r["country"]
    via = r.get("institution_local_via") if loc else r.get("institution_via")
    s = r["group_name"]
    if inst:
        s += f" · {inst}{'*' if via else ''}"
    if cc:
        s += f" · {COUNTRY_NAME.get(cc, cc)}"
    return s


def write_client_bundle(researchers, group_list, groups_raw, papers, venues, pinned):
    r_ix = {r["slug"]: i for i, r in enumerate(researchers)}
    g_ix = {g["slug"]: i for i, g in enumerate(group_list)}
    v_ix = {v["key"]: i for i, v in enumerate(VENUES)}
    t_ix = {t["key"]: i for i, t in enumerate(TOPIC_LIST)}
    a_ix = {a: i for i, a in enumerate(AREA_KEYS)}
    f_ix = {f["key"]: i for i, f in enumerate(FIELDS)}
    pr_c = {"": 0, "oral": 1, "spotlight": 2, "highlight": 3}
    used_cc = set()
    gs_out = []
    for g in group_list:
        for cc in (g["country"], g["institution_country"]):
            if cc:
                used_cc.add(cc)
        gr = groups_raw.get(g["slug"], {})
        gs_out.append([g["slug"], g["name"], g["label"], g["institution"], g["institution_country"], g["country"],
                       g["topic"] or g["description"], g["logo"], 1 if gr.get("legend") == "yes" else 0,
                       1 if g["page"] else 0, gr.get("institution", "")])
    rs_out = []
    for r in researchers:
        for cc in (r["country"], r["country_local"]):
            if cc:
                used_cc.add(cc)
        pub = (r["institution_name"], r["country"], r.get("institution_via", ""), r["group_label"], r["institution_short"])
        loc = (r["institution_local_name"], r["country_local"], r.get("institution_local_via", ""), r["group_label_local"], r["institution_local_short"])
        rs_out.append([r["slug"], r["name"], g_ix.get(r["group"], -1), *pub, 1 if r["page"] else 0,
                       1 if r["slug"] in pinned else 0, list(loc) if loc != pub else 0])
    ps_out = []
    for p in papers:
        aus = [r_ix[a["slug"]] if a["slug"] in r_ix else a["name"] for a in p["authors"]]
        wh = [{k: w[k] for k in ("at", "city", "flag", "kind", "pos", "room", "when", "zone")} for w in p.get("where", [])]
        ps_out.append([p["id"], p["date"], v_ix[p["venue"]], p["year"], t_ix[p["topic"]],
                       [t_ix[x] for x in p["tags"]], display_title(p["title"]), p["url"], p["citations"],
                       p["arxiv"], 1 if p.get("unofficial") else 0, pr_c.get(p.get("pres", ""), 0),
                       1 if p["recent"] else 0, 1 if p["five"] else 0, aus, wh or 0])
    vm = {v["key"]: v for v in venues}
    meta = {
        "areas": [{"k": a["key"], "n": a["name"], "fn": a["full_name"], "fy": a["first_year"], "f": a["formal"], "w": a["what"]} for a in AREAS],
        "topics": [{"k": t["key"], "n": t["name"], "a": a_ix[t["area"]], "d": t["description"], "l": list(t["line"])} for t in TOPIC_LIST],
        "fields": [{"k": f["key"], "n": f["name"], "fn": f["full_name"], "vs": [v_ix[v] for v in f["venues"]]} for f in FIELDS],
        "venues": [{"k": v["key"], "n": v["name"], "fn": v["full_name"], "fi": f_ix[FIELD_OF[v["key"]]],
                    "ay": vm[v["key"]]["all_years"], "ms": vm[v["key"]]["missing"], "nh": vm[v["key"]]["not_held"]} for v in VENUES],
        "ly": LAST_YEAR, "rf": RECENT_FROM[:7], "ff": FIVE_FROM[:7], "tm": TRACK_MIN, "lm": LABEL_MIN,
        "gp": GROUP_PAGES, "rp": RESEARCHER_PAGES, "pf": PAGE_FIRST, "hi": HIDDEN,
        "cn": {k: COUNTRY_NAME[k] for k in sorted(used_cc) if k in COUNTRY_NAME},
    }
    write_json(FRONTEND / "static" / "data.json", {"m": meta, "g": gs_out, "r": rs_out, "p": ps_out}, compact=True)


NEURIPS_2026_TOTALS = {"Sydney": 5303, "Atlanta": 1523, "Paris": 1067}


def build_digest(papers, p_ix, venues):
    vm = {v["key"]: v for v in venues}
    tot = vm.get("neurips", {}).get("all_years", {}).get("2026", 0)
    mine = [p for p in papers if p["venue"] == "neurips" and p["year"] == 2026]
    by_c = {}
    for p in mine:
        w = (p.get("where") or [{}])[0]
        c = w.get("city") or "Other"
        by_c.setdefault(c, {"city": c, "flag": w.get("flag", ""), "total": NEURIPS_2026_TOTALS.get(c, 0), "items": []})["items"].append((w.get("at", "~"), p["title"].lower(), p_ix[p["key"]]))
    cities = [{"city": g["city"], "flag": g["flag"], "total": g["total"], "paper_idx": [i for _, _, i in sorted(g["items"])]}
              for g in sorted(by_c.values(), key=lambda x: (-len(x["items"]), x["city"]))]
    ac = collections.Counter(p["area"] for p in mine)
    parts = [f"{ac[a]} {AREA_NAME[a]}" for a in AREA_KEYS if ac[a]]
    aw_n = sum(1 for p in mine if p.get("pres"))
    intro = f"NeurIPS 2026: {', '.join(parts)}." + (f" Includes {aw_n} oral/spotlight paper{'s' if aw_n != 1 else ''}." if aw_n else "")
    logo = "img/venues/neurips.svg" if (FRONTEND / "static" / "img" / "venues" / "neurips.svg").exists() else ""
    return {"month": "2026-12", "year": 2026, "label": "December 2026", "venue": "neurips", "venue_name": VENUE_NAME["neurips"],
            "logo": logo, "total": tot, "count": len(mine), "intro": intro, "cities": cities}


def clean_stale():
    for d in (DATA, CONTENT):
        if d.exists():
            for sub in d.iterdir():
                if sub.is_dir() and sub.name not in ("conferences", "digest", "groups", "researchers", "topics"):
                    shutil.rmtree(sub)
    for f in WORK.glob("build_report_*.txt"):
        f.unlink()


def build():
    clean_stale()
    warnings = []
    topics = load_topics(warnings)
    raw_papers, shared, co = load_attack_data(set(topics))
    people, groups, by_pid, by_name, dblp_people = load_people(warnings, shared)
    cites = read_json(JSON_DIR / "citations.json", {})
    ax = read_json(JSON_DIR / "arxiv_titles.json", {})
    first = match_papers(raw_papers, topics, by_pid, by_name, co, cites, ax)
    count = collections.Counter(s for p in first for s in p["slugs"])
    fo = {s for p in first if is_formal(p) for s in p["slugs"]}
    pinned = {r["slug"] for r in read_csv(TRACKED_CSV)} if TRACKED_CSV.exists() else set()
    tracked = {r["group"] for r in people if count[r["slug"]] >= TRACK_MIN or (count[r["slug"]] and r["slug"] in pinned)}
    shown = {r["slug"] for r in people if count[r["slug"]] >= TRACK_MIN or r["slug"] in fo or (count[r["slug"]] and (r["group"] in tracked or r["slug"] in pinned))}
    hidden = [r for r in people if r["slug"] not in shown]
    people = [r for r in people if r["slug"] in shown]
    by_pid = {k: v for k, v in by_pid.items() if v in shown}
    by_name = {k: v for k, v in by_name.items() if v in shown}
    papers = match_papers(raw_papers, topics, by_pid, by_name, co, cites, ax)
    YEARS[:] = list(range(min(FIRST_YEAR_OF[a] for a in SEL), max([LAST_YEAR, *(p["year"] for p in papers)]) + 1))
    for p in papers:
        for slug in p["by_name"]:
            warn(warnings, f"name match, confirmed by a shared co-author: {slug} on {p['key']} ({VENUE_NAME[p['venue']]} {p['year']}) {p['title'][:60]}")
    missing = set(topics) - {p["key"] for p in papers}
    if missing:
        warn(warnings, f"{len(missing)} papers in topics.csv are not in the fetched lists: {sorted(missing)[:5]}")
    coverage = read_json(WORK / "coverage.json", {})
    from_sites = read_json(VIRTUAL_COVERAGE, {})
    for extra in (RESEARCHR_COVERAGE, ROBOTICS_COVERAGE):
        for venue, years in read_json(extra, {}).items():
            from_sites.setdefault(venue, {}).update(years)
    from_sites = {v: ys for v, ys in from_sites.items() if v in VENUE_NAME}
    for venue, years in from_sites.items():
        for y, c in years.items():
            if c["papers"] > coverage.setdefault(venue, {}).get(y, {}).get("papers", 0):
                coverage[venue][y] = c
    ALL[:] = papers
    acc = dates.accepted(papers)
    for p in papers:
        d = acc.get(p["key"]) or f"{p['date']}-01"
        p["recent"], p["five"] = d >= RECENT_FROM, d >= FIVE_FROM
    pr, ss = dates.presentations(papers), dates.sessions(papers)
    for p in papers:
        p["pres"] = pr.get(dates.ident(p["venue"], p["year"], p["title"]), "")
        p["where"] = ss.get(dates.ident(p["venue"], p["year"], p["title"]), [])
    researchers, names = build_researchers(people, groups, papers, dblp_people)
    group_list = build_groups(groups, researchers, papers, names)
    GROUP.clear()
    gs = {g["slug"] for g in group_list}
    GROUP.update({r["slug"]: r["group"] for r in researchers if r["papers"] and r["group"] in gs})
    mark = {g["slug"]: {k: g[k] for k in ("color", "hue", "shape", "filled")} for g in group_list}
    for r in researchers:
        r.update(mark.get(r["group"], {"color": "other", "hue": 0, "shape": "circle", "filled": False}))
    p_ix = {p["key"]: i for i, p in enumerate(papers)}
    topics_out = build_topics(papers, researchers, group_list, names, p_ix)
    venues = build_venues(papers, researchers, coverage, names, p_ix)
    gaps = [{"venue": VENUE_NAME[v["key"]], "years": v["missing"]} for v in venues if v["missing"]]
    researchers = [r for r in researchers if r["papers"]]
    gpage, rpage = area_pages(researchers, group_list, papers, pinned)
    meta = {"generated_date": datetime.date.today().isoformat(), "first_year": YEARS[0], "last_year": YEARS[-1],
            "years": YEARS, "venues": [{"key": v["key"], "name": v["name"]} for v in VENUES],
            "fields": [{**f, "names": f["names"]} for f in FIELDS], "scored_fields": SCORED_FIELDS,
            "areas": [{k: a[k] for k in ("key", "name", "full_name", "first_year", "what", "formal")} for a in AREAS],
            "all_areas": [{"key": a["key"], "name": a["name"], "full_name": a["full_name"]} for a in AREAS],
            "topics": [{"key": t["key"], "name": t["name"], "area": t["area"]} for t in TOPICS_SEL],
            "area_papers": {a: sum(1 for p in papers if p["area"] == a) for a in SEL},
            "label_min": LABEL_MIN, "countries": COUNTRY_NAME, "recent_year": RECENT_YEAR,
            "recent_from": RECENT_FROM[:7], "five_from": FIVE_FROM[:7],
            "papers": len(papers), "tracked_papers": sum(1 for p in papers if p["slugs"]),
            "researchers": len(researchers), "groups": len(group_list), "gaps": gaps,
            "from_sites": [{"venue": VENUE_NAME[v], "year": int(y), "site": c["tocs"][0]}
                           for v, ys in from_sites.items() for y, c in ys.items() if coverage[v][y] is c],
            "gpage": {s: 1 for s in sorted(gpage)}, "rpage": {s: 1 for s in sorted(rpage)},
            "rgroup": {r["slug"]: r["group"] for r in researchers}}
    r_list_ks = ("slug", "name", "group", "group_name", "group_label", "group_label_local", "institution_name",
                 "institution_local_name", "institution_via", "institution_local_via", "country", "country_local",
                 "fields", "papers", "score", "recent_papers", "recent_score", "five_papers", "five_score",
                 "citations", "awards", "oral", "spotlight", "highlight", "award_rank", "recent_rank", "member_rank",
                 "color", "hue", "shape", "filled", "page")
    r_lean = [{k: r[k] for k in r_list_ks if k in r} for r in researchers]
    r_pages = {}
    for r in researchers:
        if r["page"]:
            rp = {k: v for k, v in r.items() if k not in ("_mine", "formal_of", "formal_last", "score_fields", "years", "areas")}
            rp["topics"] = {k: v for k, v in r["topics"].items() if v}
            rp["paper_idx"] = [p_ix[p["key"]] for p in r["_mine"]]
            r_pages[r["slug"]] = rp
    g_list_ks = ("slug", "name", "label", "institution", "institution_country", "topic", "description", "logo",
                 "members", "fields", "papers", "score", "recent_papers", "recent_score", "five_papers", "five_score",
                 "citations", "awards", "oral", "spotlight", "highlight", "award_rank", "color", "hue", "shape", "filled", "page")
    g_lean = [{k: g[k] for k in g_list_ks if k in g} for g in group_list]
    g_pages = {}
    for g in group_list:
        if g["page"]:
            gp = {k: v for k, v in g.items() if k not in ("_mine", "formal_of", "score_fields", "recent_score_fields", "years", "areas")}
            gp["topics"] = {k: v for k, v in g["topics"].items() if v}
            gp["chart"] = year_chart(f"{g['name']}: attack papers per year by field", g["_mine"], 342)
            gp["pie"] = topic_pie(g["name"], g["_mine"], "../../")
            gp["paper_idx"] = [p_ix[p["key"]] for p in g["_mine"]]
            g_pages[g["slug"]] = gp
    t_lean = [{k: t[k] for k in ("key", "area", "area_name", "name", "description", "groups", "total")} for t in topics_out]
    t_pages = {t["key"]: {k: v for k, v in t.items() if k not in ("formal_of", "years", "areas", "fields", "venues", "topics")} for t in topics_out}
    v_lean = [{k: v[k] for k in ("key", "name", "full_name", "field", "field_name", "years", "papers", "all_papers", "share", "missing", "not_held")} for v in venues]
    v_pages = {v["key"]: {k: v[k] for k in ("key", "name", "full_name", "field_name", "papers", "all_papers", "share", "years", "all_years", "missing", "not_held", "researchers", "paper_idx")} for v in venues}
    r_map = {r["slug"]: r for r in r_lean}
    who = {r["slug"]: [who_tip(r, False), who_tip(r, True)] for r in researchers}
    entries = [{**paper_entry(p, names), "tracked": bool(p["slugs"])} for p in papers]
    write_json(DATA / "meta.json", meta, compact=True)
    write_json(DATA / "researchers.json", r_lean, compact=True)
    write_json(DATA / "researcher_map.json", r_map, compact=True)
    write_json(DATA / "researcher_pages.json", r_pages, compact=True)
    write_json(DATA / "groups.json", g_lean, compact=True)
    write_json(DATA / "group_pages.json", g_pages, compact=True)
    write_json(DATA / "topics.json", t_lean, compact=True)
    write_json(DATA / "topic_pages.json", t_pages, compact=True)
    write_json(DATA / "venues.json", v_lean, compact=True)
    write_json(DATA / "venue_pages.json", v_pages, compact=True)
    write_json(DATA / "who.json", who, compact=True)
    write_json(DATA / "papers.json", entries, compact=True)
    write_json(DATA / "overview.json", {**overview(papers), "fields": field_charts(papers, venues)}, compact=True)
    write_json(DATA / "digest.json", build_digest(papers, p_ix, venues), compact=True)
    write_json(JSON_DIR / "coauthors.json", graph.coauthors(researchers, people, papers))
    if "collaboration" in HIDDEN:
        write_json(DATA / "graph.json", {}, compact=True)
    else:
        rg = meta["rgroup"]
        now_g = [{**g, "papers": g["recent_papers"]} for g in group_list if g["recent_papers"]]
        fv_g = [{**g, "papers": g["five_papers"]} for g in group_list if g["five_papers"]]
        write_json(DATA / "graph.json", {"all": graph.layout(group_list, papers, rg),
                                         "recent": graph.layout(now_g, [p for p in papers if p["recent"]], rg),
                                         "five": graph.layout(fv_g, [p for p in papers if p["five"]], rg),
                                         "recent_year": RECENT_YEAR}, compact=True)
    write_json(DATA / "candidates.json", candidates({r["slug"] for r in researchers}, hidden, count), compact=True)
    write_client_bundle(researchers, group_list, groups, papers, venues, pinned)
    write_stubs("researchers", [] if "researchers" in HIDDEN else [(r["slug"], r["name"]) for r in researchers if r["page"]])
    write_stubs("groups", [(g["slug"], g["name"]) for g in group_list if g["page"]])
    write_stubs("topics", [(t["key"], t["name"]) for t in TOPICS_SEL])
    write_stubs("conferences", [(v["key"], v["name"]) for v in VENUES])
    write_stubs("digest", [("2026-12", "December 2026")])
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "build_report.txt").write_text("\n".join(warnings) + "\n", encoding="utf-8")
    print(f"{len(papers)} attack papers, {meta['tracked_papers']} tracked, {len(researchers)} researchers ({len(r_pages)} pages), "
          f"{len(group_list)} groups ({len(g_pages)} pages), {len(warnings)} warnings", file=sys.stderr)


def main():
    argparse.ArgumentParser().parse_args()
    build()


if __name__ == "__main__":
    main()
