"""Turn the studio photographs (render-3d.py) and the owner's photos into the files in assets/camping-motion/.

  python3.13 scripts/camping/prepare-assets.py OUT

A .film file is: 4 bytes (length of the JSON), the JSON {"w","h","x":[position of every frame],"order":[...],"size":[...]}, then the WebP
frames in "order".
"""
import io, json, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[2]; SRC = Path(sys.argv[1]); TO = ROOT / 'assets/camping-motion'; TO.mkdir(exist_ok=True)
CURVE = [min(255, round(255 * (v / 255) ** 1.32)) for v in range(256)]  # the studio's light is bright; settle it for a coloured page


def load(path, shadow=True, room=0, fit=1.0):
    im = Image.open(path).convert('RGBA'); tall = im.height
    if room: wide = Image.new('RGBA', (im.width, tall + room)); wide.paste(im); im = wide
    r, g, b, a = im.split()
    im = Image.merge('RGBA', (r.point(CURVE), g.point(CURVE), b.point([min(255, round(v * .985)) for v in CURVE]), a))
    corners = [[x, y * tall / (tall + room)] for x, y in json.loads(path.with_suffix('.json').read_text())]
    if fit < 1:  # leave room below for the shadow
        w, h = im.size; dx, dy = round(w * (1 - fit) / 2), 4; page = Image.new('RGBA', (w, h)); page.paste(im.resize((round(w * fit), round(h * fit)), Image.LANCZOS), (dx, dy)); im = page; corners = [[x * fit + dx / w, y * fit + dy / h] for x, y in corners]
    if shadow:
        base = Image.new('L', im.size, 0); pts = [(x * im.width, y * im.height) for x, y in corners[:4]]
        cx, cy = (sum(p[k] for p in pts) / 4 for k in (0, 1)); ImageDraw.Draw(base).polygon([(cx + (x - cx) * 1.07, cy + (y - cy) * 1.07 + im.height * .008) for x, y in pts], fill=62); base = base.filter(ImageFilter.GaussianBlur(2))
        under = Image.new('RGBA', im.size, (38, 30, 22, 0)); under.putalpha(base); under.alpha_composite(im); im = under
    return im, corners


def webp(im, q): out = io.BytesIO(); im.save(out, 'WEBP', quality=q, method=6, alpha_quality=55); return out.getvalue()


def film(name, frames, xs, first, size, q):
    """NAME-1.film = the frames in "first" (enough to build the whole van); NAME-2.film = everything in between."""
    for n, order in ((1, first), (2, [i for i in range(len(frames)) if i not in set(first)])):
        data = [webp(frames[i].resize(size, Image.LANCZOS) if frames[i].size != size else frames[i], q) for i in order]
        head = json.dumps({'w': size[0], 'h': size[1], 'x': xs, 'order': order, 'size': [len(d) for d in data]}, separators=(',', ':')).encode()
        (TO / f'{name}-{n}.film').write_bytes(struct.pack('<I', len(head)) + head + b''.join(data)); print(f'{name}-{n}', len(order), 'frames', (TO / f'{name}-{n}.film').stat().st_size // 1024, 'KB')


def photo(src, name, width, q=80, box=None):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    if box: im = im.crop(tuple(round(v * s) for v, s in zip(box, im.size * 2)))
    im.thumbnail((width, 4000), Image.LANCZOS); im.save(TO / f'{name}.webp', quality=q, method=6); print(name, im.size)


spots = {}
if (SRC / 'build').exists():
    xs = json.loads((SRC / 'build/index.json').read_text()); frames = [load(SRC / f'build/{i:03}.png', fit=.93)[0] for i in range(len(xs))]
    whole = [i for i, x in enumerate(xs) if x == int(x)]
    film('build', frames, xs, whole, (1200, 800), 62)
    keep = [i for i, x in enumerate(xs) if x > 22 or round(x * 6) % 2 == 0]; less = [frames[i] for i in keep]; lx = [xs[i] for i in keep]
    film('build-s', less, lx, [i for i, x in enumerate(lx) if x == int(x)], (780, 520), 58)
    (TO / 'van-empty.webp').write_bytes(webp(frames[0], 82)); (TO / 'van-done.webp').write_bytes(webp(frames[-1], 82))
if (SRC / 'dive').exists():
    files = sorted((SRC / 'dive').glob('*.png')); n = len(files); frames = [load(f, shadow=False)[0] for f in files]; coarse = list(range(0, n, 6)) + [n - 1]
    film('dive', frames, [round(i / (n - 1), 4) for i in range(n)], list(dict.fromkeys(coarse)), (1200, 900), 68)
    film('dive-s', frames, [round(i / (n - 1), 4) for i in range(n)], list(dict.fromkeys(coarse)), (840, 630), 62)
    spots['plan'] = load(files[0], False)[1][4:]
for f in sorted((SRC / 'plans').glob('*.png')):
    im = load(f, shadow=False)[0]; (TO / f'plan-{f.stem}.webp').write_bytes(webp(im, 80))
for name, keep in (('cutaway', True), ('heater', False), ('roof', True)):
    if (SRC / f'stills/{name}.png').exists():
        im, at = load(SRC / f'stills/{name}.png', shadow=keep, room=110 if name == 'cutaway' else 0); (TO / f'{name}.webp').write_bytes(webp(im, 82)); spots[name] = at[4:]
if spots:
    old = json.loads((ROOT / 'scripts/camping/spots.json').read_text()) if (ROOT / 'scripts/camping/spots.json').exists() else {}
    (ROOT / 'scripts/camping/spots.json').write_text(json.dumps({**old, **{k: [[round(a, 4) for a in p] for p in v] for k, v in spots.items()}}, indent=1) + '\n')

# The photographs already published on this page and in the build guide. Pictures with children are not used here.
import base64, re
page = (ROOT / 'camping.html').read_text(); at = page.index('const PHOTOS=') + 13; PHOTOS = json.JSONDecoder().raw_decode(page[at:])[0]
for key in ('bare', 'wood', 'counterBuild', 'counter', 'drawing', 'work', 'cab', 'heater', 'av', 'plan'):
    photo(io.BytesIO(base64.b64decode(PHOTOS[key]['src'].split(',')[1])), f'photo-{key.lower()}', 620, 76)
CAMPER = ROOT / 'assets/images/camper'
pick = lambda part: next(p for p in sorted(CAMPER.iterdir()) if part in p.name)
photo(pick('popup_roof'), 'real-room', 1400, 78)
photo(pick('dramatic_sky'), 'photo-sky', 1400, 76); photo(pick('seaside_sunset'), 'photo-sea', 1400, 76); photo(pick('snow_village'), 'photo-snow', 900, 76)
