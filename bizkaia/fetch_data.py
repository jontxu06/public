"""Descarga de OpenStreetMap los trazados y paradas ferroviarios de Bizkaia y los guarda en data.json."""
import json, sys, time, urllib.parse, urllib.request

BBOX = "43.10,-3.32,43.47,-2.42"
EPS = ["https://overpass-api.de/api/interpreter",
       "https://overpass.kumi.systems/api/interpreter",
       "https://overpass.private.coffee/api/interpreter"]
RELSEL = ('(rel["route"~"^(subway|light_rail|tram|funicular)$"](%s);'
          'rel["route"="train"]["ref"~"^[CE][0-9]"](%s););' % (BBOX, BBOX))
QUERIES = {
    "rels":   "[out:json][timeout:180];%sout geom(%s);" % (RELSEL, BBOX),
    "tracks": '[out:json][timeout:120];%sway(r)(%s)["tracks"];out tags;' % (RELSEL, BBOX),
    "cons":   '[out:json][timeout:120];way["railway"~"^(construction|proposed)$"](%s);out tags geom;' % BBOX,
    "stops":  '[out:json][timeout:120];node["railway"~"^(station|halt|tram_stop)$"]["name"](%s);out tags;' % BBOX,
}

def rnd(o):
    if isinstance(o, dict):
        return {k: (round(v, 5) if k in ("lat", "lon") and isinstance(v, float) else rnd(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [rnd(x) for x in o]
    return o

def fetch(q):
    for attempt in range(4):
        for ep in EPS:
            try:
                req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": q}).encode(),
                                             headers={"User-Agent": "bizkaia-rail-map (github.com/jontxu06/public)"})
                with urllib.request.urlopen(req, timeout=240) as r:
                    return json.load(r)["elements"]
            except Exception as e:
                print(ep, e, file=sys.stderr)
        time.sleep(30)
    raise SystemExit("No se pudo descargar " + q[:60])

out = {}
for k, q in QUERIES.items():
    out[k] = rnd(fetch(q))
    print(k, len(out[k]))
    time.sleep(5)
with open("bizkaia/data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
