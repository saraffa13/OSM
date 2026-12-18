import unittest

import networkx as nx

from walking_network import build_network, is_walking_way, load_extracts
from snapping import insert_match, snap
from route_profile import profile
from navigation import navigation_cues
from route_profile import profile


class WalkingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nodes, ways = load_extracts()
        cls.graph = build_network(nodes, ways)
        cls.no_steps = build_network(nodes, ways, avoid_stairs=True)

    def test_high_line(self):
        distance, path = nx.single_source_dijkstra(self.graph, 8262308715, 2823299584, weight="length_m")
        self.assertAlmostEqual(distance, 41.60, places=2)
        self.assertIn((2823299589, 2823299590), zip(path, path[1:]))
        self.assertFalse(self.graph.has_edge(8262308715, 2823299584))

    def test_high_line_cues(self):
        path = nx.shortest_path(self.graph, 8262308715, 2823299584, weight="length_m")
        for route, direction in [(path, "up"), (path[::-1], "down")]:
            cues = navigation_cues(profile(self.graph, route)["segments"])
            self.assertEqual(len(cues), 3)
            self.assertEqual(cues[1]["text"], f"Take the stairs {direction}.")

    def test_direction_without_step_count(self):
        for path, direction in [([473364897, 11678027435], "down"), ([11678027435, 473364897], "up")]:
            result = profile(self.graph, path)
            self.assertTrue(result["partial"])
            self.assertEqual(navigation_cues(result["segments"])[0]["text"], f"Take the stairs {direction}.")

    def test_stair_direction_and_partial_flight(self):
        graph = self.graph.copy()
        a, b = 2823299589, 2823299590
        self.assertAlmostEqual(profile(graph, [a, b])["ascent_m"], 4.59)
        self.assertAlmostEqual(profile(graph, [b, a])["descent_m"], 4.59)
        mid = tuple((x + y) / 2 for x, y in zip(graph.nodes[a]["point"], graph.nodes[b]["point"]))
        insert_match(graph, snap(graph, mid, "stairs"), -1)
        self.assertAlmostEqual(profile(graph, [-1, b])["ascent_m"], 4.59 / 2)
        self.assertAlmostEqual(profile(graph, [b, -1, a])["descent_m"], 4.59)

    def test_bridge_profile(self):
        path = nx.shortest_path(self.graph, 2350521216, 11678027435, weight="length_m")
        result = profile(self.graph, path)
        self.assertGreater(result["ascent_m"], 0)
        self.assertGreater(result["descent_m"], 0)
        self.assertTrue(result["partial"])
        self.assertAlmostEqual(result["ascent_m"], profile(self.graph, path[::-1])["descent_m"])

    def test_stair_direction_and_partial_flight(self):
        graph = self.graph.copy()
        a, b = 2823299589, 2823299590
        self.assertAlmostEqual(profile(graph, [a, b])["ascent_m"], 4.59)
        self.assertAlmostEqual(profile(graph, [b, a])["descent_m"], 4.59)
        mid = tuple((x + y) / 2 for x, y in zip(graph.nodes[a]["point"], graph.nodes[b]["point"]))
        insert_match(graph, snap(graph, mid, "stairs"), -1)
        self.assertAlmostEqual(profile(graph, [-1, b])["ascent_m"], 4.59 / 2)
        self.assertAlmostEqual(profile(graph, [b, -1, a])["descent_m"], 4.59)

    def test_bridge_profile(self):
        path = nx.shortest_path(self.graph, 2350521216, 11678027435, weight="length_m")
        result = profile(self.graph, path)
        self.assertGreater(result["ascent_m"], 0)
        self.assertGreater(result["descent_m"], 0)
        self.assertTrue(result["partial"])
        self.assertAlmostEqual(result["ascent_m"], profile(self.graph, path[::-1])["descent_m"])

    def test_same_gps_different_surfaces(self):
        gps = (40.741895, -74.007719)
        with self.assertRaisesRegex(ValueError, "Several surfaces"):
            snap(self.graph, gps)
        for aware, expected in [(False, "elevated"), (True, "street")]:
            match = snap(self.graph, gps, "street", aware=aware)
            self.assertEqual(match.surface, expected)
            graph = self.graph.copy()
            start = insert_match(graph, match, -1)
            path = nx.shortest_path(graph, start, 2823299584, weight="length_m")
            self.assertEqual((2823299589, 2823299590) in list(zip(path, path[1:])), aware)
        self.assertNotIn(-1, self.graph)

    def test_outside_coverage(self):
        with self.assertRaisesRegex(ValueError, "No matching"):
            snap(self.graph, (0, 0))

    def test_stair_exclusion(self):
        self.assertFalse(any(e["tags"]["highway"] == "steps" for _, _, e in self.no_steps.edges(data=True)))
        path = nx.shortest_path(self.no_steps, 8262308715, 2823299584, weight="length_m")
        self.assertIn(2823300832, path)
        cues = navigation_cues(profile(self.no_steps, path)["segments"])
        self.assertIn("Take the elevator.", [cue["text"] for cue in cues])
        self.assertTrue(profile(self.no_steps, path)["partial"])
        self.assertTrue(profile(self.no_steps, path)["partial"])

    def test_promenade(self):
        path = nx.shortest_path(self.graph, 2350521216, 11678027435, weight="length_m")
        self.assertIn(7561173747, path)
        self.assertIn(5282235164, path)
        self.assertIn(1390643946, path)

    def test_restricted_ways(self):
        for tags in [{"access": "private"}, {"foot": "no"}, {"area": "yes"}]:
            self.assertFalse(is_walking_way({"highway": "footway", **tags}))

    def test_blocked_node_and_direction(self):
        nodes = {n: {"tags": {}, "point": (40, -74 + n / 1000)} for n in range(4)}
        nodes[1]["tags"]["barrier"] = "gate"
        ways = {10: {"nodes": [0, 1, 2, 3], "tags": {"highway": "footway", "oneway:foot": "yes"}}}
        self.assertEqual(list(build_network(nodes, ways).edges()), [(2, 3)])
