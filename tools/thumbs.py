"""Make pics/<name>-t.jpg (about 420px) for every photo that has none, for the ride pop-ups."""
import pathlib
from PIL import Image, ImageOps
R = pathlib.Path(__file__).resolve().parent.parent
n = 0
for f in sorted((R/'pics').glob('*.jp*g')) if (R/'pics').exists() else []:
    if f.stem.endswith('-t'): continue
    t = f.with_name(f.stem + '-t.jpg')
    if t.exists(): continue
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); im.thumbnail((420, 420)); im.save(t, quality=80); n += 1
print('thumbs made:', n)
