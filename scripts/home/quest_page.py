"""Build /quest/, the 合格！クエスト page.

The moving scenes come from this file. The older sections (収録数・4科・料金・FAQ …) stay in quest/index.html between
<!-- quest-keep:NAME:start --> and <!-- quest-keep:NAME:end -->, so courses27.py and content_consistency.py can still edit
them in place. Everything else inside <main> is rewritten. Called by build.py; see docs/brand/home-motion.md.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'quest'))
import unit_gallery as ug
from data import CITY, CITY_SMALL, COURSES, DATE_JA, GOALS, HS, QUIZ, SPRITE
from kit import ASSETS, CHECK, ROOT, bg, MOTION_FIRST, esc, pic, rating, rika, version

HS_UNITS, HS_Q = sum(s['units'] for s in HS), sum(s['questions'] for s in HS)


def head(tag, title, lead='', center=True, cls=''):
    lead = f'<p class="q-lead" data-rise>{lead}</p>' if lead else ''
    return f'<div class="sec-head{" center" if center else ""} {cls}"><span class="tag" data-rise>{tag}</span><h2 data-rise>{title}</h2>{lead}</div>'


# ---------------------------------------------------------------- Rika grows up
STAGES = [('赤ちゃん', 'はじめの一歩', 't01_cheer'), ('幼稚園', 'なんでも、ふしぎ', 't02_wave'), ('小学生', '元気に登校', 't03_walk'), ('中学生', 'できる！がふえる', 't04_cheer'), ('高校生', '夢に向かって', 't05_wave'),
          ('大学卒業', 'がんばった証', 't06_hop'), ('研究者', 'なぞを解く', 't07_look'), ('騎士隊長', 'たよれる存在', 't08_wave'), ('王さま', '国を、みちびく', 't09_stretch'), ('星の大賢者', 'ここが、てっぺん', 't10_cheer')]
FILM = json.loads((ROOT / 'assets/home/rika/growth.json').read_text())


def film():
    """One continuous shot, baby to great sage. The mp4 holds colour above and transparency below; quest-landing.js joins them in WebGL."""
    names = '|'.join(n for n, _, _ in STAGES)
    return (f'<div class="film" data-film="/assets/home/rika/growth.mp4?v={FILM["version"]}" data-starts="{",".join(str(v) for v in FILM["starts"])}" data-length="{FILM["seconds"]}" data-names="{names}" role="img" aria-label="リカちゃんが、赤ちゃんから学生、王さま、星の大賢者へと成長していくアニメーション">'
            f'<img src="/assets/home/rika/growth.webp" width="720" height="864" alt="" decoding="async"><canvas width="720" height="864" aria-hidden="true"></canvas></div>'
            f'<p class="film-lv" aria-hidden="true"><b>Lv.<i data-lv>1</i></b><span data-lv-name>{STAGES[0][0]}</span><em><i data-lv-bar></i></em></p>')


def growth():
    steps = ''.join(f'<li style="--i:{i};--c:{c}" data-rise><div class="g-fig">{rika(s, lazy=True)}</div><div class="g-step"><b>Lv.{i * 10 + 1}<small>〜{i * 10 + 10}</small></b><strong>{n}</strong><span>{t}</span></div></li>'
                    for i, ((n, t, s), c) in enumerate(zip(STAGES, ('#157a73', '#2470b5', '#a35f00', '#46556f', '#2f519c', '#2857b5', '#2f6ca8', '#86600a', '#7a42b0', '#1d3f9a'))))
    return (f'<section class="ql sec growth veil" id="growth">{bg("v3-sky2", "quest")}<div class="br-wrap">{head("リカちゃんの成長", "解くほどに、<br><mark>リカちゃんが大きくなる</mark>。", "正解した問題がふえるとレベルが上がり、赤ちゃんから学生、そして王さまへ。さいごは、星の大賢者。")}</div>'
            f'<div class="g-scroll" tabindex="0" role="region" aria-label="リカちゃんの成長10段階"><ol class="g-stairs" data-live>{steps}</ol></div><p class="g-note br-wrap">合格！クエストの案内役、リカちゃんの新しいすがたです。アプリには、これからの更新でお届けします。</p></section>')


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
                  f'<a class="q-btn btn-main" href="{g["href"]}" data-growth-route="{g["route"]}">{g["name"]}の教材を見る <b aria-hidden="true">→</b></a>{more}</div></article>')
    return f'''<section class="ql sec goals veil" id="learning-goals" aria-label="学習の目的から選ぶ">{bg("v3-sky2", "quest")}
<div class="br-wrap">{head("目的から選ぶ", "いま、<mark>めざしているもの</mark>は？", "中学受験をめざす子どもから、高校生、資格を学ぶ大人まで。目的を選ぶと、ぴったりの教材へ進めます。")}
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
    return f"""<section class="ql units" id="units" data-pin="units">{bg("v3-sky2", "quest")}<div class="u-pin"><div class="walls" aria-hidden="true">{walls}</div>
<div class="u-cap one"><p>この絵ひとつが、<mark>1単元</mark>。</p></div><div class="u-cap all"><h2><small>合格！クエスト</small>ぜんぶで<br><b data-units>{total:,}</b>単元。</h2><p>{len(COURSES)}教材・約{ug.TOTAL["questions"] // 10000}万問。単元ぜんぶを、絵でならべました。</p></div></div></section>
<section class="ql sec unit-book veil" id="courses" aria-label="教材と単元の一覧">{bg("v3-desk", "quest")}<div class="br-wrap">{head("単元ずかん", "目的を選んで、<mark>のぞいてみよう</mark>。", "教材ごとに、単元を絵で紹介します。教材の名前を押すと、実際の問題と全部の単元が見られます。")}</div>{ug.overview()}
<p class="note">{DATE_JA}確認の収録データ（無料・Pro対象を含む）。英語の試験別テスト（TOEIC・TOEFL・CET）は単元の数に含めていません。<a href="/quest/materials/">問題・図鑑の見本を大きく見る</a>・<a href="/quest/faq/">よくある質問</a></p></section>"""


# ---------------------------------------------------------------- high school (pinned)
def highschool():
    tabs = ''.join(f'<a class="hs-tab" href="#hs-{s["id"]}" data-hs="{i}" style="--c:{s["color"]}">{pic("logo/h-" + s["id"], eager=False)}<span>{s["name"]}</span></a>' for i, s in enumerate(HS))
    cards = ''
    for i, s in enumerate(HS):
        opts = ''.join(f'<li{" class=ok" if k == s["a"] else ""}><b>{"ABCD"[k]}</b>{esc(o)}</li>' for k, o in enumerate(s['options']))
        lang = ' lang="en"' if s['id'] == 'english' else ''
        cards += f'''<article class="hs-card" id="hs-{s["id"]}" style="--c:{s["color"]};--i:{i}"><header><strong>{s["name"]}</strong><span>{s["unit"]}</span><small>{s["units"]}単元・{s["questions"]:,}問</small></header>
<div class="wipe">{pic(f"q/{s['kind']}-before", f"{s['name']}の問題の絵（解く前）")}{pic(f"q/{s['kind']}-after", f"{s['name']}の解説の絵（答えと理由）", "after")}<i class="wipe-line" aria-hidden="true"></i></div>
<p class="hs-q"{lang}>{esc(s["q"])}</p><ol class="hs-opts"{lang}>{opts}</ol><p class="hs-why"><b>解説</b>{esc(s["why"])}</p><span class="q-stamp" aria-hidden="true">正解！</span></article>'''
    return f'''<section class="ql hs" id="highschool" data-pin="hs">{bg("v3-meadow", "quest")}<div class="petals" data-live aria-hidden="true">{"".join(f'<i style="--x:{(i * 37) % 100};--s:{6 + (i * 5) % 7};--t:{9 + (i * 7) % 8}s;--l:{-(i * 13) % 17}s"></i>' for i in range(22))}</div>
<div class="hs-pin"><div class="br-wrap hs-grid"><div class="hs-copy"><span class="tag"><span class="new">NEW</span>高校受験</span>
<h2>高校受験の5教科、<br><mark>ぜんぶ入りました。</mark></h2>
<p class="q-lead">中1の復習から、難関校の発展まで。問題の絵が、答えたとたんに「なぜそうなるか」の絵に変わります。</p>
<div class="hs-tabs" role="group" aria-label="教科を選ぶ">{tabs}</div>
<dl class="hs-nums"><div><dt>教科</dt><dd data-count="5">5</dd></div><div><dt>単元</dt><dd data-count="{HS_UNITS}">{HS_UNITS}</dd></div><div><dt>問題</dt><dd data-count="{HS_Q}">{HS_Q:,}</dd></div></dl>
<div class="q-actions"><a class="q-btn btn-main pink" href="/quest/highschool/" data-growth-route="highschool">高校受験の教材を見る <b aria-hidden="true">→</b></a></div>
<p class="q-fine">単元数・問題数は{DATE_JA}確認（無料・Pro対象を含む）。問題は自作で、過去問集ではありません。</p></div>
<div class="hs-deck">{cards}</div></div></div></section>'''


# ---------------------------------------------------------------- playable quiz
def quiz():
    cards = ''
    for i, q in enumerate(QUIZ):
        opts = ''.join(f'<button type="button" data-k="{k}">{"<b>" + "ABCD"[k] + "</b>"}{o}</button>' for k, o in enumerate(q['options']))
        cards += f'''<article class="try-card{" on" if i == 0 else ""}" data-try-answer="{q["a"]}"><p class="try-tag">{q["tag"]}<span>{i + 1} / {len(QUIZ)}</span></p><h3>{q["q"]}</h3>
<div class="wipe"><img src="{q["before"]}" alt="問題の絵" width="778" height="349" loading="lazy" decoding="async"><img src="{q["after"]}" alt="" class="after" width="778" height="349" loading="lazy" decoding="async"></div>
<div class="try-opts">{opts}</div><div class="try-result" role="status" aria-live="polite" data-why="{esc(q["why"])}"></div></article>'''
    return f'''<section class="ql sec try veil" id="try">{bg("v3-confetti", "quest")}<div class="br-wrap">{head("やってみよう", "1問だけ、<mark>解いてみる？</mark>", "タップしたら、すぐ答え合わせ。アプリと同じ問題です。")}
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


def land():
    """The green plot with crossing roads that every building stands on."""
    c, top, bot = VIEW_W / 2, TOP, TOP + N * TILE_H
    mid = (top + bot) / 2
    road = ''.join(f'<path d="M{c + (a - 0) * TILE_W / 2:.0f} {top + a * TILE_H / 2:.0f} L{c + (a - N) * TILE_W / 2:.0f} {top + (a + N) * TILE_H / 2:.0f}"/><path d="M{c - a * TILE_W / 2:.0f} {top + a * TILE_H / 2:.0f} L{c + (N - a) * TILE_W / 2:.0f} {top + (N + a) * TILE_H / 2:.0f}"/>' for a in (3.4, 10.6))
    return (f'<svg class="ground" viewBox="0 0 {VIEW_W:.0f} {VIEW_H:.0f}" aria-hidden="true"><defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#b5e88a"/><stop offset="1" stop-color="#7fcf74"/></linearGradient></defs>'
            f'<path fill="#b88a5c" d="M0 {mid:.0f} L{c:.0f} {bot:.0f} V{bot + 120:.0f} L0 {mid + 90:.0f}Z"/><path fill="#966c46" d="M{VIEW_W:.0f} {mid:.0f} L{c:.0f} {bot:.0f} V{bot + 120:.0f} L{VIEW_W:.0f} {mid + 90:.0f}Z"/>'
            f'<path fill="url(#gr)" d="M{c:.0f} {top:.0f} L{VIEW_W:.0f} {mid:.0f} L{c:.0f} {bot:.0f} L0 {mid:.0f}Z"/><g stroke="#f4ead2" stroke-width="54">{road}</g><g stroke="#fff" stroke-width="5" stroke-dasharray="26 26">{road}</g></svg>')


def kingdom():
    built = ''
    for k, (s, i, j, n) in enumerate(CITY):
        built += f'<span class="bld" data-at="{.06 + k * .058:.3f}" style="{place(s, i, j, n)}">{pic("city/" + s)}</span>'
    for k, (s, i, j) in enumerate(CITY_SMALL):
        built += f'<span class="bld tiny" data-at="{.03 + k * .07:.3f}" style="{place(s, i, j, 1)}">{pic("city/" + s)}</span>'
    home = ''
    for s, at, n in [('sym_1', 0, 1.2), ('sym_5', .3, 1.3), ('sym_18', .55, .64), ('sym_30', .8, .66)]:
        home += f'<span class="home" data-at="{at}" style="{place(s, 4, 4, 6, n)}">{pic("city/" + s, "育った王国の宮殿" if s == "sym_30" else "")}</span>'
    ground = land()
    steps = [('問題を、<br><mark>1問</mark>。', '正解すると、コインがもらえます。'), ('もう<mark>1問</mark>。', 'コインがたまると、建物が建ちます。'),
             ('きのうより、<br><mark>すこし広く</mark>。', '城、観覧車、ロケット。街がにぎやかになってきました。'), ('気づけば、<br><mark>自分だけの王国</mark>。', '学んだぶんだけ、王国が育つ。合格！クエストの「王国マップ」です。')]
    go = '<a class="q-btn btn-sub k-go" href="/quest/kingdom/">王国マップを見る <b aria-hidden="true">→</b></a>'
    caps = ''.join(f'<div class="cap" data-cap="{i}"><h2>{a}</h2><p>{b}</p></div>' if i == 0 else f'<div class="cap" data-cap="{i}"><p class="h2">{a}</p><p>{b}</p>{go if i == 3 else ""}</div>' for i, (a, b) in enumerate(steps))
    return f'''<section class="ql q-kingdom" id="kingdom-build" data-pin="kingdom">{bg("v3-sky2", "quest")}<div class="dusk" aria-hidden="true"></div><div class="k-pin">
<div class="k-caps br-wrap">{caps}</div>
<div class="k-world"><div class="k-float">{ground}{built}{home}<span class="k-cheer">{rika("t10_cheer")}</span></div></div>
<div class="k-hud" aria-hidden="true"><span>{pic("city/coin")}<b data-coins>0</b></span><span>ランク <b data-rank>1</b></span></div>
<p class="k-note">アプリの建物の絵を並べたイメージです。実際の街は、あなたの学び方で変わります。</p><canvas class="sky-fx" aria-hidden="true"></canvas></div></section>'''


def companion():
    stages = ''.join(rika(f't{n}_walk', f'stage-{i}') for i, n in enumerate(('01', '03', '05', '08', '10')))
    return (f'<div class="ql"><div class="trail" aria-hidden="true"><span class="trail-line"><i></i></span><span class="trail-rika">{stages}</span></div>'
            '<button type="button" class="motion-toggle" data-motion hidden><span aria-hidden="true"></span><b>動きを止める</b></button><canvas class="confetti" aria-hidden="true"></canvas></div>')


# ---------------------------------------------------------------- hero and page
def hero(copy):
    isles = [('city/c_st_science_2', 'a', 26), ('city/c_w_himeji', 'b', 40), ('city/c_shop_rainbow', 'c', 18), ('city/c_rocket', 'd', 54), ('city/c_shop_balloons', 'e', 34)]
    floats = ''.join(f'<span class="isle isle-{k}" data-depth="{d}"><span>{pic(n, eager=True)}</span></span>' for n, k, d in isles)
    coins = ''.join(f'<span class="coin coin-{i}">{pic("city/coin", eager=True)}</span>' for i in range(4))
    return f'''<section class="ql q-hero" id="top">{bg("v3-hero", "quest", eager=True)}<div class="mist" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="br-wrap q-hero-grid">{copy}
<div class="stage" data-stage>{floats}{coins}<div class="stage-rika" data-depth="10">{film()}</div>
<a class="flagship-card" href="#courses"><div class="flag-top"><img src="/assets/brand/quest/icon.webp" alt="合格！クエスト のアイコン" class="flag-icon" width="256" height="256" loading="eager" decoding="async"><div><strong>合格！クエスト</strong><small>受験・資格・語学</small>{rating("quest")}</div></div>
<dl class="flag-nums"><div><dt>中学受験</dt><dd>4教科</dd></div><div class="hot"><dt>高校受験</dt><dd>5教科</dd></div><div><dt>大学受験</dt><dd>10教材</dd></div></dl>
<span class="flag-go">全{ug.TOTAL["units"]:,}単元の一覧を見る <b aria-hidden="true">→</b></span></a></div></div></section>'''


KEEP = ('hero-copy', 'stats', 'school4', 'university', 'more-courses', 'experience', 'levels', 'kingdom', 'free', 'family', 'faq', 'download')


def university_links(text):
    """Courses with a page of their own are linked directly instead of to a tab of the group page."""
    for key, url in ug.PAGE.items():
        text = re.sub(rf'(<a (?:class="(?!qg-more)[^"]*" )?)href="[^"#]*#units-{key}"', lambda m: f'{m[1]}href="{url}"', text)
    return text


def page(text):
    kept = {}
    for name in KEEP:
        found = re.findall(rf'<!-- quest-keep:{name}:start -->.*?<!-- quest-keep:{name}:end -->', text, flags=re.S)
        assert len(found) == 1, f'quest/index.html: section {name} found {len(found)} times'
        kept[name] = found[0]
    k = kept.get
    main = (hero(k('hero-copy')) + goals() + k('stats') + units() + k('school4') + highschool() + k('university') + k('more-courses') + quiz() + k('experience') + k('levels')
            + growth() + kingdom() + k('kingdom') + k('free') + k('family') + k('faq') + k('download') + companion())
    start, end = text.index('<main id="main">') + len('<main id="main">'), text.index('</main>')
    text = text[:start] + university_links(main) + text[end:]
    for name in ('quest-material:assets', 'quest-gallery:assets', 'quest-landing:assets'):
        text = re.sub(rf'<!-- {name}:start -->.*?<!-- {name}:end -->', '', text, flags=re.S)
    assets = (f'<!-- quest-landing:assets:start -->{MOTION_FIRST}<link rel="stylesheet" href="/assets/css/quest-landing.css?v={version("assets/css/quest-landing.css")}">'
              f'<script defer src="/assets/js/quest-landing.js?v={version("assets/js/quest-landing.js")}"></script><!-- quest-landing:assets:end -->')
    return text.replace('</head>', assets + ug.head_assets() + '</head>', 1)
