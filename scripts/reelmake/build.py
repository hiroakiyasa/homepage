"""Build the Reel Make page in every language that has i18n/<code>.json. Standard library only; running it twice gives the same files.

  python3 scripts/reelmake/build.py            every translated language
  python3 scripts/reelmake/build.py ja en      only these
The shared header, footer, hreflang and analytics are kept from the existing page; this file owns the <head> metadata and <main>.
It also updates these pages' lines in sitemap.xml, llms.txt and llms-full.txt.
The languages the app itself does not support show English samples and English app screens, and say so.
"""
import html, json, math, re, sys
from pathlib import Path
from locales import LOCALES, APP_LANGS, RTL, page_path, store_url

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'scripts/reelmake'
ORIGIN = 'https://trailfusionai.com'
V = '20261229-6'
UPDATED = '2026-12-29'
A = '/assets/reelmake-motion/'
# App Store (Japan), read on 2026-12-29: average 4.625 from 8 ratings. Shown on the Japanese page only.
FACTS = {'rating': '4.6', 'count': '8', 'version': '0.2.8', 'updated': '2026.12.17'}
# Plan limits: packages/shared/src/plans.ts in the app. (name, seconds)
PLANS = (('Free', 15), ('Pro', 45), ('MAX', 90))
# The sample reel: (picture, seconds)
CLIPS = (('shop', 2.6), ('dough', 2.3), ('oven', 2.6), ('shelf', 2.2), ('toast', 2.4), ('bag', 2.9))
TOTAL = sum(c[1] for c in CLIPS)  # 15 seconds, the longest Free video
STYLES = ('hormozi', 'framed', 'pill', 'neon', 'pop', 'shadow', 'solid3d', 'gradient')
COLORS = ('#ffffff', '#0a0e22', '#ff2d68', '#0a72f5', '#3ce0a0', '#ff7a00', '#b537f2', '#ffd000')
MOTIONS = ('kenburns', 'zoomIn', 'zoomOut', 'panL', 'panR', 'panU', 'panD', 'none')
TRANS = ('slide', 'fade', 'wipe', 'zoom', 'spin', 'flash', 'mask', 'none')
# The ten purposes as the app renders them (showLook.ts, the look behind each theme): caption dress,
# accent colour, ink on the accent, photo. The words are samples; their typefaces are in cards.json.
PURPOSES = (('shadow', '#ffc9b0', '#fff', 'shop'), ('pill', '#ffc53d', '#5a2411', 'toast'), ('pill', '#ffe45c', '#d6477f', 'shelf'),
            ('neon', '#3df0ff', '#fff', 'oven'), ('hormozi', '#ffe600', '#0b0b0f', 'dough'), ('gradient', '#e8c06a', '#fff', 'toast'),
            ('pill', '#ff5a4f', '#fff', 'dough'), ('shadow', '#c4f5d2', '#fff', 'shop'), ('pill', '#ffe600', '#0b0b0f', 'bag'), ('pill', '#ffd98a', '#3b3355', 'shelf'))
CARD_FACES = json.loads((HERE / 'cards.json').read_text())
LANG_NAMES = ['日本語', 'English', 'Português', '中文', '한국어', 'Deutsch', 'Español', 'Français', 'हिन्दी', 'العربية', 'Русский', 'Türkçe', 'Tiếng Việt', 'ไทย', 'Italiano']
# The three screens (add the material, fix the script, finish) in each app language, made by screens.py.
SCREENS = json.loads((ROOT / 'assets/reelmake-motion/screens/sizes.json').read_text())
GUIDE_LANG = {'pt': 'pt-BR', 'zh-Hans': 'zh', 'zh-Hant': 'zh'}
CJK = ('ja', 'zh-Hans', 'zh-Hant')
esc = html.escape


def load(code):
    return json.loads((HERE / 'i18n' / f'{code}.json').read_text())


def split(text, code):
    """Pieces that are typed one by one: letters for Chinese and Japanese, whole words elsewhere so joined scripts stay joined."""
    return list(text) if code in CJK else re.findall(r'\s*\S+\s*', text)


# Help, privacy and terms are one page each for all languages (assets/reelmake/i18n.js); ?lang= picks it.
LEGAL_LANG = {'pt': 'pt-BR', 'zh-Hant': 'zh-Hans'}


def legal(page, code):
    return f'/reelmake-{page}.html?lang=' + (LEGAL_LANG.get(code, code) if code in APP_LANGS else 'en')


COMMERCIAL = 4  # the question about business use: its answer carries a link to the terms


class Page:
    def __init__(self, code):
        self.code, self.t = code, load(code)
        self.native = code in APP_LANGS          # the app speaks this language
        self.sample = self.t if self.native else load('en')
        self.lang = code if self.native else 'en'

    def h(self, key):
        """Escaped text; a newline is a line break and *words* are marked."""
        return re.sub(r'\*(.+?)\*', r'<mark>\1</mark>', esc(self.t[key])).replace('\n', '<br>')

    def img(self, src, alt='', lazy=True, w=648, h=1152, extra=''):
        return f'<img src="{src}" alt="{esc(alt)}" width="{w}" height="{h}"{" loading=lazy" if lazy else ""}{extra} decoding="async">'

    def photo(self, name, alt='', lazy=True, extra=''):
        return self.img(f'{A}{name}.webp', alt, lazy, extra=extra)

    def cap(self, text):
        return ''.join(f'<span>{esc(p)}</span>' for p in text.split('|'))

    def reel(self, name, lazy=True, first=0):
        frames = ''.join(f'<i class="rm-f{" on" if i == first else ""}">' + self.photo(c[0], '', lazy, '' if lazy else f' fetchpriority="{"high" if i == first else "low"}"') + '</i>' for i, c in enumerate(CLIPS))
        return (f'<div class="rm-reel" data-reel="{name}" role="img" aria-label="{self.h("reelAlt")}">{frames}<i class="rm-flash"></i>'
                f'<p class="rm-cap" data-style="hormozi" lang="{self.lang}" dir="auto" aria-hidden="true">{self.cap(self.sample["clips"][first][0])}</p></div>')

    def store(self, place):
        return (f'<div class="stores"><a class="store" href="{store_url(self.code)}" data-store="apple" data-app="reelmake" data-placement="{place}">'
                '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
                '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a>'
                + (f'<a class="store" href="/android.html#reelmake" data-app="reelmake" data-placement="{place}"><svg viewBox="0 0 25 28" aria-hidden="true"><path fill="#a5d4a0" d="M1 1v26l13-13Z"/><path fill="#f4d675" d="m1 1 17 10-4 3Z"/><path fill="#ec8661" d="m1 27 17-10-4-3Z"/><path fill="#fff" d="m18 11 6 3-6 3-4-3Z"/></svg><span><small>Android・先行テスト</small><strong>Google Play</strong></span></a>' if self.code == 'ja' else '') + '</div>')

    def choices(self, kind, keys):
        names = self.t[kind + 's']
        out = []
        for i, (k, name) in enumerate(zip(keys, names)):
            attr = f'type="button" data-set="{kind}" data-v="{k}" aria-pressed="{"true" if i == 0 else "false"}"'
            if kind == 'color':
                out.append(f'<button {attr} class="rm-sw" style="--c:{k}" aria-label="{esc(name)}"></button>')
            elif kind == 'style':
                out.append(f'<button {attr}><b class="rm-cap" data-style="{k}" aria-hidden="true">{"あア" if self.code == "ja" else "Aa"}</b>{esc(name)}</button>')
            else:
                out.append(f'<button {attr}><i class="rm-ic" data-ic="{k}" aria-hidden="true"><i></i></i>{esc(name)}</button>')
        return ''.join(out)

    def wave(self, n=150, seed=1.7):
        """A still waveform: louder inside each sentence, quiet between clips."""
        out, edges = [], [0]
        for c in CLIPS: edges.append(edges[-1] + c[1])
        for i in range(n):
            s = i / n * TOTAL; k = next(j for j in range(6) if s < edges[j + 1] + 1e-9); u = (s - edges[k]) / CLIPS[k][1]
            env = math.sin(math.pi * min(1, max(0, (u - .05) / .85))) ** .4 if .05 < u < .9 else .05
            h = max(.08, env * (.35 + .65 * abs(math.sin(i * seed) * math.cos(i * .37 * seed + 1))))
            out.append(f'M{i * 10 + 5} {50 - h * 46:.0f}V{50 + h * 46:.0f}')
        return f'<svg viewBox="0 0 {n * 10} 100" preserveAspectRatio="none" aria-hidden="true"><path d="{"".join(out)}" fill="none" stroke="currentColor" stroke-width="5"/></svg>'

    def screens(self):
        lang = GUIDE_LANG.get(self.code, self.lang)
        files = [(f'{A}screens/{lang}/{i}.webp?v={V}', *SCREENS[lang]) for i in (1, 2, 3)]
        assert len(files) == len(self.t['screens']), f'{self.code}: screens'
        out = []
        for (src, w, h), row in zip(files, self.t['screens']):
            title, text = row.split('|')
            out.append(f'<figure>{self.img(src, title, True, w, h)}<figcaption><b>{esc(title)}</b>{esc(text)}</figcaption></figure>')
        return ''.join(out)

    def plans(self):
        out = []
        for name, sec in PLANS:
            lines = self.t['plan' + name.title()]
            price = f'<span class="rm-price">{esc(self.t["price" + name.title()])}</span>'
            out.append(f'<li style="--s:{sec}"><h3>{name}</h3><div class="rm-len"><i>{"".join("<u></u>" for _ in range(max(3, sec // 5)))}</i><b>{sec}<small>{self.h("sec")}</small></b></div>'
                       f'<p>{"".join(f"<span>{esc(x)}</span>" for x in lines)}{price}</p></li>')
        return ''.join(out)

    def faq(self):
        out = [tuple(x) for x in self.t['faq']]
        if self.t.get('storeNote'):
            out.append(tuple(self.t['storeNote']))
        return out

    def body(self):
        t, code = self.h, self.code
        clips, alts = self.sample['clips'], self.t['alts']
        samples = self.sample['samples']
        folder = LOCALES[code][0]
        links = [(t(k), legal(k, code)) for k in ('support', 'privacy', 'terms')]
        if code != 'ja':
            links.append(('VoiceLink', f'/{folder}/voicelink.html'))
        parts = {
            'dir': 'rtl' if code in RTL else 'ltr',
            'rating': (f'<p><span aria-hidden="true">★</span> {FACTS["rating"]}<small>App Store 日本・{FACTS["count"]}件の評価</small></p>' if code == 'ja' else f'<p class="rm-for">{t("tagline")}</p>'),
            'langNote': '' if self.native else f'<p class="rm-note">{t("langNote")}</p>',
            'uses': ''.join(f'<li><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for a, b in (x.split('|') for x in self.t['uses'])),
            'steps': ''.join(f'<li><b>{esc(a)}</b><p>{esc(b)}</p></li>' for a, b in (x.split('|') for x in self.t['steps'])),
            'cols': ' '.join(f'{c[1]}fr' for c in CLIPS),
            'prints': ''.join(f'<i class="rm-print" data-print>{self.photo(c[0], "", i > 5)}</i>' for i, c in enumerate(CLIPS)),
            'hero-prints': ''.join(f'<i class="rm-hp" style="--i:{i}">{self.photo(CLIPS[k][0], "", False)}</i>' for i, k in enumerate((1, 4, 2, 5))),
            'ruler': ''.join(f'<span>{s}{t("sec")}</span>' for s in ('0', '2.5', '5', '7.5', '10', '12.5')),
            'clips': ''.join(f'<li><i>{self.photo(c[0], alts[i])}</i></li>' for i, c in enumerate(CLIPS)),
            'caps': ''.join(f'<li lang="{self.lang}" dir="auto">{esc(c[0].replace("|", "" if self.lang in CJK else " "))}</li>' for c in clips),
            'script': ''.join(f'<li lang="{self.lang}" dir="auto"><span>{"".join(f"<i>{esc(p)}</i>" for p in split(c[1], self.lang))}</span></li>' for c in clips),
            'wave': self.wave(), 'beat': ''.join(f'<path d="M{i * 8 + 4} {50 - (40 if i % 4 == 0 else 14 + i * 7 % 13)}V{50 + (40 if i % 4 == 0 else 14 + i * 7 % 13)}"/>' for i in range(120)),
            'order': ''.join(f'<li data-k="{i}"><button type="button" data-alt="{esc(alts[i])}" aria-label="{i + 1}. {esc(alts[i])}">{self.photo(c[0], alts[i])}<b>{i + 1}</b></button></li>' for i, c in enumerate(CLIPS)),
            'styles': self.choices('style', STYLES), 'colors': self.choices('color', COLORS), 'motions': self.choices('motion', MOTIONS), 'trans': self.choices('tran', TRANS).replace('data-set="tran"', 'data-set="trans"'),
            'depth': ''.join(f'<span>{esc(x)}</span>' for x in self.t['depth']),
            'bars': ''.join(f'<i style="--h:{.18 + .82 * abs(math.sin(i * 1.7) * math.cos(i * .41 + 1)):.2f};--d:{(i * 37 % 100) / 100:.2f}s"></i>' for i in range(56)),
            'line': esc(clips[2][1]),
            'langs': ''.join(f'<li dir="auto">{x}</li>' for x in LANG_NAMES),
            'screens': self.screens(), 'plans': self.plans(),
            'faq': ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p>'
                           + (f'<p><a href="{legal("terms", code)}">{t("terms")}</a></p>' if i == COMMERCIAL else '')
                           + '</details>' for i, (q, a) in enumerate(self.faq())),
            'links': ''.join(f'<a href="{u}">{label}</a>' for label, u in links),
            'sample.lang': self.lang,
            'apps-url': f'/{folder}/apps.html' if folder else '/apps.html',
            'store-url': store_url(code),
            'version': esc(self.t['version'].replace('{version}', FACTS['version']).replace('{date}', FACTS['updated'])),
        }
        purposes = []
        for face, (style, color, ink, pic), row, word in zip(CARD_FACES[code if self.native else 'en'], PURPOSES, self.t['purposes'], samples):
            name, text = row.split('|')
            purposes.append(f'<li style="--c:{color};--on:{ink};--f:\'rmc-{face}\'">{self.photo(pic)}<p class="rm-cap" data-style="{style}" lang="{self.lang}" dir="auto" aria-hidden="true"><span>{esc(word)}</span></p><div><h3>{esc(name)}</h3><small>{esc(text)}</small></div></li>')
        assert len(purposes) == 10, f'{code}: purposes'
        parts['purposes'] = ''.join(f'<ul data-drift="{d}">{"".join(purposes[a:a + 5])}</ul>' for d, a in ((1, 0), (-1, 5)))
        for i, key in enumerate(('tabs', 'panels', 'moves', 'speeds', 'ratios', 'ticks', 'segs', 'tracks')):
            parts.update({f'{key}.{n}': esc(v) for n, v in enumerate(self.t[key])})
        text = (HERE / 'main.tmpl').read_text()
        text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: self.store(m[1]), text)
        text = re.sub(r'\{\{reel:(\w+)(?::(\d))?\}\}', lambda m: self.reel(m[1], m[1] != 'hero', int(m[2] or 0)), text)
        text = re.sub(r'\{\{!([\w.-]+)\}\}', lambda m: parts[m[1]], text)
        text = re.sub(r'\{\{([\w.-]+)\}\}', lambda m: parts[m[1]] if m[1] in parts else t(m[1]), text)
        line = clips[2][1]
        data = {'clips': [[c[1], clips[i][0]] for i, c in enumerate(CLIPS)], 'letters': self.lang in CJK,
                'lines': [self.sample['lineShort'], line, line + ('' if self.lang in CJK else ' ') + self.sample['lineMore']],
                'stop': self.t['stop'], 'play': self.t['play']}
        data = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        text = text.replace('</main>', f'<script type="application/json" data-page>{data}</script></main>')
        return re.sub(r'>\n\s*<', '><', text.strip())

    def graph(self, organization):
        if self.code != 'ja':  # the developer page: let the store pick the reader's country
            organization = {**organization, 'sameAs': [u.replace('apps.apple.com/jp/developer/', 'apps.apple.com/developer/') for u in organization.get('sameAs', [])]}
        url, code = ORIGIN + page_path(self.code), self.code
        folder = LOCALES[code][0]
        home = ORIGIN + (f'/{folder}/' if folder else '/')
        title, desc = self.t['title'], self.t['description']
        return {'@context': 'https://schema.org', '@graph': [
            organization,
            {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': code,
             'isPartOf': {'@type': 'WebSite', '@id': ORIGIN + '/#site', 'name': 'TrailFusion AI', 'url': ORIGIN + '/'}},
            {'@type': 'MobileApplication', 'name': 'Reel Make', 'url': url, 'description': desc, 'inLanguage': code, 'operatingSystem': 'iOS 16.4',
             'applicationCategory': 'MultimediaApplication', 'softwareVersion': FACTS['version'], 'image': f'{ORIGIN}/assets/brand/reelmake/icon.webp',
             'downloadUrl': store_url(code), 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY' if code == 'ja' else 'USD'},
             'publisher': {'@id': ORIGIN + '/#org'}},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in self.faq()]},
            {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(
                (('TrailFusion AI', home), ('Reel Make', url)))]}]}

    def head(self, page, organization):
        title, desc = self.t['title'], self.t['description']
        page, n = re.subn(r'<title>.*?</title>', lambda m: f'<title>{esc(title)}</title>', page, count=1, flags=re.S)
        assert n == 1
        values = [('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:locale"', LOCALES[self.code][3])]
        image = ORIGIN + A + ('og.jpg' if self.code == 'ja' else 'og-en.jpg') + '?v=' + V  # the two pictures carry words
        values.append(('property="og:image"', image))
        for attr, value in values:
            page, n = re.subn(rf'<meta\b[^>]*?\s{attr}[^>]*?>', lambda m: f'<meta {attr} content="{esc(value)}">', page, count=1)
            assert n == 1, f'{self.code}: no meta {attr}'
        ld = json.dumps(self.graph(organization), ensure_ascii=False).replace('</', '<\\/')
        page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + ld + m[2], page, count=1, flags=re.S)
        # One rounded weight instead of four keeps the first load small.
        page = page.replace('M+PLUS+Rounded+1c:wght@500;700;800;900&family=Noto+Sans+JP:wght@400;500;700', 'M+PLUS+Rounded+1c:wght@800&family=Noto+Sans+JP:wght@400;700')
        page = page.replace('M+PLUS+Rounded+1c:wght@500;700;800;900&amp;family=Noto+Sans+JP:wght@400;500;700', 'M+PLUS+Rounded+1c:wght@800&amp;family=Noto+Sans+JP:wght@400;700')
        # Blocks another generator may have left on an older page.
        page = re.sub(r'<!-- seo:([\w-]+):start -->.*?<!-- seo:\1:end -->', '', page, flags=re.S)
        page = re.sub(r'<!-- reelmake:start -->.*?<!-- reelmake:end -->', '', page, flags=re.S)
        mine = ('<!-- reelmake:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
                + (f'<link rel="preload" href="{A}dela.woff" as="font" type="font/woff" crossorigin>' if self.code in ('ja', 'en') else '')
                + f'<link rel="stylesheet" href="/assets/css/reelmake-motion.css?v={V}"><link rel="stylesheet" href="/assets/css/reelmake-cards.css?v={V}"><script defer src="/assets/js/reelmake-motion.js?v={V}"></script><!-- reelmake:end -->')
        return page.replace('</head>', mine + '</head>', 1)

    def write(self, organization):
        file = ROOT / page_path(self.code).lstrip('/')
        page = self.head(file.read_text(), organization)
        page = page[:page.index('<main')] + self.body() + page[page.index('</main>') + len('</main>'):]
        file.write_text(page)
        return len(page.encode()) // 1024


OTHERS = '## Reel Make in other languages'


def name_of(title):
    return title.removesuffix(' | TrailFusion AI').removesuffix('｜TrailFusion AI')


def indexes(built):
    """The lines these pages have in the sitemap and in the two files for AI search."""
    sitemap = ROOT / 'sitemap.xml'
    text = sitemap.read_text()
    for code in built:
        url = ORIGIN + page_path(code)
        text, n = re.subn(rf'(<loc>{re.escape(url)}</loc><lastmod>)[^<]*', rf'\g<1>{UPDATED}', text)
        assert n == 1, f'sitemap: {url}'
    sitemap.write_text(text)
    everything = [c for c in LOCALES if (HERE / 'i18n' / f'{c}.json').exists()]
    for name in ('llms.txt', 'llms-full.txt'):
        file = ROOT / name
        lines = file.read_text().split('\n')
        rows = []
        for code in everything:
            p = Page(code)
            url = ORIGIN + page_path(code)
            row = f'- [{name_of(p.t["title"])}]({url}): {p.t["description"]}'
            if name == 'llms-full.txt' and code in ('ja', 'en'):
                row += ' ' + ' '.join(a for _, a in p.faq())
            if code in ('ja', 'en'):
                at = next((i for i, line in enumerate(lines) if line.startswith('- [') and f']({url})' in line), None)
                assert at is not None, f'{name}: {url}'
                lines[at] = row
            else:
                rows.append(row)
        text = re.sub(rf'{OTHERS}\n.*?(?=\n## |\Z)\n?', '', '\n'.join(lines), flags=re.S)
        if rows:
            block = OTHERS + '\n\n' + '\n'.join(rows) + '\n\n'
            text = text.replace('## Optional', block + '## Optional', 1) if '## Optional' in text else text.rstrip('\n') + '\n\n' + block.rstrip('\n') + '\n'
        file.write_text(text)


def main():
    built = [c for c in LOCALES if (HERE / 'i18n' / f'{c}.json').exists() and (not sys.argv[1:] or c in sys.argv[1:])]
    ja = (ROOT / 'reelmake.html').read_text()
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', ja, re.S)[1])
    organization = next(g for g in ld['@graph'] if g['@type'] == 'Organization')
    for code in built:
        print(page_path(code), Page(code).write(organization), 'KB')
    indexes(built)


if __name__ == '__main__':
    main()
