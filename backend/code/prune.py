import argparse
import re
import shutil
import sys

from common import FRONTEND, GROUPS_CSV, RAW, ROSTER, TOPICS, WORK, read_csv, read_json, write_csv, write_json

TOPIC_FIELDS = ["key", "venue", "year", "title", "decision", "area", "topic", "tags", "screen", "checked", "note"]
ROSTER_FIELDS = ["approved", "slug", "name", "dblp_pids", "aliases", "group", "role", "institution", "institution_short",
                 "homepage", "to_confirm", "notes"]
GROUP_FIELDS = ["slug", "name", "tools", "url", "institution", "description", "topic", "topic_source", "legend", "notes"]


def rm(p):
    if p.is_dir():
        shutil.rmtree(p)
        return True
    if p.exists():
        p.unlink()
        return True
    return False


def main():
    argparse.ArgumentParser().parse_args()
    removed = []
    for p in (RAW, WORK / "snap-venues", WORK / "fl", WORK / "fl2", WORK / "scope"):
        if rm(p):
            removed.append(str(p))
    for f in WORK.glob("build_report_*.txt"):
        f.unlink()
        removed.append(f.name)
    for d in (FRONTEND / "data", FRONTEND / "generated"):
        if d.exists():
            for sub in d.iterdir():
                if sub.is_dir() and sub.name not in ("conferences", "groups", "researchers", "topics"):
                    shutil.rmtree(sub)
                    removed.append(str(sub))
    rows = read_csv(TOPICS)
    undec = {r["key"] for r in rows if not r["decision"]}
    ab = WORK / "abstracts.json"
    if ab.exists():
        old = read_json(ab, {})
        kept = {k: v for k, v in old.items() if k in undec}
        if len(kept) != len(old):
            write_json(ab, kept, compact=True)
            print(f"abstracts.json: {len(old)} -> {len(kept)}", file=sys.stderr)
    nt = 0
    for r in rows:
        if r["decision"] in ("yes", "no"):
            if r["note"] != "ok":
                r["note"] = "ok"
                nt += 1
            if r["decision"] == "no" and r["key"].startswith(("conf/", "journals/")) and r["title"]:
                r["title"] = ""
                nt += 1
    if nt:
        write_csv(TOPICS, TOPIC_FIELDS, rows)
        print(f"topics.csv: compacted {nt} validated fields", file=sys.stderr)
    rs = read_csv(ROSTER)
    nr = 0
    for r in rs:
        if r["approved"] == "yes" and r["notes"] and r["notes"] not in ("ok", "not a group head"):
            r["notes"] = "not a group head" if "not a group head" in r["notes"] else "ok"
            nr += 1
    if nr:
        write_csv(ROSTER, ROSTER_FIELDS, rs)
        print(f"roster.csv: compacted {nr} notes", file=sys.stderr)
    gs = read_csv(GROUPS_CSV)
    ng = 0
    for g in gs:
        if g["notes"] and g["notes"] != "ok" and "to confirm" not in g["notes"]:
            m = re.search(r"merged into [a-z0-9-]+", g["notes"])
            g["notes"] = m.group(0) if m else "ok"
            ng += 1
    if ng:
        write_csv(GROUPS_CSV, GROUP_FIELDS, gs)
        print(f"groups.csv: compacted {ng} notes", file=sys.stderr)
    print(f"pruned {len(removed)} stale paths", file=sys.stderr)


if __name__ == "__main__":
    main()
