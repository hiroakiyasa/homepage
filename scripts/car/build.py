"""Build /car-concierge.html (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/car/build.py
The shared header, footer and analytics are kept from the existing page; this file owns <head> metadata and <main>.
"""
import html, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/seo'))
from parking_links import anchors
PAGE = ROOT / 'car-concierge.html'
V = '20261222-1'
# App Store (Japan), read on 2026-12-22: average 4.875 from 8 ratings.
FACTS = {'rating': '4.9', 'count': '8', 'version': '1.0.13', 'updated': '2026.12.16'}
TITLE = '車旅コンシェルジュ｜車中泊・車旅の場所探しと駐車場料金の比較アプリ｜TrailFusion AI'
DESC = '車中泊や車旅の場所探しに使える、無料・広告なしのiPhone / iPadアプリ。RVパークや道の駅、温泉、EV充電、絶景ロードを地図で探し、駐車場8万件以上の料金を停める時間で比べられます。'
OG = 'https://trailfusionai.com/assets/car/og.jpg'

VAN = '<span class="van"><img src="/assets/car/van.webp" alt="" width="900" height="616" loading="lazy"><img class="rim a" src="/assets/car/rim.webp" alt="" width="108" height="108" loading="lazy"><img class="rim b" src="/assets/car/rim.webp" alt="" width="108" height="108" loading="lazy"></span>'
STOPS = [('michinoeki', 383, 316, '道の駅', '休憩にも、その土地の味にも。', '1,036か所を収録'), ('onsen', 360, 329, '温泉', '走ったあとの体を、ゆっくりほどく。', '1万件以上'),
         ('conveni', 373, 254, 'コンビニ', '夜食も、朝のコーヒーも近くに。', ''), ('toilet', 352, 304, '公共トイレ', '知らない町でも、あわてない。', '9万件以上'),
         ('gas', 366, 261, 'ガソリンスタンド', '山道に入る前に、満タンに。', ''), ('sapa', 379, 250, 'SA・PA', '高速道路のひと休みに。', ''),
         ('camp', 355, 304, 'キャンプ場・RVパーク', '泊まる場所の候補をさがす。', ''), ('ev', 193, 307, 'EV充電', '急速も普通も、種類を見分けて。', '')]
STAMPS = [('michinoeki', '道の駅'), ('hyakusen', '百選'), ('road', '絶景ロード'), ('sandai', '三選'), ('sleep', '休憩・仮眠')]
SCREENS = [('ranking', '快適度ランキング', '休みやすい順にTOP20'), ('detail', 'スポットの詳細', '平坦さ・トイレ・夜間料金を採点'), ('price', '駐車料金の比較', '停める時間で計算して並べる'),
           ('find', '旅の発見', '絵のボタンから探す'), ('onsen', '温泉さがし', '箱根湯本の温泉を地図で'), ('ev', 'EV充電', 'プラグの種類と充電量を選ぶ'),
           ('hyakusen', '百選と絶景ルート', '次の目的地を見つける'), ('log', '旅ログ', '走った道が光って残る'), ('note', '旅の手帳', '今週のクエストとスタンプ'), ('rank', '日本ランキング', '10の指標で記録をくらべる')]
FAQ = [('車中泊できる場所は、どう探しますか。', '地図でRVパークやキャンプ場を選ぶと、泊まる場所の候補が出ます。温泉、公共トイレ、コンビニも同じ地図に重ねられます。宿泊できるかどうかは、各施設の案内で確かめてください。'),
       ('駐車場の料金は比べられますか。', '比べられます。停める日時と時間を選ぶと、8万件以上の駐車場から料金を計算して並べます。計算結果は目安なので、入庫前に現地の看板で確かめてください。'),
       ('Androidでも使えますか。', '使えます。Android版は一般公開前の先行テスト中です。Googleグループに参加してテスターになると、Google Playから無料でダウンロードできます。手順は「Androidアプリの先行テスト」のページ（trailfusionai.com/android.html）にあります。'),
       ('無料でどこまで使えますか。', '地図、駐車場検索、料金比較、EV充電や温泉などの表示、旅の発見、旅の手帳、基本の旅ログは無料です。快適度ランキングは月5回まで使えます。広告は表示しません。'),
       ('快適度は、どうやって決まりますか。', 'トイレ・コンビニ・温泉までの近さ、地面の平坦さ、夜間の料金などから100点満点で計算します。参考の目安なので、現地の状況もあわせて確認してください。'),
       ('道の駅やSA・PAで車中泊できますか。', '道の駅とSA・PAは休憩施設です。仮眠・休憩の範囲で利用し、各施設の案内に従ってください。宿泊には、RVパークやキャンプ場を探せます。'),
       ('走った記録は、勝手に取られませんか。', '旅ログの記録は、アプリ内の説明を確認して同意したときだけ始まります。走行ルートと訪れた場所は端末に記録します。くわしくはプライバシーポリシーをご覧ください。'),
       ('運転中に使えますか。', '運転中は操作せず、安全な場所に停めてからご利用ください。'),
       ('料金や営業時間は正確ですか。', '掲載情報と計算結果は参考情報です。実際の料金・営業時間・設備・充電性能・道路状況は、現地や各施設の公式情報をご確認ください。')]
RADAR = [.8, 1, .8, 1, 0, .4]  # read from the app's own chart: flat, handy, toilet, night price, Wi-Fi, hot spring


def pt(i, r):
    a = math.radians(-90 + 60 * i)
    return f'{math.cos(a) * r:.1f},{math.sin(a) * r:.1f}'


def store(place):
    return (f'<div class="stores"><a class="store" href="https://apps.apple.com/jp/app/id6751795223" data-store="apple" data-app="car-concierge" data-placement="{place}">'
            '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
            '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a>'
            f'<a class="store" href="/android.html#car-concierge" data-app="car-concierge" data-placement="{place}"><svg viewBox="0 0 25 28" aria-hidden="true"><path fill="#a5d4a0" d="M1 1v26l13-13Z"/><path fill="#f4d675" d="m1 1 17 10-4 3Z"/><path fill="#ec8661" d="m1 27 17-10-4-3Z"/><path fill="#fff" d="m18 11 6 3-6 3-4-3Z"/></svg><span><small>Android・先行テスト</small><strong>Google Play</strong></span></a></div>')


def body():
    n = iter(range(40))
    line = lambda s: ''.join(f'<span class="ch" style="--i:{next(n)}">{c}</span>' for c in s)
    stars = ''.join(f'<i style="left:{(i * 61.8) % 100:.1f}%;top:{(i * 37.7) % 58:.1f}%;--t:{2.4 + i % 5 * .7:.1f}s;--s:{1 + i % 3}px"></i>' for i in range(34))
    parts = {
        **FACTS, 'van': VAN, 'stars': stars,
        'catch': f'<span aria-hidden="true">{line("走るほど、")}<br><mark>{line("日本が好き")}</mark>{line("になる。")}</span>',
        'stops': ''.join(f'<li data-stop><img src="/assets/car/p-{k}.webp" alt="" width="{w}" height="{h}" loading="lazy" style="--w:{w}"><div><h3>{t}</h3><p>{p}</p><small>{c}</small></div></li>' for k, w, h, t, p, c in STOPS),
        'stamps': ''.join(f'<button type="button" data-stamp aria-pressed="false" style="--r:{r}deg"><img src="/assets/car/stamp-{k}.webp" alt="" width="320" height="320" loading="lazy"><span>{t}</span></button>' for (k, t), r in zip(STAMPS, (-9, 6, -4, 11, -7))),
        'screens': ''.join(f'<figure data-t="{t}" data-d="{d}"><div class="cc-phone"><div class="cc-screen"><img src="/assets/car/s-{k}.webp" alt="{t}の画面" width="640" height="1391" loading="lazy"></div></div><figcaption><b>{t}</b>{d}</figcaption></figure>' for k, t, d in SCREENS),
        'parking': f'<p class="cc-links">{anchors()}</p>',
        'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ),
        'web': ''.join(f'<polygon points="{" ".join(pt(i, r) for i in range(6))}"/>' for r in (18, 36, 54, 72, 90)) + ''.join(f'<path d="M0 0L{pt(i, 90)}"/>' for i in range(6)),
        'radar': ' '.join(pt(i, 90 * v) for i, v in enumerate(RADAR)),
    }
    text = (ROOT / 'scripts/car/main.tmpl').read_text()
    text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: store(m[1]), text)
    text = re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m[1]], text)
    # The first van is part of the first screen.
    text = text.replace(VAN, VAN.replace(' loading="lazy"', ''), 1)
    return re.sub(r'>\n\s*<', '><', text.strip())


def head(page):
    e = html.escape
    page = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', page, count=1)
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', OG)):
        page = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(value), page, count=1)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] != 'FAQPage']
    for g in graph:
        if g['@type'] == 'WebPage':
            g.update(name=TITLE, description=DESC)
        if g['@type'] == 'MobileApplication':
            g.update(description=DESC, softwareVersion=FACTS['version'], image='https://trailfusionai.com/assets/car/icon.webp')
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    ld['@graph'] = graph
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    page = re.sub(r'<!-- car:start -->.*?<!-- car:end -->', '', page, flags=re.S)
    mine = ('<!-- car:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            f'<link rel="stylesheet" href="/assets/css/car.css?v={V}"><script defer src="/assets/js/car.js?v={V}"></script><!-- car:end -->')
    return page.replace('</head>', mine + '</head>', 1)


page = PAGE.read_text()
page = head(page)
page = page[:page.index('<main')] + body() + page[page.index('</main>') + len('</main>'):]
PAGE.write_text(page)
print('car-concierge.html', len(page) // 1024, 'KB')
