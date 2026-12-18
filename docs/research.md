# Phase 1 · Can a pedestrian change levels here?

17 December 2026 · Desk research and direct inspection of four OSM extracts. These observations describe mapped connections. They do not establish current opening hours or elevator service.

## Read the map like a routing engine

In [OSM's data model](https://wiki.openstreetmap.org/wiki/Elements), a **node** has an ID and coordinates. A **way** lists node IDs in order. A **relation** groups objects with roles. **Tags** attach meaning to any of them. A walking graph can start with one edge per consecutive pair of node IDs on a permitted linear way. A bend in a path needs a node too, so many nodes are just shape points.

### A crossing and an entrance on West 14th Street

Open [Overpass Turbo](https://overpass-turbo.eu/), paste this query, run it and zoom to the results. Click each line to inspect its tags. Switch to Data to compare the node lists. The query uses live data, so IDs may change after edits.

```overpass
[out:json][timeout:25];
way(id:1054120756,277885768,277885769,277885776,277951749);
out body geom;
```

**Try predicting the route first.** The [sidewalk](https://www.openstreetmap.org/way/1054120756) crosses the [elevated walkway](https://www.openstreetmap.org/way/277951749) in plan view. Can a walker turn there?

The sidewalk segment 8262308719–8262308715 crosses the deck segment 2823299584–2845937086. The two ways have zero shared node IDs. Splitting both lines at that crossing would invent a junction. Here is a connected alternative verified by comparing adjacent ways in the local XML.

| Way | Meaning | Shared node with next row |
|---|---|---|
| 1054120756 | Sidewalk | 8262308719 |
| [277885768](https://www.openstreetmap.org/way/277885768) | Short approach named High Line, no layer | 2823299589 |
| [277885769](https://www.openstreetmap.org/way/277885769) | Steps, 27 mapped steps, incline up, layer 1 | 2823299590 |
| [277885776](https://www.openstreetmap.org/way/277885776) | Upper footway, layer 2 | 371247825 |
| 277951749 | High Line deck, bridge=yes, layer 2 | — |

The name starts before the climb. Classifying by name alone would announce arrival too early. Walking this chain backwards changes the instruction to “Take the stairs down to West 14th Street.”

Other evidence worth retaining

- [Park relation 7141751](https://www.openstreetmap.org/relation/7141751) describes a multipolygon with height 7.5 and min_height 5.5. These describe the structure. Neither is a surveyed walking elevation. The park outline is not a walking route.
- At Gansevoort, [steps 277885759](https://www.openstreetmap.org/way/277885759) lead down from way 277885764 via landing 277885760 to steps 277885761. Both flights have ramp=no. Keep the landing in geometry but combine the descent into one instruction.
- [Elevator node 2823300832](https://www.openstreetmap.org/node/2823300832) has level=1;3 and touches ways 1184565792 and 277885775. [Elevator way 1275409962](https://www.openstreetmap.org/way/1275409962) is a closed outline with level=1;4. Check entrances individually. Never route around the perimeter as if that were a lift ride. Treat the [park map](https://s3.amazonaws.com/production.assets.thehighline.org/map_pdfs/park_map-1429207108.pdf) as historical context only.

### Brooklyn Bridge from Manhattan to Brooklyn

Repeat the query with the following IDs. Adjacent ways share nodes in this order. This is one inspected chain, not a route to embed in application logic.

```overpass
[out:json][timeout:25];
way(id:32922945,439842773,808611022,808611019,439842790,439842783,375157261,439842787,439842769,808611045,808611044,808611040,808611039,432550260,40534362,808611023,1256165015,1256165016);
out body geom;
```

- [NYC DOT](https://www.nyc.gov/html/dot/html/infrastructure/brooklyn-bridge.shtml) distinguishes pedestrian, vehicle and bicycle infrastructure. [Bridge relation 14075750](https://www.openstreetmap.org/relation/14075750) includes several promenade ways. [Relation 3007378](https://www.openstreetmap.org/relation/3007378) is a bicycle route despite having the same bridge name.
- [808611022](https://www.openstreetmap.org/way/808611022) on layer 3 meets [808611019](https://www.openstreetmap.org/way/808611019) at 7561173747. This embankment has no layer and connects at 5282235164 to [439842790](https://www.openstreetmap.org/way/439842790) on layer 4. Preserve the continuous approach. Do not announce a climb based on a layer change.
- Manhattan side stairs 1228693965 join via 526503348. On the Brooklyn side [stairs 1256165016](https://www.openstreetmap.org/way/1256165016) say “Brookyln Bridge Promenade” in the snapshot. Exact name filtering loses this exit. Check foot access and connectivity. No ramp was confirmed by these examples.

## How to interpret tags

| Signal | Decision |
|---|---|
| [layer](https://wiki.openstreetmap.org/wiki/Key:layer), bridge, tunnel | Relative ordering and structure context. Never multiply layer by a floor height. A missing layer alone cannot identify street level. |
| [level](https://wiki.openstreetmap.org/wiki/Key:level), highway=elevator | Local floor identifiers. Separate stops where known and represent an explicit lift transition. Flag unresolved stops. |
| highway=steps, ramp, [incline](https://wiki.openstreetmap.org/wiki/Key:incline) | Interpret incline along way order and reverse its sign on reverse travel. A ramp alongside steps needs evidence of pedestrian suitability. A bicycle channel alone does not establish step-free access. |
| foot, access, barriers, area | Check pedestrian permission before routing. Exclude unsupported area geometry. Check restrictions even at a shared node. |
| [ele](https://wiki.openstreetmap.org/wiki/Key:ele) | Check units, reference datum and whether it describes the walking surface before using it. |

## Can we measure the climb?

Across the four extracts, deduplicating by way ID and filtering highway=footway by exact name gave 25 High Line ways and 26 Brooklyn Bridge Promenade ways. **Zero of those 51 ways had ele or incline.** This count excludes steps and node tags. It does not imply flat terrain.

| Source | Availability and accuracy | Use |
|---|---|---|
| [SRTM / NASADEM guide](https://lpdaac.usgs.gov/documents/2237/NASADEM_User_Guide_V13.pdf) | Public global land data within mission coverage, roughly 30 m sampling. SRTM mission requirement of 16 m absolute vertical error at 90% is not a local accuracy measurement. | Too coarse to separate a sidewalk and deck. Radar can also capture buildings. |
| [NYC 2017 LiDAR products](https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_LiDAR_Summary.md) | City lists 1 ft resolution. [NOAA](https://coast.noaa.gov/htdata/raster5/elevation/NYC_topobathy_BE_DEM_2017_9307/NYC_topobathy_dem_BE_2017_m9307_met_forHumans.html) reports 0.074 m non-vegetated vertical accuracy at 95% confidence on ground checks. This does not validate deck elevations. | [Bare-earth DEM](https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_BareEarthDigitalElevationModel.md) removes structures. Highest returns may be trees or cables. Classified point clouds are promising after isolating the correct surface and checking units and datum. |

For the prototype, prefer validated surface anchors. Otherwise label estimates explicitly, keep a consistent reference, interpolate by walking distance only along a coherent surface and show gaps where unsupported. Never use water level for the bridge or infer a numeric slope from “up”. Obtaining defensible height anchors remains a build task.

## Prototype height assumptions

The profile starts at 0 m relative to the origin. The West 14th Street staircase has 27 mapped steps. A demonstration assumption of 0.17 m per step gives 4.59 m of rise. This does not establish deck elevation above sea level. Split edges receive a proportional share of the full way's step count.

The [Library of Congress HAER record, page 3](https://tile.loc.gov/storage-services/master/pnp/habshaer/ny/ny1200/ny1234/data/ny1234data.pdf#page=3) lists a 3.25% roadway grade. The demo applies that slope as a rough proxy on each side of the midpoint of promenade way 375157261. It ignores vertical curves and variations between the roadway, approaches and walkway. The height function uses a fixed geographic axis so different trips share a crest. Do not treat these estimates as surveyed pedestrian grades.

Unmeasured ordinary segments default to assumed flat. Unsupported stairs, inclines, ramps and lift rides break the relative profile. In partial results, ascent and descent sum only modelled segments.

## Routing decision

OpenRouteService supports walking directions, [steepness extras](https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/extra-info/) and [elevation output and snapping radii](https://github.com/GIScience/openrouteservice/blob/main/ors-api/src/main/java/org/heigit/ors/api/requests/routing/RouteRequest.java). A radius bounds the search but does not express “I am on the upper walkway.” This is a documentation review. We have not reproduced an ORS failure.

Use a local NetworkX multigraph with OSM preprocessing and route postprocessing. Preserve parallel ways and original IDs. Compare nearest horizontal edge against surface-aware snapping on the same permitted network with the same distance cost. Project onto edges, keeping overlapping surfaces separate. Ask for surface context or report ambiguity for close candidates. Both modes may legitimately agree.

Preprocessing gives control over restrictions and connectors before shortest-path search. Postprocessing can group cues but cannot repair a wrong starting surface without rerouting. Modifying ORS would increase build complexity for two small regions. A local graph requires us to implement and test access rules ourselves.

**First tests** — preserve the five-way entrance, forbid a direct turn at the crossing, reverse the stair instruction, preserve the embankment and find the misspelled exit. See the [validation report](validation.md) for the completed checks and observed failures.

## Reproduce the data inspection

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Raw files in `data/raw` are unmodified OSM API responses. Each XML bounds element records the query box. Download links use west, south, east, north order.

[highline.osm](https://api.openstreetmap.org/api/0.6/map?bbox=-74.009,40.739,-74.005,40.742) · [chelsea.osm](https://api.openstreetmap.org/api/0.6/map?bbox=-74.011,40.7419,-74.005,40.745) · [bridge.osm](https://api.openstreetmap.org/api/0.6/map?bbox=-74.0065,40.705,-73.988,40.7135) · [brooklyn.osm](https://api.openstreetmap.org/api/0.6/map?bbox=-73.996,40.697,-73.987,40.705)

Merge overlapping extracts by element type and ID. Check versions for conflicts. Relations may extend outside the bounding boxes. Coverage is limited to the southern High Line and the bridge corridor.
