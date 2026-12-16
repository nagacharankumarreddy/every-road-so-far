"""Add a small visible version stamp (IST date-time + short id) to the built pages."""
import datetime, re, sys
ist = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
ver = ist.strftime('%d %b %H:%M').lstrip('0')
tag = ('<div id="ver" style="position:fixed;right:6px;bottom:2px;z-index:99;font:600 10px system-ui,sans-serif;'
       'color:rgba(255,255,255,.55);pointer-events:none;letter-spacing:.02em">' + ver + '</div>')
for f in ['index.html', 'real/index.html']:
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<div id="ver"[^>]*>[^<]*</div>', '', s)
    s = s + tag if '</body>' not in s else s.replace('</body>', tag + '</body>', 1)
    open(f, 'w', encoding='utf-8').write(s)
print(ver)
