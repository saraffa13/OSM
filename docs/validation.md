# Route validation and failure analysis

18 December 2026

At West 14th Street, the nearest path put a simulated street-level walker on the High Line. The baseline skipped the staircase when entering the park and added an unnecessary elevator ride on a sidewalk trip. Supplying the walking surface corrected both routes without changing the shortest-path algorithm.

## What was tested

The [HTTP check](../validation/check_routes.py) ran seven requests in each mode against the Compose service at 127.0.0.1:5174. Thirteen routes returned HTTP 200. The remaining request correctly returned 422 for ambiguous input. The checks cover snapped endpoints, GeoJSON, cumulative distance, elevation gaps, cue positions and scenario-specific OSM IDs. Expected distances are regression values for the bundled snapshot. The independent checks of connectivity come from the [OSM inspection](research.md).

| Trip and expected behavior | Standard 2D | Elevation-aware | Observed evidence |
|---|---:|---:|---|
| Stay on the High Line | 62.75 m | 62.75 m | Identical geometry. Every segment was an elevated path. |
| Enter via the West 14th Street stairs | 18.54 m | 34.24 m | Only the aware route included way 277885769 and a stair ascent cue. |
| Return to street level | 18.54 m | 34.24 m | The aware route reversed the way sequence and announced descent. |
| Walk east on the sidewalk | 108.30 m | 61.88 m | Baseline used elevator node 2823300832. Aware stayed on sidewalk 1054120756 throughout. |
| Cross from Manhattan to Brooklyn | 1,821.64 m | 1,821.64 m | Identical geometry over promenade way 375157261 and the Brooklyn staircase. Profile partial. |
| Enter with stairs excluded | 18.54 m | 64.96 m | Baseline started upstairs. Aware used elevator 2823300832, with no stairs and unknown rise. |
| Omit the origin surface at the crossing | 18.54 m | HTTP 422 | Aware requested a surface. Choosing Street reproduced the 34.24 m entry. |

Distances start at the matched point, exclude the GPS offset and measure horizontal travel. Agreement is expected when both modes identify the same endpoints. Identical lengths alone would not establish correct connectivity.

## Failure 1. The nearest line skipped a required climb

**Reproduce.** Use [the entry request](high-line.json). The simulated GPS reading is (40.741895, -74.007719). The walker is on the sidewalk and wants to reach (40.7420625, -74.0077106) on the deck. Change only the mode. Both runs use the same network, coordinates and edge costs.

**Cause.** The nearest point on elevated way 277951749 was 1.93 m away in plan view. The sidewalk was 3.92 m away. Standard snapping ignored the surface hint and started on the deck. Dijkstra then returned a valid path for the wrong origin. The sidewalk crosses that deck way without sharing a node, so adding a junction at the crossing would introduce a second error.

**Fix.** [Snapping](../backend/scripts/snapping.py) projects each endpoint onto eligible segments within 25 m. Aware mode first filters by the requested surface. Without a hint, multiple known surfaces within 3 m of the best gap trigger clarification. These thresholds are prototype choices. Splitting only the matched way on a request-local graph preserves other levels and edge direction. The same distance-weighted search then finds the entrance.

**Check.** The aware response followed the mapped way sequence below. The walker reached the stairs after 12.42 m, climbed 27 mapped steps and continued on the deck. On the reverse trip the cue changed from “up” to “down”.

| Way | Function | Shared node with next way |
|---|---|---|
| 1054120756 | Sidewalk | 8262308719 |
| 277885768 | Entrance approach | 2823299589 |
| 277885769 | Stairs | 2823299590 |
| 277885776 | Upper connection | 371247825 |
| 277951749 | High Line deck | End |

**Residual risk.** Unknown surfaces do not participate in the ambiguity count. An incorrect hint, absent bridge tag or false shared node can still produce a bad match. The baseline is this project's nearest-edge implementation. No OpenRouteService failure was reproduced.

## Failure 2. An exit can disappear under exact-name filtering

The real [Brooklyn exit](https://www.openstreetmap.org/way/1256165016) is spelled “Brookyln Bridge Promenade” in the snapshot. Exact matching on “Brooklyn Bridge Promenade” would exclude it. The importer uses pedestrian tags and shared node IDs for connectivity, and classification handles steps before structural labels. Both routes retained this exit. Some other classifications and the bridge height model still depend on recognizable names.

The same crossing passes from layer 3 through embankment way 808611019, which has no explicit layer, to layer 4. Rejecting all layer changes would cut this continuous path. The bridge test checks for all three ways. The exit's incline gives a descent direction but its rise is unknown. The reported 33.51 m ascent and 25.14 m descent cover modelled segments only and are not field measurements.

## Incomplete data experiment

The [graph test](../backend/scripts/test_walking_network.py) removes tags in memory from a copy of the West 14th Street stairs. The raw XML stays intact. This isolates missing geographic data from the separate missing GPS surface case.

| Available information | Expected and observed cue | Estimated rise |
|---|---|---:|
| 27 steps and upward incline | Take the stairs up. | 4.59 m |
| Step count removed | Take the stairs up. | Unknown |
| Step count and incline removed | Take the stairs. | Unknown |

The path still uses the staircase. Both incomplete cases return a partial profile and a null relative height after the gap. The known case assumes 0.17 m per step. A zero sum over known segments does not mean an elevator or unmeasured staircase is flat.

## Reproduce the checks

Start the app with `docker compose up`. In a second terminal at the repository root, use Python 3.10+ for the standard-library HTTP check. The graph and API tests require the project Python environment. Run the Chrome tests from the frontend directory with its npm dependencies installed.

```powershell
python validation/check_routes.py
.\.venv\Scripts\python.exe -m unittest discover -s backend/scripts -v
Set-Location frontend
$env:JAUNT_URL = "http://127.0.0.1:5174"
npx.cmd playwright test --workers=1
```

All 14 HTTP outcomes matched expectations. All 15 Python tests and 3 Chrome tests passed. The browser tests cover the packaged map and docs with outside requests blocked, reversal, stair exclusion, mobile presets and ambiguity recovery. These are snapshot and software checks. They do not establish current park access, elevator availability, wheelchair suitability, or surveyed elevation accuracy. No field walk or audible playback test was performed.
