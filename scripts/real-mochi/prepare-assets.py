"""Turn the raw renders (PNG with alpha) into the page images. python3.13 scripts/real-mochi/prepare-assets.py <render folder>...
Only pictures of the outside of the body go in; the raw renders and design data stay out of this repository."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / 'assets/real-mochi'
OUT.mkdir(parents=True, exist_ok=True)


def soften(im, edge=.17):
    """Fade the floor shadow to nothing before the picture edge and warm it, so it sits on any light background."""
    a = np.asarray(im.convert('RGBA')).astype(float)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    d = np.minimum.reduce([x / w, (w - 1 - x) / w, (h - 1 - y) / h]) / edge
    fade = np.clip(d, 0, 1); fade = fade * fade * (3 - 2 * fade)
    solid = np.clip((a[..., 3] - 235) / 20, 0, 1)
    rgb = a[..., :3]
    dark = 1 - solid
    warm = np.array([96, 62, 40.])
    # shadow pixels are nearly black with partial alpha; the soft outline of the body is bright and must stay
    shadow = dark * np.clip(1 - rgb.max(-1) / 120, 0, 1)
    a[..., :3] = rgb * (1 - shadow[..., None]) + warm * shadow[..., None]
    a[..., 3] *= 1 - shadow * (1 - fade * .82)
    return Image.fromarray(a.round().clip(0, 255).astype('uint8'), 'RGBA')


def save(im, name, q=84):
    im.save(OUT / f'{name}.webp', quality=q, method=6, alpha_quality=85); print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


corners = {}
for folder in map(Path, sys.argv[1:]):
    corners.update(json.loads((folder / 'corners.json').read_text()))
    for f in sorted(folder.glob('*.png')):
        n = f.stem
        if n.startswith('t-') or n not in corners: continue
        im = Image.open(f)
        if n.startswith('room-'):
            im = im.convert('RGB'); save(im, n, 80); save(im.crop((560, 60, 1460, 1000)).resize((720, 752), Image.LANCZOS), n + '-m', 78)
        elif n == 'hero': save(soften(im), n, 88); save(soften(im).resize((640, 640), Image.LANCZOS), 'hero-m', 84)
        elif n == 'lift': save(im.resize((760, 760), Image.LANCZOS), n)
        else: save(soften(im).resize((720, round(720 * im.height / im.width)), Image.LANCZOS), n, 80)
        corners[n] = [[round(x / im.width, 5), round(y / im.height, 5)] for x, y in corners[n]] if not n.startswith('room-') else [[round(x / 1500, 5), round(y / 1000, 5)] for x, y in corners[n]]
old = json.loads(p.read_text()) if (p := Path(__file__).with_name('corners.json')).exists() else {}
old.update({k: v for k, v in corners.items() if (OUT / f'{k}.webp').exists()})
p.write_text(json.dumps(old, separators=(',', ':')) + '\n')
