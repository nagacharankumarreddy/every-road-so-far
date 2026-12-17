"""Make a share page + preview image for every trip: t/<slug>/index.html and t/<slug>/card.jpg.
WhatsApp/Instagram read the og: tags of t/<slug>/, which then opens the map at #trip=<slug> and plays that trip."""
import json, re, pathlib, html
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://nagacharankumarreddy.github.io/every-road-so-far/'
T = json.load(open(R/'src/data.json', encoding='utf-8'))
LAND = json.load(open(R/'src/land.json', encoding='utf-8'))
F = '/usr/share/fonts/opentype/inter/'
font = lambda w, n: ImageFont.truetype(F + {'b': 'Inter-Black.otf', 'x': 'Inter-ExtraBold.otf', 's': 'Inter-SemiBold.otf'}[w], n)
COLS = ['#ff5b1f', '#1fb8ff', '#9b5cff', '#2fd47a', '#ffc53d', '#ff4fa3', '#00d1c1']
def slug(n): return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', n.split('·')[0].strip().lower().replace('&', 'and')))
stops = sorted(T['stops'], key=lambda s: s['from'])
names = []
for s in stops:
    if s['trip'] not in names: names.append(s['trip'])
starts = {n: min(s['from'] for s in stops if s['trip'] == n) for n in names}
names.sort(key=lambda n: starts[n])
fixed = {s['trip'] for s in T['stops'] if s.get('color')}
free = [n for n in names if n not in fixed]
def color(n):
    own = next((s['color'] for s in T['stops'] if s['trip'] == n and s.get('color')), None)
    return '#' + own if own else COLS[max(0, free.index(n)) % len(COLS)]
H = T['home']; HP = (float(H['lng']), float(H['lat']))
W, Hh = 1200, 630
def card(n):
    st = [s for s in stops if s['trip'] == n]
    pts = [HP]
    for s in st:
        pts += [(float(v['lng']), float(v['lat'])) for v in s.get('via', [])] + [(float(s['lng']), float(s['lat']))]
    pts.append(HP)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    photo = next((p.split('#')[0] for s in st for p in s.get('photos', []) if (R/p.split('#')[0]).exists()), None)
    mw = 640 if photo else W   # map area width
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    span = max(max(xs)-min(xs), (max(ys)-min(ys))*mw/(Hh*0.62), 2.5)*1.3
    k = mw/span
    P = lambda lo, la: (mw/2 + (lo-cx)*k, Hh*0.40 - (la-cy)*k)
    im = Image.new('RGB', (W, Hh), '#0b2a33'); d = ImageDraw.Draw(im)
    for f in LAND['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            ring = [P(*c) for c in poly[0]]
            if len(ring) > 2: d.polygon(ring, fill='#f3e2b3' if f['properties'].get('in') == 1 else '#cbbd98', outline='#8a7a55')
    c = color(n)
    glow = Image.new('RGBA', (W, Hh)); gd = ImageDraw.Draw(glow); gd.line([P(*p) for p in pts], fill=c+'90', width=18, joint='curve'); glow = glow.filter(ImageFilter.GaussianBlur(8))
    im.paste(glow, (0, 0), glow); d = ImageDraw.Draw(im)
    d.line([P(*p) for p in pts], fill=c, width=6, joint='curve')
    for s in st:
        x, y = P(float(s['lng']), float(s['lat'])); d.ellipse([x-9, y-9, x+9, y+9], fill=c, outline='white', width=3)
    x, y = P(*HP); d.ellipse([x-11, y-11, x+11, y+11], fill='#ffc53d', outline='#15211f', width=3)
    if photo:
        ph = Image.open(R/photo).convert('RGB'); r = max(560/ph.width, Hh/ph.height); ph = ph.resize((int(ph.width*r)+1, int(ph.height*r)+1))
        ph = ph.crop(((ph.width-560)//2, (ph.height-Hh)//2, (ph.width-560)//2+560, (ph.height-Hh)//2+Hh)); im.paste(ph, (640, 0))
    shade = Image.new('RGBA', (W, Hh)); sd = ImageDraw.Draw(shade)
    for i in range(230): sd.line([(0, Hh-230+i), (W, Hh-230+i)], fill=(5, 20, 26, int(225*i/230)))
    im.paste(shade, (0, 0), shade); d = ImageDraw.Draw(im)
    title = n.split('·')[0].strip(); when = n.split('·')[1].strip() if '·' in n else ''
    d.text((44, 36), 'Charan', font=font('x', 38), fill='#ffc53d')
    fs = 74
    while d.textlength(title, font=font('b', fs)) > W-90 and fs > 40: fs -= 4
    d.text((44, Hh-150), title, font=font('b', fs), fill='#fbf6ea')
    d.text((46, Hh-62), (when + '  ·  ' if when else '') + f'{len(st)} stops  ·  ride along ▶', font=font('s', 28), fill='#b8d0cf')
    return im, st
for n in names:
    sl = slug(n); out = R/'t'/sl; out.mkdir(parents=True, exist_ok=True)
    im, st = card(n); im.save(out/'card.jpg', quality=84)
    places = ', '.join(dict.fromkeys(s['place'] for s in st))
    t = html.escape(n.split('·')[0].strip() + ' · Charan'); desc = html.escape('Ride along: ' + places)[:280]
    url = SITE + 't/' + sl + '/'; img = url + 'card.jpg'
    (out/'index.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{desc}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{t}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:image" content="{img}">
<meta http-equiv="refresh" content="0;url=../../#trip={sl}"><link rel="canonical" href="{url}"></head>
<body style="background:#0b2a33;color:#fbf6ea;font-family:system-ui,sans-serif;padding:24px"><a style="color:#ffc53d" href="../../#trip={sl}">Open {t}</a>
<script>location.replace('../../#trip={sl}')</script></body></html>''', encoding='utf-8')
print('share cards:', len(names))
