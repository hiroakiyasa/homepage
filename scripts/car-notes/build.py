"""Build /car-concierge/notes/ from scripts/car-notes/NNN.json (published notes only) and its sitemap block.

  python3 scripts/car-notes/build.py
The JSON files and assets/car/notes/NNN/ are written by the publisher; do not edit the HTML by hand.
"""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'real-mochi')); sys.dont_write_bytecode = True
from build import ROOT, shell, webpage  # noqa: E402
from diary import CSS, FOLLOW, alt, apps, article, jp  # noqa: E402

OUT = ROOT / 'car-concierge/notes'; S = 'https://trailfusionai.com'; BASE = S + '/car-concierge/notes/'; IMG = '/assets/car/notes/'; e = html.escape


def crumbs(*t):
    items = [('ホーム', S + '/'), ('車旅コンシェルジュ', S + '/car-concierge.html'), ('車旅ノート', BASE), *t]
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]}


def doc(h1, body, page=''):
    tail = f'<a href="/car-concierge/notes/">車旅ノート</a> / <span>{page}</span>' if page else '<span>車旅ノート</span>'
    return f'<main id="main" class="rl rl-doc"><div class="rl-wrap narrow"><nav class="rl-crumbs" aria-label="パンくず"><a href="/">ホーム</a> / <a href="/car-concierge.html">車旅コンシェルジュ</a> / {tail}</nav><h1>{h1}</h1>{body}</div></main>'


def note(d, prev, nxt):
    u = f'{BASE}{d["slug"]}/'; t = f'{d["title"]}｜車旅ノート'
    facts = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in d['facts'])
    nav = ''.join(f'<a href="/car-concierge/notes/{x["slug"]}/"><span>{l}</span>{e(x["title"])}</a>' for x, l in ((prev, '前の話'), (nxt, '次の話')) if x)
    body = f'''<p class="md-meta"><time datetime="{d["published"]}">{jp(d["published"])}</time></p>
<img class="md-hero" src="{IMG}{d["slug"]}/cover.jpg" alt="{e(alt(d["cards"][0]))}" width="1280" height="670" fetchpriority="high">
<p class="rl-lead">{e(d["site_desc"])}</p><table><caption>この話の要点</caption><tbody>{facts}</tbody></table>
<div class="md-body">{article(d, IMG)}</div>
<p class="rl-small">文章はAIと一緒に作りました。寸法、料金、道の条件は変わります。出かける前、作る前に、最新の情報を確かめてください。</p>
<section class="md-next"><h2>いま使えるアプリ</h2>{apps()}</section>
<section class="md-studio"><h2>TrailFusion AI について</h2><p>「毎日に、ちいさな冒険を。」学ぶ、旅する、いっしょに暮らすアプリを作っている、個人のアプリスタジオです。</p><p><a href="/">ホームページを見る</a><a href="/camping.html">車の間取りを3Dで見る</a><a href="/drive-routes/">絶景ロードの地図</a></p>{FOLLOW}</section>
<nav class="md-nav" aria-label="前後の話">{nav}<a href="/car-concierge/notes/"><span>もくじ</span>車旅ノートの一覧</a></nav>'''
    art = {'@type': 'BlogPosting', '@id': u + '#article', 'headline': d['title'], 'description': d['site_desc'], 'image': f'{S}{IMG}{d["slug"]}/cover.jpg', 'datePublished': d['published'], 'dateModified': d['published'], 'inLanguage': 'ja', 'author': {'@id': S + '/#org'}, 'publisher': {'@id': S + '/#org'}, 'mainEntityOfPage': u}
    return shell(t, d['site_desc'], u, doc(e(d['title']), body, f'その{d["day"]}'), extra=CSS, graph=[{**webpage(t, d['site_desc'], u), 'dateModified': d['published']}, art, crumbs((d['title'], u))]).replace('/assets/real-mochi/og.jpg', f'{IMG}{d["slug"]}/cover.jpg').replace('og:image:width" content="1200"', 'og:image:width" content="1280"').replace('og:image:height" content="630"', 'og:image:height" content="670"')


def main():
    ds = sorted((json.loads(p.read_text()) for p in HERE.glob('[0-9]*.json')), key=lambda d: d['day'])
    if not ds: return print('no published note')
    for i, d in enumerate(ds):
        p = OUT / d['slug']; p.mkdir(parents=True, exist_ok=True); (p / 'index.html').write_text(note(d, ds[i - 1] if i else None, ds[i + 1] if i + 1 < len(ds) else None))
    t, s = '車旅ノート｜車中泊・ハイエースDIY・絶景ロードの記録と数字', '車で旅をして、ハイエースを自分で部屋に作りかえて分かったことの記録です。駐車場の料金、車中泊の電気、間取り、走った道を、写真と数字で書いています。'
    li = ''.join(f'<li><a href="/car-concierge/notes/{d["slug"]}/"><img src="{IMG}{d["slug"]}/cover.jpg" alt="" width="1280" height="670" loading="lazy" decoding="async"><span><small>{jp(d["published"])}</small><b>{e(d["title"])}</b></span></a></li>' for d in reversed(ds))
    body = f'<p class="rl-lead">{s}</p><ol class="md-list" reversed>{li}</ol>{FOLLOW}<div class="rl-actions"><a class="rl-btn" href="/car-concierge.html">車旅コンシェルジュを見る</a></div>'
    (OUT / 'index.html').write_text(shell(t, s, BASE, doc('車旅ノート', body), extra=CSS, graph=[{**webpage(t, s, BASE), 'dateModified': ds[-1]['published']}, crumbs()]).replace('/assets/real-mochi/og.jpg', f'{IMG}{ds[-1]["slug"]}/cover.jpg').replace('og:image:width" content="1200"', 'og:image:width" content="1280"').replace('og:image:height" content="630"', 'og:image:height" content="670"'))
    sm = ROOT / 'sitemap.xml'; x = re.sub(r'  <url><loc>[^<]*/car-concierge/notes/.*?</url>\n', '', sm.read_text())
    add = ''.join(f'  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, m in [(BASE, ds[-1]['published'])] + [(f'{BASE}{d["slug"]}/', d['published']) for d in ds])
    sm.write_text(x.replace('</urlset>', add + '</urlset>')); print(len(ds), 'notes')


if __name__ == '__main__': main()
