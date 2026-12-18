"""Lesson 4. Match a GPS reading to a walking edge before routing."""

from dataclasses import dataclass
from math import cos, hypot, radians

import networkx as nx

from walking_network import build_network, load_extracts


@dataclass(frozen=True)
class Match:
    a: int
    b: int
    way_id: int
    surface: str
    fraction: float
    point: tuple[float, float]
    gap_m: float


def project(gps, a, b):
    """Closest point along segment a-b in a local metre grid centered on gps."""
    north = radians(1) * 6_371_000
    east = north * cos(radians(gps[0]))
    x, y = (a[1] - gps[1]) * east, (a[0] - gps[0]) * north
    dx, dy = (b[1] - a[1]) * east, (b[0] - a[0]) * north
    squared = dx * dx + dy * dy
    fraction = max(0, min(1, -(x * dx + y * dy) / squared)) if squared else 0
    point = tuple(u + fraction * (v - u) for u, v in zip(a, b))
    return fraction, point, hypot(x + fraction * dx, y + fraction * dy)


def surface_of(tags):
    if tags.get("highway") == "steps":
        return "stairs"
    if tags.get("tunnel") not in (None, "no"):
        return "underpass"
    if tags.get("bridge") not in (None, "no"):
        return "elevated"
    if tags.get("footway") == "sidewalk":
        return "street"
    return "unknown"


def snap(graph, gps, surface=None, *, aware=True, radius_m=25, ambiguity_m=3):
    """Baseline uses distance alone. Aware mode can require a known surface."""
    candidates = []
    for a, b, edge in graph.edges(data=True):
        kind = surface_of(edge["tags"])
        if aware and surface and kind != surface:
            continue
        fraction, point, gap = project(gps, graph.nodes[a]["point"], graph.nodes[b]["point"])
        if gap <= radius_m:
            candidates.append(Match(a, b, edge["way_id"], kind, fraction, point, gap))
    if not candidates:
        raise ValueError("No matching walking path within the search radius")
    best = min(candidates, key=lambda c: c.gap_m)
    if aware and not surface:
        nearby = {c.surface for c in candidates if c.gap_m <= best.gap_m + ambiguity_m}
        if len(nearby - {"unknown"}) > 1:
            raise ValueError("Several surfaces are nearby. Specify the walking surface.")
    return best


def insert_match(graph, match, node_id):
    """Split only the matched way on a working copy, preserving allowed directions."""
    if match.fraction == 0:
        return match.a
    if match.fraction == 1:
        return match.b
    graph.add_node(node_id, point=match.point, tags={})
    for a, b, fraction in [(match.a, match.b, match.fraction),
                           (match.b, match.a, 1 - match.fraction)]:
        for key, edge in list(graph.get_edge_data(a, b, default={}).items()):
            if edge["way_id"] != match.way_id:
                continue
            graph.remove_edge(a, b, key)
            for u, v, share in [(a, node_id, fraction), (node_id, b, 1 - fraction)]:
                start = u if edge["start"] == a else v
                graph.add_edge(u, v, **{**edge, "length_m": edge["length_m"] * share, "start": start})
    return node_id


if __name__ == "__main__":
    network = build_network(*load_extracts())
    gps = (40.741895, -74.007719)  # Simulated reading near West 14th Street
    destination = 2823299584  # Known point on the High Line
    for aware in (False, True):
        match = snap(network, gps, "street", aware=aware)
        graph = network.copy()
        start = insert_match(graph, match, -1)
        distance, path = nx.single_source_dijkstra(graph, start, destination, weight="length_m")
        print("Surface-aware" if aware else "Nearest 2D")
        print(f"Matched {match.surface} way {match.way_id}, GPS gap {match.gap_m:.2f} m")
        print(f"Walk to deck point: {distance:.2f} m via {path}")
