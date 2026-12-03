import argparse
import gzip
import json
import sys
import time

import fetch_citations as fc
from common import RAW, TOPICS, WORK, all_papers, norm_title, read_csv, read_json, write_json

ABSTRACTS = WORK / "abstracts.json"


def plain(inv):
    if not inv:
        return ""
    at = {i: w for w, ix in inv.items() for i in ix}
    return " ".join(at[i] for i in sorted(at))


def schedules():
    out = {}
    for f in sorted((RAW / "virtual").glob("*.json.gz")):
        v = f.name.split("-")[0]
        for r in json.loads(gzip.open(f).read()).get("results", []):
            a = " ".join((r.get("abstract") or "").split())
            if r.get("name") and a and a != "None":
                out[(v, norm_title(r["name"]))] = a
    return out


def main():
    ap = argparse.ArgumentParser(description="Abstracts of prefilter hits for labelling: conference schedules, then OpenAlex by DOI, then OpenAlex by title (run as zsh -ic so that OPENALEX_API_KEY is set).")
    ap.add_argument("--keys", help="file with one paper key a line (default: rows of topics.csv that are yes or undecided)")
    ap.add_argument("--refresh", action="store_true", help="look again for papers with no abstract found")
    args = ap.parse_args()
    keys = ({l.strip() for l in open(args.keys) if l.strip()} if args.keys
            else {r["key"] for r in read_csv(TOPICS) if r["decision"] in ("yes", "")})
    papers = [p for p in all_papers() if p["key"] in keys]
    got = read_json(ABSTRACTS, {})
    sch = schedules()
    for p in papers:
        a = sch.get((p["venue"], norm_title(p["title"])))
        if a:
            got[p["key"]] = {"abstract": a, "source": "conference site"}
    todo = [p for p in papers if p["key"] not in got or (args.refresh and not got[p["key"]]["abstract"])]
    fc.SELECT = "id,doi,title,publication_year,abstract_inverted_index"
    dois = [p for p in todo if p.get("doi")]
    for k in range(0, len(dois), 40):
        ch = dois[k:k + 40]
        by = {(w.get("doi") or "").split("doi.org/")[-1].lower(): w
              for w in fc.call({"filter": "doi:" + "|".join(p["doi"] for p in ch)}) or []}
        for p in ch:
            a = plain((by.get(p["doi"].lower()) or {}).get("abstract_inverted_index"))
            if a:
                got[p["key"]] = {"abstract": a, "source": "openalex doi"}
        time.sleep(0.2)
    todo = [p for p in todo if p["key"] not in got or not got[p["key"]]["abstract"]]
    for n, p in enumerate(todo, 1):
        ws = fc.versions(p)
        if ws is None:
            continue
        a = next((x for x in (plain(w.get("abstract_inverted_index")) for w in ws) if x), "")
        got[p["key"]] = {"abstract": a, "source": "openalex title" if a else ""}
        if n % 100 == 0:
            print(f"  {n}/{len(todo)} title searches", file=sys.stderr)
            write_json(ABSTRACTS, got)
        time.sleep(0.12)
    write_json(ABSTRACTS, got)
    print(f"{sum(1 for p in papers if got.get(p['key'], {}).get('abstract'))}/{len(papers)} papers with an abstract",
          file=sys.stderr)


if __name__ == "__main__":
    main()
