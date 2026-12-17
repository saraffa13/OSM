"""Render two offline map views using only local OSM coordinates."""

from html import escape
from math import cos, radians
from pathlib import Path

import networkx as nx

from walking_network import build_network, load_extracts


def map_view(graph, routes, title):
    paths = []
    for network, start, end, color, label in routes:
        metres, path = nx.single_source_dijkstra(network, start, end, weight="length_m")
        paths.append((path, color, f"{label} · {metres:,.2f} m"))
    points = [graph.nodes[n]["point"] for path, _, _ in paths for n in path]
    lat, lon = zip(*points)
    cx, cy = (max(lon) + min(lon)) / 2, (max(lat) + min(lat)) / 2
    factor = cos(radians(cy))
    scale = min(730 / ((max(lon) - min(lon)) * factor), 410 / (max(lat) - min(lat)))

    def project(n):
        y, x = graph.nodes[n]["point"]
        return 450 + (x - cx) * factor * scale, 270 - (y - cy) * scale

    def point(n):
        x, y = project(n)
        return f"{x:.2f},{y:.2f}"

    svg = ['<svg viewBox="0 0 900 540" role="img" aria-label="' + escape(title) + '">']
    seen = set()
    for a, b, edge in graph.edges(data=True):
        key = (min(a, b), max(a, b), edge["way_id"])
        if key in seen:
            continue
        seen.add(key)
        x, y = project(a)
        u, v = project(b)
        if max(x, u) < 0 or min(x, u) > 900 or max(y, v) < 0 or min(y, v) > 540:
            continue
        tags = edge["tags"]
        color = "#769995" if tags.get("bridge") == "yes" else "#bdc9ce"
        name = escape(tags.get("name", tags["highway"]))
        svg.append(f'<path stroke="{color}" stroke-width="2" d="M{point(a)} L{point(b)}"><title>{name} · {edge["way_id"]}</title></path>')
    legend = []
    for path, color, label in paths:
        coords = " ".join(point(n) for n in path)
        svg.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="5" fill="none"/>')
        legend.append(f'<b style="color:{color}">{label}</b>')
    for n, label in [(paths[0][0][0], "Start"), (paths[0][0][-1], "Finish")]:
        x, y = project(n)
        svg.append(f'<circle cx="{x}" cy="{y}" r="7"/><text x="{x}" y="{y-16}">{label}</text>')
    return f'<section><h2>{title}</h2>{" ".join(legend)}{"".join(svg)}</svg></section>'


if __name__ == "__main__":
    nodes, ways = load_extracts()
    graph = build_network(nodes, ways)
    no_steps = build_network(nodes, ways, avoid_stairs=True)
    page = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>Jaunt · Walking network</title><style>
    body{max-width:940px;margin:auto;padding:3vw;font:16px system-ui;color:#16324a}
    section{margin:36px 0}svg{background:#f3f6f6;width:100%;margin-top:16px;border-radius:14px}
    text{font:bold 18px system-ui;paint-order:stroke;stroke:white;stroke-width:5;text-anchor:middle}
    b{display:inline-block;margin-right:25px}path:hover{stroke:#172a44;stroke-width:5}
    </style><h1>Walking network · New York</h1>
    North is up. Grey lines show walking paths. Green-grey lines mark mapped bridges.
    Hover over a background line for its OSM way ID. Distances are horizontal estimates.
    Elevator service and wheelchair access are unverified."""
    page += map_view(graph, [(graph, 8262308715, 2823299584, "#b54414", "Via stairs"),
                             (no_steps, 8262308715, 2823299584, "#175bc1", "Via elevator")],
                     "West 14th Street to the High Line")
    page += map_view(graph, [(graph, 2350521216, 11678027435, "#175bc1", "Promenade")],
                     "Brooklyn Bridge · Manhattan to Brooklyn")
    page += '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors · ODbL</a>'
    output = Path(__file__).resolve().parents[2] / "docs" / "network.html"
    output.write_text(page, encoding="utf-8")
    print(output)
