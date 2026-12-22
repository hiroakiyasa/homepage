"""Make the images and map data for car-concierge.html (needs Pillow, opencv; run with python3.13).

  python3.13 scripts/car/prepare-assets.py --app <car-concierge-app checkout> --cut <codex-image folder>
Screens are real captures of the app (output/store-1.0.12/shots). Drawings come from the app itself,
except the side-view van, the roadside places and the hills, which were drawn with Codex for this page.
"""
import argparse, json, math
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/car'
SCREENS = {'ranking': '01-ranking', 'map': '02-map-raw', 'price': '02-price', 'detail': '03-detail', 'find': '04-discovery',
           'ev': '05-ev', 'onsen': '06-onsen', 'hyakusen': '07-discovery-hyakusen', 'log': '08-travellog', 'note': '09-notebook', 'rank': '10-ranking'}


def save(im, name, width=None, q=80):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


def screens(app):
    src = {k: Image.open(app / f'output/store-1.0.12/shots/{v}.png').convert('RGB') for k, v in SCREENS.items()}
    # The same map without its pins, so the page can drop them in again.
    a = np.array(src['map'])[:, :, ::-1].copy()
    mask = np.zeros(a.shape[:2], np.uint8)
    for x, tip in ((651, 1320), (208, 1402), (886, 1459)):
        cv2.ellipse(mask, (x, tip - 84), (66, 74), 0, 0, 360, 255, -1)
        cv2.fillConvexPoly(mask, np.array([[x - 56, tip - 60], [x + 56, tip - 60], [x + 10, tip + 10], [x - 10, tip + 10]]), 255)
    a = cv2.inpaint(a, mask, 9, cv2.INPAINT_TELEA)
    src['map-empty'] = Image.fromarray(a[:, :, ::-1])
    sheet = src['ranking'].crop((0, 1310, 1206, 2622))
    src['sheet-ranking'] = sheet
    src['sheet-detail'] = src['detail'].crop((0, 1056, 1206, 2622))
    for k in ('ranking', 'price', 'detail', 'find', 'ev', 'onsen', 'hyakusen', 'log', 'note', 'rank', 'map-empty', 'sheet-ranking', 'sheet-detail'):
        save(src[k], 's-' + k, 640, 78)


def art(app):
    a = app / 'assets'
    for n in ('hyakusen', 'michinoeki', 'road', 'sandai', 'sleep'):
        save(Image.open(a / f'travel-quest/stamp-{n}.webp'), 'stamp-' + n, 320, 82)
    save(Image.open(a / 'travel-quest/medal-complete.webp'), 'medal', 420, 84)
    save(Image.open(a / 'travel-quest/cover-day.webp').convert('RGB'), 'view-day', 1200, 80)
    save(Image.open(a / 'travel-quest/cover-morning.webp').convert('RGB'), 'view-morning', 1200, 80)
    save(Image.open(a / 'brand/band-pro.webp').convert('RGB'), 'view-night', 1200, 82)
    save(Image.open(a / 'travel-quest/paper.webp').convert('RGB'), 'paper', 900, 70)
    save(Image.open(a / 'icon.png').convert('RGB'), 'icon', 256, 88)
    for n in (1, 3, 4):
        save(Image.open(app / f'src/assets/markers/generated/solid-numbered/rank-solid-{n}.png'), f'pin-{n}', 170, 88)


def key(im, colour):
    """Flat background to transparency, with the colour spill removed."""
    p = np.array(im.convert('RGB')).astype(np.float32)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    spill = g - np.maximum(r, b) if colour == 'green' else np.minimum(r, b) - g
    alpha = np.clip(1 - (spill - 18) / 120, 0, 1)
    if colour == 'green':
        g2 = np.where(spill > 0, np.maximum(r, b), g); rgb = np.stack([r, g2, b], -1)
    else:
        cut = np.where(spill > 0, spill, 0); rgb = np.stack([r - cut, g, b - cut], -1)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA')


def cutouts(cut):
    def job(name, n=1):
        return Image.open(sorted(cut.glob(name + '-*'))[-1] / f'image-{n:02d}.png')
    van = key(job('van'), 'green')
    van = van.crop(van.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    van = van.resize((900, round(van.height * 900 / van.width)), Image.LANCZOS)
    # One rim is lifted out so the page can turn it; the drawn rims stay underneath as the still picture.
    grey = cv2.cvtColor(np.array(van.convert('RGB')), cv2.COLOR_RGB2GRAY)
    rims = cv2.HoughCircles(cv2.medianBlur(grey, 5), cv2.HOUGH_GRADIENT, 1, 300, param1=120, param2=30, minRadius=48, maxRadius=66)[0]
    rims = sorted((c for c in rims if c[1] > van.height * .7), key=lambda c: c[0])[:2]
    print('rims', [[round(float(v), 1) for v in c] for c in rims], 'of', van.size)
    x, y, r = rims[0]; r = int(r); big = 4
    rim = van.crop((round(x) - r, round(y) - r, round(x) + r, round(y) + r))
    disc = np.zeros((2 * r * big, 2 * r * big), np.uint8); cv2.circle(disc, (r * big, r * big), (r - 1) * big, 255, -1)
    rim.putalpha(Image.fromarray(disc).resize(rim.size, Image.LANCZOS))
    save(van, 'van', 900, 86); save(rim, 'rim', None, 86)
    sheet = key(job('places'), 'magenta')
    al = (np.array(sheet.getchannel('A')) > 60).astype(np.uint8)
    joined = cv2.dilate(al, np.ones((13, 13), np.uint8))
    count, lab, stats, cen = cv2.connectedComponentsWithStats(joined)
    big = [i for i in range(1, count) if stats[i, 4] > 12000]
    big.sort(key=lambda i: (cen[i][1] > sheet.height / 2, cen[i][0]))
    print('places found', len(big))
    for i, name in zip(big, ('michinoeki', 'onsen', 'conveni', 'toilet', 'camp', 'sapa', 'gas', 'ev')):
        q = np.array(sheet); q[lab != i, 3] = 0
        im = Image.fromarray(q); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
        save(im, 'p-' + name, 420, 84)
    for n, name in ((1, 'far'), (2, 'near')):
        im = key(job('layers', n), 'magenta')
        im = im.crop((0, im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()[1], im.width, im.height))
        # The strip is the picture, then its left part, then that part mirrored: it repeats without a seam and the big mountain comes only once.
        a = np.array(im).astype(np.float32); part = a[:, :int(im.width * .42)]; mix = 170
        ramp = np.linspace(0, 1, mix)[None, :, None]
        joint = a[:, -mix:] * (1 - ramp) + part[:, :mix] * ramp
        w = Image.fromarray(np.concatenate([a[:, :-mix], joint, part[:, mix:], part[:, ::-1]], 1).astype(np.uint8), 'RGBA')
        save(w, 'hill-' + name, 2600, 74)


def thin(line, tol):
    """Douglas-Peucker."""
    if len(line) < 3:
        return line
    (x0, y0), (x1, y1) = line[0], line[-1]
    d = math.hypot(x1 - x0, y1 - y0) or 1e-9
    far, at = max((abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / d if d > 1e-6 else math.hypot(x - x0, y - y0), i) for i, (x, y) in enumerate(line[1:-1], 1))
    return thin(line[:at + 1], tol)[:-1] + thin(line[at:], tol) if far > tol else [line[0], line[-1]]


def still_map(data, stations, roads):
    big = 2
    im = Image.new('RGBA', (data['w'] * big, data['h'] * big)); g = ImageDraw.Draw(im)
    for r in roads:
        g.line([c * big for c in r], fill=(255, 210, 110, 255), width=5)
    for x, y in stations:
        g.ellipse([x * big - 5, y * big - 5, x * big + 5, y * big + 5], fill=(165, 240, 220, 255))
    haze = im.filter(ImageFilter.GaussianBlur(14)); haze.alpha_composite(im)
    save(haze, 'japan', data['w'], 78)


def japan(app):
    """Real positions: every roadside station and every scenic road / pass shown in the app."""
    d = app / 'src/data'
    k = math.cos(math.radians(36))
    def xy(lat, lng):
        x, y = (lng - 128.4) * k, 45.6 - lat
        if lat < 28.2:   # Okinawa and Amami go to the upper-left inset, as on most maps of Japan
            x, y = (lng - 123.6) * k + .35, (28.2 - lat) + 5.2 - 1.2
        return round(x * 70), round(y * 70)
    stations = sorted({xy(s['lat'], s['lng']) for s in json.loads((d / 'michinoeki/michinoeki_all.json').read_text()) if s.get('lat')})
    total = len(json.loads((d / 'michinoeki/michinoeki_all.json').read_text()))
    roads, n = [], 0
    for f in ('scenic', 'pass'):
        for r in json.loads((d / f'road-segments/{f}.json').read_text()):
            n += 1
            line = [xy(p['lat'], p['lng']) for p in r['polyline']]
            line = [p for i, p in enumerate(line) if not i or p != line[i - 1]]
            if len(line) > 1:
                roads.append([c for p in thin(line, .7) for c in p])
    xs = [p[0] for p in stations]; ys = [p[1] for p in stations]
    data = {'stations': total, 'roads': n, 'w': max(xs) + 20, 'h': max(ys) + 20, 's': [c for p in stations for c in p], 'r': roads}
    (OUT / 'japan.json').write_text(json.dumps(data, separators=(',', ':')))
    still_map(data, stations, roads)
    print('japan', total, n, data['w'], data['h'], min(xs), min(ys), (OUT / 'japan.json').stat().st_size // 1024, 'KB')


def qr():
    m = cv2.QRCodeEncoder.create().encode('https://apps.apple.com/jp/app/id6751795223')
    n = m.shape[0]
    path = ''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if m[y, x] < 128)
    (OUT / 'qr.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {n + 6} {n + 6}" shape-rendering="crispEdges"><path fill="#fff" d="M-3-3h{n + 6}v{n + 6}h-{n + 6}z"/><path fill="#1d3150" d="{path}"/></svg>')
    print('qr', n)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--app', type=Path); ap.add_argument('--cut', type=Path)
    o = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    
    if o.app:
        screens(o.app); art(o.app); japan(o.app); qr()
    if o.cut:
        cutouts(o.cut)
