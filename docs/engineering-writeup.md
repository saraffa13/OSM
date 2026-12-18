# Routing above and below the High Line

At West 14th Street, a walker on the sidewalk can be closer on a flat map to the High Line than to the sidewalk itself. In the test case, choosing the nearest path skipped 27 steps. Matching the starting level restored the climb without changing the shortest-path search.

## Why the route starts on the wrong level

The same simulated GPS reading projects 1.93 m from the deck and 3.92 m from the sidewalk. The [deck](https://www.openstreetmap.org/way/277951749) and [sidewalk](https://www.openstreetmap.org/way/1054120756) cross in plan view but share no OSM node. The actual entrance connects them through an approach, [stairs](https://www.openstreetmap.org/way/277885769) and an upper path. The 18.54 m baseline route begins upstairs. The 34.24 m route reaches the stairs after 12.42 m and finishes on the same deck.

## Where the routing decision belongs

OpenRouteService exposes [steepness information](https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/extra-info/) and snapping radii. A search radius alone cannot tell which surface the walker occupies. Rewriting instructions after routing cannot restore a missed entrance. For two small areas, a local NetworkX graph gave direct control over endpoint selection without maintaining a routing engine fork. The comparison tests our own baseline. We reviewed OpenRouteService documentation without benchmarking the service.

The importer merges four OpenStreetMap (OSM) extracts by object ID and version, filters pedestrian access and preserves parallel, directed edges. Shared nodes define possible turns. A geometric crossing creates no connection. The graph retains 7,896 nodes and 17,358 directed edges. Excluding stairs removes those edges before search.

Both modes project coordinates onto segments within 25 m. Standard mode chooses the nearest. Aware mode filters by the requested surface. With no hint, it asks for clarification if distinct known surfaces fall within 3 m of the best match. Temporary nodes split only the selected edges on a per-request copy. Dijkstra minimizes horizontal metres in both modes. Scanning and copying the graph is feasible here but would need a spatial index and lighter updates at city scale.

## What the routes showed

| Walk | Standard 2D | Aware | Evidence |
|---|---:|---:|---|
| Along the High Line | 62.75 m | 62.75 m | Both stayed on the deck. |
| Enter or exit | 18.54 m | 34.24 m | Reversing changed the stair cue. |
| Sidewalk only | 108.30 m | 61.88 m | Aware avoided an elevator detour. |
| Brooklyn Bridge | 1,821.64 m | 1,821.64 m | Both retained the Brooklyn exit. |
| Stairs excluded | 18.54 m | 64.96 m | Aware used a mapped elevator. |
| No surface hint | 18.54 m | HTTP 422 | Aware requested clarification. |

On the sidewalk trip, the same matching error made the baseline route 46.42 m longer. The baseline started above the street and sent the walker down by elevator. The corrected route stayed on a single sidewalk. On the bridge, preserving a shared-node connection across layers 3 and 4 kept the promenade continuous despite a missing layer on the intervening embankment.

## How much of the climb is known?

None of the 51 footways named High Line or Brooklyn Bridge Promenade had elevation or incline tags. OSM [layer](https://wiki.openstreetmap.org/wiki/Key:layer) describes relative ordering. [SRTM](https://lpdaac.usgs.gov/documents/2237/NASADEM_User_Guide_V13.pdf) samples roughly every 30 m, and [NYC’s bare-earth model](https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_BareEarthDigitalElevationModel.md) removes structures. Neither resolves stacked walking surfaces. The prototype measures height relative to the start and assumes ordinary unmeasured paths are flat.

At West 14th Street, 27 steps times an assumed 0.17 m gives 4.59 m of rise. For Brooklyn Bridge, a [historical roadway grade](https://tile.loc.gov/storage-services/master/pnp/habshaer/ny/ny1200/ny1234/data/ny1234data.pdf#page=3) of 3.25% approximates the slope on either side of midspan. The Brooklyn exit lacks a step count. The profile marks that gap. Its 33.51 m ascent and 25.14 m descent cover only the modelled sections.

## What happens when evidence is missing?

The cue generator prioritizes actions such as stairs over bridge tags and groups consecutive segments by action and direction. A browser can read the resulting instructions aloud. Removing the stair count in a test preserved “Take the stairs up” but left the rise unknown. Removing incline too produced “Take the stairs.” Reversing travel reverses a known incline.

All 14 HTTP outcomes matched expectations across seven paired cases. Fifteen Python tests and three browser tests passed. These checks verify the bundled network. Missing surface tags can still hide ambiguity, and neither live access nor deck heights were field-verified. The next accuracy check would compare predicted heights with surveyed walkway points.
