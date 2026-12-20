"""Export unit icons, sample question art and the unit facts shown on the site.

  python3.13 scripts/quest/prepare-unit-gallery.py --app <quest_platform checkout> --cache <folder with the downloaded sample art>

Units and counts come from the app's release-manifest.json, icons from its unit_illustrations. The sample
questions (docs/quest/unit-gallery-picks.json) were copied from the published course packs and checked by eye.
Output: assets/quest/units/**, assets/quest/samples/**, assets/home/unit-wall*.webp, docs/quest/unit-gallery.json.
"""
import argparse, json, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument('--app', type=Path, required=True); ap.add_argument('--cache', type=Path, required=True)
args = ap.parse_args()
ROOT = Path(__file__).resolve().parents[2]
MAN = json.loads((args.app / 'content/generated/release-manifest.json').read_text())['courses']
PICKS = json.loads((ROOT / 'docs/quest/unit-gallery-picks.json').read_text())
TESTS = {'TOEIC', 'TOEFL', 'CET4', 'CET6'}  # test sets, listed as text rather than as units
KEYS = {'junior-science': 'j-science', 'junior-social': 'j-social', 'junior-kokugo': 'j-kokugo', 'junior-math': 'j-math',
        'math-koukou-japan': 'h-math', 'english-koukou-japan': 'h-english', 'kokugo-koukou-japan': 'h-kokugo', 'science-koukou-japan': 'h-science', 'social-koukou-japan': 'h-social',
        'english-university-japan': 'u-eng', 'math-ia-kyotsu-japan': 'u-math', 'joho1-kyotsu-japan': 'u-info', 'physics-kyotsu-japan': 'u-phys', 'chemistry-kyotsu-japan': 'u-chem',
        'biology-kyotsu-japan': 'u-bio', 'japanhistory-kyotsu-japan': 'u-jhist', 'worldhistory-kyotsu-japan': 'u-whist', 'chiri-kyotsu-japan': 'u-geo', 'civics-politics-kyotsu-japan': 'u-civics',
        'takken-japan': 'takken', 'fp-japan': 'fp', 'bookkeeping-japan': 'boki', 'it-passport-japan': 'itpass', 'spi3-japan': 'spi3', 'driver-license-japan': 'driver', 'japanese-everyday': 'japanese', 'english-travel': 'english'}
plain = lambda s: re.sub(r'(?<=[一-龯々ヶ])\[[ぁ-んァ-ヶー]+\]', '', s or '').replace('＿＿＿', '＿').replace('____', '＿＿')


def save(im, path, q):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, 'WEBP', quality=q, method=6)
    return path.stat().st_size


out, icons = {}, []
for cid, key in KEYS.items():
    c = MAN[cid]; files = {f.name.rsplit('-', 1)[0]: f for f in (args.app / f'apps/mobile/assets/unit_illustrations/{cid}').iterdir()}
    domains = {}
    for u in c['units']:
        d = domains.setdefault(u['domainName'], {'name': u['domainName'], 'color': u.get('color'), 'units': []})
        item = {'id': u['id'], 'name': plain(u['title']), 'q': u['questionCount']}
        if u['domainName'] not in TESTS:
            # 113 English units have no picture in the app yet; those were drawn for the site in the same style.
            icons.append((files.get(u['id']) or args.cache / f'english-units/{u["id"]}.png', ROOT / f'assets/quest/units/{key}/{u["id"]}.webp'))
        d['units'].append(item)
    ds = list(domains.values())
    out[key] = {'id': cid, 'units': sum(len(d['units']) for d in ds if d['name'] not in TESTS), 'tests': sum(len(d['units']) for d in ds if d['name'] in TESTS),
                'questions': c.get('uniqueQuestionCount') or sum(u['questionCount'] for u in c['units']), 'domains': ds}


def icon(job):
    src, dst = job
    im = Image.open(src).convert('RGBA'); flat = Image.new('RGBA', im.size, 'white'); flat.alpha_composite(im)
    flat = flat.convert('RGB'); save(flat.resize((112, 112), Image.LANCZOS), dst, 74)
    return flat.resize((40, 40), Image.LANCZOS)


def sample(g):
    for side in ('before',) if g.get('single') else ('before', 'after'):
        im = Image.open(args.cache / f'{g["kind"]}-{side}.webp').convert('RGB')
        # Show the whole picture: labels sit close to the edges, so cropping the printed frame cuts words.
        im = im.crop((round(im.width * .008), round(im.height * .012), round(im.width * .992), round(im.height * .988)))
        k = min(560 / im.width, 290 / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        edge = im.getpixel((2, 2)); box = Image.new('RGB', (560, 290), edge if sum(edge) > 690 else '#fffdf8')
        box.paste(im, ((560 - im.width) // 2, (290 - im.height) // 2))
        save(box, ROOT / f'assets/quest/samples/{g["kind"]}-{side}.webp', 78)


with ThreadPoolExecutor(10) as ex:
    tiles = list(ex.map(icon, icons)); list(ex.map(sample, [g for v in PICKS.values() for g in v]))
walls = {}
for name, cols, cx, cy in (('unit-wall', 62, 9, 5), ('unit-wall-m', 32, 5, 9)):
    rows = len(tiles) // cols; wall = Image.new('RGB', (cols * 40, rows * 40), 'white')  # full rows only
    step = 811  # coprime walk, so courses are mixed like a real crowd
    for n in range(cols * rows):
        wall.paste(tiles[n * step % len(tiles)], (n % cols * 40, n // cols * 40))
    near = [(c, r) for r in range(rows // 2 - cy // 2, rows // 2 + cy // 2 + 1) for c in range(cols // 2 - cx // 2, cols // 2 + cx // 2 + 1)]
    walls[name] = {'cols': cols, 'rows': rows, 'near': [[c, r, '/'.join(icons[(r * cols + c) * step % len(tiles)][1].with_suffix('').parts[-2:])] for c, r in near]}
    print(name, wall.size, save(wall, ROOT / f'assets/home/{name}.webp', 62) // 1024, 'KB')
total = {'units': sum(c['units'] for c in out.values()), 'questions': sum(c['questions'] for c in out.values()), 'courses': len(out), 'icons': len(icons)}
(ROOT / 'docs/quest/unit-gallery.json').write_text(json.dumps({'asOf': '2026-12-20', 'total': total, 'walls': walls, 'courses': out}, ensure_ascii=False, indent=1) + '\n')
print(total, len(tiles))
