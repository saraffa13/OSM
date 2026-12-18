"""Lesson 5. Annotate a routed path with relative height estimates in metres."""

from math import cos, radians

import networkx as nx

from walking_network import build_network, load_extracts


def classify(tags):
    # A staircase can itself sit on a bridge. Keep the walking action first.
    if tags.get("highway") in {"steps", "elevator"}:
        return "stairs" if tags["highway"] == "steps" else "elevator"
    if tags.get("ramp") == "yes" or tags.get("footway") == "ramp":
        return "ramp"
    if tags.get("tunnel") in {"yes", "passage", "underpass"}:
        return "underpass"
    if tags.get("bridge") not in (None, "no"):
        return "elevated-path" if tags.get("name") == "High Line" else "bridge"
    if tags.get("embankment") == "yes" or tags.get("name") == "Brooklyn Bridge Promenade":
        return "approach"
    if tags.get("footway") in {"sidewalk", "crossing"} or tags.get("highway") == "residential":
        return "street"
    return "footway"


def bridge_height(point):
    # Local axis through the two ends of the central promenade way (OSM 375157261).
    # Approximate the roadway's 3.25% grade on either side of midspan.
    lat, lon = point
    x = (lon + 73.99635125) * 111195 * cos(radians(40.7056916))
    y = (lat - 40.7056916) * 111195
    return -abs(0.69 * x - 0.724 * y) * 0.0325


def rise(graph, a, b, edge):
    tags = edge["tags"]
    direction = 1 if edge["start"] == a else -1
    incline = tags.get("incline", "")
    if incline.endswith("%"):
        try:
            grade = float(incline[:-1])
        except ValueError:
            pass
        else:
            return direction * edge["length_m"] * grade / 100, "mapped grade"
    if tags.get("highway") == "steps" and incline in {"up", "down"}:
        count = tags.get("step_count", "")
        if count.isdigit() and edge["way_length_m"] > 0:
            # step_count describes the whole way, including when snapping split an edge.
            share = edge["length_m"] / edge["way_length_m"]
            sign = direction if incline == "up" else -direction
            return sign * int(count) * 0.17 * share, "estimated: 17 cm per step"
    if tags.get("name") == "Brooklyn Bridge Promenade":
        delta = bridge_height(graph.nodes[b]["point"]) - bridge_height(graph.nodes[a]["point"])
        return delta, "estimated: roadway grade proxy"
    if incline or classify(tags) in {"stairs", "ramp", "elevator"}:
        return None, "unknown rise"
    return 0, "assumed flat"


def profile(graph, path):
    segments = []
    samples = [{"distance_m": 0, "relative_m": 0}]
    distance = height = ascent = descent = 0
    for a, b in zip(path, path[1:]):
        edge = min(graph[a][b].values(), key=lambda item: item["length_m"])
        if segments and graph.nodes[a]["tags"].get("highway") == "elevator":
            segments.append({"type": "elevator", "node_id": a, "length_m": 0,
                             "rise_m": None, "source": "unknown rise"})
            height = None
            samples.append({"distance_m": distance, "relative_m": None})
        delta, source = rise(graph, a, b, edge)
        incline = edge["tags"].get("incline")
        direction = None
        if delta:
            direction = "up" if delta > 0 else "down"
        elif incline in {"up", "down"}:
            # A mapped direction is useful even without a measurable height.
            direction = "up" if (incline == "up") == (edge["start"] == a) else "down"
        segments.append({"type": classify(edge["tags"]), "way_id": edge["way_id"],
                         "name": edge["tags"].get("name"), "direction": direction,
                         "length_m": edge["length_m"], "rise_m": delta, "source": source})
        distance += edge["length_m"]
        height = None if height is None or delta is None else height + delta
        if delta is not None:
            ascent += max(delta, 0)
            descent += max(-delta, 0)
        samples.append({"distance_m": distance, "relative_m": height})
    return {"segments": segments, "samples": samples, "ascent_m": ascent,
            "descent_m": descent, "partial": height is None}


if __name__ == "__main__":
    network = build_network(*load_extracts())
    for label, start, end in [("Up", 8262308715, 2823299584), ("Down", 2823299584, 8262308715),
                              ("Bridge", 2350521216, 11678027435)]:
        path = nx.shortest_path(network, start, end, weight="length_m")
        result = profile(network, path)
        print(f"{label}: estimated ascent {result['ascent_m']:.2f} m, descent {result['descent_m']:.2f} m, partial={result['partial']}")
        if label == "Up":
            for segment in result["segments"]:
                print(f"  {segment['type']:14} {segment['length_m']:5.2f} m   {segment['source']}")
