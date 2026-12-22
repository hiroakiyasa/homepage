"""Search pages for the Quest section (2026-12-23). Additive and idempotent; runs last.

  python3 scripts/quest/seo_pages.py             write
  python3 scripts/quest/seo_pages.py --check     exit 1 when a page is stale
  python3 scripts/quest/seo_pages.py --selftest  recompute every number used in the exam summaries

Order: courses27.py, content_consistency.py --write, unit_gallery.py, scripts/home/build.py, then this file.
Copy lives in seo_subjects.py (nine subject pages), seo_exam.py (exam summaries) and seo_content.py (existing pages).
Everything inserted sits between <!-- quest-seo:KEY:start --> and <!-- quest-seo:KEY:end -->.
"""
import html, json, re, sys
from pathlib import Path

import past_exam
import seo_content as C
import seo_exam as X
import seo_subjects as S
import unit_gallery as ug

ROOT = Path(__file__).resolve().parents[2]
BASE = 'https://trailfusionai.com'
DAY, DAY_JA = '2026-12-23', '2026年12月23日'
DATA_JA = ug.DATE_JA
RELEASED = json.loads((ROOT / 'docs/quest/released-gallery-counts.json').read_text())['courses']
esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)
UNITS = {k: {ug.plain(u['name']) for d in c['domains'] for u in d['units']} for k, c in ug.COURSES.items()}
PICK = {g['kind']: g for v in ug.PICKS.values() for g in v}


def fill(text):
    def value(m):
        c = ug.COURSES[m[1]]
        return f"{ {'units': lambda: c['units'], 'q': lambda: c['questions'], 'atlas': lambda: RELEASED[c['id']]['pageCount']}[m[2]]():,}"
    return re.sub(r'\{([a-z0-9-]+):(units|q|atlas)\}', value, text)


# ---- editing helpers -------------------------------------------------------------------------------------------------
def marked(key, block):
    return f'<!-- quest-seo:{key}:start -->{block}<!-- quest-seo:{key}:end -->'


def drop(text, key):
    return re.sub(rf'<!-- quest-seo:{re.escape(key)}:start -->.*?<!-- quest-seo:{re.escape(key)}:end -->', '', text, flags=re.S)


def insert(text, key, block, anchor, before=True):
    text = drop(text, key)
    assert anchor in text, f'missing anchor for {key}: {anchor[:70]}'
    piece = marked(key, block)
    return text.replace(anchor, piece + anchor if before else anchor + piece, 1)


def swap(text, old, new, need=True):
    """Replace every `old`; quiet when the page already carries `new`."""
    if new in text and old not in new and old not in text:
        return text
    if new in text and old in new:
        return text
    assert old in text or not need, f'copy not found: {old[:60]}'
    return text.replace(old, new)


def meta(text, title, desc):
    title, desc = attr(fill(title)), attr(fill(desc))
    text = re.sub(r'<title>.*?</title>', lambda m: f'<title>{title}</title>', text, count=1, flags=re.S)

    def content(tag, value):
        return re.sub(r'content="[^"]*"', lambda m: f'content="{value}"', tag)
    for pattern, value in ((r'<meta [^>]*name="description"[^>]*>', desc), (r'<meta [^>]*property="og:title"[^>]*>', title), (r'<meta [^>]*property="og:description"[^>]*>', desc),
                           (r'<meta [^>]*name="twitter:title"[^>]*>', title), (r'<meta [^>]*name="twitter:description"[^>]*>', desc)):
        text = re.sub(pattern, lambda m, v=value: content(m[0], v), text)
    return text


def ld(text, title=None, desc=None, faq=()):
    """Keep JSON-LD in step with the page: names, dates and the FAQ added here."""
    def edit(m):
        data = json.loads(m[2]); graph = data.get('@graph', [data])
        for node in graph:
            kind = node.get('@type')
            if kind in ('WebPage', 'CollectionPage', 'Article'):
                if title: node['headline' if 'headline' in node else 'name'] = fill(title)
                if desc: node['description'] = fill(desc)
                node['dateModified'] = DAY
        if faq:
            page = next((n for n in graph if n.get('@type') == 'FAQPage'), None)
            if page is None:
                page = {'@type': 'FAQPage', 'mainEntity': []}; graph.append(page)
            names = {fill(q) for q, _ in faq}
            page['mainEntity'] = [e for e in page['mainEntity'] if e['name'] not in names] + [
                {'@type': 'Question', 'name': fill(q), 'acceptedAnswer': {'@type': 'Answer', 'text': fill(a)}} for q, a in faq]
        return m[1] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + m[3]
    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', edit, text, count=1, flags=re.S)


def details(faq):
    return ''.join(f'<details><summary>{esc(fill(q))}</summary><p>{esc(fill(a))}</p></details>' for q, a in faq)


def add_faq(text, faq):
    """Append to the page's own FAQ list: the .faq block of the last section that has one."""
    text = drop(text, 'faq')
    if not faq: return text
    start = max(m.start() for m in re.finditer(r'<div class="(?:growth-faq )?faq">', text))
    end = text.index('</details></div>', start) + len('</details>')
    return text[:end] + marked('faq', details(faq)) + text[end:]


# ---- blocks for the .section / .wrap pages ---------------------------------------------------------------------------
def table(caption, heads, rows):
    cell = lambda c: fill(c) if c.startswith('<a ') else esc(fill(c))
    head = ''.join(f'<th scope="col">{esc(h)}</th>' for h in heads)
    body = ''.join(f'<tr><th scope="row">{cell(r[0])}</th>' + ''.join(f'<td>{cell(c)}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return f'<div class="table-scroll seo-table"><table class="juken-table"><caption>{esc(caption)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def blocks(items):
    out = ''
    for item in items:
        if item[0] == 'table':
            out += table(*item[1:])
        elif item[0] == 'cards':
            out += '<div class="topic-grid">' + ''.join(f'<article class="topic"><h3>{esc(t)}</h3>' + (f'<p>{esc(b)}</p>' if isinstance(b, str) else '<ul class="checks-plain">' + ''.join(f'<li>{esc(x)}</li>' for x in b) + '</ul>') + '</article>' for t, b in item[1]) + '</div>'
        elif item[0] == 'note':
            out += f'<p class="fine seo-note">{esc(item[1])}</p>'
        elif item[0] == 'links':
            out += f'<nav class="seo-links" aria-label="{attr(item[1])}">' + ''.join(f'<a href="{u}">{esc(t)}</a>' for u, t in item[2]) + '</nav>'
    return out


def section(kicker, h2, p, items, tone='', id_=''):
    lead = f'<p>{esc(p)}</p>' if p else ''
    return (f'<section class="section{" " + tone if tone else ""}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}><div class="wrap"><div class="section-head"><div><span class="kicker">{esc(kicker)}</span><h2>{esc(h2)}</h2></div>{lead}</div>{blocks(items)}</div></section>')


def css(text):
    text = drop(text, 'css')
    at = '<!-- quest-gallery:assets:start -->' if '<!-- quest-gallery:assets:start -->' in text else '</head>'  # unit_gallery.py keeps its assets last
    return text.replace(at, marked('css', f'<link rel="stylesheet" href="{ug.asset("/assets/quest/quest-seo.css")}">') + at, 1)


# ---- nine subject pages ----------------------------------------------------------------------------------------------
def order_section(key, heading, lead, rows):
    for _, _, names in rows:
        for n in names: assert n in UNITS[key], (key, n)
    body = ''.join(f'<tr><th scope="row">{esc(t)}</th><td><span class="growth-mobile-label">見直し方</span>{esc(how)}</td><td><span class="growth-mobile-label">アプリの単元</span>{"、".join(esc(n) for n in names)}</td></tr>' for t, how, names in rows)
    return (f'<section class="growth-section" id="order"><div class="growth-wrap"><h2>{esc(heading)}</h2><p class="growth-section-lead">{esc(lead)}</p><div class="growth-table-wrap seo-order"><table class="growth-table"><caption>つまずきやすい所と、復習に使う単元</caption>'
            f'<thead><tr><th scope="col">つまずく所</th><th scope="col">見直し方</th><th scope="col">アプリの単元</th></tr></thead><tbody>{body}</tbody></table></div></div></section>')


def example(kind, think, other, key):
    g = PICK[kind]; assert g['course'] == ug.COURSES[key]['id'], kind
    en = '' if re.search('[ぁ-ん]', g['q']) else ' lang="en"'
    opts = ''.join(f'<li{en}{" class=ok" if i == g["a"] else ""}>{esc(ug.plain(o))}</li>' for i, o in enumerate(g['options']))
    pic = ug.picture(g, 'before' if g.get('single') else 'after', alt=f'{ug.plain(g["unit"])}の{"問題" if g.get("single") else "解説"}の絵')
    return (f'<article class="seo-ex">{pic}<div><p class="seo-ex-unit">{esc(ug.plain(g["unit"]))}</p><h3{en}>{esc(ug.clean_q(g["q"]))}</h3><ol>{opts}</ol>'
            f'<p><strong>答え：{esc(ug.plain(g["options"][g["a"]]))}</strong></p><p>{esc(think)}</p><p><b>ほかの選択肢：</b>{esc(other)}</p></div></article>')


UNI_PAGES = [('english', '英語', 'u-eng'), ('math-ia', '数学ⅠA', 'u-math'), ('information', '情報Ⅰ', 'u-info'), ('physics', '物理', 'u-phys'), ('chemistry', '化学', 'u-chem'), ('biology', '生物', 'u-bio'),
             ('japanese-history', '日本史', 'u-jhist'), ('world-history', '世界史', 'u-whist'), ('geography', '地理', 'u-geo'), ('civics', '公共・政経', 'u-civics')]
HIGH_PAGES = [('math', '数学', 'h-math'), ('english', '英語', 'h-english'), ('kokugo', '国語', 'h-kokugo'), ('science', '理科', 'h-science'), ('social', '社会', 'h-social')]
GROUP = {'university': ('大学受験', UNI_PAGES), 'highschool': ('高校受験', HIGH_PAGES)}


def related(aud, slug):
    name, pages = GROUP[aud]
    links = ''.join(f'<a href="/quest/{aud}/{s}/" data-growth-route="{aud}" data-course="{ug.COURSES[k]["id"]}">{n} →</a>' for s, n, k in pages if s != slug)
    other = ('<a href="/quest/highschool/">高校受験の5教科</a>', '中学の内容から戻りたい方は') if aud == 'university' else ('<a href="/quest/university/">大学受験の10教材</a>', '高校の内容へ進みたい方は')
    return f'<section class="growth-section"><div class="growth-wrap"><h2>{name}のほかの教科</h2><div class="growth-links">{links}</div><p class="growth-note">{other[1]}、{other[0]}をご覧ください。</p></div></section>'


def subject(spec, shell):
    key, aud, slug = spec['key'], spec['aud'], spec['slug'].split('/')[1]
    c = ug.COURSES[key]; cid = c['id']; group = GROUP[aud][0]; url = f'{BASE}/quest/{spec["slug"]}/'
    say = lambda s: s.replace('{units}', f'{c["units"]:,}').replace('{questions}', f'{c["questions"]:,}')
    faq = [(q, say(a)) for q, a in spec['faq']]
    common = f'data-audience="{aud}" data-placement="%s" data-course="{cid}"'
    full = group + ' ' + spec['name']
    parts = '・'.join(f'{d["name"]}{len(d["units"])}' for d in c['domains']) + '単元'
    if key == 'u-eng': parts = '発音・語彙・文法の基礎、リーディング第1〜8問、リスニング第1〜6問'  # 20 small domains named after the test sections
    rows = [('対象', f'{group}に向けて{spec["name"]}を復習したい{"中学生" if aud == "highschool" else "高校生・受験生"}'), ('収録', f'{c["units"]}単元・{c["questions"]:,}問（{DATA_JA}確認、無料・Pro対象を含む）'),
            ('分野', parts), ('無料', '各単元の難易度40の問題。広告が表示される場合があります'), ('Pro', '難易度50・60・70の問題。価格はアプリの購入画面が正です'), ('使える端末', 'iPhone・iPad・Android')]
    facts = ''.join(f'<tr><th scope="row">{k}</th><td>{esc(v)}</td></tr>' for k, v in rows)
    main = f'''<main id="main" class="growth-page"><nav class="growth-breadcrumb" aria-label="パンくず"><div class="growth-wrap"><a href="/quest/">合格！クエスト</a><span aria-hidden="true"> / </span><a href="/quest/{aud}/">{group}</a><span aria-hidden="true"> / </span><span>{spec["name"]}</span></div></nav><section class="growth-hero"><div class="growth-wrap"><span class="growth-kicker"><a href="/quest/{aud}/">{group}の教材</a> / {spec["name"]}</span><h1>{spec["h1"]}</h1><p class="growth-lead">{esc(say(spec["lead"]))}</p><div class="growth-actions"><a class="growth-button" href="#download" {common % "course-hero"}>アプリで始める</a><a class="growth-button secondary" href="#units" {common % "course-hero"}>収録単元を見る</a></div></div></section>{ug.mark(ug.single(key))}{order_section(key, spec["order_h"], spec["order_p"], spec["order"])}
<section class="growth-section soft" id="examples"><div class="growth-wrap"><h2>{esc(spec["ex_h"])}</h2><p class="growth-section-lead">アプリに入っている問題を、考える順番と一緒に紹介します。先に自分で選んでから読んでみてください。</p><div class="seo-examples">{"".join(example(*e, key) for e in spec["examples"])}</div></div></section>
<section class="growth-section" id="facts"><div class="growth-wrap"><h2>{full}アプリの要点</h2><div class="growth-table-wrap seo-facts"><table class="growth-table"><caption>合格！クエスト「{full}」の対象・収録・料金</caption><tbody>{facts}</tbody></table></div></div></section>
<section class="growth-section soft" id="units"><div class="growth-wrap"><h2>{spec["name"]}の収録単元</h2><p class="growth-section-lead">{c["units"]}単元の一覧です。分野を開くと、単元名と出題数を確認できます。</p>{ug.unit_lists(key)}<p class="growth-note">{DATA_JA}確認の収録データです。単元の問題数は出題数で、利用できる範囲は配信版により異なります。</p></div></section>
<section class="growth-section" id="faq"><div class="growth-wrap"><h2>{full}のよくある質問</h2><div class="growth-faq faq">{details(faq)}</div><p class="growth-note">{DAY_JA}更新。問題の作り方は<a href="/quest/how-we-make/">問題の作り方のページ</a>で説明しています。</p></div></section>{related(aud, slug)}
<section class="growth-section soft" id="download"><div class="growth-wrap"><h2>{spec["name"]}の1単元目を、無料で解いてみる。</h2><p class="growth-section-lead">「合格！クエスト」を入れて、教材の一覧で「{group}」の{spec["name"]}を選びます。</p><div class="growth-actions"><a class="growth-button" href="https://apps.apple.com/jp/app/id6775411516?ct=web_{cid}&amp;mt=8" {common % "growth-download"} data-store="apple">iPhone・iPadで始める</a><a class="growth-button secondary" href="https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app&amp;referrer=utm_source%3Dtrailfusionai%26utm_medium%3Dwebsite%26utm_campaign%3Dquest_growth_{aud}%26utm_content%3D{cid}" {common % "growth-download"} data-store="google">Androidで始める</a></div><p class="growth-note">ダウンロード無料・アプリ内課金あり。現在の利用範囲と価格はアプリ内でご確認ください。</p></div></section></main>'''
    text = re.sub(r'<main id="main".*?</main>', lambda m: main, shell, flags=re.S)
    graph = [{'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': spec['title'], 'description': spec['desc'], 'inLanguage': 'ja', 'dateModified': DAY, 'isPartOf': {'@id': BASE + '/#site'}},
             {'@type': 'SoftwareApplication', '@id': BASE + '/quest/#app', 'name': '合格！クエスト', 'applicationCategory': 'EducationalApplication', 'operatingSystem': 'iOS, iPadOS, Android', 'url': BASE + '/quest/',
              'downloadUrl': ['https://apps.apple.com/jp/app/id6775411516', 'https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app'], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}},
             crumbs([('合格！クエスト', '/quest/'), (group, f'/quest/{aud}/'), (full, f'/quest/{spec["slug"]}/')]), faqpage(faq)]
    text = page_head(text, url, spec['title'], spec['desc'], graph)
    text = re.sub(r'<body data-course="[^"]*"', f'<body data-course="{cid}"', text)
    for tag in ('quest-material', 'quest-gallery'):
        text = re.sub(rf'<!-- {tag}:assets:start -->.*?<!-- {tag}:assets:end -->', '', text, flags=re.S)
    return css(text.replace('</head>', ug.head_assets() + '</head>', 1))


def crumbs(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(items, 1)]}


def faqpage(faq):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}


def page_head(text, url, title, desc, graph):
    text = meta(text, title, desc)
    text = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, text)
    text = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, text)
    return re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>', text, count=1, flags=re.S)


# ---- exam summaries --------------------------------------------------------------------------------------------------
SUMMARIES = [('science-astronomy', '天体のまとめ'), ('science-solutions', '水溶液のまとめ'), ('science-plants', '植物のまとめ'), ('science-animals', '動物・人体のまとめ'), ('social-history', '歴史年表のまとめ'), ('social-anki', '社会の暗記 直前ガイド'), ('last-2-months', '直前2か月の進め方')]
NO_PAPERS = ('このページに、入試の過去問は入っていますか？', '入っていません。中学受験で学ぶ範囲の要点を整理し、計算の数字と確認問題は自作しました。志望校の過去問は別に解いてください。')


def summary(spec, shell):
    url = f'/quest/juken/{spec["slug"]}/'; tag = spec['slug'].replace('-', '_')
    store = re.search(r'<div class="actions">.*?</div>', shell, re.S)[0].replace('web_science_plants', 'web_' + tag).replace('exam60-science-plants', 'exam60-' + spec['slug'])
    name, k = ('理科', 'j-science') if spec['course'] == 'science' else ('社会', 'j-social')
    c = ug.COURSES[k]; faq = [*spec['faq'], NO_PAPERS]
    body = ''.join(section(kick, h2, p, items, 'white' if i % 2 else '') for i, (kick, h2, p, items) in enumerate(spec['sections']))
    more = ' '.join(f'<a class="text-link" href="/quest/juken/{s}/">{n} ↗</a>' for s, n in SUMMARIES if s != spec['slug'])
    main = (f'<main id="main"><div class="wrap crumbs"><a href="/quest/">Quest</a> / <a href="/quest/juken/">中学受験ガイド</a> / {spec["crumb"]}</div><section class="hero"><div class="wrap"><span class="eyebrow">{spec["eyebrow"]}</span><h1>{spec["h1"]}</h1><p class="hero-lead">{esc(spec["lead"])}</p>{store}'
            f'<p class="fine">このページは無料で読めます。アプリはダウンロード無料・アプリ内課金あり。塾や過去問演習の代わりではなく、復習と確認の補助教材です。合格を保証するものではありません。（{DAY_JA}更新）</p></div></section>{body}'
            f'<section class="section white"><div class="wrap"><div class="section-head"><div><span class="kicker">確認</span><h2>自分でこたえて、答えを開いて確かめる。</h2></div><p>覚えたつもりを、6問で点検します。</p></div><div class="faq">{details(spec["quiz"])}</div></div></section>'
            f'<section class="section mint"><div class="wrap split"><div><span class="kicker">合格！クエストで復習する</span><h2>表で整理したら、<br>一問一答で確かめる。</h2></div><div><p>合格！クエストの中学受験 {name}は、{c["units"]}単元・{c["questions"]:,}問を4択で復習するアプリです（{DATA_JA}確認、無料・Pro対象を含む）。{esc(spec["app"])}難易度40の問題は無料、50・60・70はProの対象です。まちがえた問題は、あとから解き直せます。</p>{store}<p class="fine">価格はアプリの購入画面が正です。問題文は自作しています（<a href="/quest/how-we-make/">問題の作り方</a>）。</p></div></div></section>'
            f'<section class="section white"><div class="wrap"><div class="section-head"><div><span class="kicker">よくある質問</span><h2>{spec["crumb"]}のよくある質問。</h2></div></div><div class="faq">{details(faq)}</div></div></section>'
            f'<section class="section"><div class="wrap"><div class="section-head"><h2>あわせて読む。</h2></div><p style="margin-bottom:15px">{more} <a class="text-link" href="/quest/juken/{spec["course"]}/">中学受験 {name}アプリ ↗</a> <a class="text-link" href="/quest/juken/anki/">暗記図鑑・暗記アプリの使い方 ↗</a></p></div></section>')
    end = shell.index('<section class="v-download"')
    text = shell[:shell.index('<main id="main">')] + main + shell[end:]
    org = {'@type': 'Organization', 'name': 'TrailFusion AI', 'url': BASE + '/'}
    old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', shell, re.S)[1])['@graph']
    graph = [{'@type': 'WebPage', '@id': BASE + url + '#page', 'url': BASE + url, 'name': spec['title'], 'description': spec['desc'], 'inLanguage': 'ja', 'dateModified': DAY},
             next(n for n in old if n['@type'] == 'SoftwareApplication'), crumbs([('Quest', '/quest/'), ('中学受験ガイド', '/quest/juken/'), (spec['crumb'], url)]),
             {'@type': 'Article', 'headline': spec['title'], 'description': spec['desc'], 'inLanguage': 'ja', 'mainEntityOfPage': BASE + url, 'datePublished': DAY, 'dateModified': DAY, 'author': org, 'publisher': org}, faqpage(faq)]
    return css(page_head(drop(text, 'css'), BASE + url, spec['title'], spec['desc'], graph))


# ---- existing pages --------------------------------------------------------------------------------------------------
DOWNLOAD = '<section class="v-download"'


def link_section(links, tone=''):
    return section('関連ページ', 'あわせて確かめる。', '', [('links', '関連ページ', links)], tone)


def head_copy(text, spec):
    text = meta(text, spec['title'], spec['desc'])
    if spec.get('h1'): text = swap(text, *spec['h1'])
    return ld(css(text), spec['title'], spec['desc'], spec['faq'])


def course(text, spec):
    text = head_copy(text, spec); h, p, rows = spec['facts']
    text = insert(text, 'facts', section('この教材の要点', h, p, [('table', f'{h}（{DATA_JA}確認、無料・Pro対象を含む）', ['項目', '内容'], [list(r) for r in rows])], 'white'), '<!-- quest-gallery:end -->', before=False)
    faq = f'<section class="section white" id="faq"><div class="wrap"><div class="section-head"><div><span class="kicker">よくある質問</span><h2>始める前に、知りたいこと。</h2></div></div><div class="faq">{details(spec["faq"])}</div><p class="fine seo-note">{DAY_JA}更新</p></div></section>'
    text = insert(text, 'faq-section', faq + link_section(spec['links']), DOWNLOAD)
    return text.replace('2026年10月25日確認の統合版収録データ', DATA_JA + '確認の統合版収録データ')


def juken(text, spec):
    text = head_copy(text, spec)
    for i, b in enumerate(spec['blocks']):
        text = insert(text, f'block{i}', section(b['kicker'], b['h2'], b['p'], b['blocks'], b['tone'], b.get('id', '')), b['before'])
    if spec.get('exam'):
        text = drop(text, 'exam')
        at = text.index('</p>', text.index('<h2>入試直前の、要点まとめ。</h2>') + 0); at = text.index('<p><a class="text-link"', at) + 3
        text = text[:at] + marked('exam', ''.join(f'<a class="text-link" href="{u}">{t}</a> ' for u, t in spec['exam'])) + text[at:]
    text = add_faq(text, spec['faq'])
    text = insert(text, 'links', link_section(spec['links']) .replace('</nav></div></section>', f'</nav><p class="fine seo-note">{DAY_JA}更新</p></div></section>'), DOWNLOAD)
    text = text.replace('2026年10月25日確認の統合版収録データ', DATA_JA + '確認の統合版収録データ')
    return re.sub(r'(問です（)2026年10月25日確認', lambda m: m[1] + DATA_JA + '確認', text)


def exam_page(text, slug, spec):
    extra = section(spec['kicker'], spec['h2'], spec['p'], spec['blocks'], spec['tone'])
    if spec['table2']:
        t = spec['table2']; extra += section(t['kicker'], t['h2'], t['p'], t['blocks'])
    text = drop(text, 'extra'); at = text.rindex('<section', 0, text.index(spec['before']))
    text = text[:at] + marked('extra', extra) + text[at:]
    text = drop(text, 'faq'); start = text.index('よくある質問。</h2>'); end = text.index('</details></div>', start) + len('</details>')
    text = text[:end] + marked('faq', details(spec['faq'])) + text[end:]
    links = ' '.join(f'<a class="text-link" href="/quest/juken/{s}/">{n} ↗</a>' for s, n in SUMMARIES if s in ('science-astronomy', 'science-solutions', 'social-history')) + ' '
    text = insert(text, 'more', links, '<h2>あわせて読む。</h2></div><p style="margin-bottom:15px">', before=False)
    text = text.replace('（2026年11月15日更新）', f'（{DAY_JA}更新）').replace('（2026年10月25日確認）', f'（{DATA_JA}確認）')
    return ld(css(text), faq=spec['faq'])


def university(text, rel, spec):
    slug = rel.split('/')[-1]
    text = meta(text, spec['title'], spec['desc'])
    if spec['lead']: text = swap(text, spec['lead'][0], fill(spec['lead'][1]))
    text = text.replace(C.FREE_OLD, C.FREE_NEW)
    text = drop(text, 'order')
    if spec['order']:
        text = insert(text, 'order', order_section(spec['key'], spec['order_h'], spec['order_p'], spec['order']), '<!-- quest-expansion:subject-learning:end -->', before=False)
    text = add_faq(text, spec['faq'])
    text = re.sub(r'<!-- quest-expansion:related-subjects:start -->.*?<!-- quest-expansion:related-subjects:end -->', lambda m: '<!-- quest-expansion:related-subjects:start -->' + related('university', slug).replace('をご覧ください。</p>', f'をご覧ください。（このページは{DAY_JA}更新）</p>') + '<!-- quest-expansion:related-subjects:end -->', text, flags=re.S)
    return ld(css(text), spec['title'], spec['desc'], spec['faq'])


def hub_links(text):
    """Point the four newer university subjects at their own pages."""
    for slug, name, key in UNI_PAGES:
        if any(s['key'] == key for s in S.SUBJECTS):
            text = re.sub(rf'(<a (?:class="(?!qg-more)[^"]*" )?)href="(?:/quest/university/)?#units-{key}"', lambda m: f'{m[1]}href="/quest/university/{slug}/"', text)
    return text


def tf_page(text, title, desc, h1, block):
    """Older article pages (study, parents): .tf-read articles."""
    text = meta(text, title, desc)
    if h1: text = swap(text, *h1)
    at = text.rindex('<div class="tf-actions">', 0, text.index('</article>'))
    text = drop(text, 'article'); at = text.rindex('<div class="tf-actions">', 0, text.index('</article>'))
    text = text[:at] + marked('article', block) + text[at:]
    return ld(text, title, desc)


def paragraphs(items):
    return ''.join(f'<h2>{esc(h)}</h2>' + ''.join(p if p.startswith('<') else f'<p>{esc(p)}</p>' for p in ps) for h, ps in items)


ul = lambda items: '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
link = lambda u, t: f'<a href="{u}">{t}</a>'
UPDATED = f'<p class="tf-note">{DAY_JA}更新</p>'


def study_words(text):
    block = paragraphs([
        ('慣用句・ことわざは、まとまりで覚える。', ['「手を焼く・手が足りない・手に余る」のように同じ体の言葉で集めたり、「猿も木から落ちる」と「弘法にも筆の誤り」のように似た意味で組にしたりすると、ばらばらに覚えるより思い出しやすくなります。', 'まちがえやすいのは、文字どおりに読むと意味がずれる言葉です。「情けは人のためならず」は、人に親切にすると、めぐって自分によいことが返るという意味です。']),
        ('1日10分の進め方の例。', [ul(['最初の3分：昨日まちがえた言葉を、意味だけ見て言ってみる', '次の5分：新しい言葉を5つ、絵や例文と一緒に確かめる', '最後の2分：今日の言葉で、短い文を1つ書く'])]),
        ('ことわざ・慣用句の表とクイズ。', [f'<p>意味の表は{link("/quest/juken/kokugo/#kotowaza", "中学受験 国語アプリのことわざ・慣用句")}、単元の一覧は{link("/quest/courses/japanese-language/", "国語の単元一覧と図鑑")}で見られます。中学生には、漢字・古文・漢文まである{link("/quest/highschool/kokugo/", "高校受験 国語の教材")}もあります。</p>', UPDATED])])
    return tf_page(text, '漢字・語彙・慣用句の覚え方｜意味と例文で増やす国語の家庭学習｜TrailFusion AI', '漢字・語彙・慣用句・ことわざを、意味と例文で覚える家庭学習のしかた。読みと意味を分けて確かめる方法、似た意味で組にする覚え方、1日10分の進め方の例を紹介します。',
                   ('<h1>ことばを、意味と用例で増やす。</h1>', '<h1>漢字・語彙・慣用句を、<br/>意味と用例で増やす。</h1>'), block)


def study_after(text):
    block = paragraphs([
        ('塾のあとの15分、科目別の例。', [ul(['<b>理科</b>：習った実験の「変えた条件」と「結果」を1行ずつ書き、同じ単元の問題を5〜10問解く', '<b>社会</b>：今日出てきた用語を3つ選び、「なぜ」を一言そえて、おうちの人に話す', '<b>算数</b>：まちがえた1問だけを、図からかき直して解く', '<b>国語</b>：意味があいまいだった言葉を調べ、短い文を作る']), 'つかれている日は、まちがい直しだけで終えてかまいません。時間や量はめやすなので、お子さまの様子に合わせてください。']),
        ('いつ解き直す？', ['その日のうちに1回、次の日に1回、週末にもう1回が始めやすい形です。1回目で正解した問題は外し、迷った問題だけを残すと、量が増えすぎません。']),
        ('単元を選んで復習する。', [f'<p>習った単元は{link("/quest/courses/science/", "理科の単元一覧")}・{link("/quest/courses/social/", "社会の単元一覧")}・{link("/quest/courses/japanese-language/", "国語の単元一覧")}・{link("/quest/courses/math/", "算数の単元一覧")}から探せます。入試が近い時期は{link("/quest/juken/last-2-months/", "直前2か月の暗記の進め方")}もご覧ください。</p>', UPDATED])])
    return tf_page(text, '塾のあとの復習のしかた｜中学受験の家庭学習、15分の例｜TrailFusion AI', '塾から帰ったあと、何をどれだけ復習すればよいかを科目別に紹介。理科・社会・算数・国語の15分の例、解き直す日の決め方、つかれた日の進め方をまとめました。中学受験の家庭学習向けです。',
                   ('<h1>塾のあと、何を復習する？</h1>', '<h1>塾のあと、何を復習する？<br/>15分でできる科目別の例。</h1>'), block)


def study_review(text):
    block = paragraphs([('教科別に、解き直す場所を決める。', [f'<p>{link("/quest/juken/science-solutions/", "理科 水溶液の計算")}や{link("/quest/juken/science-astronomy/", "理科 天体の計算")}は、式のどこでずれたかを確かめられます。順番でまちがえた歴史は{link("/quest/juken/social-history/", "歴史年表のまとめ")}、塾の日の進め方は{link("/study/after-class/", "塾のあとの復習のしかた")}で紹介しています。</p>', UPDATED])])
    return tf_page(text, '間違えた問題の復習のしかた｜原因を分けて次につなげる｜TrailFusion AI', '間違えた問題を、知識不足・読み違い・計算ミスなどの原因に分け、復習する場所を決める方法を紹介します。解き直す日の決め方と、紙の教材・アプリの使い分けも。中学受験の家庭学習向けです。', None, block)


def parents(text):
    block = paragraphs([
        ('保護者からよくある、3つの質問。', [f'<p><b>無料で使えますか。</b>統合版の「合格！クエスト」は、各単元の難易度40の問題を無料で解けます。無料範囲では広告が表示される場合があります。くわしくは{link("/quest/plans/", "無料範囲・料金・購入ガイド")}をご覧ください。</p>',
         f'<p><b>何年生から使えますか。</b>中学受験の教材は小4〜小6向けです。中学生には{link("/quest/highschool/", "高校受験の5教科")}、高校生には{link("/quest/university/", "大学受験の10教材")}があります。</p>',
         f'<p><b>塾の代わりになりますか。</b>なりません。習った単元の復習と、覚えたかどうかの確認に使う補助教材です。家庭での使い方は{link("/study/", "学習ガイド")}と{link("/study/after-class/", "塾のあとの復習のしかた")}で紹介しています。</p>', UPDATED])])
    return tf_page(text, '保護者の方へ｜合格クエストの料金・広告・学習データの案内｜TrailFusion AI', '合格クエストをお子さまに使わせる前に確かめたい、学習範囲、無料と有料のちがい、広告と個人情報、アプリ内の成績の見方、問題の誤りや不具合の報告のしかたを、保護者の方向けにまとめました。', None, block)


def brand_note(text, title, desc, h2, body):
    """Single-subject app pages keep their name; this explains how they relate to the current app."""
    text = meta(text, title, desc)
    block = f'<section class="sec"><div class="br-wrap narrow"><div class="paper"><h2 class="mini-h">{esc(h2)}</h2>{body}<p class="fine">{DAY_JA}更新</p></div></div></section>'
    return ld(insert(text, 'note', block, '<section class="sec more veil">'), title, desc)


def rika(text):
    return brand_note(text, '合格理科クエスト｜中学受験の理科を、図解とクイズで学ぶアプリ｜TrailFusion AI', '合格理科クエストは、中学受験の理科を図解とクイズで反復する、以前の理科だけの単体アプリです。これから始める方には、理科59単元に他教科も加えた統合版「合格！クエスト」を案内しています。',
        '合格理科クエストと合格！クエストの理科は、どちらを選ぶ？',
        f'<p>これから始める方は、統合版の「合格！クエスト」をお選びください。理科は{fill("{j-science:units}単元・{j-science:q}問")}（{DATA_JA}確認、無料・Pro対象を含む）で、社会・国語・算数も同じアプリで学べます。すでに合格理科クエストをお使いの方は、購入や学習記録の扱いを、アプリ内の案内と料金・購入ガイドで確かめてください。</p>'
        '<div class="pill-links"><a class="pill-link" href="/quest/juken/science/">中学受験 理科アプリの学び方と無料範囲</a><a class="pill-link" href="/quest/juken/science-astronomy/">理科 天体のまとめ</a><a class="pill-link" href="/quest/juken/science-solutions/">理科 水溶液のまとめ</a></div>')


def fp(text):
    return brand_note(text, '合格！FPクエスト｜FP試験の6分野をクエスト形式で学ぶアプリ｜TrailFusion AI', '合格！FPクエストは、ファイナンシャル・プランニングの主要分野をクエスト形式で反復できる資格学習アプリです。統合版「合格！クエスト」のFP教材（64単元・3,840問）との違いも案内します。',
        '統合版「合格！クエスト」のFP教材もあります。', f'<p>「合格！クエスト」にも、FPの6分野を{fill("{fp:units}単元・{fp:q}問")}（{DATA_JA}確認、無料・Pro対象を含む）で学べる教材があります。宅建や簿記も続けて学びたい方は、統合版をご覧ください。</p><div class="pill-links"><a class="pill-link" href="/quest/courses/fp/">FPアプリ教材の単元と無料範囲</a><a class="pill-link" href="/quest/qualifications/">資格・就職の5教材を比べる</a></div>')


INVITE_STEPS = [('アプリを入れる', '下のボタンから「合格！クエスト」を無料でダウンロードします。iPhone・iPad・Androidで使えます。'), ('招待コードを入れる', '最初の画面の「招待コードをお持ちの方」にコードを入れます。上の「アプリで開く」から開くと自動で入ります。'),
                ('すぐに Pro が7日間', '全科目の Pro 機能がすぐに使えます。10問こたえて次の日にまた開くと、招待してくれた人にも Pro が届きます。')]


def invite(text):
    broken = '<article class="flow-card"><span class="num">0{i+1}</span><h3>{t}</h3><p>{d}</p></article>'
    return text.replace(broken * 3, ''.join(f'<article class="flow-card"><span class="num">0{i}</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(INVITE_STEPS, 1)))


def plans(text):
    text = text.replace('<p>18教材のどれからでも。', '<p>27教材のどれからでも。').replace('>18教材を見る</a>', '>教材一覧を見る</a>')
    rows = [['問題', '各単元の難易度40', '難易度50・60・70も'], ['まちがい直し・王国マップ', '使える', '使える'], ['読み上げ', '最初の5単元', '対象の範囲すべて'], ['イラスト図鑑', 'プレビューのページ', '全ページ'], ['広告', '表示される場合がある', 'なし'], ['運転免許の教材', '無料', '—']]
    text = insert(css(text), 'free', section('無料とPro', '無料でできることと、Proでできること。', '対象の教材・機能・無料範囲は、配信バージョンにより異なる場合があります。', [('table', '無料とProのちがい', ['内容', '無料', 'Pro'], rows)]), '<section class="section"><div class="wrap"><div class="section-head"><div><span class="kicker">購入の前に</span>')
    text = insert(text, 'links', link_section([('/quest/invite/', '友だち招待：Proを7日間ためす'), ('/parents/', '保護者の方へ：料金・広告・学習データ'), ('/quest/faq/', '合格！クエストのよくある質問')]).replace('</nav></div></section>', f'</nav><p class="fine seo-note">{DAY_JA}更新</p></div></section>'), DOWNLOAD)
    title, desc = '合格！クエストの料金と無料範囲｜1科目・4科・全科目Pro', '合格！クエストは、各単元の難易度40の問題を無料で解けます。1科目Pro・中学受験4科Pro・全科目Proの選び方、無料とProのちがいの表、購入の復元と解約の確認方法を案内します。'
    return ld(meta(text, title, desc), title, desc)


def how(text, spec):
    text = head_copy(text, spec).replace(past_exam_note, '')
    return insert(text, 'links', link_section(spec['links']).replace('</nav></div></section>', f'</nav><p class="fine seo-note">{DAY_JA}更新</p></div></section>'), DOWNLOAD)


past_exam_note = '公共，政治・経済の教材紹介ページは準備中です。'


def materials(text, spec):
    text = text.replace('18教材の実教材を、じっくり確認', f'27教材のうち18教材の見本を掲載（{DAY_JA}更新）')
    text = text.replace('の見本を掲載</p><h1>', f'の見本を掲載（{DAY_JA}更新）</p><h1>')
    return ld(meta(text, spec['title'], spec['desc']), spec['title'], spec['desc'])


def faq_page(text):
    faq = [('高校受験・大学受験の教科ごとのページはありますか？', 'あります。高校受験は数学・英語・国語・理科・社会、大学受験は英語・数学ⅠA・情報Ⅰ・物理・化学・生物・日本史・世界史・地理・公共／政治・経済のページで、単元一覧と問題の例を見られます。')]
    text = add_faq(css(text), faq)
    text = insert(text, 'links', link_section([('/quest/highschool/', '高校受験の5教科を見る'), ('/quest/university/', '大学受験の10教材を見る'), ('/quest/invite/', '友だち招待の使い方'), ('/parents/', '保護者の方へ：料金・広告・学習データ')]).replace('</nav></div></section>', f'</nav><p class="fine seo-note">{DAY_JA}更新</p></div></section>'), DOWNLOAD)
    return ld(text, faq=faq)


# ---- run -------------------------------------------------------------------------------------------------------------
def build():
    read = lambda rel: (ROOT / rel).read_text()
    page = lambda rel: rel + '/index.html'
    out = {}
    uni_shell, exam_shell = read(page('quest/university/geography')), read(page('quest/juken/science-plants'))
    for spec in S.SUBJECTS: out[page('quest/' + spec['slug'])] = subject(spec, uni_shell)
    for spec in X.NEW_PAGES: out[page('quest/juken/' + spec['slug'])] = summary(spec, drop(exam_shell, 'extra'))
    for rel, spec in C.COURSES.items(): out[page(rel)] = course(read(page(rel)), spec)
    for rel, spec in C.JUKEN.items(): out[page(rel)] = juken(read(page(rel)), spec)
    for slug, spec in X.ADD.items(): out[page('quest/juken/' + slug)] = exam_page(read(page('quest/juken/' + slug)), slug, spec)
    for rel, spec in C.UNI.items(): out[page(rel)] = university(read(page(rel)), rel, spec)
    out[page('quest/university')] = hub_links(read(page('quest/university')))
    out[page('quest')] = swap(hub_links(read(page('quest'))), '>18教材の問題・図鑑を大きく見る</a>', '>問題・図鑑の見本を大きく見る</a>')
    out[page('quest/how-we-make')] = how(read(page('quest/how-we-make')), C.OTHER['quest/how-we-make'])
    out[page('quest/materials')] = materials(read(page('quest/materials')), C.OTHER['quest/materials'])
    out[page('quest/plans')] = plans(read(page('quest/plans')))
    out[page('quest/faq')] = faq_page(read(page('quest/faq')))
    out[page('quest/invite')] = invite(read(page('quest/invite')))
    for rel, fn in (('study/words', study_words), ('study/after-class', study_after), ('study/review', study_review), ('parents', parents)): out[page(rel)] = fn(read(page(rel)))
    out['rika-quest.html'], out['fp-quest.html'] = rika(read('rika-quest.html')), fp(read('fp-quest.html'))
    routes = json.loads(read('docs/quest/pages.json'))
    for url in [f'/quest/{s["slug"]}/' for s in S.SUBJECTS] + [f'/quest/juken/{s["slug"]}/' for s in X.NEW_PAGES]:
        if url not in routes: routes.append(url)
    out['docs/quest/pages.json'] = json.dumps(routes, ensure_ascii=False, indent=2) + '\n'
    return out


def main():
    if '--selftest' in sys.argv:
        print('ok', X.selftest()); return
    X.selftest(); check, stale = '--check' in sys.argv, []
    for rel, text in build().items():
        path = ROOT / rel
        if not path.exists() or path.read_text() != text:
            stale.append(rel)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)
    print('stale' if check else 'wrote', len(stale), stale)
    raise SystemExit(bool(check and stale))


if __name__ == '__main__':
    main()
