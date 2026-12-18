"""Lesson 7. Serve the local walking network over HTTP."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import networkx as nx
from fastapi import FastAPI, HTTPException, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from navigation import navigation_cues
from route_profile import profile
from snapping import insert_match, snap
from walking_network import build_network, load_extracts


class Location(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    surface: Literal["street", "elevated", "stairs", "underpass"] | None = None


class RouteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, json_schema_extra={
        "examples": [{
            "origin": {"lat": 40.741895, "lon": -74.007719, "surface": "street"},
            "destination": {"lat": 40.7420625, "lon": -74.0077106, "surface": "elevated"},
            "mode": "elevation-aware",
        }]
    })
    origin: Location
    destination: Location
    mode: Literal["standard", "elevation-aware"]
    avoid_stairs: bool = Field(False, description="Exclude stairs. Does not certify wheelchair access.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    nodes, ways = load_extracts()
    app.state.networks = {flag: build_network(nodes, ways, avoid_stairs=flag) for flag in (False, True)}
    yield


app = FastAPI(title="Jaunt pedestrian routing", lifespan=lifespan, docs_url=None, redoc_url=None)
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


@app.get("/docs", include_in_schema=False)
@app.get("/api/docs", include_in_schema=False)
def docs():
    assets = {}
    if (DIST / "swagger").is_dir():
        assets = dict(swagger_js_url="/swagger/swagger-ui-bundle.js",
                      swagger_css_url="/swagger/swagger-ui.css",
                      swagger_favicon_url="/swagger/favicon-32x32.png")
    return get_swagger_ui_html(openapi_url=app.openapi_url, title=app.title, **assets)


@app.get("/api/health")
def health(request: Request):
    if not all(request.app.state.networks.values()):
        raise HTTPException(503, "Walking data unavailable")
    return {"status": "ready"}


@app.post("/api/route")
def route(body: RouteRequest, request: Request):
    """Standard uses horizontal proximity. Elevation-aware respects optional surface hints."""
    graph = request.app.state.networks[body.avoid_stairs].copy()
    aware = body.mode == "elevation-aware"
    matches = {}

    def attach(label, location, temporary_id):
        try:
            match = snap(graph, (location.lat, location.lon), location.surface, aware=aware)
        except ValueError as error:
            raise HTTPException(422, f"{label}: {error}") from error
        matches[label] = {"lat": match.point[0], "lon": match.point[1], "surface": match.surface,
                          "gap_m": round(match.gap_m, 2), "way_id": match.way_id}
        return insert_match(graph, match, temporary_id)

    # The destination may lie on one of the two halves created by the origin.
    start = attach("origin", body.origin, -1)
    end = attach("destination", body.destination, -2)
    try:
        distance, path = nx.single_source_dijkstra(graph, start, end, weight="length_m")
    except nx.NetworkXNoPath as error:
        raise HTTPException(404, "No connected walking route for these endpoints and restrictions.") from error

    result = profile(graph, path)
    warnings = ["Elevations are relative estimates. Unmeasured ordinary paths are assumed flat."]
    if result["partial"]:
        warnings.append("Unknown height changes are excluded from ascent and descent.")
    if not aware and (body.origin.surface or body.destination.surface):
        warnings.append("Standard mode ignores surface hints.")
    if any(s["type"] == "elevator" for s in result["segments"]):
        warnings.append("Elevator service is unverified.")
    # GeoJSON coordinates use longitude first. A zero-length trip still needs two positions.
    points = [graph.nodes[n]["point"][::-1] for n in path]
    return {
        "mode": body.mode, "avoid_stairs": body.avoid_stairs, "snapping": matches,
        "geometry": {"type": "LineString", "coordinates": points if len(points) > 1 else points * 2},
        "distance_m": round(distance, 2),
        "ascent_m": round(result["ascent_m"], 2), "descent_m": round(result["descent_m"], 2),
        "partial": result["partial"], "elevation_profile": result["samples"],
        "segments": result["segments"], "cues": navigation_cues(result["segments"]),
        "warnings": warnings, "attribution": "© OpenStreetMap contributors (ODbL)",
    }


# Register the static file handler last so it cannot shadow the API.
if (DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
