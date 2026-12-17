"""Build the real (MapLibre) map as the site's main page, the 3D map at /3d, and /real as a redirect to /."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
s = (R/'src/real.src.html').read_text(encoding='utf-8')
d = json.dumps(json.load(open(R/'src/data.json', encoding='utf-8')), ensure_ascii=False).replace('<', '\\u003c')
land = (R/'src/land.json').read_text(encoding='utf-8')
html = '<!doctype html><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1">' + s.replace('%%DATA%%', d).replace('%%LAND%%', land)
old = (R/'index.html').read_text(encoding='utf-8')
if 'maplibre' not in old:  # index.html was just rebuilt by build.py: keep the 3D map at /3d
    (R/'3d').mkdir(exist_ok=True)
    (R/'3d/index.html').write_text(old.replace('<head>', '<head><base href="../">', 1) if '<head>' in old else old.replace('<meta charset', '<base href="../"><meta charset', 1), encoding='utf-8')
(R/'index.html').write_text(html, encoding='utf-8')
(R/'real').mkdir(exist_ok=True)
(R/'real/index.html').write_text('<!doctype html><meta charset=utf8><meta http-equiv="refresh" content="0;url=../"><link rel="canonical" href="../"><a href="../">Moved to the main page</a>', encoding='utf-8')
print('built index.html (real map), real/ redirect')

import subprocess, sys
subprocess.run([sys.executable, str(R/'tools/share_cards.py')], check=True)
