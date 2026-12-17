# Jaunt Engineering Assignment: Elevation-Aware Pedestrian Routing & Navigation Cues

| Field | Details |
| :--- | :--- |
| **From** | Chandrasekar Subramanian (Jaunt) |
| **Submission Date** | 18-Dec-2026 |
| **Focus Locations** | The High Line & Brooklyn Bridge (New York City) |
| **AI Tools** | Fully allowed and encouraged |
| **Evaluation Focus** | Researching unfamiliar problems, evaluating technical approaches, architectural decision-making, and translating decisions into a working prototype |

---

## 1. The Problem

Traditional pedestrian routing systems using OpenStreetMap (OSM) and engines such as OpenRouteService (ORS) struggle with vertical structures (e.g., walking on the High Line above Manhattan's streets or crossing the Brooklyn Bridge pedestrian promenade). Common failures include:

* Incorrectly routing someone from an elevated walkway onto a street directly beneath it.
* Assuming two geographically overlapping pathways are physically connected.
* Ignoring actual stairs, ramps, or elevators used to enter or exit an elevated structure.
* Failing to explain elevation changes through appropriate navigation instructions.

**Core Challenge:** Design and implement a working prototype that understands vertical relationships (network connectivity, geographic topology, routing correctness, and navigation intelligence) and generates accurate pedestrian routes with appropriate navigation cues.

---

## 2. Expected Outcome

Build a self-contained application demonstrating the difference between **traditional 2D routing** and **elevation-aware pedestrian routing**. Your solution should:

1. **Respect vertical connectivity:** Generate routes that remain on elevated structures where appropriate and enter/exit only through valid access points.
2. **Provide an elevation profile:** Show ascents, descents, and changes in height.
3. **Classify route segments:** Categorize segments such as `street`, `stairs`, `ramp`, `elevated-path`, `bridge`, and `underpass`.
4. **Generate natural-language navigation cues:** Explain meaningful changes in level.
   > **Illustrative examples (not prescribed wording):**
   > * *"Take the stairs up to the High Line at Gansevoort Street."*
   > * *"Continue along the Brooklyn Bridge pedestrian promenade. The path climbs gradually ahead."*

> **Special Note:** Highlight the difference between a route taken **on the High Line** versus a route taken **on the road at the same location**.

---

## 3. Part One — Research & Investigation

Before implementation, investigate and document the following areas:

### OpenStreetMap (OSM) Data
* How OSM represents elevated structures and pedestrian access.
* Relevant tags and concepts: `layer`, `level`, `bridge`, `ele`, `incline`, `highway=steps`, ramps, elevators, and access points.
* Connectivity between pedestrian pathways at different levels.

### Routing Engines
* What ORS (or a comparable routing engine) already supports out of the box.
* Where additional engineering is necessary, with clear documentation of the chosen engine's limitations.

### Elevation Data
* Potential sources such as SRTM, digital elevation models (DEMs), and NYC LiDAR data.
* Accuracy, resolution, availability, and the limitations of using terrain elevation for elevated pedestrian structures.

### Real-World Validation
* Inspect the **High Line** and **Brooklyn Bridge** directly in OSM.
* Identify relevant ways, relations, access points, and any missing or questionable data.
* Document which data sources you trust and why.

---

## 4. Part Two — Architecture & Technical Decisions

Design your approach before writing code. Clearly explain:

* **Multi-elevation representation:** How you represent pedestrian paths across multiple elevations.
* **Invalid connection prevention:** How you prevent invalid transitions between vertically separated paths.
* **Access point detection:** How you identify legitimate entry and exit points.
* **Elevation profiling:** How you calculate or approximate elevation profiles.
* **Segment classification:** How you classify individual route segments.
* **Audio cue generation:** How you transform route data into meaningful natural-language cues.
* **Engine integration:** How you integrate with an existing routing engine (evaluate preprocessing the graph, modifying the engine, postprocessing outputs, or a hybrid approach).

*Explain why you chose your architecture, what alternatives you rejected, and how you handle data quality issues (missing OSM tags, inaccurate elevations, and other limitations).*

---

## 5. Part Three — Build a Working Prototype

Deliver a locally runnable solution with these four components:

### A. Dockerized Application
* Must start cleanly with a single command:
  ```bash
  docker compose up
  ```
* Include all necessary services plus a small relevant OSM extract or prebuilt routing graph.
* Require **no additional manual configuration**.

### B. Working HTTP API
* **Inputs:** `origin`, `destination`, and `routing mode` (standard 2D vs. elevation-aware).
* **Outputs:**
  * Walking route geometry
  * Elevation profile
  * Segment classifications
  * Navigation cues

### C. Visual Comparison
* Clearly show the difference between the standard 2D route and the elevation-aware route.
* A lightweight map UI, side-by-side visualization, or well-structured GeoJSON output with an elevation profile is sufficient.
* Visual polish is not required—the engineering difference should be immediately obvious.

### D. Real Geographic Data
* Use genuine walking-network data (no artificial straight-line connections).
* Precomputed data or cached routes are acceptable as long as the routing and elevation logic is reusable rather than hardcoded for individual examples.

---

## 6. Part Four — Validation & Failure Analysis

Test your solution against **at least 4–5 scenarios**:

1. Walking along the High Line.
2. Entering or exiting the High Line mid-route.
3. Crossing the Brooklyn Bridge from Manhattan toward Brooklyn.
4. A route where an elevated structure should **not** be used.
5. Incomplete or incorrect geographic data.

**Failure Analysis & Fix:**
* Identify cases where your system produces incorrect results.
* Fix **at least one meaningful issue** and document the root cause, your fix, and any remaining limitations.

---

## 7. Submission Requirements

1. **Code Repository (GitHub or equivalent):** Full source code, Docker configuration, required data, and setup instructions.
2. **README:** Instructions to start the app, invoke the API (with example `curl` requests), and view the visual comparison.
3. **Short Demo Recording:** Walkthrough demonstrating the API and how elevation-aware routing differs from the 2D baseline.
4. **Engineering Write-Up (1–2 pages):**
   * Problem understanding and assumptions
   * Research findings and sources
   * *(Include architectural decisions, trade-offs, and validation/failure analysis)*