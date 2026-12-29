"""Build the VoiceLink page in every language that has i18n/<code>.json. Standard library only; running it twice gives the same files.

  python3 scripts/voicelink/build.py            every translated language
  python3 scripts/voicelink/build.py ja en      only these
Each page keeps the header, footer, hreflang and analytics it already has; this file owns the <head> metadata and <main>.
A language without a translation file is left exactly as it is. It also updates these pages' lines in sitemap.xml, llms.txt
and llms-full.txt.
"""
import html, json, re, sys
from math import sqrt
from urllib.parse import quote
from locales import LOCALES, RTL, page_path, store_url
import check

ROOT = check.ROOT
HERE = ROOT / 'scripts/voicelink'
A = '/assets/voicelink-motion'
ORIGIN = 'https://trailfusionai.com'
V = '20261229-3'
UPDATED = '2026-12-29'
# The one switch for what arrives with 2.1.0. Set it to True once Apple has approved that version, then run this file again.
# While False, the sentences in ONLY_210 appear nowhere (page, structured data, llms files) and the version shown is 2.0.1.
RELEASED_210 = False
VERSION = '2.1.0' if RELEASED_210 else '2.0.1'
ONLY_210 = ('subs.trial', 'memo.trial', 'plan.trial', 'notes.speechTold', 'faq.device.told', 'faq.trial.q', 'faq.trial.a', 'faq.data.q', 'faq.data.a')
# Japan's App Store rating, read on 2026-12-29. Shown on the Japanese page only; other countries have their own numbers.
RATING = {'rating': '5.0', 'count': '3'}
# The 20 translation languages of the app: code, recognised automatically, three example sentences written for this page.
APP = [('ja', 1, '駅はどこですか。', '水をください。', 'また明日。'), ('en', 1, 'Where is the station?', 'Water, please.', 'See you tomorrow.'),
       ('zh-Hans', 1, '车站在哪里？', '请给我水。', '明天见。'), ('zh-Hant', 1, '車站在哪裡？', '請給我水。', '明天見。'),
       ('ko', 1, '역이 어디예요?', '물 좀 주세요.', '내일 봐요.'), ('es', 0, '¿Dónde está la estación?', 'Agua, por favor.', 'Hasta mañana.'),
       ('fr', 0, 'Où est la gare ?', "De l'eau, s'il vous plaît.", 'À demain.'), ('de', 0, 'Wo ist der Bahnhof?', 'Wasser, bitte.', 'Bis morgen.'),
       ('it', 0, "Dov'è la stazione?", 'Acqua, per favore.', 'A domani.'), ('pt', 0, 'Onde fica a estação?', 'Água, por favor.', 'Até amanhã.'),
       ('ru', 0, 'Где находится вокзал?', 'Воды, пожалуйста.', 'До завтра.'), ('ar', 0, 'أين المحطة؟', 'ماء، من فضلك.', 'أراك غدًا.'),
       ('hi', 0, 'स्टेशन कहाँ है?', 'कृपया पानी दीजिए।', 'कल मिलते हैं।'), ('th', 0, 'สถานีอยู่ที่ไหน', 'ขอน้ำหน่อย', 'เจอกันพรุ่งนี้'),
       ('tr', 0, 'İstasyon nerede?', 'Su, lütfen.', 'Yarın görüşürüz.'), ('vi', 0, 'Nhà ga ở đâu?', 'Cho tôi xin nước.', 'Hẹn gặp lại ngày mai.'),
       ('id', 0, 'Di mana stasiunnya?', 'Boleh minta air?', 'Sampai jumpa besok.'), ('nl', 0, 'Waar is het station?', 'Water, alstublieft.', 'Tot morgen.'),
       ('pl', 0, 'Gdzie jest dworzec?', 'Poproszę wodę.', 'Do jutra.'), ('uk', 0, 'Де знаходиться вокзал?', 'Води, будь ласка.', 'До завтра.')]
CODES = [a[0] for a in APP]
# Greetings that flow into the phone on the first screen (the same on every page).
WORDS = ['こんにちは', 'Hello', '你好', '안녕하세요', 'Hola', 'Bonjour', 'Guten Tag', 'Ciao', 'Olá', 'Здравствуйте', 'مرحبا', 'नमस्ते', 'สวัสดี', 'Merhaba', 'Xin chào', 'Halo', 'Hallo', 'Cześć', 'Вітаю']
# What is heard in the caption demo, and the words of the person across the table: always a language other than the page's.
HEARD = {'en': ['Every morning, the boats come back before sunrise.', 'The fish is sold within an hour.', 'My grandmother opened this stall sixty years ago.', 'Come early, and bring a basket.'],
         'es': ['Cada mañana, los barcos vuelven antes del amanecer.', 'El pescado se vende en menos de una hora.', 'Mi abuela abrió este puesto hace sesenta años.', 'Venga temprano y traiga una cesta.']}
THEIRS = {'en': 'Put it between you.\nJust talk.', 'es': 'Ponlo en medio\ny habla.'}
# Where each finished line of the Japanese live screen ends, in % from the bottom of the capture.
JA_CUTS = [62.5, 53.3, 42.8, 33.2, 28.2, 0]
JA_HEIGHT = {'s-live': 1304, 's-live-empty': 1304, 's-face': 1304, 's-memo': 1304, 's-watch': 438, 's-pro': 1294, 's-settings': 1305}
PRO = [('audio', 'audio'), ('caption', 'caption'), ('voice', 'voice'), ('summary', 'summary'), ('', 'export'), ('', 'glossary')]
WAYS = [('M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3ZM5 11a7 7 0 0 0 14 0M12 18v3', 'siri'), ('M8 4a4 4 0 0 0 0 8h8a4 4 0 0 0 0-8ZM8 8h.01M8 14a3.5 3.5 0 0 0 0 7h8a3.5 3.5 0 0 0 0-7ZM16 17.5h.01', 'control'),
        ('M7 3h9a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM21 8v3', 'action'), ('M12 3 3 8l9 5 9-5ZM3 13l9 5 9-5', 'shortcuts'), ('M8 7h8a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM9 7l.5-4h5l.5 4M9 17l.5 4h5l.5-4', 'watch')]
FAQ = ['offline', 'upload', 'price', 'trial', 'video', 'languages', 'device', 'summary', 'account', 'data']
# Scripts that the web font of the headings covers; the others use the system's own fonts (see voicelink-motion.css).
WEB_FONT = ('ja', 'en', 'ca', 'hr', 'cs', 'da', 'nl', 'fi', 'fr', 'de', 'hu', 'id', 'it', 'ms', 'nb', 'pl', 'pt', 'ro', 'ru', 'sk', 'es', 'sv', 'tr', 'uk', 'fil')
NAMES = json.loads((HERE / 'langnames.json').read_text())
SHOTS = json.loads((ROOT / 'assets/voicelink-motion/l/shots.json').read_text())
esc = html.escape


def pictures(code):
    """name -> (url, width, height), and where the lines of the live screen end."""
    if code == 'ja':
        return {n: (f'{A}/{n}.webp', 360 if n == 's-watch' else 600, h) for n, h in JA_HEIGHT.items()}, JA_CUTS
    s = SHOTS[code]
    return {n: (f'{A}/{v["src"]}', 360 if n == 's-watch' else 600, v['h']) for n, v in s['img'].items()}, s['cuts']


def og_image(code):
    name = 'og.jpg' if code == 'ja' else f'l/{LOCALES[code][0]}/og.jpg'
    return f'{ORIGIN}{A}/{name}' if (ROOT / f'assets/voicelink-motion/{name}').exists() else f'{ORIGIN}/assets/brand/og-global.jpg'


class Page:
    def __init__(self, code):
        self.code, self.t = code, check.load(code)
        self.names = NAMES[code]
        self.languages = ('、' if code in ('ja', 'zh-Hans', 'zh-Hant') else '، ' if code == 'ar' else ', ').join(self.names)
        self.pic, self.cuts = pictures(code)
        # The page's own language is the translation side; a page language the app cannot translate into shows English.
        own = CODES.index(code) if code in CODES else 1
        other = 1 if code == 'ja' else 5
        self.pick = (other if other != own else 1, own)
        self.sample = own
        self.foreign = 'es' if code == 'en' else 'en'

    def text(self, key):
        return self.t[key].replace('{languages}', self.languages).replace('{version}', VERSION)

    def h(self, key):
        return esc(self.text(key)).replace('\n', '<br>')

    def joined(self, key, more):
        """A sentence, followed by the one that is only true from 2.1.0."""
        if not RELEASED_210:
            return self.text(key)
        return self.text(key) + ('' if self.code in ('ja', 'zh-Hans', 'zh-Hant') else ' ') + self.text(more)

    def answer(self, k):
        return self.joined('faq.device.a', 'faq.device.told') if k == 'device' else self.text(f'faq.{k}.a')

    def topics(self):
        return [k for k in FAQ if RELEASED_210 or f'faq.{k}.q' not in ONLY_210]

    def faq(self):
        return [(self.text(f'faq.{k}.q'), self.answer(k)) for k in self.topics()]

    def store(self, place):
        return (f'<div class="stores"><a class="store" href="{esc(store_url(self.code))}" data-store="apple" data-app="voicelink" data-placement="{place}">'
                '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
                f'<span><small>{self.h("store.device")}</small><strong>App Store</strong></span></a></div>')

    def img(self, name, extra=''):
        src, w, h = self.pic[name]
        return f'src="{src}"{extra} width="{w}" height="{h}"'

    def live(self, extra, lazy):
        attr = ' loading="lazy"' if lazy else ' fetchpriority="high"'
        return (f'<div class="vl-phone{extra}"><div class="vl-screen" data-rows><img {self.img("s-live-empty", " alt=\"\"")}{attr}>'
                f'<img class="rows" {self.img("s-live", f" alt=\"{esc(self.text("live.alt"))}\"")}{attr}></div></div>')

    def say(self):
        text = self.text('hero.catch1')
        # One letter at a time for Chinese and Japanese; whole words elsewhere, so joined scripts stay joined.
        parts = list(text) if self.code in ('ja', 'zh-Hans', 'zh-Hant') else re.findall(r'\S+\s*', text)
        return ''.join(f'<span style="--i:{i}">{esc(p.rstrip())}</span>' + (' ' if p != p.rstrip() else '') for i, p in enumerate(parts))

    def fit(self):
        """How much to shrink the two big lines of the first screen so a long translation still sits beside the phone."""
        def em(s):
            return sum(1 if ord(c) > 0x2E7F else .34 if c in ' .,!。、' else .58 for c in s)
        lines = [self.text('hero.catch1'), self.text('hero.catch2')]
        word = max(em(w) for line in lines for w in line.split())
        whole = max(map(em, lines))
        if self.code in ('ja', 'zh-Hans', 'zh-Hant'):
            return min(1, round(6 / whole, 2))
        return round(max(.4, min(1, 5.6 / word, sqrt(6 / whole))), 2)

    def body(self):
        t, (frm, to) = self.h, self.pick
        ring = ''.join(f'<span data-lang="{i}" style="--i:{i}" dir="auto">{esc(n.replace("（", " ").replace("）", ""))}</span>' for i, n in enumerate(self.names))
        arrow = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
        note = (f'<p><span aria-hidden="true">★</span> {RATING["rating"]}<small>{esc(self.text("hero.ratingNote").replace("{count}", RATING["count"]))}</small></p>' if self.code == 'ja'
                else f'<p class="vl-for">{t("hero.ratingNote")}</p>')
        links = [('links.support', '/voicelink-support.html' + ('' if self.code == 'ja' else '#en')), ('links.privacy', '/voicelink-privacy.html' + ('' if self.code == 'ja' else '#en')),
                 ('links.contact', '/support/' if self.code == 'ja' else '/en/business/'), ('links.apps', f'/{LOCALES[self.code][0]}/apps.html' if self.code != 'ja' else '/apps.html')]
        parts = {
            'note': note, 'say': self.say(), 'live': self.live('', False), 'air': self.live(' nobar', True), 'ring': ring,
            'up': arrow('M6 15l6-6 6 6'), 'down': arrow('M6 9l6 6 6-6'),
            'phrases': ''.join(f'<label><input type="radio" name="vl-phrase" value="{i}"{" checked" if not i else ""}><span dir="auto">{esc(s)}</span></label>' for i, s in enumerate(APP[self.sample][2:])),
            'theirs': esc(THEIRS[self.foreign]).replace('\n', '<br>'), 'theirs.lang': self.foreign, 'heard': esc(HEARD[self.foreign][0]), 'heard.lang': self.foreign,
            'pro': ''.join('<li>' + (f'<img src="{A}/c-{icon}.webp" alt="" width="240" height="240" loading="lazy">' if icon else '<i aria-hidden="true"></i>') + f'<div><b>{t(f"pro.{k}.title")}</b><span>{t(f"pro.{k}.text")}</span></div></li>' for icon, k in PRO),
            'ways': ''.join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>{t("ways." + k)}</li>' for d, k in WAYS),
            'faq': ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in self.faq()),
            'links': ''.join(f'<a href="{href}">{t(key)}</a>' for key, href in links),
            'left3': esc(self.text('ready.left').replace('{n}', '3')),
            'qr': f'{A}/qr.svg' if self.code == 'ja' else f'{A}/l/qr/{self.code.lower()}.svg',
            'version': t('end.version'), 'store': esc(store_url(self.code)),
            'subs.lead': esc(self.joined('subs.lead', 'subs.trial')), 'memo.note': esc(self.joined('memo.note', 'memo.trial')),
            'notes.speech': esc(self.joined('notes.speech', 'notes.speechTold')),
            'trial': f'<p class="vl-trial">{t("plan.trial")}</p>' if RELEASED_210 else '',
            **{name: self.img(name) for name in self.pic},
        }
        for side, i in (('from', frm), ('to', to)):
            parts.update({f'{side}.n': str(i + 1), f'{side}.name': esc(self.names[i]), f'{side}.lang': CODES[i], f'{side}.text': esc(APP[i][2])})
        parts['from.how'] = t('dials.auto' if APP[frm][1] else 'dials.manual')
        text = (HERE / 'main.tmpl').read_text()
        text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: self.store(m[1]), text)
        text = re.sub(r'\{\{!([\w.-]+)\}\}', lambda m: parts[m[1]], text)
        text = re.sub(r'\{\{([\w.]+)\}\}', lambda m: t(m[1]), text)
        ui = {k: self.text(v) for k, v in (('auto', 'dials.auto'), ('manual', 'dials.manual'), ('airOn', 'air.on'), ('airOff', 'air.off'), ('seat', 'face.seat'), ('back', 'face.back'),
              ('clockEnd', 'memo.clockEnd'), ('clockTalk', 'memo.clockTalk'), ('clockSum', 'memo.clockSum'), ('clockDone', 'memo.clockDone'),
              ('left', 'ready.left'), ('done', 'ready.done'), ('stop', 'motion.stop'), ('play', 'motion.play'))}
        data = {'langs': [[c, self.names[i], a, *s] for i, (c, a, *s) in enumerate(APP)], 'pick': list(self.pick), 'cuts': self.cuts, 'words': WORDS,
                'talk': [[h, self.text(f'subs.line{i + 1}')] for i, h in enumerate(HEARD[self.foreign])], 'ui': ui}
        data = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        k = self.fit()
        if k < 1:
            text = text.replace('<section class="vl-hero"', f'<section style="--k:{k}" class="vl-hero"', 1)
        text = text.replace('</main>', f'<script type="application/json" data-page>{data}</script></main>')
        return re.sub(r'>\n\s*<', '><', text.strip())

    def letters(self, main):  # only the letters set in the heading font are requested, as one small file
        text = ''.join(m[1] for m in re.findall(r'<(h1|h2|h3|dt|b|button|p class="(?:vl-catch|day|theirs)[^>]*)[^>]*>(.*?)</(?:h1|h2|h3|dt|b|button|p)>', main, re.S))
        text = html.unescape(re.sub(r'<[^>]*>', '', text)) + ''.join(self.names) + ''.join(''.join(a[2:]) for a in APP)
        text += self.text('ready.done') + self.text('ready.left') + self.text('face.back') + ''.join(map(chr, range(33, 127)))
        return ''.join(sorted(set(text) - {' ', '\n'}))

    def graph(self, page):
        url = ORIGIN + page_path(self.code)
        folder = LOCALES[self.code][0]
        home = ORIGIN + (f'/{folder}/' if folder else '/')
        old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
        org = next(g for g in old['@graph'] if g['@type'] == 'Organization')
        title, desc = self.text('meta.title'), self.text('meta.description')
        return {'@context': 'https://schema.org', '@graph': [
            org,
            {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': self.code,
             'isPartOf': {'@type': 'WebSite', '@id': ORIGIN + '/#site', 'name': 'TrailFusion AI', 'url': ORIGIN + '/'}},
            {'@type': 'SoftwareApplication', 'name': self.text('hero.title'), 'description': desc, 'url': url, 'inLanguage': self.code, 'operatingSystem': 'iOS 26',
             'applicationCategory': 'UtilitiesApplication', 'softwareVersion': VERSION, 'image': f'{ORIGIN}{A}/icon.webp', 'downloadUrl': store_url(self.code, False),
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY' if self.code == 'ja' else 'USD'}, 'publisher': {'@id': ORIGIN + '/#org'}},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in self.faq()]},
            {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(
                ((self.text('meta.breadcrumbHome'), home), (self.text('meta.breadcrumbApps'), home + 'apps.html'), (self.text('hero.title'), url)))]}]}

    def head(self, page, main):
        title, desc = self.text('meta.title'), self.text('meta.description')
        page = re.sub(r'<title>.*?</title>', lambda m: f'<title>{esc(title)}</title>', page, count=1, flags=re.S)
        for attr, value in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:image"', og_image(self.code)), ('property="og:locale"', LOCALES[self.code][3])):
            page, n = re.subn(rf'<meta\b[^>]*?\s{attr}[^>]*?>', lambda m: f'<meta {attr} content="{esc(value)}">', page, count=1)
            assert n == 1, f'{self.code}: no meta {attr}'
        ld = json.dumps(self.graph(page), ensure_ascii=False).replace('</', '<\\/')
        page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + ld + m[2], page, count=1, flags=re.S)
        page = re.sub(r'<!-- voicelink:start -->.*?<!-- voicelink:end -->', '', page, flags=re.S)
        font = ('<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@900&amp;text=' + quote(self.letters(main)) + '&amp;display=swap" rel="stylesheet">') if self.code in WEB_FONT else ''
        mine = ('<!-- voicelink:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
                + font + f'<link rel="stylesheet" href="/assets/css/voicelink-motion.css?v={V}"><script defer src="/assets/js/voicelink-motion.js?v={V}"></script><!-- voicelink:end -->')
        return page.replace('</head>', mine + '</head>', 1)

    def write(self):
        file = ROOT / page_path(self.code).lstrip('/')
        main = self.body()
        page = self.head(file.read_text(), main)
        page = page[:page.index('<main')] + main + page[page.index('</main>') + len('</main>'):]
        file.write_text(page.rstrip('\n') + '\n' if self.code != 'ja' else page)
        return len(page) // 1024


OTHERS = '## VoiceLink AI Translator in other languages'


def indexes(built):
    """The lines these pages have in the sitemap and in the two files for AI search."""
    sitemap = ROOT / 'sitemap.xml'
    text = sitemap.read_text()
    for path in [page_path(c) for c in built] + ['/voicelink-privacy.html', '/voicelink-support.html']:
        text, n = re.subn(rf'(<loc>{re.escape(ORIGIN + path)}</loc><lastmod>)[^<]*', rf'\g<1>{UPDATED}', text)
        assert n == 1, f'sitemap: {path}'
    sitemap.write_text(text)
    for name in ('llms.txt', 'llms-full.txt'):
        file = ROOT / name
        lines = file.read_text().split('\n')
        for code in built:
            p = Page(code)
            url = ORIGIN + page_path(code)
            row = f'- [{p.text("meta.title").removesuffix(" | TrailFusion AI").removesuffix("｜TrailFusion AI")}]({url}): {p.text("meta.description")}'
            if name == 'llms-full.txt' and code in ('ja', 'en'):
                row += ' ' + ' '.join(p.answer(k) for k in ('price', 'trial', 'device', 'summary', 'data') if k in p.topics())
            at = next((i for i, line in enumerate(lines) if f']({url})' in line), None)
            if at is not None:
                lines[at] = row
        # Japanese and English have their lines above; every other language is listed in one section of its own.
        rows = []
        for code in built:
            if code not in ('ja', 'en'):
                p = Page(code)
                rows.append(f'- [{p.text("meta.title").removesuffix(" | TrailFusion AI").removesuffix("｜TrailFusion AI")}]({ORIGIN + page_path(code)}): {p.text("meta.description")}')
        text = re.sub(rf'{OTHERS}\n.*?(?=\n## |\Z)\n?', '', '\n'.join(lines), flags=re.S)
        if rows:
            block = OTHERS + '\n\n' + '\n'.join(rows) + '\n\n'
            text = text.replace('## Optional', block + '## Optional', 1) if '## Optional' in text else text.rstrip('\n') + '\n\n' + block.rstrip('\n') + '\n'
        file.write_text(text)


def main():
    built = [c for c in LOCALES if (check.I18N / f'{c}.json').exists() and (not sys.argv[1:] or c in sys.argv[1:])]
    problems = [p for c in built for p in check.problems(c)]
    if problems:
        raise SystemExit('\n'.join(problems))
    for code in built:
        print(page_path(code), Page(code).write(), 'KB')
    indexes(built)


if __name__ == '__main__':
    main()
