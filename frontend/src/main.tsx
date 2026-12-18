import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowDownUp,
  ArrowUpRight,
  ChevronDown,
  MapPin,
  Mountain,
  Navigation,
  Route as RouteIcon,
  Footprints,
  Layers,
  Check,
  AudioLines,
  Square,
} from "lucide-react";
import {
  AreaChart,
  Area,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import "@fontsource-variable/inter/index.css";
import RouteMap from "./Map";
import { calculate, cases, colors, modes, type Route } from "./routes";
import "./style.css";

function Profile({ route, index }: { route: Route; index: number }) {
  return (
    <section className="profile panel">
      <div className="row">
        <h2>
          <Mountain /> Elevation profile
        </h2>
        <small>
          Relative to start · {route.partial ? "Partial estimate" : "Estimated"}
        </small>
      </div>
      <div className="plot">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={route.elevation_profile}
            margin={{ top: 10, right: 32, left: 0, bottom: 0 }}
          >
            <defs>
              <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
                <stop stopColor={colors[index]} stopOpacity=".22" />
                <stop
                  offset="100%"
                  stopColor={colors[index]}
                  stopOpacity=".02"
                />
              </linearGradient>
            </defs>
            <CartesianGrid
              vertical={false}
              stroke="#e4e8ee"
              strokeDasharray="4 4"
            />
            <XAxis
              dataKey="distance_m"
              type="number"
              domain={[0, "dataMax"]}
              tickFormatter={(v) => +v.toFixed(1) + " m"}
              tickLine={false}
              axisLine={false}
              minTickGap={22}
            />
            <YAxis
              width={48}
              domain={[
                (v: number) => Math.min(0, v),
                (v: number) => Math.max(1, v),
              ]}
              tickLine={false}
              axisLine={false}
              tickFormatter={(v) => +v.toFixed(1) + " m"}
            />
            <Tooltip
              labelFormatter={(v) => "Distance " + Number(v).toFixed(1) + " m"}
              formatter={(v) => [Number(v).toFixed(2) + " m", "Height"]}
            />
            <Area
              dataKey="relative_m"
              stroke={colors[index]}
              strokeWidth={3}
              fill="url(#shade)"
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      <small>
        {route.partial
          ? "Gaps indicate unknown height changes. Totals include only modelled segments."
          : route.segments.some((s) => s.source.includes("proxy"))
            ? "Bridge slope uses a roadway grade estimate."
            : "Unmeasured paths are assumed flat. Stair estimates use 17 cm per step."}
      </small>
    </section>
  );
}

function Directions({ route }: { route: Route }) {
  const [speaking, setSpeaking] = useState(false);
  useEffect(() => () => window.speechSynthesis?.cancel(), [route]);
  function play() {
    if (speaking) {
      speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const speech = new SpeechSynthesisUtterance(
      route.cues.map((c) => c.text.replace(/ m\./g, " metres.")).join(" "),
    );
    speech.lang = "en-US";
    speech.onend = speech.onerror = () => setSpeaking(false);
    setSpeaking(true);
    speechSynthesis.speak(speech);
  }
  return (
    <section className="directions">
      <div className="row">
        <h2>
          <Navigation />
          Directions
        </h2>
        {"speechSynthesis" in window && (
          <button className="listen" onClick={play}>
            {speaking ? <Square /> : <AudioLines />}
            {speaking ? "Stop" : "Listen"}
          </button>
        )}
      </div>
      <ol>
        {route.cues.map((c, i) => (
          <li key={i}>
            <b>{i + 1}</b>
            <div>
              {c.text}
              <small>{i ? "At " + c.at_m + " m" : "Start"}</small>
            </div>
          </li>
        ))}
      </ol>
      <details>
        <summary>Route details &amp; assumptions</summary>
        <p>
          Origin matched to way {route.snapping.origin.way_id},{" "}
          {route.snapping.origin.gap_m} m from GPS.
        </p>
        {route.warnings.map((w) => (
          <p key={w}>{w}</p>
        ))}
        {route.segments.map((s, i) => (
          <p key={i}>
            {s.type} · {s.length_m.toFixed(1)} m · {s.source}
          </p>
        ))}
      </details>
    </section>
  );
}

function App() {
  const [id, setId] = useState(0),
    [reverse, flip] = useState(false),
    [avoid, setAvoid] = useState(false);
  const [surface, setSurface] = useState("street"),
    [active, setActive] = useState(1);
  const [result, setResult] = useState<{
    routes: (Route | null)[];
    errors: string[];
  }>();
  const scenario = cases[id];
  const a = { ...scenario.origin, surface: surface || undefined };
  const [origin, destination] = reverse
    ? [scenario.destination, a]
    : [a, scenario.destination];
  useEffect(() => {
    const control = new AbortController();
    setResult(undefined);
    Promise.allSettled(
      [0, 1].map((i) =>
        calculate(origin, destination, avoid, i, control.signal),
      ),
    ).then((items) => {
      if (control.signal.aborted) return;
      setResult({
        routes: items.map((r) => (r.status === "fulfilled" ? r.value : null)),
        errors: items.map((r) =>
          r.status === "rejected" ? r.reason.message : "",
        ),
      });
    });
    return () => control.abort();
  }, [id, surface, reverse, avoid]);
  const current = result?.routes[active];
  const [basic, aware] = result?.routes ?? [];
  return (
    <>
      <header>
        <div className="brand">
          <span>
            <RouteIcon />
          </span>
          Jaunt
        </div>
        <span className="divider" />
        Route explorer
        <a href="/api/docs" target="_blank" rel="noreferrer">
          API docs <ArrowUpRight />
        </a>
      </header>
      <main>
        <aside className="panel">
          <div className="setup">
            <div className="row">
              <h1>Compare routes</h1>
              <small>
                <MapPin />
                New York
              </small>
            </div>
            <label>
              Scenario
              <div className="select">
                <select
                  value={id}
                  onChange={(e) => {
                    const next = +e.target.value;
                    setId(next);
                    flip(false);
                    setAvoid(false);
                    setSurface(cases[next].origin.surface || "");
                    setActive(1);
                  }}
                >
                  {cases.map((c, i) => (
                    <option key={i} value={i}>
                      {c.title}
                    </option>
                  ))}
                </select>
                <ChevronDown />
              </div>
            </label>
            <div className="endpoints">
              <div>
                <p>{reverse ? scenario.to : scenario.from}</p>
                <p>{reverse ? scenario.from : scenario.to}</p>
              </div>
              <button aria-label="Reverse route" onClick={() => flip(!reverse)}>
                <ArrowDownUp />
              </button>
            </div>
            <div className="row">
              <label>
                {reverse ? "End" : "Start"} surface
                <div className="select">
                  <select
                    value={surface}
                    onChange={(e) => {
                      setSurface(e.target.value);
                      setActive(1);
                    }}
                  >
                    <option value="">Automatic</option>
                    <option value="street">Street</option>
                    <option value="elevated">Elevated</option>
                  </select>
                  <ChevronDown />
                </div>
              </label>
              <label className="avoid">
                <input
                  type="checkbox"
                  checked={avoid}
                  onChange={(e) => setAvoid(e.target.checked)}
                />
                <span>
                  <Check />
                </span>
                Avoid stairs
              </label>
            </div>
          </div>
          <div className="results">
            <div className="cards">
              {modes.map((mode, i) => {
                const r = result?.routes[i];
                return (
                  <button
                    key={i}
                    style={{ "--accent": colors[i] } as React.CSSProperties}
                    aria-pressed={active === i}
                    onClick={() => setActive(i)}
                  >
                    <strong>{mode}</strong>
                    <b>
                      {r ? r.distance_m + " m" : result ? "Unavailable" : "…"}
                    </b>
                    <small>
                      {r
                        ? "Start · " + r.snapping.origin.surface
                        : result
                          ? "Check inputs"
                          : "Calculating"}
                    </small>
                  </button>
                );
              })}
            </div>
            {current && (
              <>
                <div className="metrics">
                  <span>
                    ↗ {current.partial ? "Partial " : ""}Ascent{" "}
                    <b>
                      {current.partial && !current.ascent_m
                        ? "—"
                        : current.ascent_m + " m"}
                    </b>
                  </span>
                  <span>
                    ↘ Descent{" "}
                    <b>
                      {current.partial && !current.descent_m
                        ? "—"
                        : current.descent_m + " m"}
                    </b>
                  </span>
                </div>
                {basic &&
                  aware &&
                  basic.snapping.origin.surface !==
                    aware.snapping.origin.surface && (
                    <div className="notice">
                      <Layers />
                      The same GPS point matches two levels. Standard 2D uses
                      the nearest path. Elevation-aware uses your selected
                      surface.
                    </div>
                  )}
                {current.segments.some((s) => s.type === "elevator") && (
                  <p>Elevator service is unverified.</p>
                )}
              </>
            )}
            {result?.errors[active] && (
              <p role="alert">{result.errors[active]}</p>
            )}
          </div>
          {current && <Directions route={current} />}
        </aside>
        <article>
          {result && result.routes.some(Boolean) ? (
            <RouteMap
              routes={result.routes}
              origin={origin}
              bridge={id === 3}
              active={active}
            />
          ) : (
            <div className="map empty">
              <Footprints />
              {result ? "No route available" : "Finding walking routes…"}
            </div>
          )}
          {current ? (
            <Profile route={current} index={active} />
          ) : (
            <div className="panel empty">
              {result
                ? "Select another surface or route to view elevation."
                : "Calculating elevation…"}
            </div>
          )}
        </article>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
