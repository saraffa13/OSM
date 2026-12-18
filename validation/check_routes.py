"""Check the running Jaunt API against the bundled NYC snapshot. Python 3.10+."""
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5174"


def point(lat, lon, surface=None):
    return dict(lat=lat, lon=lon, surface=surface)


gps = point(40.741895, -74.007719)
street = dict(gps, surface="street")
deck = point(40.7420625, -74.0077106, "elevated")
south = point(40.7413576, -74.0079048, "elevated")
east = point(40.741576, -74.0071177, "street")
manhattan = point(40.7124569, -74.0047634)
brooklyn = point(40.7006343, -73.9899444, "stairs")

cases = {
    "enter": (street, deck),
    "exit": (deck, street),
    "along": (dict(gps, surface="elevated"), south),
    "street": (street, east),
    "bridge": (manhattan, brooklyn),
    "elevator": (street, deck),
    "ambiguous": (gps, deck),
}


def run(case, mode):
    origin, destination = cases[case]
    payload = dict(origin=origin, destination=destination, mode=mode, avoid_stairs=case == "elevator")
    request = Request(BASE + "/api/route", json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if case == "ambiguous" and mode == "elevation-aware" and error.code == 422:
            detail = json.load(error)["detail"]
            assert "Several surfaces" in detail
            return None
        raise

def verify(route, expected):
    assert route["distance_m"] == expected
    points = route["geometry"]["coordinates"]
    assert route["geometry"]["type"] == "LineString" and len(points) >= 2
    for point_xy, label in [(points[0], "origin"), (points[-1], "destination")]:
        match = route["snapping"][label]
        assert point_xy == [match["lon"], match["lat"]]
    samples = route["elevation_profile"]
    assert len(samples) == len(route["segments"]) + 1
    assert round(samples[-1]["distance_m"], 2) == expected
    assert all(a["distance_m"] <= b["distance_m"] for a, b in zip(samples, samples[1:]))
    assert route["partial"] == any(s["relative_m"] is None for s in samples)
    assert route["cues"] and all(0 <= c["at_m"] <= expected for c in route["cues"])


expected = {
    "enter": (18.54, 34.24), "exit": (18.54, 34.24), "along": (62.75, 62.75),
    "street": (108.30, 61.88), "bridge": (1821.64, 1821.64),
    "elevator": (18.54, 64.96), "ambiguous": (18.54, None),
}

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so validation assertions are enabled.")
    for case, (baseline_m, aware_m) in expected.items():
        baseline = run(case, "standard")
        aware = run(case, "elevation-aware")
        verify(baseline, baseline_m)
        if case == "ambiguous":
            assert aware is None
            print("ambiguous: standard 18.54 m, aware HTTP 422")
            continue
        verify(aware, aware_m)
        segments = aware["segments"]
        kinds = {s["type"] for s in segments}
        if case in {"enter", "exit"}:
            ids = list(dict.fromkeys(s["way_id"] for s in segments))
            entry = [1054120756, 277885768, 277885769, 277885776, 277951749]
            assert ids == (entry if case == "enter" else entry[::-1])
            assert {s["type"] for s in baseline["segments"]} == {"elevated-path"}
            end = "origin" if case == "enter" else "destination"
            assert baseline["snapping"][end]["gap_m"] == 1.93
            assert aware["snapping"][end]["gap_m"] == 3.92
            up = case == "enter"
            assert (aware["ascent_m"], aware["descent_m"]) == ((4.59, 0) if up else (0, 4.59))
            assert aware["cues"][1]["text"] == ("Take the stairs up." if up else "Take the stairs down.")
        elif case == "along":
            assert kinds == {"elevated-path"} and aware["geometry"] == baseline["geometry"]
        elif case == "street":
            assert kinds == {"street"} and all(s["way_id"] == 1054120756 for s in segments)
            assert any(s["type"] == "elevator" for s in baseline["segments"])
        elif case == "bridge":
            assert aware["geometry"] == baseline["geometry"]
            assert {808611022, 808611019, 439842790, 375157261} <= {s["way_id"] for s in segments}
            assert segments[-1]["way_id"] == 1256165016 and segments[-1]["rise_m"] is None
            assert aware["partial"] and aware["cues"][-1]["text"] == "Take the stairs down."
        elif case == "elevator":
            assert "stairs" not in kinds and aware["partial"]
            assert any(s.get("node_id") == 2823300832 for s in segments)
        print(f"{case}: standard {baseline_m:.2f} m, aware {aware_m:.2f} m")

