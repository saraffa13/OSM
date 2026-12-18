.\.venv\Scripts\python.exe -m uvicorn api:app --app-dir backend/scripts --reload

run automated tests : .\.venv\Scripts\python.exe -m unittest discover -s backend/scripts -v
## Route explorer

Start FastAPI from the project root using the command above. In a second PowerShell terminal run

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open http://127.0.0.1:5173. Select a distance card to change the chart and directions. Both routes remain on the map. Try the ambiguous GPS scenario, then select Street.

From frontend, build with `npm.cmd run build`. With FastAPI running and Chrome installed, run `npx.cmd playwright test --workers=1`.

The bundled maps cover the two demo areas. To regenerate them from the OSM extracts, run `.\.venv\Scripts\python.exe backend/scripts/basemap.py` at the project root.
