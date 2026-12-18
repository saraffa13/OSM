"""Lesson 3: build a walking network from the local OSM extracts."""

from xml.etree import ElementTree

import networkx as nx

from inspect_connections import RAW
from weighted_graph import haversine_m


def load_extracts(directory=RAW):
    """Keep the latest version of each object, with separate ID spaces."""
    nodes, ways = {}, {}
    for path in sorted(directory.glob("*.osm")):
        for item in ElementTree.parse(path).getroot():
            if item.tag not in {"node", "way"}:
                continue
            objects = nodes if item.tag == "node" else ways
            osm_id = int(item.attrib["id"])
            version = int(item.attrib["version"])
            if osm_id in objects and objects[osm_id]["version"] >= version:
                continue
            tags = {t.attrib["k"]: t.attrib["v"] for t in item.findall("tag")}
            record = {"tags": tags, "version": version}
            if item.tag == "node":
                record["point"] = (float(item.attrib["lat"]), float(item.attrib["lon"]))
            else:
                record["nodes"] = [int(n.attrib["ref"]) for n in item.findall("nd")]
            objects[osm_id] = record
    return nodes, ways


ALLOWED = {"yes", "designated", "permissive", "official"}


def permits_walking(tags):
    access = tags.get("foot", tags.get("access"))
    if access is not None and access not in ALLOWED:
        return False
    if tags.get("locked") == "yes":
        return False
    if tags.get("barrier") not in {None, "kerb", "bollard", "entrance"}:
        return access in ALLOWED
    return True


def is_walking_way(tags, *, avoid_stairs=False):
    if not permits_walking(tags) or tags.get("area") == "yes" or tags.get("indoor") == "yes":
        return False
    kind = tags.get("highway")
    if kind == "steps":
        return not avoid_stairs
    if kind in {"footway", "pedestrian", "path", "living_street"}:
        return True
    # Prefer actual sidewalks to parallel vehicle lanes in these NYC extracts.
    return kind in {"cycleway", "service", "residential", "unclassified"} and tags.get("foot") in ALLOWED


def build_network(nodes, ways, *, avoid_stairs=False):
    graph = nx.MultiDiGraph()
    for way_id, way in ways.items():
        tags = way["tags"]
        if not is_walking_way(tags, avoid_stairs=avoid_stairs):
            continue
        refs = way["nodes"]
        way_length = sum(haversine_m(nodes[a]["point"], nodes[b]["point"])
                         for a, b in zip(refs, refs[1:]) if a in nodes and b in nodes)
        for a, b in zip(refs, refs[1:]):
            if a == b or a not in nodes or b not in nodes:
                continue
            if not all(permits_walking(nodes[n]["tags"]) for n in (a, b)):
                continue
            graph.add_node(a, **nodes[a])
            graph.add_node(b, **nodes[b])
            length = haversine_m(nodes[a]["point"], nodes[b]["point"])
            # Vehicle one-way rules do not automatically apply to pedestrians.
            direction = tags.get("oneway:foot")
            if direction != "-1" and tags.get("foot:forward") != "no":
                graph.add_edge(a, b, length_m=length, way_length_m=way_length, way_id=way_id, tags=tags, start=a)
            if direction not in {"yes", "1", "true"} and tags.get("foot:backward") != "no":
                graph.add_edge(b, a, length_m=length, way_length_m=way_length, way_id=way_id, tags=tags, start=a)
    return graph


if __name__ == "__main__":
    nodes, ways = load_extracts()
    graph = build_network(nodes, ways)
    print(f"Unique OSM objects: {len(nodes):,} nodes and {len(ways):,} ways")
    print(f"Walking network: {len(graph):,} nodes and {graph.number_of_edges():,} directed edges")
    print(f"Walking ways: {len({e['way_id'] for _, _, e in graph.edges(data=True)}):,}")
    for label, start, end in [("West 14th Street", 8262308715, 2823299584),
                              ("Brooklyn Bridge", 2350521216, 11678027435)]:
        distance, path = nx.single_source_dijkstra(graph, start, end, weight="length_m")
        print(f"{label}: {distance:.2f} m via {len(path) - 1} edges")
