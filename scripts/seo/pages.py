"""Search-facing titles, short answers, FAQs and links for the hand-kept pages. Run it last; running it twice gives the same files.

  python3.13 scripts/seo/pages.py            (after any page build: scripts/brand/build.py, scripts/<key>/build.py, ...)

It only touches the files in PAGES and IDS_ONLY:
- <title>, description, Open Graph / Twitter copies and the WebPage entry in JSON-LD
- blocks between <!-- seo:NAME:start --> and <!-- seo:NAME:end -->, always replaced as a whole
- FAQPage in JSON-LD, made from the same text that is printed on the page
- on LATE_FONTS pages, the Google Fonts list loads without blocking the first paint
- one identity for the publisher (#org), the site (#site) and the maker (/about/#hiro)
Pages with their own build script keep their titles there; here they only get the shared identity.
Facts come from the pages themselves, the App Store listings quoted there, and the sources linked in the text.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from parking_links import anchors
from pages_content import PAGES, IDS_ONLY, LATE_FONTS, HOME_RATINGS
sys.path.insert(0, str(ROOT / 'scripts/home'))
from data import STORE as HOME_STORE

SITE = 'https://trailfusionai.com'
e = html.escape
UPDATED = '2026-12-23'
SAME_AS = ['https://www.instagram.com/trailfusionai/', 'https://www.tiktok.com/@trailfusionai', 'https://x.com/trailfusionai', 'https://www.threads.com/@shevchenkofun',
           'https://www.youtube.com/@VAN_OASIS', 'https://apps.apple.com/jp/developer/hiroaki-yuasa/id1785484491']
PERSON_SAME_AS = ['https://github.com/hiroakiyasa', 'https://apps.apple.com/jp/developer/hiroaki-yuasa/id1785484491']
RENAME = {f'{SITE}/#organization': f'{SITE}/#org', f'{SITE}/#website': f'{SITE}/#site', f'{SITE}/partners/#hiroaki-yuasa': f'{SITE}/about/#hiro'}
STYLE = ('<style>.sx{background:#f5f8fc;color:#22304a;padding:clamp(44px,7vw,84px) 20px;font-size:16px;line-height:1.95;position:relative;z-index:1}.sx>div{max-width:900px;margin:0 auto}'
         '.sx h2{font-size:clamp(23px,3vw,34px);line-height:1.5;margin:0 0 16px;color:#17263f;font-weight:800}.sx *+h2{margin-top:56px}.sx h3{font-size:clamp(18px,2vw,22px);line-height:1.6;margin:38px 0 8px;color:#17263f;font-weight:800}'
         '.sx p{margin:0 0 14px;color:#33415a}.sx a{color:#0b5cad;text-decoration:underline;text-underline-offset:4px;font-weight:700}'
         '.sx .t td{min-width:0!important}.sx .t{overflow-x:auto;margin:18px 0 8px;background:#fff;border:1px solid #d9e2ee;border-radius:14px}.sx table{border-collapse:collapse;min-width:0;width:100%;font-size:15px;line-height:1.75}.sx th,.sx td{padding:12px 15px;text-align:left;vertical-align:top;border-top:1px solid #e6ecf4;color:#22304a;white-space:normal;word-break:normal;overflow-wrap:anywhere}'
         '.sx thead th{border-top:0;background:#e9f1fa;font-size:13.5px;white-space:nowrap}.sx tbody th{font-weight:800;min-width:6em;background:none}'
         '.sx details{background:#fff;border:1px solid #d9e2ee;border-radius:14px;padding:0 20px;margin:0 0 10px}.sx summary{cursor:pointer;font-weight:800;padding:15px 0;color:#17263f;font-size:16.5px}.sx details p{padding:0 0 16px;margin:0}'
         '.sx ul.l{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 0;padding:0}.sx ul.l a{display:block;background:#fff;border:1px solid #cfdcec;border-radius:12px;padding:9px 15px;font-size:15px;line-height:1.6;text-decoration:none}.sx ul.l a:hover{background:#e9f1fa}'
         '.sx .d{margin-top:22px;font-size:13.5px;color:#5a6880}@media(max-width:640px){.sx th,.sx td{padding:10px 11px}.sx table{font-size:14px}}</style>')


def links(items): return '<ul class="l">' + ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in items) + '</ul>'


def table(heads, rows):
    return '<div class="t"><table><thead><tr>' + ''.join(f'<th scope="col">{e(h)}</th>' for h in heads) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{e(r[0])}</th>' + ''.join(f'<td>{e(c)}</td>' for c in r[1:]) + '</tr>' for r in rows) + '</tbody></table></div>'


def render(block, lang):
    out = []
    for kind, *args in block:
        if kind == 'h2': out.append(f'<h2>{e(args[0])}</h2>')
        elif kind == 'h3': out.append(f'<h3>{e(args[0])}</h3>')
        elif kind == 'p': out.append(f'<p>{args[0]}</p>')
        elif kind == 'table': out.append(table(*args))
        elif kind == 'links': out.append(links(args[0]))
        elif kind == 'parking': out.append('<ul class="l">' + anchors().replace('<a ', '<li><a ').replace('</a>', '</a></li>') + '</ul>')
        elif kind == 'faq': out.append(''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in args[0]))
        elif kind == 'date': out.append(f'<p class="d"><time datetime="{UPDATED}">' + ('2026年12月23日</time>更新' if lang == 'ja' else 'Updated December 23, 2026</time>') + '</p>')
        else: raise ValueError(kind)
    return '<section class="sx"><div>' + ''.join(out) + '</div></section>'


def set_meta(page, attr, value):
    """The value of one <meta>, whichever way round its attributes are written."""
    done = 0
    def swap(m):
        nonlocal done
        if f'{attr[0]}="{attr[1]}"' not in m[0]: return m[0]
        done += 1
        return re.sub(r'content="[^"]*"', lambda _: f'content="{e(value)}"', m[0], count=1)
    return re.sub(r'<meta\b[^>]*>', swap, page), done


def identity(node):
    if isinstance(node, list): return [identity(x) for x in node]
    if not isinstance(node, dict): return node
    node = {k: (RENAME.get(v, v) if k == '@id' else identity(v)) for k, v in node.items()}
    kind = node.get('@type')
    if kind == 'Organization' and node.get('@id') == f'{SITE}/#org':
        node.setdefault('logo', f'{SITE}/assets/icons/trailfusion-lockup.webp'); node['sameAs'] = SAME_AS
        node['founder'] = {'@type': 'Person', '@id': f'{SITE}/about/#hiro', 'name': '湯浅 浩章'}
    if kind == 'Person' and node.get('@id') == f'{SITE}/about/#hiro' and len(node) > 3:
        node.update({'name': '湯浅 浩章', 'alternateName': ['Hiroaki Yuasa', 'Hiro'], 'url': f'{SITE}/about/', 'sameAs': PERSON_SAME_AS})
        node.setdefault('worksFor', {'@id': f'{SITE}/#org'})
    return node


def apply(name, spec):
    path = ROOT / name; page = path.read_text(encoding='utf-8'); lang = 'en' if name.startswith('en/') else 'ja'
    page = re.sub(r'<!-- seo:(?!rules)([\w-]+):start -->.*?<!-- seo:\1:end -->', '', page, flags=re.S)
    page = re.sub(r'<!-- late-font --><link [^>]*><noscript>(.*?)</noscript>', r'\1', page)
    if name in LATE_FONTS:
        page = re.sub(r'<link href="(https://fonts\.googleapis\.com/css2[^"]*)" rel="stylesheet"/?>', lambda m: f'<!-- late-font --><link rel="stylesheet" href="{m[1]}" media="print" onload="this.media=\'all\'"><noscript>{m[0]}</noscript>', page)
    title, desc = spec.get('title'), spec.get('desc')
    if title:
        page, n = re.subn(r'<title>.*?</title>', lambda _: f'<title>{e(title, quote=False)}</title>', page, count=1, flags=re.S); assert n == 1, name
        page, n = set_meta(page, ('property', 'og:title'), title); assert n == 1, name
        page, _ = set_meta(page, ('name', 'twitter:title'), title)
    if desc:
        for attr in (('name', 'description'), ('property', 'og:description')): page, n = set_meta(page, attr, desc); assert n == 1, (name, attr)
        page, _ = set_meta(page, ('name', 'twitter:description'), desc)
    for old, new in spec.get('text', []):
        if new not in page: assert page.count(old) == 1, (name, page.count(old), old[:60]); page = page.replace(old, new)
    faq = []
    for i, (anchor, block) in enumerate(spec.get('blocks', [])):
        assert page.count(anchor) == 1, (name, page.count(anchor), anchor)
        page = page.replace(anchor, f'<!-- seo:part{i}:start -->{render(block, lang)}<!-- seo:part{i}:end -->{anchor}')
        faq += [qa for kind, *args in block if kind == 'faq' for qa in args[0]]
    for i, (anchor, markup) in enumerate(spec.get('raw', [])):
        assert page.count(anchor) == 1, (name, page.count(anchor), anchor)
        page = page.replace(anchor, f'<!-- seo:raw{i}:start -->{markup}<!-- seo:raw{i}:end -->{anchor}')
    if spec.get('blocks'): page = page.replace('</head>', f'<!-- seo:style:start -->{STYLE}<!-- seo:style:end --></head>', 1)

    def ld(m):
        data = identity(json.loads(m[1])); graph = data.get('@graph')
        if graph is None: return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
        for g in graph:
            if g['@type'] in ('WebPage', 'AboutPage', 'CollectionPage') and spec:
                if title: g['name'] = title
                if desc: g['description'] = desc
                if any(k == 'date' for _, b in spec.get('blocks', []) for k, *_ in b): g['dateModified'] = UPDATED
            if g['@type'] == 'MobileApplication' and desc and sum(x['@type'] == 'MobileApplication' for x in graph) == 1: g['description'] = desc
        if faq:
            graph[:] = [g for g in graph if g['@type'] != 'FAQPage']
            graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
        return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, page, flags=re.S)
    path.write_text(page, encoding='utf-8')


def home_ratings(name):
    path = ROOT / name; page = path.read_text(encoding='utf-8')
    for slug, href in (('quest', '/quest/'), ('car-concierge', '/car-concierge.html')):
        score, count, _ = HOME_STORE[slug]
        page, n = re.subn(rf'(<a class="mini" href="{re.escape(href)}"(?:(?!</a>).)*?★</b>)[\d.]+<small>\d+件', lambda m: f'{m[1]}{score}<small>{count}件', page, flags=re.S)
        assert n == 1, (name, slug, n)
    path.write_text(page, encoding='utf-8')


for name, spec in PAGES.items(): apply(name, spec)
for name in IDS_ONLY: apply(name, {})
for name in HOME_RATINGS: home_ratings(name)
print('seo pages:', len(PAGES), '+', len(IDS_ONLY))
