import argparse

from common import AREAS, FRONTEND, HIDDEN

MENUS = [
    ("Groups", "groups", "/", 1),
    ("Researchers", "researchers", "/researchers", 2),
    ("Collaboration", "collaboration", "/collaboration", 3),
    ("Topics", "topics", "/topics", 4),
    ("Papers", "papers", "/papers", 5),
    ("Conferences", "conferences", "/conferences", 6),
    ("Monthly digest", "digest", "/digest", 7),
    ("About", "about", "/about", 8),
]


def join(xs, plain=False):
    if len(xs) == 1:
        return xs[0]
    last = " and " if plain or not any(" and " in x for x in xs) else ", and "
    return ", ".join(xs[:-1]) + last + xs[-1]


def main():
    argparse.ArgumentParser().parse_args()
    what = "adversarial attacks on " + join([x["what"].removeprefix("adversarial attacks on ") for x in AREAS])
    since = min(x["first_year"] for x in AREAS)
    title = f"{join([x['name'] for x in AREAS], True)} attack"
    desc = f"Tracking papers, researchers and groups on {what} at top CSRankings venues since {since}."
    hid = ", ".join(f"'{x}'" for x in HIDDEN)
    lines = [
        "baseURL = '/'",
        "locale = 'en-us'",
        "title = 'Awesome Adv-ML'",
        "disableKinds = ['taxonomy', 'term', 'rss']",
        "",
        "[markup.goldmark.renderer]",
        "  unsafe = true",
        "",
        "[params]",
        f"  hidden = [{hid}]",
        "  local = true",
        "  repository = 'dynaroars/awesome-adv-ml'",
        "  short = 'attack'",
        f"  title = '{title}'",
        f"  what = '{what}'",
        f"  description = '{desc}'",
        "",
    ]
    if HIDDEN:
        paths = ",".join(f"/{x},/{x}/**" for x in HIDDEN)
        lines += [
            "[[cascade]]",
            "  [cascade.build]",
            "    list = 'never'",
            "    render = 'never'",
            "  [cascade.target]",
            f"    path = '{{{paths}}}'",
            "",
        ]
    for src, tgt in (("content", "content"), ("generated", "content"), ("layouts", "layouts"),
                     ("static", "static"), ("data", "data"), ("assets", "assets")):
        lines += ["[[module.mounts]]", f"  source = '{src}'", f"  target = '{tgt}'"]
    lines.append("")
    for nm, ident, ref, w in MENUS:
        lines += ["[[menus.main]]", f"  name = '{nm}'", f"  identifier = '{ident}'", f"  pageRef = '{ref}'", f"  weight = {w}"]
    p = FRONTEND / "hugo.toml"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
