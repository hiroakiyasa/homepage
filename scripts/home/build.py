"""Build the animated Japanese home page (index.html) and /quest/highschool/.

  python3 scripts/home/build.py          write
  python3 scripts/home/build.py --check  exit 1 if the committed pages are stale

Only the <main> content, the description and the marked asset block of index.html are replaced. The shared
header, SNS menu, business notice and footer stay exactly as the brand scripts wrote them, so run this LAST
(after scripts/brand/build.py, scripts/quest/growth.py or material_gallery.py). See docs/brand/home-motion.md.
"""
import hashlib, html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'quest'))
import unit_gallery as ug
from data import (APP_COUNT, CITY, CITY_SMALL, COURSES, DATE, DATE_JA, GOALS, HS, QUIZ, SPRITE, STORE)

ROOT = Path(__file__).resolve().parents[2]
ASSETS = json.loads((ROOT / 'docs/brand/home-assets.json').read_text())
CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor"/><path d="m5.5 10.2 3 3 6-6.4" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
APPLE = '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
GOOGLE = '<svg viewBox="0 0 25 28" aria-hidden="true"><path fill="#a5d4a0" d="M1 1v26l13-13Z"/><path fill="#f4d675" d="m1 1 17 10-4 3Z"/><path fill="#ec8661" d="m1 27 17-10-4-3Z"/><path fill="#fff" d="m18 11 6 3-6 3-4-3Z"/></svg>'
HS_UNITS, HS_Q = sum(s['units'] for s in HS), sum(s['questions'] for s in HS)
esc = lambda s: html.escape(s, quote=True)


def version(path):
    return hashlib.sha256((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:10]


def bg(name, kind='brand', eager=False, pos=''):
    folder = '/assets/brand/bg/' if kind == 'brand' else '/assets/quest/backgrounds/'
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="bg" aria-hidden="true"><source media="(max-width:720px)" srcset="{folder}{name}-m.webp">'
            f'<img src="{folder}{name}.webp" alt="" {load} decoding="async"{pos}></picture>')


def pic(name, alt='', cls='', eager=False, extra=''):
    a = ASSETS[name]
    return (f'<img src="/assets/home/{name}.webp" alt="{esc(alt)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} width="{a["w"]}" height="{a["h"]}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"{extra}>')


def rika(sheet, cls='', loop=True, height=None, lazy=False):
    """Sprite strip: the inner layer slides with steps(), so it animates on the compositor only."""
    a = ASSETS['rika/' + sheet]
    if lazy:
        return (f'<span class="rika {cls}" aria-hidden="true" style="--w:{a["fw"]};--h:{a["h"]};--n:{a["frames"]};--d:{a["frames"] / a["fps"]:.2f}s;--body:{a["body"]};--foot:{a["foot"]}">'
                f'<i><img src="/assets/home/rika/{sheet}.webp" width="{a["w"]}" height="{a["h"]}" alt="" loading="lazy" decoding="async"></i></span>')
    return (f'<span class="rika {cls}" aria-hidden="true" style="--w:{a["fw"]};--h:{a["h"]};--n:{a["frames"]};--d:{a["frames"] / a["fps"]:.2f}s'
            f'{f";--rh:{height}px" if height else ""}"><i style="background-image:url(/assets/home/rika/{sheet}.webp)"></i></span>')


def head(tag, title, lead='', center=True, cls=''):
    lead = f'<p class="lead" data-rise>{lead}</p>' if lead else ''
    return f'<div class="sec-head{" center" if center else ""} {cls}"><span class="tag" data-rise>{tag}</span><h2 data-rise>{title}</h2>{lead}</div>'


def stores(app, place, small=False, google=None):
    ids = {'quest': '6775411516', 'mochi': '6826491845', 'car-concierge': '6751795223', 'reelmake': '6779420680', 'voicelink': '6746684736'}
    s = ' small' if small else ''
    out = (f'<a class="store{s}" href="https://apps.apple.com/jp/app/id{ids[app]}" data-store="apple" data-app="{app}" data-placement="{place}">{APPLE}'
           '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a>')
    if app == 'quest':
        out += (f'<a class="store{s}" href="https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app" data-store="google" data-app="quest" data-placement="{place}">{GOOGLE}'
                '<span><small>Android</small><strong>Google Play</strong></span></a>')
    return f'<div class="stores">{out}</div>'


def rating(app):
    if app not in STORE:
        return ''
    score, count, _ = STORE[app]
    return f'<span class="rating" title="App Store（日本）の評価・{DATE_JA}"><b aria-hidden="true">★</b>{score}<small>{count}件の評価</small></span>'


def checks(items):
    return '<ul class="checks">' + ''.join(f'<li data-rise>{CHECK}{x}</li>' for x in items) + '</ul>'


def letters(text, start=0):
    """Each character rises on its own; screen readers get the plain h1 through aria-label."""
    return ''.join(f'<span class="ch" style="--i:{start + i}">{c}</span>' for i, c in enumerate(text))


# ---------------------------------------------------------------- Rika grows up
STAGES = [('赤ちゃん', 'はじめの一歩', 't01_cheer'), ('幼稚園', 'なんでも、ふしぎ', 't02_wave'), ('小学生', '元気に登校', 't03_walk'), ('中学生', 'できる！がふえる', 't04_cheer'), ('高校生', '夢に向かって', 't05_wave'),
          ('大学卒業', 'がんばった証', 't06_hop'), ('研究者', 'なぞを解く', 't07_look'), ('騎士隊長', 'たよれる存在', 't08_wave'), ('王さま', '国を、みちびく', 't09_stretch'), ('星の大賢者', 'ここが、てっぺん', 't10_cheer')]
FILM = json.loads((ROOT / 'assets/home/rika/growth.json').read_text())


def film():
    """One continuous shot, baby to great sage. The mp4 holds colour above and transparency below; home-motion.js joins them in WebGL."""
    names = '|'.join(n for n, _, _ in STAGES)
    return (f'<div class="film" data-film="/assets/home/rika/growth.mp4?v={FILM["version"]}" data-starts="{",".join(str(v) for v in FILM["starts"])}" data-length="{FILM["seconds"]}" data-names="{names}" role="img" aria-label="リカちゃんが、赤ちゃんから学生、王さま、星の大賢者へと成長していくアニメーション">'
            f'<img src="/assets/home/rika/growth.webp" width="720" height="864" alt="" decoding="async"><canvas width="720" height="864" aria-hidden="true"></canvas></div>'
            f'<p class="film-lv" aria-hidden="true"><b>Lv.<i data-lv>1</i></b><span data-lv-name>{STAGES[0][0]}</span><em><i data-lv-bar></i></em></p>')


def growth():
    steps = ''.join(f'<li style="--i:{i};--c:{c}" data-rise><div class="g-fig">{rika(s, lazy=True)}</div><div class="g-step"><b>Lv.{i * 10 + 1}<small>〜{i * 10 + 10}</small></b><strong>{n}</strong><span>{t}</span></div></li>'
                    for i, ((n, t, s), c) in enumerate(zip(STAGES, ('#157a73', '#2470b5', '#a35f00', '#46556f', '#2f519c', '#2857b5', '#2f6ca8', '#86600a', '#7a42b0', '#1d3f9a'))))
    return (f'<section class="sec growth veil" id="growth">{bg("v3-sky2", "quest")}<div class="br-wrap">{head("リカちゃんの成長", "解くほどに、<br><mark>リカちゃんが大きくなる</mark>。", "正解した問題がふえるとレベルが上がり、赤ちゃんから学生、そして王さまへ。さいごは、星の大賢者。")}</div>'
            f'<div class="g-scroll" tabindex="0" role="region" aria-label="リカちゃんの成長10段階"><ol class="g-stairs" data-live>{steps}</ol></div><p class="g-note br-wrap">合格！クエストの案内役、リカちゃんの新しいすがたです。アプリには、これからの更新でお届けします。</p></section>')


# ---------------------------------------------------------------- hero
def hero():
    isles = [('city/c_st_science_2', 'a', 26), ('city/c_w_himeji', 'b', 40), ('city/c_shop_rainbow', 'c', 18), ('city/c_rocket', 'd', 54), ('city/c_shop_balloons', 'e', 34)]
    floats = ''.join(f'<span class="isle isle-{k}" data-depth="{d}"><span>{pic(n, eager=True)}</span></span>' for n, k, d in isles)
    coins = ''.join(f'<span class="coin coin-{i}">{pic("city/coin", eager=True)}</span>' for i in range(4))
    dock = ''.join(f'<a href="{u}" class="dock-item" style="--i:{i}"><img src="/assets/brand/{s}/icon.webp" alt="" class="dock-icon" width="256" height="256" loading="eager" decoding="async"><span>{n}</span></a>'
                   for i, (s, n, u) in enumerate([('mochi', 'もちのへや', '/mochi.html'), ('car-concierge', '車旅コンシェルジュ', '/car-concierge.html'), ('reelmake', 'Reel Make', '/reelmake.html'),
                                                  ('voicelink', 'VoiceLink AI通訳', '/voicelink.html'), ('buddytalk', 'BuddyTalk', '/buddytalk.html'), ('wood-golem', '森のウッドゴーレム', '/wood-golem.html')]))
    return f'''<section class="hero">{bg("hero", eager=True)}<div class="mist" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="br-wrap hero-grid"><div class="hero-copy"><span class="tag">TrailFusion のアプリ</span>
<h1 aria-label="毎日に、ちいさな冒険を。"><!-- 毎日に、ちいさな冒険を。 --><span aria-hidden="true">{letters("毎日に、")}<br>{letters("ちいさな", 4)}<b>{letters("冒険", 8)}</b>{letters("を。", 10)}</span></h1>
<p class="lead">学ぶ、話す、旅する、つくる。暮らしの中の「むずかしい」「めんどう」を、つい続けたくなるアプリに変えています。</p>
<div class="actions"><a class="btn btn-main" href="/quest/">合格！クエストを見る <b aria-hidden="true">→</b></a><a class="btn btn-sub" href="#highschool"><span class="new">NEW</span>高校受験の5教科</a></div>{hero_social()}</div>
<div class="stage" data-stage>{floats}{coins}<div class="stage-rika" data-depth="10">{film()}</div>
<a class="flagship-card" href="/quest/" data-tilt><span class="flag-ribbon">いちばんの自信作</span>
<div class="flag-top"><img src="/assets/brand/quest/icon.webp" alt="合格！クエスト のアイコン" class="flag-icon" width="256" height="256" loading="eager" fetchpriority="high" decoding="async"><div><strong>合格！クエスト</strong><small>受験・資格・語学</small>{rating("quest")}</div></div>
<dl class="flag-nums"><div><dt>中学受験</dt><dd>4教科</dd></div><div class="hot"><dt>高校受験</dt><dd>5教科</dd></div><div><dt>大学受験</dt><dd>10教材</dd></div></dl>
<span class="flag-go">ぜんぶで{len(COURSES)}教材を、ひとつのアプリに <b aria-hidden="true">→</b></span></a></div>
</div><div class="br-wrap dock-wrap"><p class="dock-label">ほかにも、暮らしのいろんな場面に</p><div class="dock">{dock}</div></div></section>'''


# ---------------------------------------------------------------- logo belt + goals
def belt():
    def row(items, cls):
        tiles = ''.join(f'<li>{pic("logo/" + k, "合格！クエスト " + n)}</li>' for k, n in items)
        ghost = ''.join(f'<li>{pic("logo/" + k)}</li>' for k, n in items)
        return f'<div class="belt {cls}"><ul>{tiles}</ul><ul aria-hidden="true" class="ghost">{ghost}</ul></div>'
    order = COURSES[4:9] + COURSES[:4] + COURSES[19:24]
    return f'<div class="belts" data-live>{row(order, "left")}{row(COURSES[9:19] + COURSES[24:], "right")}</div>'


def goals():
    n = len(GOALS)
    cards = ''
    for i, g in enumerate(GOALS):
        more = ''.join(f'<a class="goal-sub" href="{u}">{t} →</a>' for u, t in g['extra'])
        talk = '<span class="talk t1">Hello!</span><span class="talk t2">こんにちは</span><span class="talk t3">Nice to<br>meet you!</span>' if g['id'] == 'lang' else ''
        cards += (f'<article class="goal{" on" if i == 0 else ""}" style="--c:{g["color"]};--i:{i}" data-goal="{g["id"]}">'
                  f'<div class="goal-art"><img src="{g["img"]}-1536.webp" srcset="{g["img"]}-768.webp 768w, {g["img"]}-1536.webp 1536w" sizes="(max-width:860px) 100vw, 700px" width="1536" height="1024" alt="" loading="lazy" decoding="async">{talk}</div>'
                  f'<button type="button" class="goal-tab" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="goal-{g["id"]}"><small>{g["sub"]}</small><strong>{g["name"]}</strong></button>'
                  f'<div class="goal-body" id="goal-{g["id"]}"><h3>{"<span class=new>NEW</span>" if g.get("new") else ""}{g["name"]}</h3><p>{g["text"]}</p>'
                  f'<a class="btn btn-main" href="{g["href"]}" data-growth-route="{g["route"]}">{g["name"]}の教材を見る <b aria-hidden="true">→</b></a>{more}</div></article>')
    return f'''<section class="sec goals veil" id="learning-goals" aria-label="学習の目的から選ぶ">{bg("v3-sky2", "quest")}
<div class="br-wrap">{head("合格！クエスト", "いま、<mark>めざしているもの</mark>は？", "中学受験から大学受験、資格、語学まで。目的を選ぶと、ぴったりの教材へ進めます。")}
<div class="goal-deck" style="--n:{n}" data-goals>{cards}</div></div>
<p class="belt-title" data-rise>{len(COURSES)}教材、ぜんぶ入り。</p>{belt()}</section>'''


# ---------------------------------------------------------------- every unit at once (pinned zoom-out)
def units():
    total, walls = ug.TOTAL['units'], ''
    for name, cls in (('unit-wall', 'wide'), ('unit-wall-m', 'tall')):
        w = ug.DATA['walls'][name]
        near = ''.join(f'<img src="/assets/quest/units/{p}.webp" alt="" width="112" height="112" loading="lazy" decoding="async" style="left:{c / w["cols"] * 100:.3f}%;top:{r / w["rows"] * 100:.3f}%;width:{100 / w["cols"]:.3f}%">' for c, r, p in w['near'])
        walls += (f'<div class="wall {cls}" style="--cols:{w["cols"]};--rows:{w["rows"]}"><img class="wall-all" src="/assets/home/{name}.webp" alt="" width="{w["cols"] * 40}" height="{w["rows"] * 40}" loading="lazy" decoding="async">'
                  f'<div class="wall-near">{near}</div></div>')
    return f"""<section class="units" id="units" data-pin="units">{bg("v3-sky2", "quest")}<div class="u-pin"><div class="walls" aria-hidden="true">{walls}</div>
<div class="u-cap one"><p>この絵ひとつが、<mark>1単元</mark>。</p></div><div class="u-cap all"><h2><small>合格！クエスト</small>ぜんぶで<br><b data-units>{total:,}</b>単元。</h2><p>{len(COURSES)}教材・約{ug.TOTAL["questions"] // 10000}万問。単元ぜんぶを、絵でならべました。</p></div></div></section>
<section class="sec unit-book veil" aria-label="教材と単元の一覧">{bg("v3-desk", "quest")}<div class="br-wrap">{head("単元ずかん", "目的を選んで、<mark>のぞいてみよう</mark>。", "教材ごとに、単元を絵で紹介します。教材の名前を押すと、実際の問題と全部の単元が見られます。")}</div>{ug.overview()}
<p class="note">{DATE_JA}確認の収録データ（無料・Pro対象を含む）。英語の試験別テスト（TOEIC・TOEFL・CET）は単元の数に含めていません。<a href="/quest/materials/">問題と図鑑を大きく見る</a>・<a href="/quest/faq/">よくある質問</a></p></section>"""


# ---------------------------------------------------------------- high school (pinned)
def highschool():
    tabs = ''.join(f'<a class="hs-tab" href="#hs-{s["id"]}" data-hs="{i}" style="--c:{s["color"]}">{pic("logo/h-" + s["id"], eager=False)}<span>{s["name"]}</span></a>' for i, s in enumerate(HS))
    cards = ''
    for i, s in enumerate(HS):
        opts = ''.join(f'<li{" class=ok" if k == s["a"] else ""}><b>{"ABCD"[k]}</b>{esc(o)}</li>' for k, o in enumerate(s['options']))
        lang = ' lang="en"' if s['id'] == 'english' else ''
        cards += f'''<article class="hs-card" id="hs-{s["id"]}" style="--c:{s["color"]};--i:{i}"><header><strong>{s["name"]}</strong><span>{s["unit"]}</span><small>{s["units"]}単元・{s["questions"]:,}問</small></header>
<div class="wipe">{pic(f"q/{s['kind']}-before", f"{s['name']}の問題の絵（解く前）")}{pic(f"q/{s['kind']}-after", f"{s['name']}の解説の絵（答えと理由）", "after")}<i class="wipe-line" aria-hidden="true"></i></div>
<p class="hs-q"{lang}>{esc(s["q"])}</p><ol class="hs-opts"{lang}>{opts}</ol><p class="hs-why"><b>解説</b>{esc(s["why"])}</p><span class="stamp" aria-hidden="true">正解！</span></article>'''
    return f'''<section class="hs" id="highschool" data-pin="hs">{bg("v3-meadow", "quest")}<div class="petals" data-live aria-hidden="true">{"".join(f'<i style="--x:{(i * 37) % 100};--s:{6 + (i * 5) % 7};--t:{9 + (i * 7) % 8}s;--l:{-(i * 13) % 17}s"></i>' for i in range(22))}</div>
<div class="hs-pin"><div class="br-wrap hs-grid"><div class="hs-copy"><span class="tag"><span class="new">NEW</span>高校受験</span>
<h2>高校受験の5教科、<br><mark>ぜんぶ入りました。</mark></h2>
<p class="lead">中1の復習から、難関校の発展まで。問題の絵が、答えたとたんに「なぜそうなるか」の絵に変わります。</p>
<div class="hs-tabs" role="group" aria-label="教科を選ぶ">{tabs}</div>
<dl class="hs-nums"><div><dt>教科</dt><dd data-count="5">5</dd></div><div><dt>単元</dt><dd data-count="{HS_UNITS}">{HS_UNITS}</dd></div><div><dt>問題</dt><dd data-count="{HS_Q}">{HS_Q:,}</dd></div></dl>
<div class="actions"><a class="btn btn-main pink" href="/quest/highschool/" data-growth-route="highschool">高校受験の教材を見る <b aria-hidden="true">→</b></a></div>
<p class="fine">単元数・問題数は{DATE_JA}確認（無料・Pro対象を含む）。問題は自作で、過去問集ではありません。</p></div>
<div class="hs-deck">{cards}</div></div></div></section>'''


# ---------------------------------------------------------------- playable quiz
def quiz():
    cards = ''
    for i, q in enumerate(QUIZ):
        opts = ''.join(f'<button type="button" data-k="{k}">{"<b>" + "ABCD"[k] + "</b>"}{o}</button>' for k, o in enumerate(q['options']))
        cards += f'''<article class="try-card{" on" if i == 0 else ""}" data-answer="{q["a"]}"><p class="try-tag">{q["tag"]}<span>{i + 1} / {len(QUIZ)}</span></p><h3>{q["q"]}</h3>
<div class="wipe"><img src="{q["before"]}" alt="問題の絵" width="778" height="349" loading="lazy" decoding="async"><img src="{q["after"]}" alt="" class="after" width="778" height="349" loading="lazy" decoding="async"></div>
<div class="try-opts">{opts}</div><div class="try-result" role="status" aria-live="polite" data-why="{esc(q["why"])}"></div></article>'''
    return f'''<section class="sec try veil" id="try">{bg("v3-confetti", "quest")}<div class="br-wrap">{head("やってみよう", "1問だけ、<mark>解いてみる？</mark>", "タップしたら、すぐ答え合わせ。アプリと同じ問題です。")}
<div class="try-grid"><div class="try-rika"><div class="try-poses">{rika("t03_hop", "pose idle")}{rika("t03_cheer", "pose good")}{rika("t03_sad", "pose bad")}</div><p class="say static" data-say>まずは理科から！</p>
<div class="purse" aria-hidden="true">{pic("city/coin")}<b data-purse>0</b></div></div>
<div class="try-deck" data-try>{cards}</div></div></div></section>'''


# ---------------------------------------------------------------- kingdom (pinned peak)
TILE_W, TILE_H, N = 181.0, 90.5, 14
VIEW_W, TOP, VIEW_H = N * TILE_W, 620.0, 620.0 + N * TILE_H + 150


def place(sprite, i, j, size, scale=1.0):
    """CSS percentages for a sprite whose base centre sits on tile (i+size/2, j+size/2)."""
    w, h, ax, ay = SPRITE[sprite]
    cx, cy = i + size / 2, j + size / 2
    x, y = VIEW_W / 2 + (cx - cy) * TILE_W / 2, TOP + (cx + cy) * TILE_H / 2
    return (f'left:{(x - ax * scale) / VIEW_W * 100:.2f}%;top:{(y - ay * scale) / VIEW_H * 100:.2f}%;width:{w * scale / VIEW_W * 100:.2f}%;z-index:{round((cx + cy) * 10)}')


def kingdom():
    built = ''
    for k, (s, i, j, n) in enumerate(CITY):
        built += f'<span class="bld" data-at="{.06 + k * .058:.3f}" style="{place(s, i, j, n)}">{pic("city/" + s)}</span>'
    for k, (s, i, j) in enumerate(CITY_SMALL):
        built += f'<span class="bld tiny" data-at="{.03 + k * .07:.3f}" style="{place(s, i, j, 1)}">{pic("city/" + s)}</span>'
    home = ''
    for s, at, n in [('sym_1', 0, 1.2), ('sym_5', .3, 1.3), ('sym_18', .55, .64), ('sym_30', .8, .66)]:
        home += f'<span class="home" data-at="{at}" style="{place(s, 4, 4, 6, n)}">{pic("city/" + s, "育った王国の宮殿" if s == "sym_30" else "")}</span>'
    c, top, bot = VIEW_W / 2, TOP, TOP + N * TILE_H
    mid = (top + bot) / 2
    road = ''.join(f'<path d="M{c + (a - 0) * TILE_W / 2:.0f} {top + a * TILE_H / 2:.0f} L{c + (a - N) * TILE_W / 2:.0f} {top + (a + N) * TILE_H / 2:.0f}"/><path d="M{c - a * TILE_W / 2:.0f} {top + a * TILE_H / 2:.0f} L{c + (N - a) * TILE_W / 2:.0f} {top + (N + a) * TILE_H / 2:.0f}"/>' for a in (3.4, 10.6))
    ground = (f'<svg class="ground" viewBox="0 0 {VIEW_W:.0f} {VIEW_H:.0f}" aria-hidden="true"><defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#b5e88a"/><stop offset="1" stop-color="#7fcf74"/></linearGradient></defs>'
              f'<path fill="#b88a5c" d="M0 {mid:.0f} L{c:.0f} {bot:.0f} V{bot + 120:.0f} L0 {mid + 90:.0f}Z"/><path fill="#966c46" d="M{VIEW_W:.0f} {mid:.0f} L{c:.0f} {bot:.0f} V{bot + 120:.0f} L{VIEW_W:.0f} {mid + 90:.0f}Z"/>'
              f'<path fill="url(#gr)" d="M{c:.0f} {top:.0f} L{VIEW_W:.0f} {mid:.0f} L{c:.0f} {bot:.0f} L0 {mid:.0f}Z"/><g stroke="#f4ead2" stroke-width="54">{road}</g><g stroke="#fff" stroke-width="5" stroke-dasharray="26 26">{road}</g></svg>')
    steps = [('問題を、<br><mark>1問</mark>。', '正解すると、コインがもらえます。'), ('もう<mark>1問</mark>。', 'コインがたまると、建物が建ちます。'),
             ('きのうより、<br><mark>すこし広く</mark>。', '城、観覧車、ロケット。街がにぎやかになってきました。'), ('気づけば、<br><mark>自分だけの王国</mark>。', '学んだぶんだけ、王国が育つ。合格！クエストの「王国マップ」です。')]
    go = '<a class="btn btn-sub k-go" href="/quest/kingdom/">王国マップを見る <b aria-hidden="true">→</b></a>'
    caps = ''.join(f'<div class="cap" data-cap="{i}"><h2>{a}</h2><p>{b}</p></div>' if i == 0 else f'<div class="cap" data-cap="{i}"><p class="h2">{a}</p><p>{b}</p>{go if i == 3 else ""}</div>' for i, (a, b) in enumerate(steps))
    return f'''<section class="kingdom" id="kingdom" data-pin="kingdom">{bg("v3-sky2", "quest")}<div class="dusk" aria-hidden="true"></div><div class="k-pin">
<div class="k-caps br-wrap">{caps}</div>
<div class="k-world"><div class="k-float">{ground}{built}{home}<span class="k-cheer">{rika("t10_cheer")}</span></div></div>
<div class="k-hud" aria-hidden="true"><span>{pic("city/coin")}<b data-coins>0</b></span><span>ランク <b data-rank>1</b></span></div>
<p class="k-note">アプリの建物の絵を並べたイメージです。実際の街は、あなたの学び方で変わります。</p><canvas class="sky-fx" aria-hidden="true"></canvas></div></section>'''


# ---------------------------------------------------------------- proof, apps, trust, maker, faq, closing
def proof():
    total = sum(c for _, c, _ in STORE.values()) + 122 + 33  # plus the two earlier single-subject apps
    cells = [('教材（合格！クエスト）', len(COURSES), '中学・高校・大学受験、資格、語学'), ('学べる単元', ug.TOTAL['units'], 'このページで絵つきで紹介中'), ('App Storeで公開中', APP_COUNT, '本のアプリ'), ('App Storeの評価', total, '件（全アプリの合計）')]
    body = ''.join(f'<div data-rise style="--i:{i}"><dt>{a}</dt><dd><span class="num" data-count="{b}">{b:,}</span><small>{c}</small></dd></div>' for i, (a, b, c) in enumerate(cells))
    return f'''<section class="proof veil" aria-label="数字で見る TrailFusion">{bg("kites")}<div class="br-wrap"><dl class="proof-board">{body}</dl>
<p class="note">{DATE_JA}時点。アプリ数と評価は App Store（日本）の公開情報、教材と問題は合格！クエストの収録データです。</p></div></section>'''


def spot(slug, name, cat, color, art, title, text, items, fx, app=None):
    shots = ''.join(f'<figure class="shot s{k}"><img src="/assets/brand/{slug}/shot-{k}.webp" alt="{name}の画面 {k}" width="600" height="1304" loading="lazy" decoding="async"></figure>' for k in (1, 2, 3))
    return f'''<article class="spot" id="{slug}" style="--c:{color}" data-spot>{bg(art)}<div class="spot-copy"><p class="spot-app"><img src="/assets/brand/{slug}/icon.webp" alt="{name} のアイコン" class="spot-icon" width="256" height="256" loading="lazy" decoding="async"><span><small style="color:{color}">{cat}</small><strong>{name}</strong>{rating(slug)}</span></p>
<h3>{title}</h3><p>{text}</p>{checks(items)}{stores(slug, "home-spot", True)}<a class="text-link" href="/{slug}.html">くわしく見る →</a></div><div class="spot-shots" data-live>{shots}{fx}</div></article>'''


VAN = '<svg class="van" viewBox="0 0 120 66" aria-hidden="true"><path fill="#fff" stroke="#1d3150" stroke-width="3" d="M6 50V18q0-10 10-10h62q8 0 13 7l12 17q11 2 11 10v8Z"/><path fill="#ff9d5c" d="M8 36h104v6H8Z"/><path fill="#9fdcff" stroke="#1d3150" stroke-width="2.5" d="M14 15h20v14H14Zm26 0h20v14H40Zm26 0h11q4 0 7 4l7 10H66Z"/><g class="wheel"><circle cx="30" cy="51" r="11" fill="#1d3150"/><circle cx="30" cy="51" r="5" fill="#fff"/><path stroke="#1d3150" stroke-width="2" d="M30 46v10M25 51h10"/></g><g class="wheel w2"><circle cx="90" cy="51" r="11" fill="#1d3150"/><circle cx="90" cy="51" r="5" fill="#fff"/><path stroke="#1d3150" stroke-width="2" d="M90 46v10M85 51h10"/></g></svg>'


def apps():
    bubbles = '<div class="fx fx-talk" aria-hidden="true"><span>きょうね、</span><span>うん、きかせて。</span><span>ちょっと楽になった！</span></div>'
    route = ('<div class="fx fx-route" aria-hidden="true"><svg viewBox="0 0 560 460"><path class="road" d="M20 420C120 330 40 250 170 220S340 280 370 170 440 60 540 40"/><path class="dash" d="M20 420C120 330 40 250 170 220S340 280 370 170 440 60 540 40"/></svg>'
             f'<span class="pin p1">道の駅</span><span class="pin p2">温泉</span><span class="pin p3">今夜はここ</span><span class="drive">{VAN}</span></div>')
    reel = '<div class="fx fx-reel" aria-hidden="true">' + ''.join(f'<img src="/assets/brand/about/journey-{n}.webp" alt="" loading="lazy" decoding="async" style="--i:{i}">' for i, n in enumerate(('02', '05', '08', '11'))) + '<span class="wave">' + '<i></i>' * 18 + '</span></div>'
    voice = '<div class="fx fx-voice" aria-hidden="true"><span class="cap-a"><b>こんにちは</b><b>駅はどこですか？</b><b>ありがとう！</b></span><span class="wave">' + '<i></i>' * 14 + '</span><span class="cap-b"><b>Hello</b><b>Where is the station?</b><b>Thank you!</b></span></div>'
    out = spot('mochi', 'もちのへや', '心をととのえる', '#d9577a', 'room', '話すと、気持ちが<br><mark>ことば</mark>になる。', 'もちもちの相棒「もち」と、声や文字でおはなし。うれしい日もモヤモヤする日も、そばで聞いて表情で応えます。',
               ['声で話せる、もちもちの相棒', '昔の人の考え方で気持ちを整理する「ことばの引き出し」', '日記と気分カレンダーで、ふたりの日々が思い出に'], bubbles)
    out += spot('car-concierge', '車旅コンシェルジュ', '旅する', '#0f8a70', 'coast', '今夜どこで休む？を、<br><mark>ひとつの地図</mark>で。', '親子の北海道旅から生まれた車旅アプリ。道の駅・RVパーク・SA／PA・駐車場・温泉を同じ地図で探せます。',
                ['入庫と出庫の時刻を指定して、駐車料金を比較', 'EV充電スポットと、充電時間・料金の目安', '走った道を「旅ログ」として地図に残せる'], route)
    out += spot('reelmake', 'Reel Make', 'つくる', '#b4530f', 'studio', '写真を選ぶだけで、<br><mark>ナレーションつき</mark>の動画に。', 'スマホの写真と短い動画から、縦型のリール動画をAIが仕上げます。動画づくりの知識はいりません。',
                ['構成・台本・ナレーション・字幕・カット編集をAIが自動で', '最大60種類の多言語ボイスから話し手を選べる', 'SNSに合わせた縦型サイズで書き出し'], reel)
    out += spot('voicelink', 'VoiceLink AI通訳', 'つながる', '#5b48c9', 'world', '話した内容は、<br><mark>端末の外に出ない</mark>。', '音声認識・翻訳・要約をすべて iPhone・iPad の中で処理するリアルタイム通訳アプリです。',
                ['言語モデルのダウンロード後は機内モードでも使える', '原文と訳文を1文ずつ並べて表示。20言語に対応', 'アカウント登録なし・広告なし。Pro は買い切り'], voice)
    mini = [('buddytalk', 'BuddyTalk', '学ぶ', '#1d6fd6', '/buddytalk.html', 'AIと話して、英語が口から出てくるように。話す練習に絞った英会話アプリ。'), ('quest', 'English Quest', '学ぶ', '#1d6fd6', '/quest/courses/english/', '合格！クエスト内の英語教材。語彙・文法・実用英会話を、問題と図鑑で学べます。'),
            ('fp-quest', '合格！FPクエスト', '学ぶ', '#1d6fd6', '/fp-quest.html', 'ファイナンシャル・プランナーの6分野を、図鑑と問題で学ぶ。'), ('word-blaster', 'ワードブラスター', '学ぶ', '#1d6fd6', '/word-blaster.html', '単語が敵になって飛んでくる。10言語に対応した単語学習シューティング。'),
            ('wood-golem', '森のウッドゴーレム', '遊ぶ', '#8a5a00', '/wood-golem.html', '棒取りゲームの読み合いと、ゴーレムの成長物語を楽しむ戦略パズル。'), ('hacking-timer', 'ハッキングタイマー', '集中する', '#334a6b', '/hacking-timer.html', '30分・1時間ごとの時報をApple Watchの音や振動でお知らせ。曜日と時間帯を選べます。')]
    cards = ''.join(f'<a class="mini" href="{u}" style="--c:{c};--i:{i}" data-rise data-tilt><img src="/assets/brand/{s}/icon.webp" alt="" class="mini-icon" width="256" height="256" loading="lazy" decoding="async"><span><small>{k}</small><strong>{n}</strong>{rating(s) if s != "quest" else ""}</span><p>{d}</p></a>'
                    for i, (s, n, k, c, u, d) in enumerate(mini))
    return f'''<section class="sec spots veil" id="apps">{bg("dawn")}{head("アプリのなかま", "暮らしのいろんな場面に、<br><mark>ちいさな相棒</mark>を。", "話す、旅する、つくる、伝える。どのアプリも「自分たちが使いたかったもの」から始まっています。")}<div class="br-wrap spot-stack">{out}</div></section>
<section class="sec more veil">{bg("shelf")}<div class="br-wrap">{head("ほかのアプリ", "学ぶ・遊ぶ・集中する。")}<div class="mini-grid">{cards}</div><p class="center"><a class="btn btn-sub" href="/apps.html">すべてのアプリと規約・サポート →</a></p></div></section>'''


def trust():
    names = {'quest': '合格！クエスト', 'reelmake': 'Reel Make', 'car-concierge': '車旅コンシェルジュ', 'hacking-timer': 'ハッキングタイマー', 'buddytalk': 'BuddyTalk'}
    rows = ''.join(f'<li><span>{names[s]}</span><time datetime="{d}">{d.replace("-", ".")}</time></li>' for d, s in sorted(((v[2], k) for k, v in STORE.items() if k in names), reverse=True))
    cards = [('自分と家族が使うものから', '合格！クエストは家族の中学受験から、車旅コンシェルジュは親子の北海道旅から生まれました。まず自分たちが毎日使い、気づいたことを直しています。'),
             ('集めるもの・集めないものを書く', 'すべてのアプリにプライバシーポリシーと問い合わせ窓口を用意しています。VoiceLink は話した内容を端末の外に送りません。'),
             ('子どもが使うアプリは、とくに丁寧に', '合格！クエストは、無料で使える範囲・Pro・広告の扱いを料金ページで説明しています。サブスクリプションは App Store／Google Play の設定で管理・解約できます。'),
             ('出したあとも直し続ける', f'最近の更新日（App Store）<ul class="updates">{rows}</ul>')]
    body = ''.join(f'<article data-rise style="--i:{i}"><span class="no">0{i + 1}</span><h3>{h}</h3><div>{d}</div></article>' for i, (h, d) in enumerate(cards))
    return f'<section class="sec trust veil">{bg("planes")}<div class="paper-plane" data-live aria-hidden="true"><svg viewBox="0 0 80 60"><path fill="#fff" stroke="#8db9e6" stroke-width="2" d="m2 28 76-26-30 54-12-20Z"/><path fill="#dcecfb" stroke="#8db9e6" stroke-width="2" d="m78 2-42 34 12 20Z"/></svg></div><div class="br-wrap">{head("信頼のために", "安心して使ってもらうために、<br><mark>決めていること</mark>。")}<div class="trust-grid">{body}</div></div></section>'
 

def maker():
    cards = ''.join(f'<a class="g-card" href="{u}"><strong>{a}</strong><span>{b}</span></a>' for u, a, b in [('/travel/story.html', '車旅の記録', '47都道府県、約5万kmを走った旅のこと。'), ('/camping.html', 'キャンピングカーDIY', '3Dの間取りを見る。内装やレイアウト、作る順番を体験。'), ('/maintenance.html', '整備', '3Dで愛車の仕組みを知る。部品と動力のつながり、整備の記録まで。')])
    return f'''<section class="sec maker veil" id="maker">{bg("desk")}<div class="br-wrap maker-grid"><div>{head("つくり手", "ひとりの親が、<br><mark>家族と一緒に</mark>、<br>つくっています。", "TrailFusion AI は、湯浅 浩章（Hiro）の個人開発スタジオです。家族で中学受験に向き合い、親子で日本中を車で旅し、キャンピングカーを自分の手で作ってきました。その「困った」と「楽しい」を、アプリにしています。", False)}
<dl class="maker-nums"><div><dt>App Store掲載数<br><small>{DATE.replace("-", "/")}時点・日本</small></dt><dd data-count="{APP_COUNT}">{APP_COUNT}</dd></div><div><dt>車で旅した都道府県</dt><dd data-count="47">47</dd></div><div><dt>走った距離</dt><dd>約5万km</dd></div></dl>
<div class="actions"><a class="btn btn-sub" href="/about/">つくり手について →</a><a class="btn btn-sub" href="/partners/">協業のご相談 →</a></div></div>
<div class="garage" data-live><picture class="bg garage-bg" aria-hidden="true"><source media="(max-width:720px)" srcset="/assets/brand/bg/garage-m.webp"><img src="/assets/brand/bg/garage.webp" alt="" loading="lazy" decoding="async"></picture><span class="garage-van" aria-hidden="true">{VAN}</span><div class="garage-in"><span class="tag">つくり手のガレージ</span>
<h3>アプリの外の、<br>つくり手の時間。</h3><p>アプリではありませんが、アプリづくりの原点になった趣味の記録です。</p><div class="g-cards">{cards}</div><a class="text-link" href="/garage/">ガレージをのぞく →</a></div></div></div></section>'''


FAQ = [('TrailFusion AI はだれが運営していますか？', '湯浅 浩章による個人開発スタジオです。App Store に表示されるアプリの提供者名は「hiroaki yuasa」です。'),
       ('アプリは無料ですか？', 'すべて無料でダウンロードできます。一部の機能や教材はアプリ内課金です。内容と価格は各アプリの購入画面でご確認ください。'),
       ('高校受験の教材はどこから使えますか？', f'合格！クエストの中にあります。数学・英語・国語・理科・社会の5教科（{HS_UNITS}単元）を、教材の一覧から選んで始められます。すでにアプリをお使いの方は、最新版に更新してください。'),
       ('問い合わせはどこからできますか？', 'サポートページ、またはメール（trailfusionai@gmail.com）からお問い合わせください。アプリ別の利用規約とプライバシーポリシーもサポートページにまとめています。'),
       ('ハイエース整備やキャンピングカーDIYのページはどこにありますか？', 'このページの「つくり手のガレージ」にある「キャンピングカーDIY」から3Dの間取り、「整備」から3Dで愛車の仕組みを直接開けます。制作ガイドや整備記録も、それぞれのページから使えます。'),
       ('以前の理科・国語のアプリを使っています。', '購入・学習記録の扱いはアプリや購入商品によって異なります。アプリ内の案内と料金・購入ガイドをご確認ください。')]


# What each account is for; addresses come from scripts/add-social-links.mjs.
FOLLOW = [('instagram', 'Instagram', 'https://www.instagram.com/trailfusionai/', '受験の一問一答を、<br>短い動画で。'), ('tiktok', 'TikTok', 'https://www.tiktok.com/@trailfusionai', 'すきま時間に、<br>ちいさなクイズ。'),
          ('x', 'X（Twitter）', 'https://x.com/trailfusionai', 'アプリの最新情報を、<br>いちはやく。'), ('threads', 'Threads', 'https://www.threads.com/@shevchenkofun', 'つくり手の、<br>ふだんのひとこと。'),
          ('youtube', 'YouTube', 'https://www.youtube.com/@VAN_OASIS', '車旅とものづくりを、<br>動画でゆっくり。')]


def follow():
    link = lambda i, n, u, body: f'<a class="{{}}" data-platform="{i}" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{n}の公式プロフィールを新しいタブで開く">{body}</a>'
    cards = ''.join(f'<li data-rise style="--i:{k}">' + link(i, n, u, f'<i><svg viewBox="0 0 24 24" aria-hidden="true"><use href="/assets/icons/social.svg#{i}"/></svg></i><strong>{n}</strong><span>{t}</span><b>フォローする</b>').format('f-card') + '</li>' for k, (i, n, u, t) in enumerate(FOLLOW))
    return f'<section class="sec follow veil" id="follow">{bg("planes")}<div class="br-wrap">{head("公式SNS", "つづきは、<br><mark>SNSで会おう</mark>。", "クイズも、新しいアプリも、旅のことも。好きな場所でフォローしてください。")}<ul class="f-cards" data-live>{cards}</ul></div></section>'


def hero_social():
    return '<p class="hero-social"><span>フォローする</span>' + ''.join(f'<a class="tf-social-link" data-platform="{i}" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{n}の公式プロフィールを新しいタブで開く"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="/assets/icons/social.svg#{i}"/></svg></a>' for i, n, u, _ in FOLLOW) + '</p>'


def ending():
    items = ''.join(f'<details data-rise style="--i:{i}"><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))
    return f'''<section class="sec faq-sec veil">{bg("mailbox")}<div class="br-wrap narrow">{head("よくある質問", "はじめての方へ。")}<div class="faq">{items}</div></div></section>
<section class="closing" data-closing>{bg("hero")}<div class="mist" aria-hidden="true"><i></i><i></i></div><div class="br-wrap"><div class="closing-rika">{rika("t05_cheer")}</div><div class="closing-card"><h2>つぎの冒険は、<br>きみの番。</h2><p>合格！クエストは無料でダウンロードできます。</p>{stores("quest", "home-closing")}
<p class="fine">アプリ内課金・広告あり。対応端末・教材・機能はOSや配信バージョンによって異なります。</p></div></div></section>'''


def companion():
    stages = ''.join(rika(f't{n}_walk', f'stage-{i}') for i, n in enumerate(('01', '03', '05', '08', '10')))
    return (f'<div class="trail" aria-hidden="true"><span class="trail-line"><i></i></span><span class="trail-rika">{stages}</span></div>'
            '<button type="button" class="motion-toggle" data-motion hidden><span aria-hidden="true"></span><b>動きを止める</b></button><canvas class="confetti" aria-hidden="true"></canvas>')


def home(text):
    body = hero() + goals() + units() + highschool() + quiz() + growth() + kingdom() + proof() + apps() + trust() + maker() + follow() + ending() + companion()
    start, end = text.index('<main id="main">') + len('<main id="main">'), text.index('<!-- tf-business-main:start -->')
    text = text[:start] + body + text[end:]
    text = text.replace('18教材の学習アプリ「合格！クエスト」を中心に', f'中学受験・高校受験・大学受験・資格・語学の{len(COURSES)}教材が入った学習アプリ「合格！クエスト」を中心に')
    text = re.sub(r'<!-- quest-gallery:assets:start -->.*?<!-- quest-gallery:assets:end -->', '', text, flags=re.S)
    block = (f'<!-- home-motion:start --><script>(function(d){{try{{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo");else d.classList.add("qg-still")}}catch(e){{d.classList.add("mo")}}}})(document.documentElement)</script>'
             f'<link rel="stylesheet" href="/assets/css/home-motion.css?v={version("assets/css/home-motion.css")}"><script defer src="/assets/js/home-motion.js?v={version("assets/js/home-motion.js")}"></script><!-- home-motion:end -->' + ug.head_assets())
    text = re.sub(r'<!-- home-motion:start -->.*?<!-- home-motion:end -->', '', text, flags=re.S)
    # The replaced sections were the only users of the older Quest entry styles on this page.
    text = re.sub(r'<!-- quest-material:assets:start -->.*?<!-- quest-material:assets:end -->', '', text, flags=re.S)
    return text.replace('</head>', block + '</head>', 1)


def main():
    from highschool import page
    targets = {'index.html': home((ROOT / 'index.html').read_text()), 'quest/highschool/index.html': page()}
    stale = [p for p, t in targets.items() if not (ROOT / p).is_file() or (ROOT / p).read_text() != t]
    if '--check' in sys.argv:
        print('stale:', stale or 'none')
        raise SystemExit(bool(stale))
    for p in stale:
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_text(targets[p])
    print('wrote', stale)


if __name__ == '__main__':
    main()
