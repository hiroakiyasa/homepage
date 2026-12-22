"""Make the images and conversation data for buddytalk.html (needs Pillow; run with python3.13).

  python3.13 scripts/buddytalk/prepare-assets.py --app <GP_Teachers-repo/rn checkout> --raw <buddytalk-avatar-work/art/raw>
Everything comes from the BuddyTalk app itself: the partners (body poses, eyes, mouth shapes), the places they stand in,
the icons, and the 1,500 Community Talk scenes. The screens are the app captures already in assets/brand/buddytalk.
"""
import argparse, json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/buddytalk-motion'
WIDE = ('home', 'cafe', 'shop', 'travel', 'station', 'lounge', 'mystery', 'city')
SMALL = WIDE + ('classroom', 'studio', 'sports', 'festival', 'office', 'nature', 'museum', 'fantasy')
BODIES = ('explain', 'offer', 'point', 'think', 'listen', 'wave', 'thumbs', 'cheer', 'heart')
EYES = ('open', 'blink', 'blinkHalf', 'smile', 'laugh', 'surprised', 'thinking')
MOUTHS = ('sil', 'PP', 'FF', 'TH', 'SS', 'RR', 'aa', 'E', 'I', 'O', 'U', 'smile', 'laugh', 'surprised', 'thinking', 'listening')
RECT = {'female': {'eyes': (178, 167, 345, 146), 'mouth': (159, 277, 383, 183)}, 'male': {'eyes': (217, 77, 273, 144), 'mouth': (219, 196, 270, 182)}}
# Community theme -> place, the same table as the app's src/partner/scenes.ts
PLACE = {'introductions': 'lounge', 'food': 'cafe', 'shopping': 'shop', 'home': 'home', 'transport': 'station', 'travel': 'travel', 'school': 'classroom', 'creative': 'studio',
         'sports': 'sports', 'events': 'festival', 'friendship': 'city', 'family': 'home', 'work': 'office', 'service': 'cafe', 'technology': 'office', 'nature': 'nature',
         'culture': 'museum', 'mystery': 'mystery', 'fantasy': 'fantasy', 'community': 'city'}


def save(im, name, q):
    im.save(OUT / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


def places(raw):
    for n in WIDE:
        im = Image.open(raw / f'scene-{n}.png').convert('RGB')
        save(im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS), 'place-' + n, 74)
    for n in SMALL:
        im = Image.open(raw / f'scene-{n}.png').convert('RGB')
        save(im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS), 'place-' + n + '-s', 72)


def partners(app):
    for who, short in (('female', 'f'), ('male', 'm')):
        src = app / 'assets/partner' / who
        save(Image.open(src / 'portrait.webp').convert('RGBA'), f'{short}-portrait', 82)
        save(Image.open(src / 'base.webp').convert('RGBA'), f'{short}-rest', 80)
        for b in BODIES:
            for step in 'gm':
                save(Image.open(src / f'body-{step}_{b}.webp').convert('RGBA'), f'{short}-{step}-{b}', 78)
        # One sheet per partner: eyes in the first rows, mouths below, four across.
        (_, _, ew, eh), (_, _, mw, mh) = RECT[who]['eyes'], RECT[who]['mouth']
        rows = -(-len(EYES) // 4)
        sheet = Image.new('RGBA', (4 * max(ew, mw), rows * eh + -(-len(MOUTHS) // 4) * mh))
        for i, n in enumerate(EYES):
            sheet.paste(Image.open(src / f'eyes-{n}.webp').convert('RGBA'), (i % 4 * ew, i // 4 * eh))
        for i, n in enumerate(MOUTHS):
            sheet.paste(Image.open(src / f'mouth-{n}.webp').convert('RGBA'), (i % 4 * mw, rows * eh + i // 4 * mh))
        save(sheet, f'{short}-face', 80)


def extras(app):
    art = app / 'assets/app-art'
    for n in ('course-daily', 'course-grammar', 'tab-story', 'premium'):
        im = Image.open(art / f'{n}.webp').convert('RGB')
        save(im.resize((320, 320), Image.LANCZOS), n, 82)
    for i in range(1, 7):
        im = Image.open(ROOT / f'assets/brand/buddytalk/shot-{i}.webp').convert('RGB')
        save(im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS), f'screen-{i}', 80)


def scenes(app):
    """1,500 titles. The lines are included only for the 500 free scenes (levels 1-5)."""
    out, themes = [], sorted(set(PLACE.values()))
    for f, people in (('community-foundations-two-person', 2), ('community-foundations-three-person', 3), ('community-two-person', 2), ('community-three-person', 3)):
        for s in json.loads((app / f'assets/data/{f}.json').read_text()):
            level = s.get('learningLevel') or s['difficultyLevel'] + 5
            who = [[p['name'], p['gender'][0]] for p in s['participants']]
            assert len(who) == people - 1, s['id']
            row = [level, themes.index(PLACE[s['themeId']]), s['title']['ja'], who]
            if level <= 5:
                row += [s['openingLine'], s['openingLineTranslation']['ja'], s['suggestedPhrases'][0], s['suggestedPhraseTranslations'][0]['ja'] if isinstance(s['suggestedPhraseTranslations'], list) else '']
            out.append(row)
    out.sort(key=lambda r: r[0])
    counts = [sum(r[0] == n for r in out) for n in range(1, 11)]
    assert len(out) == 1500 and counts == [100] * 5 + [200] * 5, counts
    names = sorted({tuple(p) for r in out for p in r[3]})
    for r in out:
        r[3] = [names.index(tuple(p)) for p in r[3]]
    path = OUT / 'scenes.json'
    path.write_text(json.dumps({'places': themes, 'names': names, 'scenes': out}, ensure_ascii=False, separators=(',', ':')))
    print('scenes.json', path.stat().st_size // 1024, 'KB', out[0], out[700])


p = argparse.ArgumentParser(); p.add_argument('--app', type=Path, required=True); p.add_argument('--raw', type=Path, required=True)
a = p.parse_args(); OUT.mkdir(exist_ok=True)
places(a.raw); partners(a.app); extras(a.app); scenes(a.app)
