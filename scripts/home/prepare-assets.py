"""Copy and shrink the app's own artwork for the animated Japanese home page and /quest/highschool/.

  python3.13 scripts/home/prepare-assets.py --jyuken <folder of the app checkouts> --app <quest_platform checkout>

Everything here is real app material (course logos, Rika sprite sheets, kingdom buildings, question art
and atlas pages). Output: assets/home/** plus docs/brand/home-assets.json (sizes, frames, sources).
"""
import argparse, hashlib, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--jyuken', type=Path, required=True)
ap.add_argument('--app', type=Path, required=True)
ap.add_argument('--rika', type=Path, help='folder with newer Rika sprite sheets and manifest.json; only the sprites are rebuilt')
args = ap.parse_args()
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/home'
APP = args.app / 'apps/mobile/assets'
J = args.jyuken

LOGOS = {
    'j-science': J / 'rika-app/assets/images/icon.png', 'j-social': J / 'shakai-app/assets/images/icon.png',
    'j-kokugo': J / 'kokugo-app/assets/images/icon.png', 'english': J / 'eigo-app/assets/images/icon.png',
    **{k: APP / f'course-logos/{v}.png' for k, v in {
        'j-math': 'math', 'h-math': 'math-koukou-v1', 'h-social': 'social-koukou-v1', 'h-science': 'science-koukou-v1',
        'h-kokugo': 'kokugo-koukou-v1', 'h-english': 'english-koukou-v1', 'u-info': 'joho1-v2', 'u-math': 'math1a-kyotsu-v2',
        'u-geo': 'chiri-kyotsu-v2', 'u-jhist': 'japanhistory-kyotsu-v2', 'u-chem': 'chemistry-kyotsu-v2', 'u-phys': 'physics-kyotsu-v2',
        'u-civics': 'civics-kyotsu-v2', 'u-whist': 'worldhistory-kyotsu-v2', 'u-bio': 'biology-kyotsu-v2', 'u-eng': 'univenglish-v1',
        'takken': 'takken', 'fp': 'fp', 'boki': 'bookkeeping-v2', 'itpass': 'it-passport', 'spi3': 'spi3-v2',
        'japanese': 'japanese-global-v2', 'driver': 'driver-license-v2'}.items()},
}
# sheet -> output height
GROWTH = ('t01_cheer', 't02_wave', 't03_walk', 't04_cheer', 't05_wave', 't06_hop', 't07_look', 't08_wave', 't09_stretch', 't10_cheer')
SPRITES = {**{name: 300 for name in GROWTH}, **{f't{n}_walk': 150 for n in ('01', '05', '08', '10')}, 't05_cheer': 330, 't03_cheer': 330, 't03_hop': 330, 't03_sad': 330}
KINGDOM = ('c_school c_library c_castle c_ferris_wheel c_university c_w_himeji c_windmill c_st_science_2 c_st_social_2 c_st_math_2 '
           'c_st_kokugo_2 c_st_english_2 c_hr_cosmic_library c_shop_rainbow c_shop_balloons c_shop_carousel c_observatory c_sakura c_tree '
           'c_fountain c_lighthouse c_rocket c_w_horyuji c_clocktower c_cafe c_house c_bakery c_pagoda c_bookstore sym_1 sym_5 sym_10 sym_18 sym_30').split()
QUESTIONS = {'math': ['hsm-linear-function-l40-q07'], 'social': ['hss-his-europe-unification-l40-q18', 'hss-his-edo-industry-culture-l40-q29'],
             'science': ['hsc-earth-diurnal-l40-q09', 'hsc-bio-photosynthesis-l40-q01'], 'kokugo': ['hsj-goi-kanyo-l40-q21'],
             'english': ['hse-first-progressive-l40-q01']}
facts = {}


def save(im, name, q=82):
    path = OUT / f'{name}.webp'
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, 'WEBP', quality=q, method=6, alpha_quality=88)
    facts[name] = {**facts.get(name, {}), 'w': im.width, 'h': im.height, 'bytes': path.stat().st_size}


def source(name, path):
    facts.setdefault(name, {}).update(source=str(path).split('jyuken_sience/')[-1], sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def logo(item):
    name, path = item
    source('logo/' + name, path)
    save(Image.open(path).convert('RGB').resize((224, 224), Image.LANCZOS), 'logo/' + name, 78)


SHEETS = args.rika or APP / 'board3d/piece'
PIECES = json.loads((SHEETS / 'manifest.json').read_text())['sprites']


def sprite(item):
    """Resize frame by frame so neighbouring frames never bleed into each other."""
    name, height = item
    meta, path = PIECES[name], SHEETS / f'{name}.webp'
    sheet = Image.open(path).convert('RGBA')
    fw, n = meta['w'], meta['frames']
    height = min(height, meta['h'])  # never enlarge
    w = round(fw * height / meta['h'])
    out = Image.new('RGBA', (w * n, height))
    for i in range(n):
        out.paste(sheet.crop((i * fw, 0, (i + 1) * fw, meta['h'])).resize((w, height), Image.LANCZOS), (i * w, 0))
    source('rika/' + name, path)
    facts['rika/' + name].update(frames=n, fps=meta['fps'], fw=w, body=round(.95 * .951 * meta['ppu'] / meta['h'], 4), foot=round(meta['ay'] / meta['h'], 4))
    save(out, 'rika/' + name, 74)


def building(name):
    path = APP / f'city/kit/{name}.webp'
    im = Image.open(path).convert('RGBA')
    if name.startswith('sym_'):
        im.thumbnail((760, 760), Image.LANCZOS)
    source('city/' + name, path)
    save(im, 'city/' + name, 84)


def coin():
    """The app's floating coin sprite is cropped at the top, so the site draws its own in the same gold."""
    im = Image.new('RGBA', (480, 480))
    d = ImageDraw.Draw(im)
    for box, color in (((20, 30, 460, 470), '#a86a12'), ((20, 14, 460, 454), '#ffd24d'), ((58, 52, 422, 416), '#e9a21c'), ((70, 64, 410, 404), '#f8bd35')):
        d.ellipse(box, fill=color)
    for box in ((170, 232, 310, 346), (118, 188, 176, 260), (172, 130, 230, 208), (250, 130, 308, 208), (304, 188, 362, 260)):
        d.ellipse(box, fill='#fff2c2')
    d.arc((40, 34, 440, 434), 195, 265, fill='#fff6d6', width=14)
    facts['city/coin'] = {'source': 'drawn by scripts/home/prepare-assets.py'}
    save(im.resize((96, 96), Image.LANCZOS), 'city/coin', 90)


def question(item):
    subject, kind = item
    unit = kind.rsplit('-l', 1)[0]
    for side in ('before', 'after'):
        path = J / f'koukou_{subject}_quest/content/{subject}-koukou-quiz-images/grid-v1/{unit}/{kind}-{side}.webp'
        im = Image.open(path).convert('RGB')
        # The printed card frame sits in the outer edge; the page draws its own.
        im = im.crop((round(im.width * .05), round(im.height * .035), round(im.width * .95), round(im.height * .945)))
        source(f'q/{kind}-{side}', path)
        save(im, f'q/{kind}-{side}', 82)


FACTS = ROOT / 'docs/brand/home-assets.json'
if args.rika:
    facts.update({k: v for k, v in json.loads(FACTS.read_text()).items() if not k.startswith('rika/')})
    jobs = [(sprite, list(SPRITES.items()))]
else:
    facts.update({k: v for k, v in json.loads(FACTS.read_text()).items() if k.startswith('cast/')})  # prepare-cast.py
    jobs = [(logo, list(LOGOS.items())), (sprite, list(SPRITES.items())), (building, KINGDOM),
            (question, [(s, k) for s, ks in QUESTIONS.items() for k in ks])]
    coin()
with ThreadPoolExecutor(6) as pool:
    for fn, items in jobs:
        list(pool.map(fn, items))
FACTS.write_text(json.dumps(dict(sorted(facts.items())), ensure_ascii=False, indent=1) + '\n')
print(len(facts), 'files', sum(f['bytes'] for f in facts.values()) // 1024, 'KB')
