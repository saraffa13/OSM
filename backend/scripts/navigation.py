"""Lesson 6. Turn consecutive walking segments into spoken instructions."""

from itertools import groupby

import networkx as nx

from route_profile import profile
from walking_network import build_network, load_extracts


def cue_key(segment):
    kind = segment["type"]
    name = segment.get("name")
    if kind in {"street", "footway"}:
        kind, name = "walk", None
    elif kind in {"approach", "bridge"} and name:
        kind = "crossing"
    return kind, name, segment.get("direction")


def navigation_cues(segments):
    cues = []
    distance = 0
    for (kind, name, direction), group in groupby(segments, key=cue_key):
        length = sum(segment["length_m"] for segment in group)
        if kind in {"stairs", "elevator", "ramp"}:
            action = f" {direction}" if direction else ""
            text = f"Take the {kind}{action}."
        else:
            surface = {"walk": "path", "elevated-path": "elevated walkway",
                       "underpass": "underpass", "approach": "approach"}.get(kind, kind)
            label = name or surface
            article = "the " if not name or name == "High Line" else ""
            slope = {"up": " uphill", "down": " downhill"}.get(direction, "")
            span = f" for {round(length)} m" if length >= 1 else ""
            text = f"Continue{slope} along {article}{label}{span}."
        cues.append({"at_m": round(distance, 2), "text": text})
        distance += length
    return cues


if __name__ == "__main__":
    graph = build_network(*load_extracts())
    for title, start, end in [("To the High Line", 8262308715, 2823299584),
                              ("Back to the sidewalk", 2823299584, 8262308715),
                              ("Brooklyn Bridge", 2350521216, 11678027435)]:
        print(title)
        path = nx.shortest_path(graph, start, end, weight="length_m")
        for cue in navigation_cues(profile(graph, path)["segments"]):
            print(f"  {cue['at_m']:7.2f} m  {cue['text']}")
