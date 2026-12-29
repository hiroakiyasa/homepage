"""The ten purpose cards, set in the typeface the app renders them in (python3.13, needs fonttools).

  python3.13 scripts/reelmake/card_fonts.py --fonts <reel-app>/worker/engine/assets/fonts
Run it again after changing a sample word. Writes assets/reelmake-motion/card/*.woff (cut to the
letters used), assets/css/reelmake-cards.css and cards.json (language -> the face of each card).
The choice follows packages/shared/src/showLook.ts (look per theme) and scriptFonts.ts (face per language).
"""
import argparse, json, re
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from locales import LOCALES, APP_LANGS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'assets/reelmake-motion/card'

FILES = {
    'dela': 'DelaGothicOne-Regular', 'shippori': 'ShipporiMincho-ExtraBold', 'potta': 'PottaOne-Regular', 'rock': 'RocknRollOne-Regular',
    'reggae': 'ReggaeOne-Regular', 'oldmincho': 'ZenOldMincho-Black', 'mplus': 'MPLUS1p-Black', 'klee': 'KleeOne-SemiBold',
    'maru': 'ZenMaruGothic-Black', 'yusei': 'YuseiMagic-Regular', 'anton': 'Anton-Regular', 'bebas': 'BebasNeue-Regular',
    'black-han-sans': 'BlackHanSans-Regular', 'jua': 'Jua-Regular', 'do-hyeon': 'DoHyeon-Regular', 'nanum-myeongjo': 'NanumMyeongjo-ExtraBold',
    'gaegu': 'Gaegu-Bold', 'zcool-kuaile': 'ZCOOLKuaiLe-Regular', 'zcool-qingke': 'ZCOOLQingKeHuangYou-Regular', 'zcool-xiaowei': 'ZCOOLXiaoWei-Regular',
    'ma-shan-zheng': 'MaShanZheng-Regular', 'kanit': 'Kanit-Black', 'mitr': 'Mitr-Bold', 'itim': 'Itim-Regular', 'trirong': 'Trirong-Bold',
    'mali': 'Mali-Bold', 'prompt': 'Prompt-Black', 'lalezar': 'Lalezar-Regular', 'amiri': 'Amiri-Bold', 'tajawal': 'Tajawal-Black',
    'rakkas': 'Rakkas-Regular', 'baloo-bhaijaan': 'BalooBhaijaan2-VF', 'marhey': 'Marhey-VF', 'rozha-one': 'RozhaOne-Regular',
    'khand': 'Khand-Bold', 'kalam': 'Kalam-Bold', 'poppins': 'Poppins-Black', 'baloo': 'Baloo2-VF', 'lobster': 'Lobster-Regular',
    'russo-one': 'RussoOne-Regular', 'playfair': 'PlayfairDisplay-VF', 'caveat': 'Caveat-VF', 'comfortaa': 'Comfortaa-VF',
}
# (Japanese face, Latin face) of the look behind each card, in the order of the cards.
LOOKS = (('shippori', 'shippori'), ('potta', 'anton'), ('maru', 'maru'), ('rock', 'bebas'), ('reggae', 'anton'),
         ('oldmincho', 'oldmincho'), ('mplus', 'bebas'), ('klee', 'klee'), ('mplus', 'anton'), ('yusei', 'yusei'))
ORDER = ('dela', 'potta', 'maru', 'shippori', 'oldmincho', 'klee', 'yusei', 'rock', 'reggae', 'mplus')
SCRIPT = {
    'ko': 'black-han-sans do-hyeon jua nanum-myeongjo nanum-myeongjo gaegu gaegu do-hyeon black-han-sans do-hyeon',
    'zh': 'zcool-qingke zcool-kuaile zcool-kuaile zcool-xiaowei zcool-xiaowei zcool-xiaowei zcool-kuaile zcool-qingke ma-shan-zheng zcool-qingke',
    'th': 'kanit mitr mitr trirong trirong itim itim prompt kanit prompt',
    'ar': 'lalezar baloo-bhaijaan baloo-bhaijaan amiri amiri marhey marhey tajawal rakkas tajawal',
    'hi': 'poppins baloo baloo rozha-one rozha-one kalam kalam khand khand poppins',
    'ru': 'mplus lobster maru playfair playfair comfortaa caveat russo-one russo-one mplus',
    'latx': 'anton lobster baloo playfair playfair itim mali kanit anton mplus',
}
SCRIPT = {k: dict(zip(ORDER, v.split())) for k, v in SCRIPT.items()}
BY_LANG = {'ko': 'ko', 'zh': 'zh', 'th': 'th', 'ar': 'ar', 'hi': 'hi', 'ru': 'ru', 'tr': 'latx', 'vi': 'latx'}
WESTERN = re.compile('[^\u0000-ÿŒœ‐-…€]')


def group(text, lang):
    for pattern, name in (('[؀-ۿ]', 'ar'), ('[฀-๿]', 'th'), ('[ऀ-ॿ]', 'hi')):
        if re.search(pattern, text):
            return name
    if re.search('[぀-ヿ]', text):
        return None
    if re.search('[가-힯]', text):
        return 'ko'
    if re.search('[㐀-鿿]', text):
        return None if lang == 'ja' else 'zh'
    if re.search('[Ѐ-ӿ]', text):
        return 'ru'
    return BY_LANG.get(lang) or ('latx' if WESTERN.search(text) else None)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--fonts', type=Path, required=True)
    folder = a.parse_args().fonts
    cmaps = {}

    def covers(face, text):
        if face not in cmaps:
            cmaps[face] = set(TTFont(folder / f'{FILES[face]}.ttf').getBestCmap())
        return all(c.isspace() or ord(c) in cmaps[face] for c in text)

    used, table = {}, {}
    for code in LOCALES:
        if code not in APP_LANGS:
            continue
        words = json.loads((HERE / 'i18n' / f'{code}.json').read_text())['samples']
        lang = 'zh' if code.startswith('zh') else code
        row = []
        for (ja, latin), word in zip(LOOKS, words):
            g = group(word, lang)
            face = SCRIPT[g][ja] if g else (ja if re.search('[぀-ヿ]', word) or lang == 'ja' else latin)
            # Traditional Chinese has letters the simplified display faces lack: keep one face for the whole word.
            face = next((f for f in (face, ja, 'mplus') if covers(f, word)), None)
            assert face, f'{code}: no face covers {word}'
            row.append(face)
            used.setdefault(face, set()).update(word)
        table[code] = row

    OUT.mkdir(parents=True, exist_ok=True)
    css = ['/* made by scripts/reelmake/card_fonts.py */']
    for face in sorted(used):
        font = TTFont(folder / f'{FILES[face]}.ttf')
        o = subset.Options()
        o.layout_features = ['*']  # Arabic, Hindi and Thai need their shaping rules
        o.notdef_outline, o.hinting = True, False
        s = subset.Subsetter(o)
        s.populate(text=''.join(sorted(used[face])))
        s.subset(font)
        font.flavor = 'woff'
        font['head'].modified = font['head'].created
        font.recalcTimestamp = False
        font.save(OUT / f'{face}.woff')
        css.append(f"@font-face {{ font-family: 'rmc-{face}'; src: url(/assets/reelmake-motion/card/{face}.woff) format('woff'); font-display: swap; }}")
    (ROOT / 'assets/css/reelmake-cards.css').write_text('\n'.join(css) + '\n')
    (HERE / 'cards.json').write_text(json.dumps(table, indent=1) + '\n')
    print(len(used), 'faces,', sum((OUT / f'{f}.woff').stat().st_size for f in used) // 1024, 'KB')


if __name__ == '__main__':
    main()
