"""Lesson 2: measure mapped paths and find the shortest walk in a small sample."""

from math import asin, cos, radians, sin, sqrt

import networkx as nx

from inspect_connections import HIGH_LINE, PROMENADE, read_map


def haversine_m(start, end):
    """Approximate surface distance in metres between two (latitude, longitude) pairs."""
    lat1, lon1 = map(radians, start)
    lat2, lon2 = map(radians, end)
    a = sin((lat2 - lat1) / 2) ** 2
    a += cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    angle = 2 * asin(sqrt(min(1.0, a)))
    return 6_371_000 * angle


def build_weighted_graph(ways, coordinates):
    # The selected examples allow walking both ways. Preserve parallel paths.
    graph = nx.MultiGraph()
    for way_id, way in ways.items():
        nodes = way["nodes"]
        for a, b in zip(nodes, nodes[1:]):
            distance = haversine_m(coordinates[a], coordinates[b])
            graph.add_edge(a, b, length_m=distance, way_id=way_id, tags=way["tags"], start=a)
    return graph


def show_route(graph, origin, destination):
    distance, path = nx.single_source_dijkstra(graph, origin, destination, weight="length_m")
    for a, b in zip(path, path[1:]):
        # Dijkstra uses the cheapest parallel edge between these two nodes.
        edge = min(graph[a][b].values(), key=lambda item: item["length_m"])
        print(f"{a} -> {b}  {edge['length_m']:6.2f} m  {edge['tags']['highway']}  way {edge['way_id']}")
    print(f"Shortest mapped distance: {distance:.2f} m")


if __name__ == "__main__":
    branches = [277885758, 1077054296, 277945777, 1077054295,
                277945774, 277945773, 277945775, 277945772]
    ways, coordinates = read_map(set(HIGH_LINE + PROMENADE + branches))
    graph = build_weighted_graph(ways, coordinates)
    print("West 14th Street sidewalk to the deck")
    show_route(graph, 8262308715, 2823299584)

    print("\nTwo forks on the High Line")
    start, end = 2823299583, 4634753632
    for path in nx.all_simple_paths(graph, start, end):
        length = nx.path_weight(graph, path, weight="length_m")
        print(f"{len(path) - 1} edges, {length:.2f} m")
    show_route(graph, start, end)
