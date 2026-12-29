"""Make the per-language pictures: assets/voicelink-motion/l/<folder>/ and l/shots.json.

  python3.13 scripts/voicelink/prepare-l10n.py <app source folder> <empty work folder>

App screens are the how-to captures in the app source; the Pro and settings screens are cut out of the public App Store
pictures (downloaded into the work folder). Nothing in a screen is redrawn; the "empty" live screen only has its lines of text
removed. A language without its own picture uses the English one. The Japanese pictures are the ones already in
assets/voicelink-motion/ (prepare-assets.py) and are not touched.
"""
import hashlib, io, json, subprocess, sys, time, urllib.request
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageFilter
from locales import LOCALES, APP_ID, store_url

APP, WORK = Path(sys.argv[1]) / 'Tsuyaku/Features/Guide/Shots', Path(sys.argv[2])
A = Path(__file__).resolve().parents[2] / 'assets/voicelink-motion'
OUT = A / 'l'
QUALITY = {'s-live': 72, 's-live-empty': 66, 's-face': 72, 's-memo': 70, 's-watch': 80, 's-pro': 70, 's-settings': 68}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'page-build'}), timeout=40).read()


def store_pictures():
    """{page code: [st2, st3]} for the languages the App Store listing has its own pictures for."""
    urls, found = {}, {}
    for code, (folder, country, shot, _) in LOCALES.items():
        if code == 'ja':
            continue
        cache = WORK / f'{code}.json'
        if not cache.exists():
            query = {'en': 'us', 'ar': 'sa&lang=ar', 'ca': 'es&lang=ca_es', 'es': 'es', 'hi': 'in&lang=hi_in', 'ms': 'my&lang=ms_my'}.get(code, country)
            cache.write_bytes(get(f'https://itunes.apple.com/lookup?id={APP_ID}&country={query}'))
            time.sleep(1.5)
        urls[code] = json.loads(cache.read_text())['results'][0]['screenshotUrls']
    for code, u in urls.items():
        if code != 'en' and u[1] == urls['en'][1]:
            continue
        found[code] = []
        for n in (1, 2):
            f = WORK / f'{code}-st{n + 1}.png'
            if not f.exists():
                f.write_bytes(get(u[n].replace('320x480bb.jpg', '1320x2868bb.png')))
            found[code].append(Image.open(f).convert('RGB'))
    return found


def heic(kind, lang):
    f = WORK / f'guide-{kind}-{lang}.png'
    if not f.exists():
        subprocess.run(['sips', '-s', 'format', 'png', APP / f'guide-{kind}-{lang}.heic', '--out', f], check=True, capture_output=True)
    return Image.open(f).convert('RGB')


def edge(a, lo, hi):
    """The row between lo and hi where the margin of the screen changes most: the edge of one of the app's panels.
    Only the columns beside the text are read, so a line of text is never taken for an edge."""
    side = np.concatenate([a[lo:hi, 16:22], a[lo:hi, 578:584]], axis=1).mean(2)
    return lo + int(np.abs(np.diff(side, axis=0)).mean(1).argmax()) + 1


def live_parts(live, rtl):
    """Where each finished line ends (% from the bottom) and the same screen with the lines removed."""
    a = np.asarray(live).astype(float)
    top, end = edge(a, 322, 385), edge(a, 1030, 1085)
    xs = range(505, 545) if rtl else range(62, 100)  # the coloured bar beside each translation
    best = []
    for x in xs:
        lit = a[top:end - 4, x].sum(1) - a[top:end - 4, x - 6 if not rtl else x + 6].sum(1) > 75
        runs, start = [], None
        for y, on in enumerate(list(lit) + [False]):
            if on and start is None:
                start = y
            if not on and start is not None:
                if y - start >= 22:
                    runs.append(top + y)
                start = None
        if len(runs) > len(best):
            best = runs
    cuts = [round((live.height - min(y + 9, end)) / live.height * 100, 1) for y in best][:5] + [0]
    left, right = a[top + 4:end - 2, 1:6].mean(1), a[top + 4:end - 2, -6:-1].mean(1)
    t = np.linspace(0, 1, live.width)[None, :, None]
    fill = left[:, None] * (1 - t) + right[:, None] * t
    a[top + 4:end - 2] = np.asarray(Image.fromarray(fill.clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)))
    return cuts, Image.fromarray(a.astype('uint8')), [top, end]


def phone(picture, clock, offset):
    """Cut the screen out of an App Store picture: its top is found from the 9:41 in the status bar."""
    area = cv2.cvtColor(np.asarray(picture)[200:1100], cv2.COLOR_RGB2GRAY)
    score = cv2.matchTemplate(area, clock, cv2.TM_CCOEFF_NORMED)
    _, best, _, at = cv2.minMaxLoc(score)
    assert best > .6, f'status bar not found ({best:.2f})'
    top = at[1] + 200 - offset
    im = picture.crop((134, top, 1188, min(2868, top + 2292)))
    return im.resize((600, round(600 * im.height / im.width)), Image.LANCZOS)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    store = store_pictures()
    st2 = np.asarray(store['en'][0])
    # The clock of the English purchase picture, and its distance from the top of the screen.
    ys, xs = np.where(st2[560:760, 200:420].min(2) > 215)
    y0, x0 = ys.min() + 560, xs.min() + 200
    clock = cv2.cvtColor(st2[y0 - 6:y0 + 40, x0 - 6:x0 + 110], cv2.COLOR_RGB2GRAY)
    bezel = y0 - 6
    column = st2[300:y0, 150:154].mean((1, 2))
    screen_top = 300 + int(np.where(np.abs(np.diff(column)) > 12)[0].max()) + 1
    offset = bezel - screen_top
    print('clock at', x0, y0, 'screen top', screen_top, 'offset', offset)

    shots, seen = {}, {}
    for code in ['en'] + [c for c in LOCALES if c not in ('ja', 'en')]:
        folder, _, lang, _ = LOCALES[code]
        cuts, empty, area = live_parts(heic('live', lang), code in ('ar', 'he'))
        pictures = {'s-live': heic('live', lang), 's-live-empty': empty, 's-face': heic('conversation', lang), 's-memo': heic('memo', lang), 's-watch': heic('watch', lang)}
        if code in store:
            pictures['s-pro'], pictures['s-settings'] = (phone(p, clock, offset) for p in store[code])
        entry = {'cuts': cuts, 'area': area, 'img': {}}
        for name in QUALITY:
            if name not in pictures:
                entry['img'][name] = shots['en']['img'][name]
                continue
            buf = io.BytesIO()
            pictures[name].save(buf, 'WEBP', quality=QUALITY[name], method=6)
            data = buf.getvalue()
            key = hashlib.md5(data).hexdigest()
            if key not in seen:
                (OUT / folder).mkdir(exist_ok=True)
                (OUT / folder / f'{name}.webp').write_bytes(data)
                seen[key] = {'src': f'l/{folder}/{name}.webp', 'h': pictures[name].height}
            entry['img'][name] = seen[key]
        shots[code] = entry
    (OUT / 'shots.json').write_text(json.dumps(shots, separators=(',', ':')) + '\n')
    qr = OUT / 'qr'
    qr.mkdir(exist_ok=True)
    for code in LOCALES:
        if code == 'ja':
            continue
        m = cv2.QRCodeEncoder.create().encode(store_url(code))
        n = m.shape[0]
        path = ''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if m[y, x] < 128)
        (qr / f'{code.lower()}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {n + 6} {n + 6}" shape-rendering="crispEdges"><path fill="#fff" d="M-3-3h{n + 6}v{n + 6}h-{n + 6}z"/><path fill="#0b1430" d="{path}"/></svg>')
    sizes = [f.stat().st_size for f in OUT.rglob('*') if f.is_file()]
    print('files', len(sizes), 'total KB', sum(sizes) // 1024, 'own store pictures', sorted(store))
    for code, e in shots.items():
        print(code, e['cuts'], e['area'], end='; ')
    print()


main()
