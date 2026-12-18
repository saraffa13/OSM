import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { LocateFixed, Minus, Plus } from "lucide-react";
import { colors, modes, type Route, type Point } from "./routes";

type Props = {
  routes: (Route | null)[];
  origin: Point;
  bridge: boolean;
  active: number;
};
export default function RouteMap({ routes, origin, bridge, active }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const map = useRef<L.Map | null>(null);
  const fit = useRef(() => {});
  useEffect(() => {
    const m = L.map(host.current!, {
      zoomControl: false,
      zoomSnap: 0.1,
      minZoom: 13,
      maxZoom: 23,
      scrollWheelZoom: false,
    });
    map.current = m;
    m.attributionControl.setPrefix(false);
    const bounds: L.LatLngBoundsExpression = bridge
      ? [
          [40.697, -74.0065],
          [40.7135, -73.987],
        ]
      : [
          [40.739, -74.011],
          [40.745, -74.005],
        ];
    L.imageOverlay(bridge ? "/brooklyn.svg" : "/chelsea.svg", bounds, {
      attribution:
        '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>',
    }).addTo(m);
    m.setMaxBounds(L.latLngBounds(bounds).pad(0.5));
    const line = (r: Route) =>
      r.geometry.coordinates.map(([x, y]): L.LatLngTuple => [y, x]);
    const points = routes.flatMap((r) => (r ? line(r) : []));
    fit.current = () => {
      m.invalidateSize();
      m.fitBounds(L.latLngBounds([...points, [origin.lat, origin.lon]]), {
        paddingTopLeft: [60, 82],
        paddingBottomRight: [65, 75],
        maxZoom: 20.7,
        animate: false,
      });
    };
    fit.current();
    const observer = new ResizeObserver(() => fit.current());
    observer.observe(host.current!);
    function label(lat: number, lon: number, title: string, angle: number) {
      L.marker([lat, lon], {
        interactive: false,
        icon: L.divIcon({
          className: "mapLabel",
          iconSize: [160, 20],
          html:
            '<div style="transform:rotate(' +
            angle +
            'deg)">' +
            title +
            "</div>",
        }),
      }).addTo(m);
    }
    if (bridge) {
      label(40.7107, -74.005, "MANHATTAN", 0);
      label(40.6991, -73.9915, "BROOKLYN", 0);
      label(40.7055, -73.999, "East River", -25);
    } else {
      label(40.742036, -74.00792, "W 14th St", 29);
      label(40.74185, -74.00748, "W 14th St", 29);
      label(40.74171, -74.00777, "High Line", -81);
      label(40.74218, -74.00768, "High Line", -81);
    }
    const gps = L.latLng(origin.lat, origin.lon);
    for (const [i, r] of routes.entries()) {
      if (!r) continue;
      L.polyline([gps, line(r)[0]], {
        color: colors[i],
        dashArray: "2 5",
        weight: 2,
      }).addTo(m);
    }
    for (const i of [1, 0]) {
      const r = routes[i];
      if (!r) continue;
      const path = line(r);
      L.polyline(path, {
        color: "white",
        weight: i ? 10 : 6,
        dashArray: i ? undefined : "7 9",
      }).addTo(m);
      L.polyline(path, {
        color: colors[i],
        weight: i ? 6 : 4,
        dashArray: i ? undefined : "7 9",
      })
        .addTo(m)
        .bindTooltip(modes[i]);
      L.circleMarker(path[0], {
        color: "white",
        weight: 2,
        fillOpacity: 1,
        fillColor: colors[i],
        radius: 7,
      })
        .addTo(m)
        .bindTooltip(modes[i] + " start");
    }
    const selected = routes[active] || routes[1 - active];
    if (selected) {
      const path = line(selected);
      const pin = (p: L.LatLngExpression, title: string, kind: string) =>
        L.marker(p, {
          icon: L.divIcon({
            className: "pin " + kind,
            html: title,
            iconSize: [64, 25],
            iconAnchor: [32, 36],
          }),
        }).addTo(m);
      pin(path[path.length - 1], "Finish", "end");
      let pos = 0;
      for (const s of selected.segments) {
        if (!bridge && (s.type === "stairs" || s.type === "elevator")) {
          const a = path[pos],
            b = path[pos + 1] || a;
          L.marker([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], {
            icon: L.divIcon({
              className: "actionPin",
              html: s.type,
              iconSize: [65, 24],
              iconAnchor: [-8, 12],
            }),
          }).addTo(m);
        }
        if (!s.node_id) pos++;
      }
    }
    L.circleMarker(gps, {
      color: "#152842",
      fillColor: "white",
      fillOpacity: 1,
      radius: 6,
      weight: 3,
    })
      .addTo(m)
      .bindTooltip("GPS origin");
    L.marker(gps, {
      icon: L.divIcon({
        className: "pin",
        html: "GPS",
        iconSize: [48, 24],
        iconAnchor: [24, -13],
      }),
    }).addTo(m);
    return () => {
      observer.disconnect();
      m.remove();
    };
  }, [routes, origin.lat, origin.lon, bridge, active]);
  return (
    <div className="map">
      <div className="canvas" ref={host} />
      <div className="legend">
        <span />
        Standard 2D <span />
        Elevation-aware
      </div>
      <div className="controls">
        <button aria-label="Zoom in" onClick={() => map.current?.zoomIn()}>
          <Plus />
        </button>
        <button aria-label="Zoom out" onClick={() => map.current?.zoomOut()}>
          <Minus />
        </button>
        <button aria-label="Fit routes" onClick={() => fit.current()}>
          <LocateFixed />
        </button>
      </div>
    </div>
  );
}
