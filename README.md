# Jaunt · Elevation-aware pedestrian routing

Compare pedestrian routes on Manhattan’s High Line, the streets below it and the Brooklyn Bridge promenade.

## Engineering evidence

Read the [two-page engineering write-up](output/pdf/jaunt-engineering.pdf), [editable text](docs/engineering-writeup.md) and [validation and failure analysis](docs/validation.md). With Compose running, use Python 3.10+ to replay all seven paired scenarios with `python validation/check_routes.py`.

## Start

Run this command at the repository root with Docker Desktop running in Linux container mode or Docker Engine with Compose v2.

```sh
docker compose up
```

Open [Route explorer](http://127.0.0.1:5174) and [interactive API docs](http://127.0.0.1:5174/api/docs). The first build downloads base images and packages. The built image contains the walking data, map backgrounds, fonts and API documentation. No environment file, API key, database or external map service is required. Browser speech availability depends on the device.

Check readiness with `docker compose ps` or [GET /api/health](http://127.0.0.1:5174/api/health). Stop the app with Ctrl+C, then run `docker compose down` to remove the service and its network. After changing source code, use `docker compose up --build` to rebuild.

## Compare routes

1. Choose **Enter the High Line** and **Street**. The orange dashed route starts on the deck, 1.93 m from the simulated GPS reading. The blue route starts on the sidewalk, 3.92 m away, and includes the mapped stairs. Switch cards to compare the directions and elevation profiles.
2. Reverse the trip to hear the descent instruction. **Avoid stairs** excludes stair edges. The mapped elevator has no verified operating status or known rise.
3. Compare **Walk along the High Line** and **Stay at street level**. They use the same origin coordinates with different surface hints and destinations.
4. Choose **Cross Brooklyn Bridge**. Both modes may agree. Check the promenade and partial profile.
5. Choose **Ambiguous GPS location**. With automatic matching the aware mode reports ambiguity. Select **Street** to resolve it.

## HTTP API

Run these examples from the repository root. In Windows PowerShell use `curl.exe` for the first command.

```sh
curl -sS -H "Content-Type: application/json" --data-binary "@docs/high-line.json" http://127.0.0.1:5174/api/route
```

For the baseline in a POSIX shell, use the same endpoints and change the mode.

```sh
curl -sS -H 'Content-Type: application/json' -d '{
  "origin":{"lat":40.741895,"lon":-74.007719,"surface":"street"},
  "destination":{"lat":40.7420625,"lon":-74.0077106,"surface":"elevated"},
  "mode":"standard"
}' http://127.0.0.1:5174/api/route
```

Both endpoints accept optional `surface` values of `street`, `elevated`, `stairs` or `underpass`. Set `avoid_stairs` to true to remove stair edges. Standard mode ignores surface hints. Aware mode filters by surface before snapping. Both run distance-weighted Dijkstra on the same walking network for a given stairs preference.

The response includes snapped endpoints, GeoJSON LineString coordinates in longitude-latitude order, horizontal distance, segments, relative elevation samples, ascent, descent, cues and warnings. A 422 response means invalid input, ambiguity or no eligible snap within 25 m. A 404 means the two matched positions have no connected route.

## How the image works

The Node stage installs locked dependencies with `npm ci` and builds React with Vite. The Python stage copies the compiled frontend and local OSM extracts, then runs Uvicorn as an unprivileged user. FastAPI serves the UI and API on the same origin. Compose maps host loopback port 5174 to container port 8000. The health check waits for both in-memory walking graphs to be populated.

## Verification

Run the Python tests in the running container.

```sh
docker compose exec -T jaunt python -m unittest discover -s backend/scripts -v
```

Optional browser tests require Node, npm and Chrome on the host. From `frontend`, run `npm ci`, set `JAUNT_URL` to `http://127.0.0.1:5174` and run `npx playwright test --workers=1`. In PowerShell set the variable with `$env:JAUNT_URL="http://127.0.0.1:5174"`.

## Scope and data

The two local extracts around each site cover selected corridors. Routes between those disconnected regions are unavailable. Heights are estimates relative to the origin. The stair example assumes 17 cm per step. The bridge uses roadway grade as a proxy. Partial profiles omit unknown vertical changes from totals. The prototype does not verify closures or certify accessible routes.

See [research and data provenance](docs/research.md) and [local development commands](command.md). Map and network data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
