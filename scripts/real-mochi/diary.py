"""Build /real-mochi/diary/ from scripts/real-mochi/diary/NNN.json (published days only) and refresh the sitemap block.

  python3 scripts/real-mochi/diary.py     then: python3 scripts/seo/llms.py
The JSON files and assets/real-mochi/diary/NNN/ are written by the diary publisher; do not edit the HTML by hand.
"""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from build import ROOT, URL, crumbs, doc, shell, webpage  # noqa: E402

OUT = ROOT / 'real-mochi/diary'; BASE = URL + 'diary/'; IMG = '/assets/real-mochi/diary/'
CSS = '<link rel="stylesheet" href="/assets/css/mochi-diary.css?v=20261227-3">'
e = html.escape
jp = lambda d: '{}年{}月{}日'.format(*map(int, d.split('-')))
APPS = [('合格！クエスト', '学ぶ。iPhone・Android。解くほど街が育つ学習アプリ', '/assets/brand/quest/icon.webp', '/quest/'), ('車旅コンシェルジュ', '旅する。iPhone。駐車場の料金や車中泊の場所を探せる', '/assets/brand/car-concierge/icon.webp', '/car-concierge.html'), ('もちのへや', 'いっしょに暮らす。iPhone。もちと話せるアプリ', '/assets/brand/mochi/icon.webp', '/mochi.html')]
FOLLOW = '<p class="md-follow"><b>つづきを受け取る</b><a href="https://note.com/legal_sable5871">note</a><a href="https://www.threads.com/@trailfusionai">Threads</a><a href="https://qiita.com/trailfusion_ai">Qiita</a><a href="https://zenn.dev/trailfusionai">Zenn</a></p>'


def alt(c):
    t = c['title'].replace('\n', '')
    if c['t'] == 'list': return t + '：' + '、'.join(c['items'])
    if c['t'] == 'num': return t + '：' + '、'.join(f'{a} {b}' for a, b in c['pairs'])
    return t + '　' + (c.get('foot') or c.get('cap') or '')


def article(d, IMG=IMG):
    out, items, kind = [], [], ['ul']
    rich = lambda t: re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', e(t))
    def flush():
        if items: out.append(f'<{kind[0]}>' + ''.join(f'<li>{rich(i)}</li>' for i in items) + f'</{kind[0]}>'); items.clear()
    for b in re.split(r'\n\s*\n', d['note']):
        for part in (b.split('\n') if re.match(r'- |\d+\. ', b) else [b]):
            m = re.fullmatch(r'\{\{IMAGE_(\d+)\}\}', part.strip())
            li = re.match(r'(- |\d+\. )(.+)', part)
            if li:
                k = 'ul' if li[1] == '- ' else 'ol'
                if k != kind[0]: flush(); kind[0] = k
                items.append(li[2].strip()); continue
            flush()
            if m:
                i = int(m[1])
                if i == 1: continue
                if i == 2 and d.get('has_video'):
                    out.append(f'<video class="md-video" src="{IMG}{d["slug"]}/clip.mp4" controls muted playsinline preload="none" poster="{IMG}{d["slug"]}/clip.jpg" aria-label="計算の中で歩く練習をするもち"></video>'); continue
                out.append(f'<img class="md-card" src="{IMG}{d["slug"]}/{i}.jpg" alt="{e(alt(d["cards"][i - 1]))}" width="1080" height="1350" loading="lazy" decoding="async">')
            elif part.startswith('## '): out.append(f'<h2>{e(part[3:])}</h2>')
            elif part.startswith('### '): out.append(f'<h3>{e(part[4:])}</h3>')
            else: out.append('<p>' + rich(part.strip()).replace('\n', '<br>') + '</p>')
    flush()
    return ''.join(out)


def apps():
    return '<ul class="md-apps">' + ''.join(f'<li><a href="{u}"><img src="{i}" alt="" width="64" height="64" loading="lazy"><span><b>{n}</b>{t}</span></a></li>' for n, t, i, u in APPS) + '</ul>'


def day(d, prev, nxt):
    u = f'{BASE}{d["slug"]}/'; title = f'{d["title"]}｜リアルもち 製作日記{d["day"]}'
    facts = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in d['facts'])
    nav = ''.join(f'<a href="/real-mochi/diary/{x["slug"]}/"><span>{l}</span>{e(x["title"])}</a>' for x, l in ((prev, '前の話'), (nxt, '次の話')) if x)
    body = f'''<p class="md-meta">{d["day"]}日目・<time datetime="{d["published"]}">{jp(d["published"])}</time></p>
<img class="md-hero" src="{IMG}{d["slug"]}/cover.jpg" alt="{e(alt(d["cards"][0]))}" width="1280" height="670" fetchpriority="high">
<p class="rl-lead">{e(d["site_desc"])}</p><table><caption>この話の要点</caption><tbody>{facts}</tbody></table>
<div class="md-body">{article(d)}</div>
<p class="rl-small">{d["when"]}2026年12月27日時点の記録をもとに書いています。リアルもちは開発中で、画像は設計データから作ったイメージです。仕様や外観は変わることがあります。</p>
<section class="md-next"><h2>いま使えるアプリ</h2>{apps()}<div class="rl-actions"><a class="rl-btn" href="/real-mochi/#reserve">リアルもちを先行予約する</a></div><p class="rl-small">2027年発売予定。先行予約にお金はかかりません。</p></section>
<section class="md-studio"><h2>TrailFusion AI について</h2><p>「毎日に、ちいさな冒険を。」合格！クエスト、車旅コンシェルジュ、もちのへやなどを作っている、個人のアプリスタジオです。</p><p><a href="/">ホームページを見る</a><a href="/apps.html">アプリの一覧</a><a href="/about/">つくり手の話</a></p>{FOLLOW}</section>
<nav class="md-nav" aria-label="前後の話">{nav}<a href="/real-mochi/diary/"><span>もくじ</span>製作日記をはじめから</a></nav>'''
    art = {'@type': 'BlogPosting', '@id': u + '#article', 'headline': d['title'], 'description': d['site_desc'], 'image': f'https://trailfusionai.com{IMG}{d["slug"]}/cover.jpg', 'datePublished': d['published'], 'dateModified': d['published'], 'inLanguage': 'ja', 'author': {'@id': 'https://trailfusionai.com/#org'}, 'publisher': {'@id': 'https://trailfusionai.com/#org'}, 'mainEntityOfPage': u}
    page = shell(title, d['site_desc'], u, doc(e(d['title']), body, f'製作日記 {d["day"]}日目'), extra=CSS, graph=[{**webpage(title, d['site_desc'], u), 'dateModified': d['published']}, art, crumbs(('製作日記', BASE), (d['title'], u))])
    return page.replace('<a href="/real-mochi/">リアルもち</a> / <span>', '<a href="/real-mochi/">リアルもち</a> / <a href="/real-mochi/diary/">製作日記</a> / <span>', 1).replace('/assets/real-mochi/og.jpg', f'{IMG}{d["slug"]}/cover.jpg').replace('og:image:width" content="1200"', 'og:image:width" content="1280"').replace('og:image:height" content="630"', 'og:image:height" content="670"')


def home(days):
    # トップページの「リアルもち」の欄に、新しい3話を出す。トップが作り直されても、次の公開で入る
    p = ROOT / 'index.html'; s = re.sub(r'<!-- diary:start -->.*?<!-- diary:end -->', '', p.read_text(), flags=re.S)
    a = '先行予約の案内へ</a></div></div>'
    if s.count(a) != 1: raise SystemExit('index.html: リアルもちの欄が見つからない')
    li = ''.join(f'<li><a href="/real-mochi/diary/{d["slug"]}/"><img src="{IMG}{d["slug"]}/cover.jpg" alt="" width="1280" height="670" loading="lazy" decoding="async"><span><small>{d["day"]}日目</small><b>{e(d["title"])}</b></span></a></li>' for d in days[:-4:-1])
    b = f'<!-- diary:start -->{CSS}<div class="md-home"><h3>製作日記、毎日更新中</h3><p>AIと一緒にロボットを作る記録です。基板、熱、部品選び、費用まで、数字とグラフで書いています。</p><ul>{li}</ul><a class="more" href="/real-mochi/diary/">製作日記をぜんぶ見る <i aria-hidden="true">→</i></a></div><!-- diary:end -->'
    p.write_text(s.replace(a, a + b))


def main():
    days = sorted((json.loads(p.read_text()) for p in (HERE / 'diary').glob('*.json')), key=lambda d: d['day'])
    if not days: raise SystemExit('no published day')
    for i, d in enumerate(days):
        p = OUT / d['slug']; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(day(d, days[i - 1] if i else None, days[i + 1] if i + 1 < len(days) else None))
    t, s = 'リアルもち 製作日記｜AIと作る手のひらロボットの記録', 'アプリの中のもちに、手のひらサイズの体を作る記録です。設計、回路、基板、部品選びをAIに任せながら、うまくいかなかったことも、そのまま毎日書いています。'
    items = ''.join(f'<li><a href="/real-mochi/diary/{d["slug"]}/"><img src="{IMG}{d["slug"]}/cover.jpg" alt="" width="1280" height="670" loading="lazy" decoding="async"><span><small>{d["day"]}日目・{jp(d["published"])}</small><b>{e(d["title"])}</b></span></a></li>' for d in reversed(days))
    body = f'<p class="rl-lead">{s}</p><ol class="md-list" reversed>{items}</ol>{FOLLOW}<div class="rl-actions"><a class="rl-btn" href="/real-mochi/">リアルもちを見る</a></div>'
    (OUT / 'index.html').write_text(shell(t, s, BASE, doc('リアルもち<br>製作日記', body, '製作日記'), extra=CSS, graph=[{**webpage(t, s, BASE), 'dateModified': days[-1]['published']}, crumbs(('製作日記', BASE))]))
    home(days)
    sm = ROOT / 'sitemap.xml'; x = re.sub(r'  <url><loc>[^<]*/real-mochi/diary/.*?</url>\n', '', sm.read_text())
    add = ''.join(f'  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, m in [(BASE, days[-1]['published'])] + [(f'{BASE}{d["slug"]}/', d['published']) for d in days])
    sm.write_text(x.replace('</urlset>', add + '</urlset>')); print(len(days), 'days')


if __name__ == '__main__': main()
