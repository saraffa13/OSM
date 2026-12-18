"""Generate offline map context from the same extracts, separate from routing."""
from pathlib import Path
from math import radians, log, tan, pi
from walking_network import load_extracts

nodes, ways = load_extracts()
out = Path(__file__).resolve().parents[2] / "frontend" / "public"


def mercator(lat):
    return log(tan(pi/4 + radians(lat)/2))


def render(name, south, west, north, east):
    scale = 6371000 * 0.758
    width = radians(east-west)*scale
    height = (mercator(north)-mercator(south))*scale

    def xy(n):
        lat, lon = nodes[n]["point"]
        return radians(lon-west)*scale, (mercator(north)-mercator(lat))*scale

    def points(refs):
        return " ".join("%.2f,%.2f" % xy(n) for n in refs)

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" preserveAspectRatio="none">',
           '<rect width="100%" height="100%" fill="#efefe9"/>']
    coast = [[890490703,1525575088,1525575087,179060405,630828600,1257083252,179060551]]
    if name == "chelsea":
        coast = [[1525235207,1525235219,1525000215,1525000213]]
    for ids in coast:
        pts = points([n for i in ids for n in ways[i]["nodes"]])
        closure = f"0,{height} 0,0" if name == "chelsea" else f"-500,{height+900} -500,900"
        svg.append(f'<polygon points="{pts} {closure}" fill="#bddfe8"/>')
    layers = [[] for _ in range(7)]
    for way in ways.values():
        refs, t = way["nodes"], way["tags"]
        if not any(south <= nodes[n]["point"][0] <= north and west <= nodes[n]["point"][1] <= east for n in refs):
            continue
        pts = points(refs)
        kind = t.get("highway")
        if "building" in t:
            layers[1].append(f'<polygon points="{pts}" fill="#e1e1da" stroke="#d4d5ce" stroke-width=".35"/>')
        elif t.get("leisure") in ("park","garden") or t.get("landuse") in ("grass","recreation_ground"):
            layers[0].append(f'<polygon points="{pts}" fill="#cde4c8"/>')
        elif kind and t.get("area") != "yes":
            if kind in ("path","footway","steps","pedestrian","cycleway"):
                if t.get("bridge")=="yes" and t.get("name")=="High Line":
                    layers[4].append(f'<polyline points="{pts}" stroke="#bdddb6" stroke-width="7"/>')
                    layer,color,size = 5,"#f9f8eb",2.4
                else:
                    layer,color,size = 3,"#ffffff",1.9
            else:
                layer,color,size = 2,"#ffffff", 5 if kind=="service" else 10
            layers[layer].append(f'<polyline points="{pts}" stroke="{color}" stroke-width="{size}"/>')
    for layer in layers:
        svg.extend(['<g fill="none" stroke-linecap="round" stroke-linejoin="round">', *layer, '</g>'])
    (out / f"{name}.svg").write_text("".join(svg)+"</svg>", encoding="utf8")


render("chelsea",40.739,-74.011,40.745,-74.005)
render("brooklyn",40.697,-74.0065,40.7135,-73.987)
