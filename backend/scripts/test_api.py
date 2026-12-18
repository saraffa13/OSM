import unittest

import httpx

from api import app, lifespan


STREET = {"lat": 40.741895, "lon": -74.007719, "surface": "street"}
DECK = {"lat": 40.7420625, "lon": -74.0077106, "surface": "elevated"}


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        await self.enterAsyncContext(lifespan(app))
        self.client = await self.enterAsyncContext(httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ))

    async def route(self, **changes):
        body = {"origin": STREET, "destination": DECK, "mode": "elevation-aware", **changes}
        return await self.client.post("/api/route", json=body)

    async def test_modes_and_stair_exclusion(self):
        baseline = (await self.route(mode="standard")).json()
        self.assertEqual(baseline["distance_m"], 18.54)
        self.assertEqual(baseline["snapping"]["origin"]["surface"], "elevated")
        route = (await self.route()).json()
        self.assertEqual(route["distance_m"], 34.24)
        self.assertEqual(route["geometry"]["coordinates"][-1], [DECK["lon"], DECK["lat"]])
        self.assertEqual(route["ascent_m"], 4.59)
        self.assertEqual(route["cues"][1]["text"], "Take the stairs up.")
        lift = (await self.route(avoid_stairs=True)).json()
        self.assertTrue(lift["partial"])
        self.assertIn("elevator", [s["type"] for s in lift["segments"]])
        self.assertNotIn(-1, app.state.networks[False])

    async def test_same_edge(self):
        a = {"lat": 40.74192, "lon": -74.007737, "surface": "elevated"}
        b = {"lat": 40.74197, "lon": -74.007728, "surface": "elevated"}
        for origin, destination in [(a, b), (b, a)]:
            data = (await self.route(origin=origin, destination=destination)).json()
            self.assertEqual(len(data["segments"]), 1)
            self.assertAlmostEqual(data["distance_m"], 5.61, delta=0.05)

    async def test_errors(self):
        for invalid in [{"mode": "car"}, {"origin": {"lat": 91, "lon": 0}},
                        {"origin": {"lat": 0, "lon": 0}}, {"origin": {**STREET, "surface": None}}]:
            self.assertEqual((await self.route(**invalid)).status_code, 422)
        disconnected = await self.route(destination={"lat": 40.707174, "lon": -73.9982175, "surface": "elevated"})
        self.assertEqual(disconnected.status_code, 404)
