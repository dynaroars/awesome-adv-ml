import collections
import itertools
import math

import networkx as nx

from common import split_list

WIDTH = 2400
ASPECT = 1.6
PAD = 30
LABEL_W = 7.2


def group_edges(papers, rgroup, gids):
    weight = collections.Counter()
    for p in papers:
        gs = sorted({rgroup[s] for s in p["slugs"] if s in rgroup and rgroup[s] in gids})
        for a, b in itertools.combinations(gs, 2):
            weight[(a, b)] += 1
    return weight


def radius_of(papers):
    return round(7 + 2.2 * math.sqrt(max(papers, 1)), 1)


def boxes(pos, size):
    return {k: (x - size[k][0], y - 11, x + size[k][1], y + 11) for k, (x, y) in pos.items()}


def separate(pos, size, rounds=250, gap=6):
    ks = sorted(pos)
    n = len(ks)
    xs = [pos[k][0] for k in ks]
    ys = [pos[k][1] for k in ks]
    ls = [size[k][0] for k in ks]
    rs = [size[k][1] for k in ks]
    idx = list(range(n))
    for _ in range(rounds):
        moved = False
        idx.sort(key=lambda i: xs[i] - ls[i])
        for p in range(n):
            a = idx[p]
            ax0, ay0, ax1, ay1 = xs[a] - ls[a], ys[a] - 11, xs[a] + rs[a], ys[a] + 11
            for q in range(p + 1, n):
                c = idx[q]
                cx0 = xs[c] - ls[c]
                if cx0 >= ax1 + gap:
                    break
                cy0, cx1, cy1 = ys[c] - 11, xs[c] + rs[c], ys[c] + 11
                oy = (ay1 if ay1 < cy1 else cy1) - (ay0 if ay0 > cy0 else cy0) + gap
                if oy <= 0:
                    continue
                ox = (ax1 if ax1 < cx1 else cx1) - (ax0 if ax0 > cx0 else cx0) + gap
                if ox <= 0:
                    continue
                moved = True
                if oy < ox:
                    d = oy / 2 if ys[a] >= ys[c] else -oy / 2
                    ys[a] += d
                    ys[c] -= d
                    ay0, ay1 = ys[a] - 11, ys[a] + 11
                else:
                    d = ox / 2 if xs[a] >= xs[c] else -ox / 2
                    xs[a] += d
                    xs[c] -= d
                    ax0, ax1 = xs[a] - ls[a], xs[a] + rs[a]
        if not moved:
            break
    return {ks[i]: (xs[i], ys[i]) for i in range(n)}


def ordered(g, comp):
    h = nx.Graph()
    h.add_nodes_from(sorted(comp))
    h.add_edges_from(sorted((min(a, b), max(a, b), d) for a, b, d in g.subgraph(comp).edges(data=True)))
    return h


def component_layout(g, size, aspect=ASPECT):
    n = g.number_of_nodes()
    if n == 1:
        return {next(iter(g.nodes)): (0.0, 0.0)}
    pos = nx.spring_layout(g, weight="weight", k=2.2 / math.sqrt(n), iterations=80, seed=1)
    span = 115 * math.sqrt(n)
    xs = [x for x, _ in pos.values()]
    ys = [y for _, y in pos.values()]
    if (max(ys) - min(ys)) > (max(xs) - min(xs)):
        pos = {k: (y, x) for k, (x, y) in pos.items()}
        xs, ys = ys, xs
    sx = span * math.sqrt(1.35 * aspect) / ((max(xs) - min(xs)) or 1)
    sy = span * math.sqrt(1.35 / aspect) / ((max(ys) - min(ys)) or 1)
    pos = {k: ((x - min(xs)) * sx, (y - min(ys)) * sy) for k, (x, y) in pos.items()}
    pos = separate(pos, size, rounds=250)
    x0 = min(x - size[k][0] for k, (x, _) in pos.items())
    y0 = min(y for _, y in pos.values())
    return {k: (x - x0, y - y0) for k, (x, y) in pos.items()}


def geometry(shape, x, y, r):
    if shape == "square":
        h = 0.89 * r
        return {"rx": round(x - h, 1), "ry": round(y - h, 1), "side": round(2 * h, 1)}
    if shape == "diamond":
        d = 1.25 * r
        pts = [(x, y - d), (x + d, y), (x, y + d), (x - d, y)]
    elif shape == "triangle":
        c = 1.56 * r
        pts = [(x, y - c), (x + c * 0.866, y + c / 2), (x - c * 0.866, y + c / 2)]
    else:
        return {}
    return {"points": " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}


def layout(groups, papers, rgroup):
    by_slug = {g["slug"]: g for g in groups}
    weight = group_edges(papers, rgroup, set(by_slug))
    g = nx.Graph()
    for (a, b), w in sorted(weight.items()):
        g.add_edge(a, b, weight=w)
    comps = sorted(nx.connected_components(g), key=lambda c: (-len(c), min(c)))
    if not comps:
        return {"width": WIDTH, "height": 400, "nodes": [], "edges": [], "legend": [], "groups": {}, "total_groups": len(groups)}
    lcc = comps[0]
    sub = ordered(g, lcc)
    size = {s: (radius_of(by_slug[s]["papers"]) + 2, radius_of(by_slug[s]["papers"]) + 8 + LABEL_W * len(by_slug[s]["label"]))
            for s in lcc}
    pos = component_layout(sub, size, aspect=ASPECT if len(lcc) >= 20 else 1.35)
    placed = {s: (PAD + x, PAD + y + 12) for s, (x, y) in pos.items()}
    height = max((y for _, y in placed.values()), default=0) + PAD + 24
    width = max([WIDTH] + [x + size[s][1] + PAD for s, (x, _) in placed.items()])
    degree = dict(sub.degree())
    nodes = []
    for s in sorted(placed):
        x, y = placed[s]
        gr = by_slug[s]
        radius = radius_of(gr["papers"])
        nodes.append({"id": s, "name": gr["label"], "full_name": gr["name"], "x": round(x, 1), "y": round(y, 1), "r": radius,
                      "lx": round(x + radius + 4, 1), "ly": round(y + 4, 1), "color": gr["color"], "hue": gr["hue"],
                      "shape": gr["shape"], "filled": gr["filled"], **geometry(gr["shape"], x, y, radius),
                      "papers": gr["papers"], "members": len(gr["members"]), "degree": degree[s],
                      "group": gr["name"], "group_slug": s,
                      "url": f"groups/{s}/" if gr.get("page") else ""})
    edges = []
    for a, b, d in sorted(sub.edges(data=True)):
        w = d["weight"]
        (x1, y1), (x2, y2) = placed[a], placed[b]
        edges.append({"a": a, "b": b, "a_name": by_slug[a]["label"], "b_name": by_slug[b]["label"], "weight": w,
                      "x1": round(x1, 1), "y1": round(y1, 1), "x2": round(x2, 1), "y2": round(y2, 1),
                      "wx": round((x1 + x2) / 2, 1), "wy": round((y1 + y2) / 2, 1),
                      "width": round(1.2 + 1.3 * math.sqrt(w), 1)})
    drawn = {n["color"] for n in nodes}
    legend = [{"color": gr["color"], "hue": gr["hue"], "shape": gr["shape"], "filled": gr["filled"], "label": gr["label"],
               "slug": gr["slug"], "logo": gr["logo"], "country": gr["country"], "country_name": gr["country_name"]}
              for gr in sorted((x for x in groups if x.get("legend_order") is not None), key=lambda x: x["legend_order"])
              if gr["color"] in drawn]
    if "other" in drawn:
        legend.append({"color": "other", "hue": 0, "shape": "circle", "filled": False, "label": "", "slug": ""})
    info = {gr["slug"]: {"name": gr["name"], "description": gr.get("topic") or gr.get("description", ""), "tools": gr.get("tools", []),
                         "researchers": len(gr["members"]), "papers": gr["papers"], "logo": gr["logo"],
                         "country": gr["country"], "country_name": gr["country_name"],
                         "hue": gr["hue"], "shape": gr["shape"], "filled": gr["filled"]}
            for gr in groups if gr["slug"] in lcc}
    return {"width": round(width), "height": round(height), "nodes": nodes, "edges": edges, "legend": legend,
            "groups": info, "total_groups": g.number_of_nodes()}


def coauthors(researchers, people, papers):
    ids = {r["slug"] for r in researchers}
    pids = {r["slug"]: split_list(r["dblp_pids"]) for r in people}
    keys = collections.defaultdict(list)
    own = collections.defaultdict(list)
    for p in papers:
        for s in p["slugs"]:
            if s in ids:
                own[s].append(p["key"])
        for a, b in itertools.combinations(sorted(s for s in p["slugs"] if s in ids), 2):
            keys[(a, b)].append(p["key"])
    g = nx.Graph()
    g.add_nodes_from(sorted(ids))
    g.add_edges_from(sorted(keys))
    comps = sorted((sorted(c) for c in nx.connected_components(g)), key=lambda c: (-len(c), c))
    return {"components": [{"size": len(c), "members": c, "papers": sorted({k for m in c for k in own[m]})} for c in comps],
            "people": {r["slug"]: {"name": r["name"], "group": r["group"], "pids": pids.get(r["slug"], []), "papers": sorted(own[r["slug"]])}
                       for r in sorted(researchers, key=lambda r: r["slug"])},
            "edges": [{"a": a, "b": b, "papers": v} for (a, b), v in sorted(keys.items())]}
