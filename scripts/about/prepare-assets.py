"""Make the images and fonts for /about/ (needs Pillow, opencv, fonttools, brotli).

  python scripts/about/prepare-assets.py --cut <codex-image folder> --japan <simplemaps japan svg> --fonts <folder with the two TTFs> [--only name]
Sources: the 12 published illustrations (assets/brand/about), photos already published on /travel/ and /camping.html,
real screens of the app, and four pictures drawn with Codex for this page (stationery, paper boats, child at a desk, paper town).
"""
import argparse, base64, io, json, random, re
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/about-motion'
ART = ROOT / 'assets/brand/about'
# Text-free part of each illustration, and a rough outline of what stands in front (in 654 px wide coordinates).
CROPS = {1: (0, 480, 1055, 1072), 2: (0, 275, 1055, 850), 3: (0, 272, 1055, 745), 4: (0, 240, 1055, 905), 5: (0, 57, 1055, 710), 6: (0, 884, 1055, 1340), 11: (462, 445, 1055, 1120)}
FRONT = {
    1: [[(0, 392), (0, 215), (100, 165), (112, 120), (108, 50), (150, 8), (210, 8), (262, 70), (262, 120), (275, 160), (298, 185), (425, 185), (420, 255), (470, 240), (480, 262), (652, 265), (652, 392)]],
    2: [[(0, 0), (300, 0), (300, 60), (262, 105), (290, 130), (300, 175), (300, 255), (330, 245), (540, 245), (560, 195), (654, 195), (654, 356), (0, 356)]],
    3: [[(0, 215), (130, 205), (150, 140), (192, 105), (190, 30), (240, 0), (312, 30), (314, 85), (355, 110), (362, 150), (395, 165), (440, 245), (455, 215), (520, 212), (528, 130), (650, 130), (650, 293), (0, 293)]],
    5: [[(0, 0), (160, 0), (218, 60), (218, 140), (180, 185), (200, 235), (300, 222), (305, 262), (250, 285), (170, 300), (172, 405), (0, 405)]],
    6: [[(0, 0), (185, 0), (228, 52), (215, 132), (190, 197), (225, 242), (240, 285), (0, 285)], [(415, 285), (440, 227), (490, 182), (415, 187), (410, 172), (470, 162), (490, 142), (435, 97), (445, 52), (540, 27), (645, 87), (645, 162), (654, 192), (654, 285)]],
}


def save(im, name, width=None, q=80):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


def key(im):
    """Green background to transparency, with the green spill removed."""
    p = np.array(im.convert('RGB')).astype(np.float32)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    spill = g - np.maximum(r, b)
    alpha = np.clip(1 - (spill - 18) / 120, 0, 1)
    rgb = np.stack([r, np.where(spill > 0, np.maximum(r, b), g), b], -1)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA')


def trim(im, pad=4):
    x0, y0, x1, y1 = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), x1 + pad, y1 + pad))


def dioramas():
    """Each illustration becomes a paper theatre: a filled-in back card and a cut-out front card with a white paper edge."""
    for n, box in CROPS.items():
        im = cv2.cvtColor(np.array(Image.open(ART / f'journey-{n:02d}.webp').convert('RGB').crop(box)), cv2.COLOR_RGB2BGR)
        h, w = im.shape[:2]
        if n not in FRONT:
            save(Image.fromarray(im[:, :, ::-1]), f'p{n:02d}', 1055, 80); continue
        m = np.zeros((h, w), np.uint8)
        for p in FRONT[n]:
            cv2.fillPoly(m, [(np.array(p) * 1055 / 654).astype(np.int32)], 255)
        pad = cv2.copyMakeBorder(m, 60, 60, 60, 60, cv2.BORDER_REPLICATE)
        sure = cv2.erode(pad, np.ones((45, 45)))[60:-60, 60:-60]; maybe = cv2.dilate(pad, np.ones((45, 45)))[60:-60, 60:-60]
        t = np.full((h, w), cv2.GC_PR_BGD, np.uint8); t[m > 0] = cv2.GC_PR_FGD; t[sure > 0] = cv2.GC_FGD; t[maybe == 0] = cv2.GC_BGD
        cv2.setRNGSeed(7); cv2.grabCut(im, t, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        a = np.where((t == 1) | (t == 3), 255, 0).astype(np.uint8)
        if n == 3: a[160:262, 222:322] = 0  # a slip of window left beside the shoulder
        a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((7, 7))), cv2.MORPH_CLOSE, np.ones((9, 9)))
        count, lab, st, _ = cv2.connectedComponentsWithStats(a)
        for i in range(1, count):
            if st[i, 4] < 9000: a[lab == i] = 0
        soft = cv2.GaussianBlur(a, (0, 0), 1.6)
        half = cv2.resize(im, None, fx=.5, fy=.5); ms = cv2.dilate(cv2.resize(soft, None, fx=.5, fy=.5), np.ones((9, 9)))
        hole = ((ms > 10) & (cv2.erode(ms, np.ones((61, 61))) < 10)).astype(np.uint8) * 255
        fill = cv2.GaussianBlur(cv2.resize(cv2.inpaint(half, hole, 5, cv2.INPAINT_TELEA), (w, h)), (0, 0), 2)
        mb = cv2.resize(ms, (w, h))[..., None] / 255.
        save(Image.fromarray((im * (1 - mb) + fill * mb).astype(np.uint8)[:, :, ::-1]), f'd{n:02d}-back', 1055, 78)
        edge = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), (0, 0), 1.3) / 255.
        k = soft[..., None] / 255.
        rgb = im[:, :, ::-1] * k + np.array([253, 250, 241]) * (1 - k)
        save(Image.fromarray(np.dstack([rgb, edge * 255]).astype(np.uint8), 'RGBA'), f'd{n:02d}-front', 1055, 80)


def small_posters():
    for n in range(1, 13):
        save(Image.open(ART / f'journey-{n:02d}.webp').convert('RGB'), f'journey-{n:02d}-s', 420, 74)


def cutouts(cut):
    job = lambda name, n: Image.open(sorted(cut.glob(name + '-*'))[-1] / f'image-{n:02d}.png')
    t = key(job('tools', 1))
    save(trim(t.crop((250, 200, 1420, 330))), 'pencil', 900, 84)
    save(trim(t.crop((20, 540, 430, 800))), 'eraser', 340, 84)
    save(trim(t.crop((480, 480, 860, 850))), 'spool', 300, 84)
    save(trim(t.crop((930, 520, 1150, 830))), 'pin', 96, 86)
    b = key(job('tools', 2))
    for i, name in enumerate(('shakai', 'rika', 'kokugo', 'sansu')):
        save(trim(b.crop((round(i * 402) + 25, 340, round(i * 402) + 435, 620))), 'boat-' + name, 360, 84)


def dots(cut):
    """10,000 points whose density follows the light in the picture: x and y as two bytes each, then one byte of light each."""
    im = Image.open(sorted(cut.glob('child-*'))[-1] / 'image-01.png').convert('L')
    im = im.crop((110, 60, 1300, 1080)); a = np.array(im).astype(np.float32) / 255
    figure = cv2.GaussianBlur((a > .035).astype(np.float32), (0, 0), 1)
    fine = cv2.GaussianBlur(a, (0, 0), 1.2); edge = np.abs(cv2.Sobel(fine, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(fine, cv2.CV_32F, 0, 1))
    p = (figure * .16 + a * .5 + np.clip(edge, 0, .6) * 3.2).ravel(); p /= p.sum()
    rng = np.random.default_rng(12); at = rng.choice(p.size, 10000, replace=False, p=p)
    h, w = a.shape; xy = np.stack([(at % w) / w, (at // w) / h], 1); light = np.clip(cv2.dilate(a, np.ones((5, 5))).ravel()[at] * .9 + .2, 0, 1)
    (OUT / 'one.bin').write_bytes((xy * 65535).astype('<u2').tobytes() + (light * 255).astype(np.uint8).tobytes()); print('one.bin', w, h)
    still = Image.new('RGBA', (w, h), (255, 226, 170, 0)); d = ImageDraw.Draw(still)
    for (x, y), v in zip(xy, light): d.rectangle((x * w - 2, y * h - 2, x * w + 2, y * h + 2), fill=(255, 226, 170, int(v * 255)))
    save(still, 'one-still', 1190, 60)


def town(cut):
    im = Image.open(sorted(cut.glob('town-*'))[-1] / 'image-01.png').convert('RGB')
    a = np.array(im); r, g, b = [a[..., i].astype(int) for i in range(3)]
    lit = ((r > 165) & (g > 110) & (r - b > 70)).astype(np.uint8)
    lit = cv2.morphologyEx(lit, cv2.MORPH_CLOSE, np.ones((7, 7)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(lit)
    wins = [st[i] for i in range(1, n) if st[i, 4] > 60]
    warm = ((r - b > 25) & (r > 60)).astype(np.uint8) * 255
    mask = cv2.dilate(lit * 255, np.ones((9, 9))) | (warm & cv2.dilate(lit * 255, np.ones((41, 41))))
    soft = cv2.GaussianBlur(mask, (0, 0), 3)[..., None] / 255.
    grey = a.mean(-1, keepdims=True); dark = np.clip(grey * np.array([.16, .25, .36]) + np.array([10, 20, 34]), 0, 255)
    off = a * (1 - soft) + dark * soft
    save(Image.fromarray(off.astype(np.uint8)), 'town-off', 1672, 80); save(im, 'town-on', 1672, 80)
    boxes = [[int(x), int(y), int(w), int(h)] for x, y, w, h, _ in wins]
    (OUT / 'town.json').write_text(json.dumps({'w': im.width, 'h': im.height, 'windows': boxes}, separators=(',', ':'))); print('windows', len(boxes))


def hokkaido(svg, font):
    """A pencilled map of Hokkaido: outline from simplemaps.com (free for commercial use), places from latitude and longitude."""
    d = re.search(r'<path d="([^"]*)"[^>]*id="JP01"', Path(svg).read_text())[1]
    # "m" after "z" starts from the first point of the closed path
    subs, x, y = [], 0, 0
    for part in re.findall(r'm[^z]*z', d):
        toks = re.findall(r'([ml])([^ml]*)', part.rstrip('z')); pts = []
        for cmd, args in toks:
            v = [float(i) for i in re.findall(r'-?\d*\.?\d+', args)]
            for i in range(0, len(v), 2): x, y = x + v[i], y + v[i + 1]; pts.append((x, y))
        x, y = pts[0]; subs.append(pts)
    main = max(subs, key=len); xs, ys = [p[0] for p in main], [p[1] for p in main]
    W, H = 1920, 1280
    s = min(W * .74 / (max(xs) - min(xs)), H * .84 / (max(ys) - min(ys)))
    ox, oy = (W - s * (max(xs) - min(xs))) / 2 + 40 - s * min(xs), (H - s * (max(ys) - min(ys))) / 2 - s * min(ys)
    P = lambda p: (p[0] * s + ox, p[1] * s + oy)
    geo = lambda lon, lat: P((min(xs) + (lon - 139.77) / (145.82 - 139.77) * (max(xs) - min(xs)), min(ys) + (45.52 - lat) / (45.52 - 41.40) * (max(ys) - min(ys))))
    im = Image.new('RGB', (W, H), '#f3ecd8'); dr = ImageDraw.Draw(im)
    for i in range(0, W, 64): dr.line((i, 0, i, H), fill='#e4dbc0', width=2)
    for i in range(0, H, 64): dr.line((0, i, W, i), fill='#e4dbc0', width=2)
    land = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(land)
    for sub in subs: ld.polygon([P(p) for p in sub], fill=255)
    for i, c in ((26, '#c9dfe0'), (15, '#b5d3d6')):
        g = land.filter(ImageFilter.GaussianBlur(i)).point(lambda v: 255 if v > 24 else 0); im.paste(c, mask=g)
    im.paste('#fbf6e6', mask=land); dr = ImageDraw.Draw(im); rnd = random.Random(4)
    for sub in subs:
        q = [P(p) for p in sub]
        for j in (0, 1): dr.line([(a + rnd.uniform(-1.6, 1.6), b + rnd.uniform(-1.6, 1.6)) for a, b in q + q[:1]], fill='#4a4a52', width=4 - j, joint='curve')
    road = lambda pts, c: [dr.line((*[pts[i][m] + (pts[i + 1][m] - pts[i][m]) * a for m in (0, 1)], *[pts[i][m] + (pts[i + 1][m] - pts[i][m]) * b for m in (0, 1)]), fill=c, width=9)
                           for i in range(len(pts) - 1) for n in [max(1, round(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) / 34))] for j in range(n) for a, b in [(j / n, (j + .6) / n)]]
    road([geo(*p) for p in ((141.68, 43.97), (141.66, 44.30), (141.76, 44.72), (141.74, 45.10), (141.66, 45.36))], '#d2382e')
    road([geo(*p) for p in ((145.02, 44.02), (144.45, 43.62), (144.10, 43.45), (144.38, 43.00))], '#d2382e')
    f = ImageFont.truetype(str(font), 58)
    for name, lon, lat, dx, dy in (('知床', 145.08, 44.05, -40, -98), ('オロロンライン', 141.70, 44.66, -440, -34), ('阿寒', 144.10, 43.45, -150, -40), ('釧路', 144.38, 42.99, 26, 6)):
        a, b = geo(lon, lat)
        if name != 'オロロンライン': dr.ellipse((a - 15, b - 15, a + 15, b + 15), fill='#d2382e', outline='#fff', width=4)
        dr.text((a + dx, b + dy), name, font=f, fill='#33333b', stroke_width=5, stroke_fill='#fbf6e6')
    save(im, 'o-travel-a', 960, 82)


def origins():
    fit = lambda im, box: im.convert('RGB').crop(box).resize((960, 640), Image.LANCZOS)
    text = (ROOT / 'camping.html').read_text()
    photo = lambda k: Image.open(io.BytesIO(base64.b64decode(re.search(rf'"{k}": \{{"title": "[^"]*", "source": "[^"]*", "src": "data:image/webp;base64,([^"]*)"', text)[1])))
    save(fit(Image.open(ART / 'journey-02.webp'), (150, 278, 1005, 848)), 'o-learn-a', 960, 80)
    save(fit(Image.open(ROOT / 'assets/quest/kingdom-day-tablet.webp'), (300, 240, 1200, 840)), 'o-learn-b', 960, 80)
    save(fit(Image.open(next((ROOT / 'assets/images/camper').glob('camper_seaside_sunset*'))), (0, 60, 1280, 913)), 'o-travel-b', 960, 80)
    save(fit(photo('drawing'), (60, 95, 1035, 745)), 'o-make-a', 960, 78)
    save(fit(photo('wood'), (0, 40, 1100, 773)), 'o-make-b', 960, 78)
    save(fit(photo('work'), (0, 560, 931, 1181)), 'o-ai-a', 960, 78)
    grid = Image.new('RGB', (960, 640), '#f3ecd8'); d = ImageDraw.Draw(grid)
    for i in range(0, 960, 32): d.line((i, 0, i, 640), fill='#e4dbc0')
    for i in range(0, 640, 32): d.line((0, i, 960, i), fill='#e4dbc0')
    apps = ['quest', 'car-concierge', 'reelmake', 'voicelink', 'buddytalk', 'mochi', 'word-blaster', 'hacking-timer']
    for i, a in enumerate(apps):
        ic = Image.open(ROOT / f'assets/brand/{a}/icon.webp').convert('RGB').resize((176, 176), Image.LANCZOS)
        m = Image.new('L', (704, 704), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 703, 703), 160, fill=255); m = m.resize((176, 176), Image.LANCZOS)
        x, y = 62 + i % 4 * 220, 118 + i // 4 * 228
        sh = Image.new('L', (960, 640), 0); sh.paste(90, (x + 4, y + 10), m); grid.paste('#5b5340', mask=sh.filter(ImageFilter.GaussianBlur(9))); grid.paste(ic, (x, y), m)
    save(grid, 'o-ai-b', 960, 84)


def fonts(folder):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    text = {'klee': (ROOT / 'scripts/about/letters.txt').read_text(), 'yomogi': '勉強しなさいもう1問！花丸'}
    for name, file in (('klee', 'KleeOne-SemiBold.ttf'), ('yomogi', 'Yomogi-Regular.ttf')):
        f = TTFont(folder / file); o = subset.Options(); o.layout_features = ['kern', 'palt']; o.hinting = False
        s = subset.Subsetter(o); s.populate(text=text[name]); s.subset(f); f.flavor = 'woff2'; f.save(OUT / f'{name}.woff2')
        print(name, len(set(text[name])), (OUT / f'{name}.woff2').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cut', type=Path); ap.add_argument('--japan'); ap.add_argument('--fonts', type=Path); ap.add_argument('--only', default='')
    o = ap.parse_args(); OUT.mkdir(exist_ok=True)
    steps = {'dioramas': dioramas, 'posters': small_posters, 'cutouts': lambda: cutouts(o.cut), 'dots': lambda: dots(o.cut), 'town': lambda: town(o.cut),
             'map': lambda: hokkaido(o.japan, o.fonts / 'KleeOne-SemiBold.ttf'), 'origins': origins, 'fonts': lambda: fonts(o.fonts)}
    for k in (o.only.split(',') if o.only else steps): steps[k]()
