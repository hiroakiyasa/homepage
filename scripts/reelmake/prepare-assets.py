"""Make assets/reelmake-motion/ from output/reelmake-motion/ (python3.13, needs Pillow, numpy, fonttools).

  python3.13 scripts/reelmake/prepare-assets.py --fonts <reel-app>/worker/engine/assets/fonts
photos/  six pictures drawn with Codex for this page      layers/  the same shop drawn as three layers (green = cut out)
screens/ real app screens, see capture-screens.py         fonts    the app's own caption fonts (SIL OFL), cut to the letters used
"""
import argparse, re
from pathlib import Path
import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / 'output/reelmake-motion', ROOT / 'assets/reelmake-motion'
FONTS = {'dela': 'DelaGothicOne-Regular', 'shippori': 'ShipporiMincho-ExtraBold', 'potta': 'PottaOne-Regular', 'hachi': 'HachiMaruPop-Regular', 'rampart': 'RampartOne-Regular',
         'oldmincho': 'ZenOldMincho-Black', 'mplus': 'MPLUS1p-Black', 'klee': 'KleeOne-SemiBold', 'maru': 'ZenMaruGothic-Black'}


def save(im, name, width, q):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS) if im.width > width else im
    im.save(OUT / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


def key(im):
    """Green background to transparency, with the green spill removed."""
    p = np.array(im.convert('RGB')).astype(np.float32); r, g, b = p[..., 0], p[..., 1], p[..., 2]
    spill = g - np.maximum(r, b)
    return Image.fromarray(np.dstack([r, np.where(spill > 0, np.maximum(r, b), g), b, np.clip(1 - (spill - 18) / 120, 0, 1) * 255]).astype(np.uint8), 'RGBA')


def fonts(folder):
    text = (ROOT / 'scripts/reelmake/main.tmpl').read_text() + (ROOT / 'scripts/reelmake/build.py').read_text() + (ROOT / 'assets/js/reelmake-motion.js').read_text()
    every = ''.join(sorted(set(re.sub(r'[\x00-\x1f]', '', text)) | set(map(chr, range(32, 127)))))
    look = {m[1]: m[2] for m in re.finditer(r"\('(\w+)', '[^']+', '([^']+)', '[^']+', '\w+', '#", text)}
    for k, file in FONTS.items():
        font = TTFont(folder / f'{file}.ttf')
        o = subset.Options(); o.layout_features = ['kern', 'palt', 'liga']; o.notdef_outline = True; o.hinting = False
        s = subset.Subsetter(o); s.populate(text=every if k == 'dela' else look[k]); s.subset(font)
        font.flavor = 'woff'; font['head'].modified = font['head'].created; font.recalcTimestamp = False
        font.save(OUT / f'{k}.woff'); print(k, (OUT / f'{k}.woff').stat().st_size // 1024, 'KB')


a = argparse.ArgumentParser(); a.add_argument('--fonts', type=Path, required=True); a = a.parse_args()
OUT.mkdir(exist_ok=True)
for n in ('shop', 'dough', 'oven', 'shelf', 'toast', 'bag'):
    save(Image.open(SRC / f'photos/{n}.jpg').convert('RGB'), n, 648, 74)
save(Image.open(SRC / 'layers/back.png').convert('RGB'), 'layer-back', 860, 74)
save(key(Image.open(SRC / 'layers/main.png')), 'layer-main', 860, 82)
save(key(Image.open(SRC / 'layers/front.png')), 'layer-front', 860, 80)
for n in ('source', 'story', 'look', 'voice', 'progress', 'result', 'post'):
    save(Image.open(SRC / f'screens/{n}.png').convert('RGB'), f's-{n}', 640, 80)
fonts(a.fonts)
