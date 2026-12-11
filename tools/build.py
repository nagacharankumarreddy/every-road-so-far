"""Build the site from src/.

Writes:
  index.html            GitHub Pages version (loads trips.json at runtime)
  trips.json            copy of src/data.json
  docs/claude-artifact.html  self-republishing version used on claude.ai
Run from the repo root:  python3 tools/build.py
"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root/'src/page.src.html').read_text()
for p in ['%%DATA%%', '%%GEO%%', '%%TOWNS%%', '%%BGM%%', '%%HUNTER%%', '%%ENGINE%%', '%%TRAIN%%', '%%SRC%%']:
    assert src.count(p) == 1, p
data = json.loads((root/'src/data.json').read_text())
geo = (root/'src/geo.json').read_text()
towns = (root/'src/towns.json').read_text()
dj = json.dumps(data, separators=(',', ':'), ensure_ascii=False).replace('<', '\\u003c')

# claude.ai artifact: page carries its own source so it can republish itself
enc = src.replace('</script', '<\\/script')
import base64
BGM = base64.b64encode((root/'src'/'bgm.mp3').read_bytes()).decode()
art = src.replace('%%DATA%%', dj, 1).replace('%%GEO%%', geo, 1).replace('%%TOWNS%%', towns, 1).replace('%%BGM%%', BGM, 1).replace('%%HUNTER%%', base64.b64encode((root/'src'/'hunter.glb').read_bytes()).decode(), 1).replace('%%ENGINE%%', base64.b64encode((root/'src'/'engine.mp3').read_bytes()).decode(), 1).replace('%%TRAIN%%', base64.b64encode((root/'src'/'train.mp3').read_bytes()).decode(), 1).replace('%%SRC%%', '<script type="text/plain" id="src">' + enc + '</script>', 1)
(root/'docs/claude-artifact.html').write_text(art)

# GitHub Pages
main = src.replace('%%DATA%%', dj, 1).replace('%%GEO%%', geo, 1).replace('%%TOWNS%%', towns, 1).replace('%%BGM%%', '', 1).replace('%%HUNTER%%', '', 1).replace('%%ENGINE%%', '', 1).replace('%%TRAIN%%', '', 1).replace('%%SRC%%', '', 1).replace('<script type="text/plain" id="hunter">', '<script type="text/plain" id="hunter" data-src="hunter.glb">', 1).replace('<script type="text/plain" id="engsnd">', '<script type="text/plain" id="engsnd" data-src="engine.mp3">', 1).replace('<script type="text/plain" id="trainsnd">', '<script type="text/plain" id="trainsnd" data-src="train.mp3">', 1).replace('<script type="text/plain" id="bgm">', '<script type="text/plain" id="bgm" data-src="bgm.mp3">', 1)
main = main.replace('<script type="application/json" id="trips">', '<script type="application/json" id="trips" data-src="trips.json">', 1)
head = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<meta property="og:title" content="Every road so far · charan_chapters"><meta property="og:description" content="A 3D ride map of every trip from Hyderabad: hills, coasts, ghats and treks across India."><meta property="og:image" content="https://nagacharankumarreddy.github.io/every-road-so-far/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="https://nagacharankumarreddy.github.io/every-road-so-far/"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">'
        '<style>:root{padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n')
(root/'index.html').write_text(head + main + '\n</body></html>\n')
(root/'trips.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
import shutil
for f in ['bgm.mp3','hunter.glb','engine.mp3','train.mp3']: shutil.copy(root/'src'/f, root/f)
print('built index.html, trips.json, docs/claude-artifact.html')
