import unittest

import networkx as nx

from walking_network import build_network, is_walking_way, load_extracts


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

    def test_stair_exclusion(self):
        self.assertFalse(any(e["tags"]["highway"] == "steps" for _, _, e in self.no_steps.edges(data=True)))
        path = nx.shortest_path(self.no_steps, 8262308715, 2823299584, weight="length_m")
        self.assertIn(2823300832, path)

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
