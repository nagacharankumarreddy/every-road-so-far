# Travel map

A scroll-driven 3D map of my South India bike rides, built with three.js.

## Add a trip
Edit `trips.json`. Each stop looks like this:

```json
{"id":"s11","trip":"Coastal ride · Feb 2025","place":"Gokarna","state":"Karnataka","lat":14.55,"lng":74.32,
 "from":"2025-02-28","to":"2025-03-02","kind":"beach",
 "note":"Cliff trail from Kudle to Om beach.",
 "photos":["images/gokarna-1.jpg","images/gokarna-2.jpg"]}
```

- `kind` picks the drawn postcard when there are no photos: beach, hills, ruins, temple, backwater, falls, city.
- Put photos in `images/` (resize to about 1600px wide first) and list their paths in `photos`.
- Stops are sorted by the `from` date automatically.
- Set `"sample": false` once the sample trips are replaced.
- `trip` groups stops into one ride. Between different trips the camera flies over with the trip name instead of riding.
- `home` in `trips.json` (Hyderabad) is the base: every trip starts and ends there automatically, so don't add it as a stop.
- Add `"arrive":"flight"` or `"arrive":"train"` to a stop you reached without the bike.

## Project layout (for editing the code)

| Path | What it is |
|---|---|
| `index.html`, `trips.json`, `images/` | The live GitHub Pages site (generated, plus your photos) |
| `src/page.src.html` | Page source: HTML, CSS and the three.js scene. Has `%%DATA%%`, `%%GEO%%`, `%%SRC%%` placeholders |
| `src/data.json` | Trip data the build embeds (also copied to `trips.json`) |
| `src/geo.json` | Pre-projected India and neighbour outlines (SVG path strings) |
| `src/towns.json` | ~290 Indian city names (over 150k people) with population tier, from GeoNames (CC BY 4.0) via `all-the-cities`; regenerate with `tools/towns.mjs` |
| `tools/build.py` | Builds `index.html`, `trips.json` and `docs/claude-artifact.html` from `src/` |
| `tools/indpov.mjs` | Replaces the India outline in `src/geo.json` with Natural Earth's India point-of-view border (full Jammu & Kashmir and Ladakh); needs `ne_10m_admin_0_countries_ind.geojson` from github.com/nvkelso/natural-earth-vector |
| `tools/geo.mjs` | Regenerates `src/geo.json` from Natural Earth / datamaps (needs `npm i world-atlas@2 topojson-client@3 topojson-simplify@3 d3-geo@3 datamaps@0.5.9`, run inside a folder with those modules, then drop the `lines` and `labels` keys) |
| `docs/claude-artifact.html` | Version published on claude.ai; its Edit trips panel republishes itself |

Edit `src/`, then run `python3 tools/build.py`. To just add trips on the live site, editing `trips.json` is enough (it is loaded at runtime).

Tech: three.js r128 from cdnjs, no build step for the browser. Map projection: x = (lng − 66) · 30 · cos 22°, y = (37 − lat) · 30.
