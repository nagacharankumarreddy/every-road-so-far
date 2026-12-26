"""Build the real (MapLibre) map as the site's main page, the 3D map at /3d, and /real as a redirect to /."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
s = (R/'src/real.src.html').read_text(encoding='utf-8')
d = json.dumps(json.load(open(R/'src/data.json', encoding='utf-8')), ensure_ascii=False).replace('<', '\\u003c')
land = (R/'src/land.json').read_text(encoding='utf-8')
import re, subprocess as sp, shutil, os
def mini_land(t):
    j = json.loads(t)
    def rnd(o):
        if isinstance(o, list): return [rnd(x) for x in o]
        if isinstance(o, float): return round(o, 3)
        if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
        return o
    return json.dumps(rnd(j), separators=(',', ':'))
land = mini_land(land)
def mini_js(js):
    tr = '/home/claude/gt/node_modules/.bin/terser'
    if not os.path.exists(tr): return js
    r = sp.run([tr, '--compress', 'passes=1', '--mangle', '--ecma', '2020'], input=js.encode(), capture_output=True)
    return r.stdout.decode() if r.returncode == 0 and r.stdout else js
m = re.search(r'(<script type="text/plain" id="main">)(.*?)(</script>)', s, re.S)
if m: s = s[:m.start(2)] + mini_js(m.group(2)) + s[m.end(2):]
s = re.sub(r'<style>(.*?)</style>', lambda mm: '<style>' + re.sub(r'\s*([{};:,>])\s*', r'\1', re.sub(r'/\*.*?\*/', '', mm.group(1), flags=re.S)).strip() + '</style>', s, flags=re.S)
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
subprocess.run([sys.executable, str(R/'tools/thumbs.py')], check=True)
