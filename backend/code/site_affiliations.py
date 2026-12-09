import argparse
import gzip
import json
import re
import sys

from common import FRONTEND, JSON_DIR, RAW, VENUE_NAME, VIRTUAL_SITES, norm_name, norm_title, read_json, write_json
from fetch_dblp import fetch

OUT = JSON_DIR / "site_affiliations.json"
FIRST_SITE_YEAR = 2020
UNIT = re.compile(r"^\s*(?:the\s+)?(?:(?:machine learning )?department|school|faculty|division|college of)\b", re.I)


def generic(inst):
    return bool(UNIT.match(inst)) and not re.search(r"universit|institut|college\b", inst, re.I) \
        and not re.search(r"\b[A-Z]{3,}\b", inst)


def site_lists(years, missing=None, net=False):
    out = {}
    for venue, site in VIRTUAL_SITES.items():
        for year in years:
            path = RAW / f"virtual/{venue}-{year}.json.gz"
            if path.exists():
                data = gzip.decompress(path.read_bytes())
            elif net:
                data = fetch(f"{site}/static/virtual/data/{venue}-{year}-orals-posters.json", f"virtual/{venue}-{year}.json")
            else:
                data = None
            if not data or not data.lstrip().startswith(b"{"):
                if missing is not None:
                    missing.add((venue, year))
                continue
            for r in json.loads(data).get("results", []):
                authors = [((a.get("fullname") or "").strip(), (a.get("institution") or "").strip())
                           for a in r.get("authors") or []]
                out.setdefault((venue, norm_title(r.get("name") or "")), authors)
    return out


def same_person(a, b):
    a, b = norm_name(a).split(), norm_name(b).split()
    return bool(a and b) and (a == b or (a[-1] == b[-1] and a[0][0] == b[0][0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()
    papers = read_json(FRONTEND / "data" / "papers.json", [])
    if not papers:
        print(f"no built papers yet, {OUT.name} kept as it is", file=sys.stderr)
        return
    years = sorted({p["year"] for p in papers if p["venue"] in VIRTUAL_SITES and p["year"] >= FIRST_SITE_YEAR})
    missing = set()
    lists = site_lists(years, missing, args.fetch)
    if not lists:
        print(f"no raw virtual lists, {OUT.name} kept as it is", file=sys.stderr)
        return
    found = {}
    for p in sorted(papers, key=lambda p: p["date"]):
        printed = lists.get((p["venue"], norm_title(p["title"])))
        if not printed:
            continue
        for a in p["authors"]:
            if not a["slug"]:
                continue
            inst = next((i for n, i in printed if i and same_person(n, a["name"]) and not generic(i)), "")
            if inst:
                found[a["slug"]] = {"institution": inst, "year": p["year"], "venue": p["venue_name"],
                                    "paper": p["id"]}
    key_of = {VENUE_NAME[v]: v for v in VIRTUAL_SITES}
    for slug, e in read_json(OUT, {}).items():
        if (key_of.get(e["venue"]), e["year"]) in missing and (slug not in found or found[slug]["year"] <= e["year"]):
            found[slug] = e
    write_json(OUT, dict(sorted(found.items())))
    print(f"{len(found)} researchers with an institution from {len(years)} years of conference pages -> {OUT}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
