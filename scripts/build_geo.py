"""Census cartographic boundary files (2024, 1:20,000,000) -> projected, simplified SVG paths.
Projection: the Albers USA layout used by d3.geoAlbersUsa (lower 48, Alaska at 0.35 scale, Hawaii),
written out here so the page needs no mapping library. Output: data/processed/geo.json"""
import io, json, math, zipfile, requests, shapefile
from shapely.geometry import shape, mapping
from common import RAW, PROC, UA, STATES

URLS = {"state": "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip",
        "county": "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_20m.zip"}

K, TX, TY = 1070, 480, 250
def mk(rot, ccx, ccy, par, kk, tx, ty):
    p0, p1 = math.radians(par[0]), math.radians(par[1])
    sy0 = math.sin(p0); n = (sy0 + math.sin(p1)) / 2; c = 1 + sy0 * (2 * n - sy0); r0 = math.sqrt(c) / n
    def raw(lam_deg, lat):
        lam = math.radians(lam_deg); ph = math.radians(lat)
        r = math.sqrt(max(0.0, c - 2 * n * math.sin(ph))) / n
        return r * math.sin(lam * n), r0 - r * math.cos(lam * n)
    cx, cy = raw(ccx, ccy)                       # d3: center is in rotated coordinates
    def f(lon, lat):
        lam = ((lon + rot + 180) % 360) - 180
        x, y = raw(lam, lat); return tx + kk * (x - cx), ty - kk * (y - cy)
    return f
PROJ = {"lower48": mk(96, -0.6, 38.7, (29.5, 45.5), K, TX, TY),
        "02": mk(154, -2, 58.5, (55, 65), 0.35 * K, TX - 0.307 * K, TY + 0.201 * K),
        "15": mk(157, -3, 19.9, (8, 18), K, TX - 0.205 * K, TY + 0.212 * K)}

def project_geom(geom, st):
    f = PROJ.get(st, PROJ["lower48"])
    def ring(coords): return [f(x, y) for x, y in coords]
    g = mapping(geom)
    if g["type"] == "Polygon": polys = [g["coordinates"]]
    else: polys = g["coordinates"]
    return shape({"type": "MultiPolygon", "coordinates": [[ring(r) for r in poly] for poly in polys]})

def to_path(geom, tol):
    g = geom.simplify(tol, preserve_topology=True)
    out = []
    polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
    for p in polys:
        if p.area < tol * tol * 0.5: continue
        for r in [p.exterior, *p.interiors]:
            pts = list(r.coords)[:-1]
            if len(pts) < 3: continue
            out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)

geo = {"viewBox": [0, 0, 975, 610], "state": {}, "county": {}}
for kind, url in URLS.items():
    zp = RAW / url.split("/")[-1]
    if not zp.exists(): zp.write_bytes(requests.get(url, headers=UA, timeout=300).content)
    z = zipfile.ZipFile(zp); base = [n[:-4] for n in z.namelist() if n.endswith(".shp")][0]
    rd = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")))
    flds = [f[0] for f in rd.fields[1:]]
    for sr in rd.iterShapeRecords():
        rec = dict(zip(flds, sr.record)); st = rec["STATEFP"]
        if st not in STATES: continue
        fips = st if kind == "state" else st + rec["COUNTYFP"]
        g = project_geom(shape(sr.shape.__geo_interface__), st)
        geo[kind][fips] = to_path(g, 0.35 if kind == "state" else 0.5)
    print(kind, len(geo[kind]), "shapes")
(PROC / "geo.json").write_text(json.dumps(geo, separators=(",", ":")))
print("geo.json", round((PROC / "geo.json").stat().st_size / 1024), "KB")
