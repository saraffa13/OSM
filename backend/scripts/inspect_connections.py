"""Lesson 1: compare real OSM ways and build a tiny walking graph."""

from pathlib import Path
from xml.etree import ElementTree


RAW = Path(__file__).resolve().parents[2] / "data" / "raw"

# These IDs select examples from the research notes, not routing rules.
HIGH_LINE = [1054120756, 277885768, 277885769, 277885776, 277951749]
PROMENADE = [808611022, 808611019, 439842790]


def read_map(wanted):
    ways = {}
    coordinates = {}
    for path in sorted(RAW.glob("*.osm")):
        root = ElementTree.parse(path)
        for node in root.findall("node"):
            coordinates[int(node.attrib["id"])] = (float(node.attrib["lat"]), float(node.attrib["lon"]))
        for way in root.findall("way"):
            way_id = int(way.attrib["id"])
            if way_id in wanted:
                ways[way_id] = {
                    "nodes": [int(nd.attrib["ref"]) for nd in way.findall("nd")],
                    "tags": {tag.attrib["k"]: tag.attrib["v"] for tag in way.findall("tag")},
                }
    missing = wanted - ways.keys()
    if missing:
        raise ValueError(f"Missing OSM ways: {sorted(missing)}")
    return ways, coordinates


def read_ways(wanted):
    ways, _ = read_map(wanted)
    return ways


def build_graph(ways):
    # For this exercise only, the selected paths allow walking both ways.
    neighbors = {}
    for way in ways.values():
        nodes = way["nodes"]
        for a, b in zip(nodes, nodes[1:]):
            neighbors.setdefault(a, set()).add(b)
            neighbors.setdefault(b, set()).add(a)
    return neighbors


def compare(ways, first, second):
    left, right = ways[first], ways[second]
    shared = sorted(set(left["nodes"]) & set(right["nodes"]))
    layers = [way["tags"].get("layer", "missing") for way in (left, right)]
    print(f"{first} -> {second} | layers {layers[0]} -> {layers[1]} | shared nodes {shared}")


if __name__ == "__main__":
    ways = read_ways(set(HIGH_LINE + PROMENADE))
    graph = build_graph(ways)

    print("Sidewalk and deck at the crossing")
    compare(ways, HIGH_LINE[0], HIGH_LINE[-1])
    for title, chain in [("Via the stairs", HIGH_LINE), ("Promenade", PROMENADE)]:
        print(f"\n{title}")
        for first, second in zip(chain, chain[1:]):
            compare(ways, first, second)

    print("\nNeighbors at the bottom of the 27 steps:", sorted(graph[2823299589]))
