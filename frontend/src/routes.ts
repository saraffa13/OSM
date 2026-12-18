export type Point = { lat: number; lon: number; surface?: string };
export type Route = {
  distance_m: number;
  ascent_m: number;
  descent_m: number;
  partial: boolean;
  geometry: { coordinates: [number, number][] };
  snapping: {
    origin: Point & { gap_m: number; way_id: number };
    destination: Point;
  };
  cues: { at_m: number; text: string }[];
  segments: {
    type: string;
    length_m: number;
    source: string;
    node_id?: number;
  }[];
  elevation_profile: { distance_m: number; relative_m: number | null }[];
  warnings: string[];
};
const gps = { lat: 40.741895, lon: -74.007719 };
const street = { ...gps, surface: "street" };
const deck = { lat: 40.7420625, lon: -74.0077106, surface: "elevated" };
export const cases: {
  title: string;
  from: string;
  to: string;
  origin: Point;
  destination: Point;
}[] = [
  {
    title: "Enter the High Line",
    from: "West 14th Street",
    to: "High Line walkway",
    origin: street,
    destination: deck,
  },
  {
    title: "Walk along the High Line",
    from: "High Line at W 14th",
    to: "High Line southbound",
    origin: { ...gps, surface: "elevated" },
    destination: { lat: 40.7413576, lon: -74.0079048, surface: "elevated" },
  },
  {
    title: "Stay at street level",
    from: "West 14th Street",
    to: "Sidewalk eastbound",
    origin: street,
    destination: { lat: 40.741576, lon: -74.0071177, surface: "street" },
  },
  {
    title: "Cross Brooklyn Bridge",
    from: "Manhattan entrance",
    to: "Brooklyn stairs",
    origin: { lat: 40.7124569, lon: -74.0047634 },
    destination: { lat: 40.7006343, lon: -73.9899444, surface: "stairs" },
  },
  {
    title: "Ambiguous GPS location",
    from: "West 14th Street",
    to: "High Line walkway",
    origin: gps,
    destination: deck,
  },
];
export const colors = ["#bd5418", "#3158dd"];
export const modes = ["Standard 2D", "Elevation-aware"];
export async function calculate(
  origin: Point,
  destination: Point,
  avoid: boolean,
  index: number,
  signal: AbortSignal,
): Promise<Route> {
  const response = await fetch("/api/route", {
    method: "POST",
    signal,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      origin,
      destination,
      avoid_stairs: avoid,
      mode: index ? "elevation-aware" : "standard",
    }),
  });
  if (response.status >= 500)
    throw Error("Routing service unavailable. Check that FastAPI is running.");
  const data = await response.json();
  if (!response.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check the selected endpoints.",
    );
  return data;
}
