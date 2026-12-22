"""Make the images for word-blaster.html (needs Pillow, numpy, scipy; run with python3.13).

  python3.13 scripts/word-blaster/prepare-assets.py --store <App Store captures: i1-i5, p1, p2 .png> --art <codex-image folder>
Screens are the real App Store captures (the first two are posters, so only the phone's screen is cut out).
The player's ship, the three enemies, the boss and the sky were drawn with Codex for this page.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/word-blaster-motion'


def save(im, name, width=None, q=82):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')
    return im


def key(im):
    """Flat green to transparency, with the green spill removed."""
    p = np.array(im.convert('RGB')).astype(np.float32); r, g, b = p[..., 0], p[..., 1], p[..., 2]
    spill = g - np.maximum(r, b); alpha = np.clip(1 - (spill - 18) / 120, 0, 1)
    return Image.fromarray(np.dstack([r, np.where(spill > 0, np.maximum(r, b), g), b, alpha * 255]).astype(np.uint8), 'RGBA')


def trim(im):
    return im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())


def plate(im):
    """Where the blank name plate sits, as fractions of the picture: x, y, width, height."""
    p = np.array(im).astype(int); brown = (p[..., 3] > 200) & (p[..., 0] - p[..., 2] > 18) & (p[..., 0] < 90)
    lab, _ = ndimage.label(ndimage.binary_opening(brown, iterations=3)); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
    ys, xs = np.where(lab == big); h, w = lab.shape
    return [round(float(v), 4) for v in (xs.min() / w, ys.min() / h, (xs.max() - xs.min()) / w, (ys.max() - ys.min()) / h)]


ap = argparse.ArgumentParser(); ap.add_argument('--store', type=Path, required=True); ap.add_argument('--art', type=Path, required=True); a = ap.parse_args()
shot = lambda n: Image.open(a.store / f'{n}.png').convert('RGB')
art = lambda n, i=1: Image.open(sorted(a.art.glob(f'wb-{n}-*/image-0{i}.png'))[-1])
OUT.mkdir(exist_ok=True)

save(shot('i2').crop((240, 820, 1040, 2542)), 's-play', 800, 80)
save(shot('i1').crop((202, 775, 1080, 2560)), 's-level', 720, 78)
save(shot('i4'), 's-ja', 720, 74); save(shot('i3'), 's-boss', 720, 74)
save(shot('i5').crop((40, 2180, 1300, 2558)), 's-mistakes', 960, 80)
save(shot('p1'), 's-ipad', 1000, 78)

plates = {}
sheet = key(art('enemy'))
lab, n = ndimage.label(ndimage.binary_dilation(np.array(sheet)[..., 3] > 40, iterations=4))
parts = sorted((s for s in ndimage.find_objects(lab) if s[1].stop - s[1].start > 200), key=lambda s: s[1].start)
for i, s in enumerate(parts, 1):
    im = save(trim(sheet.crop((s[1].start, s[0].start, s[1].stop, s[0].stop))), f'enemy-{i}', 640, 88); plates[f'enemy-{i}'] = [im.width, im.height, *plate(im)]
im = save(trim(key(art('boss', 2))), 'boss', 1300, 84); plates['boss'] = [im.width, im.height, *plate(im)]
im = save(trim(key(art('ship'))), 'ship', 520, 88); plates['ship'] = [im.width, im.height]
space = art('space').convert('RGB')
save(space, 'space', 1672, 72); w = round(space.height * .62)
save(space.crop(((space.width - w) // 2, 0, (space.width + w) // 2, space.height)), 'space-m', 720, 70)
(ROOT / 'scripts/word-blaster/plates.json').write_text(json.dumps(plates, indent=1) + '\n'); print(plates)
