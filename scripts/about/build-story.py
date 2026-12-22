#!/usr/bin/env python3
"""Build /about/ (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/about/build-story.py
The shared header, footer, business details and analytics are kept from the existing page. This file owns the <head>
metadata, <main> (scripts/about/main.tmpl) and the 12-part story (story-data.json, public prose only).
"""
from __future__ import annotations
from html import escape
from pathlib import Path
import json
import math
import re

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'scripts/about/story-data.json').read_text(encoding='utf-8'))
PAGE = ROOT / 'about/index.html'
V = '20261222-1'
UPDATED = '2026-12-23'
START = '<!-- BEGIN ABOUT FOUNDER STORY : generated from scripts/about/story-data.json -->'
END = '<!-- END ABOUT FOUNDER STORY -->'
ART = '/assets/brand/about/'
MO = '/assets/about-motion/'
SITE = 'https://trailfusionai.com'
TITLE = '開発者・湯浅浩章について｜親子の学びから始まった12の物語｜TrailFusion AI'
DESC = ('「勉強しなさい」を「もう1問！」へ。40代でAIを使ったアプリ開発に挑んだTrailFusion AIの開発者が、息子の中学受験、最初の失敗、教材の工夫、'
        '利用者の声から学んだ4か月を12枚のイラストで語ります。')
INTRO = ('息子に「勉強しなさい」と言うたびに、親として何か違うと思っていました。'
         '社会や理科をもっと面白く伝えたい。そんな身近な葛藤から、40代で学習アプリを作り始めました。')
DETAIL = ('完成しただけでは、息子は20〜30問でやめてしまった。ランキングや街づくりを加え、教材を一つにまとめ、'
          '一人ひとりの声を聞きながら作り直してきた4か月の実録を、12枚のイラストとともにお届けします。')
WARNING = ('<p class="about-story__metrics-warning"><strong>数字について：</strong>この制作画像の利用人数・セッション数は集計期間や定義の再照合中です。'
           '未検証の数値は画像上で伏せており、学習効果や成績の証拠としては扱っていません。</p>')
SIZE = {1: (1054, 1492), 7: (1067, 1474), 12: (1067, 1474)}
WIDE = {1, 4, 9, 10, 11, 12}  # the others stand in pairs
# Buildings of the learning town in the app: image, column, row on a 4 x 4 sheet, and drawn width in tiles.
TOWN = [('c_house', 1, 2), ('c_tree', 0, 1), ('c_bakery', 2, 1), ('c_school', 1, 0), ('c_cafe', 3, 2), ('c_library', 0, 3), ('c_windmill', 0, 0), ('c_clocktower', 2, 3), ('c_sakura', 3, 0), ('c_pagoda', 3, 3), ('c_shop_carousel', 2, 0), ('c_observatory', 0, 2)]
ORIGINS = [
    ('学ぶ', '家族の中学受験から、合格！クエストへ。', '「覚えるだけでは続かない。クイズ・解説・図鑑・復習が自然につながれば、もっと楽しく学べる」。家族で受験に向き合う中で感じたことが、教育アプリの原点です。', '/quest/', '合格！クエスト',
     'learn', '教科書を囲む夜の机', 'アプリの中で育つ街', '教科書と親子のAIイメージ（想像の人物）', 'アプリの実際の画面'),
    ('旅する', '親子の北海道旅から、車旅コンシェルジュへ。', '知床、オロロンライン、阿寒から釧路へ続く道。家族で出会った「日本にこんな場所があった」という驚きを、ほかの人も見つけやすくしたいと考えました。', '/car-concierge.html', '車旅コンシェルジュ',
     'travel', '北海道の地図', 'オロロンラインの夕日', '北海道の地図。知床、オロロンライン、阿寒、釧路の印', '夕日のオロロンラインに停めたハイエースの写真'),
    ('つくる', '未知でも、調べて作れば形にできる。', '専門知識がほとんどない状態から、キャンピングカーの断熱・床・家具・電装・空調まで自分で完成させました。この経験が、最後まで作り切る今の開発スタイルにつながっています。', '/garage/', 'つくり手のガレージ',
     'make', '手描きの図面', '木を張った車内', 'スライドベッドの手描き原案の写真', '天井と壁に木を張った、実車の車内の写真'),
    ('AIと', 'AIを、実際に手を動かす相棒に。', '調査、設計、実装、画像づくり、テスト、公開、分析、改善までをAIとつなぎ、小さなチームでも大きな挑戦を形にしています。', '/apps.html', 'アプリ一覧',
     'ai', '車内の仕事席', '生まれたアプリ', 'MacBookと外付けモニターを置いた、実車の仕事席の写真', '公開しているアプリのアイコン8つ'),
]


def e(t: str) -> str:
    return escape(t, quote=True)


# Where a heading may break (browsers without phrase-aware line breaking need this).
BREAKS = ['4か月で、|何が|変わったのか。', '「勉強しなさい」の|あとで。', '人生は、|まだ|午前10時。', 'AIは、|もう一人の|手になった。', '20〜30問で、|息子の|手が|止まった。', '「次の1問」に、|理由をつくる。',
          '「覚える」が|「わかる」に|変わる瞬間。', '作れた。|でも、|届かなかった。', '広告の前に、|「離れた理由」を|知る。', '4か月。|小さな灯りが|増えていた。', '一通のメールに、|報われた夜。', '1万人より、|まず|目の前の一人。',
          '「勉強しなさい」の|向こうに、|学びの|原点があった。', '作れた。|でも、|使い続けたいとは|限らない。', '楽しいだけでは|学べない。|作るだけでは|届かない。', 'いちばん|心に残ったのは、|一人の声だった。']


def phrases(t: str) -> str:
    return next((e(b).replace('|', '<wbr>') for b in BREAKS if b.replace('|', '') == t), e(t))


def img(src: str, w: int, h: int, cls: str = '', alt: str = '') -> str:
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{src}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy">'


def diorama(n: int, w: int, h: int, extra: str = '') -> str:
    return (f'<div class="ab-dio" data-dio style="--ar:{w}/{h}">{img(f"{MO}d{n:02d}-back.webp", w, h, "back")}'
            f'{img(f"{MO}d{n:02d}-front.webp", w, h, "front")}{extra}</div>')


def clock() -> str:
    ticks = ''.join(f'<path d="M50 9v{7 if i % 3 == 0 else 3}" transform="rotate({i * 30} 50 50)"/>' for i in range(12))
    return f'<svg class="ab-clock" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46"/>{ticks}<path class="h" d="M50 52V28"/><path class="m" d="M50 54V16"/><circle class="c" cx="50" cy="50" r="3.4"/></svg>'


def toy(n: int) -> str:
    """The paper mechanism of each episode. Without JavaScript every one is a finished, readable picture."""
    if n == 1:
        leaves = [('はじめ', '作ってみた'), ('最初', '20〜30問で止まった'), ('そのあと', '知られなかった'), ('それでも', '自分から社会を開いた')]
        cards = ''.join(f'<span style="--i:{i}"><small>{a}</small>{b}</span>' for i, (a, b) in enumerate(leaves))
        return diorama(1, 1055, 592, f'<button type="button" class="ab-cal" data-cal aria-label="カレンダーをめくる">{cards}<i>めくる</i></button>')
    if n == 2:
        return diorama(2, 1055, 575, '<button type="button" class="ab-flap" data-flap aria-pressed="false"><span class="a">もっとやって</span><span class="b">どこで止まった？</span></button>') + '<p class="ab-hint">札をめくると、かける言葉が変わります。</p>'
    if n == 3:
        return diorama(3, 1055, 473, f'<div class="sky"></div>{clock()}') + '<div class="ab-row" data-clock><label for="ab-hour">人生を一日にたとえたら</label><input id="ab-hour" type="range" min="0" max="23" value="10"><output for="ab-hour">午前10時</output></div>'
    if n == 4:
        times = [('朝', '前夜の成果を確認し、次の作業をお願いする。', 27, 24), ('昼休み', 'スマホから進捗を見る。', 46, 46), ('夜', '自分でも操作する。', 76, 72)]
        tabs = ''.join(f'<button type="button" class="ab-btn" data-x="{x}" data-y="{y}" data-t="{t}" aria-pressed="false">{k}</button>' for k, t, x, y in times)
        checks = ''.join(f'<label><input type="checkbox"><svg viewBox="0 0 40 36" aria-hidden="true"><path pathLength="1" d="M6 18l10 12L36 4"/></svg><span>{t}</span></label>' for t in ('楽しく、わかりやすく、また使いたいと思えるか', '問題・正答・解説が正しいか'))
        return (f'<div class="ab-day" data-day><div class="ab-print">{img(MO + "p04.webp", 1055, 665)}<div class="ab-spot"></div></div><div class="ab-tabs">{tabs}</div><p class="say" aria-live="polite">朝は前夜の成果を確認し、昼休みに進捗を見て、夜は自分でも操作する。</p></div>'
                f'<fieldset class="ab-checks" data-checks><legend>自分で確かめる、二つのこと</legend>{checks}<b class="stamp" aria-hidden="true">確認</b></fieldset>')
    if n == 5:
        marks = ''.join(f'<i class="{"on" if i < 25 else ""}" style="--r:{(i * 47) % 23 - 11}deg"></i>' for i in range(30))
        return diorama(5, 1055, 653) + (f'<div class="ab-drill" data-drill><div class="marks" aria-hidden="true">{marks}</div>{img(MO + "pencil.webp", 900, 50, "pen")}'
                                        '<div class="ab-row"><button type="button" class="ab-btn" data-more>5問とく</button><p aria-live="polite">20〜30問で、手が止まった。</p></div></div>')
    if n == 6:
        homes = ''.join(f'<img src="/assets/home/city/{k}.webp" alt="" loading="lazy" style="--x:{50 + (c - r) * 12.5}%;--y:{(c + r + 2) * 12.5}%;--z:{c + r}" data-b="{i}">' for i, (k, c, r) in enumerate(TOWN))
        return diorama(6, 1055, 456) + (f'<div class="ab-town" data-town><div class="land" aria-hidden="true"><svg viewBox="0 0 400 206"><path d="M200 2l198 99-198 99L2 101z"/><path class="thick" d="M2 101l198 99 198-99v5L200 205 2 106z"/><path class="road" d="M101 52l198 99M200 2M299 52L101 151"/></svg>{homes}</div><b class="cheer" aria-hidden="true">もう1問！</b>'
                                        '<div class="ab-row"><button type="button" class="ab-btn main" data-more>5問とく</button><p aria-live="polite">解くほど、街が大きくなる。</p></div><p class="ab-hint">建物はアプリの素材。ここはサイト用の体験です。</p></div>')
    if n == 7:
        q = '/assets/quest/learning-microscope-'
        return (f'<div class="ab-turn" data-turnpage><div class="pages"><div class="after">{img(q + "after.webp", 864, 384, alt="プレパラートを置くステージを図示した、理科の実際の解説イラスト")}</div><div class="before">{img(q + "before.webp", 864, 384, alt="顕微鏡を観察する子ども。理科の実際の問題用イラスト")}</div></div>'
                '<p class="q">顕微鏡でプレパラートをのせる場所はどれですか。</p><div class="ab-row"><button type="button" class="ab-btn main" data-open hidden>めくって、理由を見る</button><button type="button" class="ab-btn" data-voice hidden>読み上げを聞く</button></div>'
                '<p class="ab-hint">合格！クエストの実際の問題（理科）。答えは「ステージ」です。</p></div>')
    if n == 8:
        boats = ''.join(f'<button type="button" data-boat style="--i:{i}" aria-label="{t}の船を入口へ送る">{img(f"{MO}boat-{k}.webp", 360, 170)}<b>{t}</b></button>' for i, (k, t) in enumerate((('shakai', '社会'), ('rika', '理科'), ('kokugo', '国語'), ('sansu', '算数'))))
        return (f'<div class="ab-sea" data-sea><div class="wave w1"></div><div class="wave w2"></div>{boats}<div class="wave w3"></div><div class="dock"><span>ひとつの入口</span><strong>合格！<br>クエスト</strong></div></div>'
                '<div class="ab-row"><button type="button" class="ab-btn main" data-gather hidden>ひとつにまとめる</button><p data-sea-say aria-live="polite">教科ごとに分かれていた入口を、ひとつに。</p></div>')
    if n == 9:
        steps = ''
        for i in range(17):
            x, y = 34 + i * 38, 210 - 70 * (i / 16) + 26 * math.sin(i * .75)
            steps += f'<use href="#ab-foot" transform="translate({x:.0f} {y:.0f}) rotate({78 + 14 * math.cos(i * .75):.0f}) scale({"-1 1" if i % 2 else "1 1"})" opacity="{max(.12, 1 - i / 17):.2f}"/>'
        days = ''.join(f'<text x="{x}" y="60">{t}</text><path d="M{x} 74v170"/>' for x, t in ((70, 'はじめて'), (330, '翌日'), (590, '7日後')))
        notes = ''.join(f'<text x="{x}" y="{y}">{a}<tspan x="{x}" dy="20">{b}</tspan></text>' for x, y, a, b in ((172, 136, 'どの教材まで', '進んだ？'), (388, 116, '迷っている', 'のかも'), (588, 98, 'ここで手が', '止まった？')))
        svg = f'<svg viewBox="0 0 700 290" aria-hidden="true"><defs><g id="ab-foot"><ellipse cx="0" cy="-6" rx="6" ry="9"/><ellipse cx="0" cy="9" rx="4.4" ry="5"/></g></defs><g class="days">{days}</g>{steps}<g class="notes">{notes}</g></svg>'
        spots = ''.join(f'<button type="button" class="ab-btn" data-x="{x}" data-y="{y}">{t}</button>' for t, x, y in (('はじめて', 172, 140), ('翌日', 388, 122), ('7日後', 588, 104)))
        return f'<div class="ab-look" data-look>{svg}<div class="lens" aria-hidden="true" hidden></div></div><div class="ab-row" data-spots hidden>{spots}</div><p class="ab-hint">虫めがねを動かすと、足あとの理由をたずねるメモが見えます。</p>'
    if n == 11:
        notes = [('届いたレビューの趣旨', '問題を報告したら、すぐに修正してもらえた。'), ('届いた要望の趣旨', '兄弟で1台のiPadを使い分けたい。')]
        ps = ''.join(f'<p><small>{a}</small>{b}</p>' for a, b in notes)
        bars = lambda a: ''.join(f'<i style="--w:{w}%"></i>' for w in a)
        return (f'<div class="ab-mail" data-mail>{img(MO + "p11.webp", 593, 675, "photo")}<div class="cover"><div class="sheet">{ps}</div><div class="front"></div><div class="lid"></div><button type="button" class="ab-btn" data-open hidden>手紙をひらく</button></div>'
                f'<div class="who" data-who><div class="tabs"><button type="button" aria-pressed="true">ひとりめ</button><button type="button" aria-pressed="false">ふたりめ</button></div><div class="cards"><div class="on">{bars((82, 46, 64))}</div><div>{bars((28, 71, 39))}</div></div><small>記録を別々に（例）</small></div></div>')
    return ''


def copy(item: dict, inner: str = '') -> str:
    n = item['day']
    paragraphs = '\n'.join(f'<p>{e(p)}</p>' for p in item['paragraphs'])
    return (f'<div class="ab-copy"><p class="ab-no">EPISODE <b>{n:02d}</b> / 12</p>\n<h4 id="episode-{n:02d}-title">{phrases(item["title"])}</h4>\n<p class="ab-sub">{e(item["subtitle"])}</p>\n'
            f'<blockquote>{e(item["insight"])}</blockquote>\n<details class="ab-full" open><summary>本文を読む</summary>\n{paragraphs}\n</details>\n{WARNING if item.get("caution") else ""}{inner}</div>')


def poster(item: dict) -> str:
    n = item['day']; src = f'{ART}journey-{n:02d}.webp'; w, h = SIZE.get(n, (1055, 1491))
    assert (ROOT / src[1:]).stat().st_size > 25_000
    return (f'<figure class="ab-poster"><a class="story-zoom" data-poster="{n}" href="{src}" target="_blank" rel="noopener" aria-label="第{n}話のイラストを拡大して読む（別タブで開きます）">'
            f'<img srcset="{MO}journey-{n:02d}-s.webp 420w, {src} 1055w" sizes="110px" src="{src}" alt="{e(item["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
            f'<figcaption>{e(item["caption"])} <a href="{src}" target="_blank" rel="noopener">画像の文字を拡大して読む</a></figcaption></figure>')


def episode(item: dict) -> str:
    n = item['day']; assert len(item['paragraphs']) >= 4
    head = f'<article class="about-story__entry ab-ep ab-ep{n}{" wide" if n in WIDE else ""}" id="episode-{n:02d}" aria-labelledby="episode-{n:02d}-title" data-ep="{n}">'
    if n == 10:
        return (f'{head}<div class="ab-lights" data-lights>{img(MO + "town-off.webp", 1672, 941)}<canvas aria-hidden="true"></canvas><p class="ab-hint">家をなぞると、灯りがともります。灯りの数は、利用者の数を表すものではありません。</p></div>'
                f'<div class="ab-paper">{copy(item)}{poster(item)}</div></article>')
    if n == 12:
        return (f'{head}<div class="ab-one" data-one><div class="pin">{img(MO + "one-still.webp", 1190, 1020, "still", "一人の子どもが机でノートに書いている、点で描いた絵")}<canvas aria-hidden="true"></canvas>'
                f'<p class="many" aria-hidden="true"><b>1万人</b>より、</p><p class="single" aria-hidden="true">まず<b>目の前の一人。</b></p><p class="ab-hint">点の数は1万個。人物は想像の絵です。</p></div></div><div class="ab-paper">{copy(item)}{poster(item)}</div></article>')
    return f'{head}<i class="ab-pinhead" aria-hidden="true"></i><div class="ab-toy ab-toy{n}">{toy(n)}</div>{copy(item, poster(item))}</article>'


def story() -> str:
    chapters, eps = DATA['chapters'], DATA['episodes']
    assert len(chapters) == 4 and [x['day'] for x in eps] == list(range(1, 13))
    links = ''.join(f'<a href="#{e(c["id"])}"><small>{e(c["label"])} · {e(c["range"])}</small><strong>{e(c["short"])}</strong></a>' for c in chapters)
    out = (f'{START}\n<section class="about-story" id="developer-story" aria-labelledby="developer-story-title">\n<header class="ab-opening"><div class="ab-wrap">'
           '<p class="ab-eyebrow">TRAILFUSION AI · DEVELOPER STORY / 12 CHAPTERS</p><h2 id="developer-story-title">「勉強しなさい」から、<br><em>「もう1問！」</em>へ。</h2>'
           f'<p class="ab-lead">{e(INTRO)}</p><p>{e(DETAIL)}</p>'
           '<div class="ab-themes" aria-label="この物語のテーマ"><span>親子の受験勉強から</span><span>40代の学び直し</span><span>AIと個人開発</span><span>公開後も直し続ける</span></div>'
           '<div class="ab-ways" hidden data-ways><button type="button" class="ab-btn main" data-album-open>12枚の絵だけを見る</button><button type="button" class="ab-btn" data-all aria-pressed="false">12話の本文をすべて開く</button></div>'
           f'<nav class="about-story__contents" aria-label="12のエピソードの目次">{links}</nav>'
           '<p class="ab-note">掲載する人物・場面は、実体験をもとに制作したAIイメージです。実際の子どもや家族の写真ではありません。この記録は合格や成績向上を保証するものではありません。</p></div></header>\n')
    for i, c in enumerate(chapters):
        cards = '\n'.join(episode(x) for x in eps[3 * i:3 * i + 3])
        out += (f'<section class="ab-chapter ab-ch{i + 1}" id="{e(c["id"])}" aria-labelledby="{e(c["id"])}-title">\n<header class="ab-chead"><p>{e(c["label"])} · {e(c["range"])} / 12</p>'
                f'<h3 id="{e(c["id"])}-title">{phrases(c["title"])}</h3><p>{e(c["lead"])}</p></header>\n<div class="ab-board">{cards}</div>\n</section>\n')
    out += ('<aside class="ab-closing" aria-labelledby="story-closing-title"><div class="ab-wrap ab-narrow"><p class="ab-eyebrow">WHAT I WANT TO BUILD NEXT</p>'
            '<h3 id="story-closing-title">まず、一人をよく見て。<br>学び続けたくなる未来へ。</h3>'
            '<p>私は「作ったら終わり」にしたくありません。使ってくれた人が迷った場所を調べ、問題と答えの正しさを確かめ、必要なら何度でも直す。息子に楽しく学んでほしいという出発点は、これからも変わりません。</p>'
            '<p>この考え方は、家族との車旅やキャンピングカーのDIY、AIを使った他のアプリ開発にもつながっています。大きな成功談を語るよりも、まず目の前で困っている誰かの「こうできたら」を形にしたいのです。</p>'
            '<div class="ab-actions"><a class="ab-btn main" href="/quest/">合格！クエストの学び方を見る</a><a class="ab-btn" href="/car-concierge.html">旅から生まれたアプリ</a><a class="ab-btn" href="/garage/">つくり手のガレージ</a></div>'
            '<div class="stores"><a class="store small" href="https://apps.apple.com/jp/app/id6775411516" data-store="ios" data-app="quest" data-placement="about-story" target="_blank" rel="noopener noreferrer" aria-label="合格！クエストをApp Storeで見る"><span><small>iPhone / iPad</small><strong>App Store</strong></span></a>'
            '<a class="store small" href="https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app" data-store="android" data-app="quest" data-placement="about-story" target="_blank" rel="noopener noreferrer" aria-label="合格！クエストをGoogle Playで見る"><span><small>Android</small><strong>Google Play</strong></span></a></div>'
            '<p class="ab-note">まずは気になる単元を一つ。無料で試せる範囲と有料機能はストア内でご確認ください。 学習効果や合格を保証するものではありません。</p></div></aside>\n'
            f'</section>\n{END}')
    return out


def origins() -> str:
    out = ''
    for tag, title, text, href, label, k, a, b, alt_a, alt_b in ORIGINS:
        out += (f'<article><div class="ab-pleat" data-pleat tabindex="-1">{img(f"{MO}o-{k}-a.webp", 960, 640, "a", alt_a)}{img(f"{MO}o-{k}-b.webp", 960, 640, "b", alt_b)}</div>'
                f'<p class="ab-pleat-cap"><span>{a}</span><i aria-hidden="true"></i><span>{b}</span></p><span class="ab-tag">{tag}</span><h3>{title}</h3><p>{text}</p><a class="ab-link" href="{href}">{label} →</a></article>')
    return out


def head(page: str) -> str:
    page, n = re.subn(r'<title>[^<]+</title>', f'<title>{e(TITLE)}</title>', page, count=1); assert n == 1
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', f'{SITE}{ART}og-story.jpg')):
        page, n = re.subn(rf'(<meta {attr} content=")[^"]*(")', lambda m: m[1] + e(value) + m[2], page, count=1); assert n == 1, attr
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1]); graph = ld['@graph']
    web = next(x for x in graph if x.get('@type') == 'WebPage')
    web.update(name=TITLE, description=DESC, image=f'{SITE}{ART}og-story.jpg', about={'@id': f'{SITE}/about/#hiro'}, dateModified=UPDATED)
    graph[:] = [x for x in graph if x.get('@id') != f'{SITE}/about/#hiro']
    graph.append({'@type': 'Person', '@id': f'{SITE}/about/#hiro', 'name': '湯浅 浩章', 'alternateName': 'Hiro', 'url': f'{SITE}/about/',
                  'description': 'TrailFusion AIの開発者。親子の中学受験、車旅、DIYを出発点に、AIを活用したアプリを開発しています。',
                  'worksFor': {'@id': f'{SITE}/#org'}, 'knowsAbout': ['学習アプリ設計', 'AIを使った個人開発', 'キャンピングカーDIY', '家族の車旅']})
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    page = re.sub(r'<link rel="stylesheet" href="/assets/css/about-story.css[^>]*>', '', page)
    page = re.sub(r'<!-- about:start -->.*?<!-- about:end -->', '', page, flags=re.S)
    mine = ('<!-- about:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            f'<link rel="preload" href="{MO}klee.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/css/about-motion.css?v={V}"><script defer src="/assets/js/about-motion.js?v={V}"></script><!-- about:end -->')
    return page.replace('</head>', mine + '</head>', 1)


def build() -> None:
    page = PAGE.read_text(encoding='utf-8')
    business = re.search(r'<!-- tf-business-main:start -->.*?<!-- tf-business-main:end -->', page, re.S)[0]
    rail = ''.join(f'<a href="#episode-{x["day"]:02d}" aria-label="第{x["day"]}話 {e(x["title"])}"><i></i><span>{e(x["title"])}</span></a>' for x in DATA['episodes'])
    parts = {'story': story(), 'origins': origins(), 'business': business, 'rail': rail}
    main = re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m[1]], (ROOT / 'scripts/about/main.tmpl').read_text(encoding='utf-8')).strip()
    page = head(page)
    page = page[:page.index('<main')] + main + page[page.index('</main>') + len('</main>'):]
    assert page.count('id="episode-') == 24
    PAGE.write_text(page, encoding='utf-8')
    # Every letter that may be set in the pencil typeface (prepare-assets.py cuts the font down to these).
    plain = re.sub(r'<p>[^<]{46,}</p>|<p class="(ab-lead|ab-hint|ab-note|about-story__metrics-warning)".*?</p>|<figcaption.*?</figcaption>|\b(alt|title)="[^"]*"', '', re.sub(r'<details.*?</details>', '本文を読む', main, flags=re.S), flags=re.S) + (ROOT / 'assets/js/about-motion.js').read_text(encoding='utf-8')
    (ROOT / 'scripts/about/letters.txt').write_text(''.join(sorted({c for c in plain if ord(c) > 31})), encoding='utf-8')
    sitemap = ROOT / 'sitemap.xml'
    xml, n = re.subn(rf'(<loc>{SITE}/about/</loc><lastmod>)[^<]*', rf'\g<1>{UPDATED}', sitemap.read_text(encoding='utf-8'), count=1); assert n == 1
    sitemap.write_text(xml, encoding='utf-8')
    print('about/index.html', len(page) // 1024, 'KB, 12 episodes, 4 chapters')


if __name__ == '__main__':
    build()
