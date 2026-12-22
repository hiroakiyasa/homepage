"""Build the story around the 3D studio in /camping.html. Standard library only; running it twice gives the same file.

  python3 scripts/camping/build.py

The studio itself (the four hiace-* scripts, its markup and its CSS) is never rewritten: this file checks their SHA-256 and
only adds sections before and after it. Texts are in story.tmpl / after.tmpl; steps, floor plans and videos are read from the studio.
"""
import hashlib, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; HERE = Path(__file__).parent; PAGE = ROOT / 'camping.html'
V = '20261222-1'; A = '/assets/camping-motion/'
STUDIO = {'hiace-launch': '', 'hiace-model': '', 'hiace-worker': '', 'hiace-app': ''}
STUDIO.update(json.loads((HERE / 'studio.sha256.json').read_text()))
page = PAGE.read_text(encoding='utf-8')
script = lambda key: re.search(rf'<script id="{key}"[^>]*>(.*?)</script>', page, re.S)[1]
for key, want in STUDIO.items():
    assert hashlib.sha256(script(key).encode()).hexdigest() == want, f'{key} changed: the studio must stay as it is'
model = script('hiace-model')
STEPS = json.JSONDecoder().raw_decode(model[model.index('const BUILD_STEPS=') + 18:])[0]
ROOMS = [dict(re.findall(r"(\w+):'((?:[^'])*)'", line)) for line in re.search(r'const LAYOUTS=\[\n(.*?)\n\];', model, re.S)[1].splitlines()]
SPOTS = json.loads((HERE / 'spots.json').read_text()); e = html.escape

PRINTS = [(1, 2, 'bare', 'ベース車の荷室（参考写真）', 554, 554), (6, 7, 'wood', '木を張った天井と壁', 620, 465), (8, 8, 'counterbuild', '製作途中のカウンター', 620, 465), (9, 9, 'counter', 'シンクまで続く天板', 620, 465),
          (10, 11, 'drawing', 'スライドベッドの手描き原案', 620, 465), (12, 12, 'work', '仕事をするときの席', 620, 899), (13, 13, 'cab', '前席の上の棚とモニター', 620, 465), (17, 17, 'heater', '施工中のFFヒーター', 620, 827), (21, 21, 'av', 'カーテンを閉めた夜', 620, 465)]
LOADS = [('LED照明', 10, 5), ('換気扇', 20, 6), ('冷蔵庫', 30, 24), ('スマホの充電', 20, 3), ('PCの充電', 65, 4), ('電子レンジ', 1000, .2)]
GEAR = [('寝る', '就寝設備', '寝床の広さと、車体への固定。'), ('料理する', '炊事設備', 'コンロを安全に置ける台。'), ('水を使う', '給排水設備', '給水と排水のタンクは別々に。'), ('しまう', '収納・テーブル', '走っても開かない収納。')]
ROAD = [('相談する', '車検証と改造の計画を持って、管轄の窓口へ。必要な設備と事前審査の有無を確かめます。'), ('そろえる', '平面図、側面図、寸法と重量の資料。材料や設備の証明も準備します。'), ('検査を受ける', '構造等変更検査などを予約。変えた設備、寸法、重量が、申告と合うかを見てもらいます。'), ('車検証を見る', '手続きのあと、用途、形状、定員の記載まで確かめて完了です。')]
CLIPS = [('wSBkspu0b-o', '朝、ベッドから空を見上げる', '朝', 'wood'), ('yDUakk_gexU', '週末、走り出した先で', '昼', 'sky'), ('NjLs6DgbKZ0', '日が落ちてからの車内タイム', '夜', 'av')]
STRIP = [('sky', '北海道・美瑛', 1280, 960), ('sea', '海沿いの夕暮れ', 1280, 960), ('snow', '雪の里', 900, 1200)]
CHAPTERS = [('why', 'なぜハイエースか', '広さ、部品、作る前の3つの質問'), ('layouts', '用途別の間取り', '平面図と、就寝人数'), ('base-car', 'ベース車選び', 'ボディ、駐車場、エンジン、年式'), ('foundation', '基礎工事', '制振、断熱、床下地、先行配線'), ('interior', '内装仕上げ', '天井、壁、照明、カーテン'),
            ('galley', '家具とギャレー', '固定、重さ、水まわり'), ('electrical', 'サブバッテリー', '容量、充電、ヒューズ、試験'), ('ff-heater', 'FFヒーター', '排気、燃料、一酸化炭素対策'), ('roof-ac', 'ルーフエアコン', '防水、補強、電源'), ('registration', '8ナンバー', '設備、書類、検査の日'), ('costs', '費用と失敗', '段階別の費用と、やり直し')]
OWN = {'why', 'base-car', 'foundation', 'interior', 'galley', 'costs'}  # old links such as camping.html#foundation land on these


def pic(name, alt, w, h, lazy=True, extra=''): return f'<img src="{A}{name}.webp" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy" if lazy else ""}{extra}>'.replace('loading=lazy', 'loading="lazy"')


phrases = lambda t: "".join(f"<span>{e(x)}</span>" for x in re.findall(r"[^、]+、?", t))  # lines break after a comma, never inside a word


def plan():
    (x0, y0), _, (x1, y1), _ = SPOTS['plan']; x0, x1, y0, y1 = x0 * 1200, x1 * 1200, y0 * 900, y1 * 900
    dim = lambda x, y, x2, y2, t, tx, ty: f'<path class="d" pathLength="1" d="M{x} {y}L{x2} {y2}"/><text x="{tx}" y="{ty}">{t}</text>'
    rect = lambda c, x, y, w, h: f'<rect class="{c}" pathLength="1" x="{x}" y="{y}" width="{w}" height="{h}"/>'
    return (f'<g transform="translate({x0:.1f} {y0:.1f}) scale({(x1 - x0) / 3540:.5f} {(y1 - y0) / 1730:.5f})">' + rect('f a', 100, 0, 2000, 500) + rect('f b', 100, 500, 1950, 270) + rect('f c', 100, 770, 1950, 960) + rect('f s', 2480, 150, 600, 1350) + rect('o', 0, 0, 3540, 1730)
            + '<path class="d" pathLength="1" d="M180 90H640V410H180ZM760 120H1180V400H760Z"/>' + dim(0, -150, 3540, -150, '3540', 1770, -190) + dim(-150, 0, -150, 1730, '1730', -330, 890)
            + ''.join(f'<text class="n{" m" if "×" in t or "270" in t else ""}" x="{x}" y="{y}">{t}</text>' for x, y, t in [(410, 285, 'シンク'), (970, 295, 'コンロ'), (1620, 215, '調理台'), (1620, 390, '2000 × 500'), (1075, 670, '就寝時に広げる 270'), (1075, 1220, 'ベッド'), (1075, 1400, '1950 × 960'), (2780, 790, '座席'), (2780, 960, '600 × 1350')]) + '</g>')


def ticks():
    out = [f'<b style="--n:{n}"{" class=five" if n % 5 == 0 else ""}>{n}</b>'.replace('class=five', 'class="five"') for n in range(23)]
    return ''.join(out) + '<b style="--n:23" class="five end">完成</b>'


part = {
    'steps': ''.join(f'<li data-n="{s["id"]}"><b>{s["id"]:02}</b><h3>{phrases(s["headline"])}</h3><p><strong>{e(s["title"])}</strong>{e(s["description"])}</p></li>' for s in STEPS[:]) + '<li data-n="23"><b>完成</b><h3><span>屋根をかぶせて、</span><span>出発。</span></h3><p>空っぽだった荷室が、眠れて、働けて、料理もできる一台になりました。</p></li>',
    'prints': ''.join(f'<figure data-a="{a}" data-b="{b}" style="--r:{(-1) ** i * (2 + i % 3)}deg">{pic("photo-" + k, t, w, h)}<figcaption>{t}</figcaption></figure>' for i, (a, b, k, t, w, h) in enumerate(PRINTS)),
    'ticks': ticks(), 'plan': plan(),
    'breakers': ''.join(f'<button type="button" aria-pressed="false" data-load="{round(w * h)}"><i aria-hidden="true"></i><b>{n}</b><small>{w}W × {str(h).rstrip("0").rstrip(".") if isinstance(h, float) else h}時間</small></button>' for n, w, h in LOADS),
    'cells': '<s></s>' * 9,
    'pins': ''.join(f'<button type="button" class="ca-pin-b" data-gear="{i}" aria-pressed="false" style="left:{SPOTS["cutaway"][(0, 1, 2, 4)[i]][0] * 100:.1f}%;top:{SPOTS["cutaway"][(0, 1, 2, 4)[i]][1] * 100:.1f}%"><i aria-hidden="true">＋</i><span>{n}</span></button>' for i, (n, _, _) in enumerate(GEAR)),
    'checks': ''.join(f'<li data-row="{i}"><i aria-hidden="true"></i><b>{t}</b><span>{d}</span></li>' for i, (_, t, d) in enumerate(GEAR)),
    'road': ''.join(f'<li data-rise><b>{i + 1}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(ROAD)),
    'windows': ''.join(f'<button type="button" class="ca-win" data-video="{v}" data-title="{t}" data-rise><span class="ca-glass">{pic("photo-" + k, "", 620, 465)}<em>{w}</em><i aria-hidden="true"></i></span><b>{t}</b></button>' for v, t, w, k in CLIPS),
    'strip': ''.join(f'<figure>{pic("photo-" + k, t + "に停めたハイエース", w, h)}<figcaption>{t}</figcaption></figure>' for k, t, w, h in STRIP),
    'chips': ''.join(f'<button type="button" data-room="{r["id"]}" aria-pressed="{str(i == 0).lower()}">{r["label"]}</button>' for i, r in enumerate(ROOMS)),
    'tops': ''.join(f'<img data-of="{r["id"]}" data-time="{t}" class="{"on" if (i, t) == (0, "day") else ""}" src="{A}plan-{r["id"]}-{t}.webp" alt="{r["label"]}の間取りを上から見た3D（{"夜" if t == "night" else "昼"}）" width="1240" height="560" loading="lazy">' for i, r in enumerate(ROOMS) for t in ('day', 'night')),
    'rooms': ''.join(f'<div data-of="{r["id"]}"{" class=on" if i == 0 else ""}><h3>{r["tag"]}</h3><p>{r["desc"]}</p><p class="ca-sleep">{r["sleep"]}</p><button type="button" class="ca-btn" data-board="{r["id"]}">この部屋に乗り込む</button></div>'.replace('class=on', 'class="on"') for i, r in enumerate(ROOMS)),
    'chapters': ''.join(f'<li{f" id={chr(34)}{k}{chr(34)}" if k in OWN else ""}><a href="/camping-guide.html#{k}"><b>{i + 1}</b><strong>{t}</strong><span>{d}</span></a></li>' for i, (k, t, d) in enumerate(CHAPTERS)),
}
fill = lambda name: re.sub(r'>\n\s*<', '><', re.sub(r'\{\{(\w+)\}\}', lambda m: part[m[1]], (HERE / name).read_text()).strip())
story, after = fill('story.tmpl'), fill('after.tmpl').replace('<li id="galley">', '<li id="galley"><span id="furniture"></span>')

# ---- head
mine = ('<!-- camping-motion:head --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo","ca-on")}catch(e){d.classList.add("mo","ca-on")}})(document.documentElement)</script>'
        '<link rel="preload" as="image" media="(min-width:768px)" href="/assets/media/ffba92eed86e975c78-1400.webp">'
        '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&amp;text=0123456789&amp;display=swap" rel="stylesheet">'
        f'<link rel="stylesheet" href="/assets/css/camping-motion.css?v={V}"><script defer src="/assets/js/camping-motion.js?v={V}"></script><!-- /camping-motion:head -->')
page = re.sub(r'<!-- camping-motion:head -->.*?<!-- /camping-motion:head -->', '', page, flags=re.S).replace('</head>', mine + '</head>', 1)
page = re.sub(r'(<meta content=")[^"]*(" property="og:image"/>)', r'\1https://trailfusionai.com/assets/camping-motion/og.jpg\2', page)

# ---- body: one <main> holds the story, the studio and the chapters; the studio's own title becomes an h2
page = re.sub(r'(class="launch-poster"[^>]*?)loading="lazy"', r'\1loading="eager"', page, count=1)  # the studio waits for this picture before it starts; it is no longer in the first screen
counter = re.search(r'<div class="tf-preserved-counter">.*?</div>', page, re.S)[0]
page = page.replace(counter, '', 1)
page = re.sub(r'<!-- camping-motion:(story|after) -->.*?<!-- /camping-motion:\1 -->', '', page, flags=re.S)
page = page.replace('<div id="tf-main"></div>', '<main id="tf-main">', 1)
page = page.replace('<main class="detail-section" id="detail" tabindex="-1">', '<section aria-label="この場面の解説" class="detail-section" id="detail" tabindex="-1">', 1)
page = page.replace('<div aria-live="polite" id="detail-panel"></div></main>', '<div aria-live="polite" id="detail-panel"></div></section></main>', 1)
page = page.replace('<h1>空と海のあいだに、<br/><em>もうひとつの、わが家。</em></h1>', '<h2>空と海のあいだに、<br/><em>もうひとつの、わが家。</em></h2>', 1)
page = page.replace('<main id="tf-main">', f'<main id="tf-main"><!-- camping-motion:story -->{story}<!-- /camping-motion:story -->', 1)
tail = '<div aria-live="polite" id="detail-panel"></div></section>'
assert page.count(tail) == 1
page = page.replace(tail, f'{tail}<!-- camping-motion:after -->{after}{counter}<!-- /camping-motion:after -->', 1)
page = re.sub(r'(<!-- /camping-motion:story -->)\s*', r'\1\n', page)
assert page.count('<h1') == 1 + script('hiace-app').count('<h1') + model.count('<h1') and page.count('id="hiace-atelier"') == 1
for key, want in STUDIO.items(): assert hashlib.sha256(re.search(rf'<script id="{key}"[^>]*>(.*?)</script>', page, re.S)[1].encode()).hexdigest() == want
PAGE.write_text(page, encoding='utf-8')
print('camping.html', len(page.encode()) // 1024, 'KB, story', len(story.encode()) // 1024, 'KB')
