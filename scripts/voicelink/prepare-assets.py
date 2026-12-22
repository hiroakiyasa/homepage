"""Make assets/voicelink-motion/ from the app's own pictures and the three Codex paintings.

  python3.13 scripts/voicelink/prepare-assets.py <folder with st1-3.png (App Store, 1320x2868) and table/harbor/clouds.png>
Screens come from the app source (the how-to page, captured from the real app). Nothing in a screen is redrawn; the "empty" live
screen only has its lines of text removed so the page can bring them back one by one.
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import cv2
import numpy as np

SRC, OUT = Path(sys.argv[1]), Path(__file__).resolve().parents[2] / 'assets/voicelink-motion'
APP = Path('/Users/user/swift/local_llm/Tsuyaku')
OUT.mkdir(exist_ok=True)


def save(im, name, q=84):
    im.save(OUT / f'{name}.webp', quality=q, method=6)


def shot(name):
    with tempfile.TemporaryDirectory() as d:
        f = f'{d}/x.png'
        subprocess.run(['sips', '-s', 'format', 'png', APP / f'Features/Guide/Shots/guide-{name}-ja.heic', '--out', f], check=True, capture_output=True)
        return Image.open(f).convert('RGB')


live = shot('live')
save(live, 's-live', 88)
a = np.asarray(live).astype(float)
TOP, END = 342, 1064  # the lines of text, in the 600x1304 capture
left, right = a[TOP:END, 1:6].mean(1), a[TOP:END, -6:-1].mean(1)
t = np.linspace(0, 1, 600)[None, :, None]
fill = left[:, None] * (1 - t) + right[:, None] * t
a[TOP:END] = np.asarray(Image.fromarray(fill.clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)))
save(Image.fromarray(a.astype('uint8')), 's-live-empty', 80)
save(shot('conversation'), 's-face', 88)
save(shot('memo'), 's-memo', 88)
save(shot('watch'), 's-watch', 88)

# App Store pictures: only the part inside the drawn phone.
for n, name, box in ((2, 's-pro', (134, 594, 1188, 2868)), (3, 's-settings', (134, 474, 1188, 2766))):
    save(Image.open(SRC / f'st{n}.png').convert('RGB').crop(box).resize((600, round(600 * (box[3] - box[1]) / (box[2] - box[0])))), name, 86)

for k in ('audio', 'caption', 'voice', 'summary'):
    save(Image.open(APP / f'Assets.xcassets/card-{k}.imageset/card-{k}.jpg').convert('RGB'), f'c-{k}', 80)
save(Image.open(APP / 'Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png').convert('RGB').resize((256, 256), Image.LANCZOS), 'icon', 90)

for name, w, q in (('harbor', 1400, 74), ('clouds', 1600, 72)):
    f = SRC / f'{name}.png'
    if f.exists():
        im = Image.open(f).convert('RGB')
        if name == 'clouds':  # lift the moonlit cloud tops a little
            im = im.point(lambda v: min(255, round(v * 1.45 if v > 24 else v + (v * .45 * v / 24))))
        save(im.resize((w, round(w * im.height / im.width)), Image.LANCZOS), name, q)

f = SRC / 'table.png'
if f.exists():  # cut the round table out of the green ground
    im = Image.open(f).convert('RGB'); p = np.asarray(im).astype(int)
    solid = (p[..., 1] - np.maximum(p[..., 0], p[..., 2])) < 60
    ys, xs = np.where(solid); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    print('table', x0, x1, y0, y1)
    im = im.crop((x0 + 5, y0 + 5, x1 - 4, y1 - 4)).resize((1100, 1100), Image.LANCZOS)
    m = Image.new('L', (2200, 2200)); ImageDraw.Draw(m).ellipse((6, 6, 2193, 2193), fill=255)
    im.putalpha(m.resize((1100, 1100), Image.LANCZOS)); save(im, 'table', 78)
m = cv2.QRCodeEncoder.create().encode('https://apps.apple.com/jp/app/id6746684736')
n = m.shape[0]; path = ''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if m[y, x] < 128)
(OUT / 'qr.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {n + 6} {n + 6}" shape-rendering="crispEdges"><path fill="#fff" d="M-3-3h{n + 6}v{n + 6}h-{n + 6}z"/><path fill="#0b1430" d="{path}"/></svg>')
print(*(f'{f.name} {f.stat().st_size // 1024}KB' for f in sorted(OUT.iterdir())))
