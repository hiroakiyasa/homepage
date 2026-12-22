"""Illustrated question samples and unit lists shared by the home page and the Quest pages.

  python3 scripts/quest/unit_gallery.py          write the marked blocks
  python3 scripts/quest/unit_gallery.py --check  exit 1 when a page is stale

Data: docs/quest/unit-gallery.json (units and counts) and unit-gallery-picks.json (real questions), both made by
prepare-unit-gallery.py. Only the text between the quest-gallery markers and the existing .unit-groups lists change.
"""
import hashlib, html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'docs/quest/unit-gallery.json').read_text())
PICKS = json.loads((ROOT / 'docs/quest/unit-gallery-picks.json').read_text())
COURSES, TOTAL = DATA['courses'], DATA['total']
DATE_JA = '2026年12月20日'
TESTS = {'TOEIC', 'TOEFL', 'CET4', 'CET6'}
NAMES = {'j-science': '理科', 'j-social': '社会', 'j-kokugo': '国語', 'j-math': '算数', 'h-math': '数学', 'h-english': '英語', 'h-kokugo': '国語', 'h-science': '理科', 'h-social': '社会',
         'u-eng': '英語', 'u-math': '数学ⅠA', 'u-info': '情報Ⅰ', 'u-phys': '物理', 'u-chem': '化学', 'u-bio': '生物', 'u-jhist': '日本史', 'u-whist': '世界史', 'u-geo': '地理', 'u-civics': '公共・政経',
         'takken': '宅建士', 'fp': 'FP', 'boki': '簿記', 'itpass': 'ITパスポート', 'spi3': 'SPI3', 'driver': '運転免許', 'english': '英語', 'japanese': '日本語'}
GROUPS = {'junior': ('中学受験', '/quest/juken/', '#246ac0'), 'high': ('高校受験', '/quest/highschool/', '#c23a6b'), 'univ': ('大学受験', '/quest/university/', '#11796d'),
          'work': ('資格・就職', '/quest/qualifications/', '#7950a8'), 'lang': ('語学', '/quest/languages/', '#956117')}
MEMBERS = {g: [k for k in NAMES if (k[:2] == p if p else k in ks)] for g, p, ks in
           [('junior', 'j-', ()), ('high', 'h-', ()), ('univ', 'u-', ()), ('work', '', ('takken', 'fp', 'boki', 'itpass', 'spi3', 'driver')), ('lang', '', ('english', 'japanese'))]}
COLORS = ['#2f7fd6', '#1f9463', '#c0562a', '#6d5bd0', '#b3702a', '#c23a6b', '#11796d', '#8a5a00']
SINGLE = {'quest/juken/science': 'j-science', 'quest/juken/social': 'j-social', 'quest/juken/kokugo': 'j-kokugo', 'quest/juken/math': 'j-math',
          'quest/courses/science': 'j-science', 'quest/courses/social': 'j-social', 'quest/courses/japanese-language': 'j-kokugo', 'quest/courses/math': 'j-math',
          'quest/courses/takken': 'takken', 'quest/courses/fp': 'fp', 'quest/courses/bookkeeping': 'boki', 'quest/courses/it-passport': 'itpass', 'quest/courses/spi3': 'spi3',
          'quest/courses/driver-license': 'driver', 'quest/courses/english': 'english', 'quest/courses/japanese': 'japanese',
          'quest/university/information': 'u-info', 'quest/university/math-ia': 'u-math', 'quest/university/geography': 'u-geo', 'quest/university/japanese-history': 'u-jhist',
          'quest/university/chemistry': 'u-chem', 'quest/university/physics': 'u-phys', 'quest/university/english': 'u-eng', 'quest/university/biology': 'u-bio',
          'quest/university/world-history': 'u-whist', 'quest/university/civics': 'u-civics',
          'quest/highschool/math': 'h-math', 'quest/highschool/english': 'h-english', 'quest/highschool/kokugo': 'h-kokugo', 'quest/highschool/science': 'h-science', 'quest/highschool/social': 'h-social'}
PAGE = {}
for _path, _key in SINGLE.items():
    PAGE.setdefault(_key, f'/{_path}/')  # the course's own page, when it has one
HUBS = {'quest/juken': 'junior', 'quest/university': 'univ', 'quest/qualifications': 'work', 'quest/languages': 'lang'}
# Number-entry questions: the card needs the given condition and the answer written out.
FIX = {'I10-40-Q02': ('f(x)＝x²−6x＋5 を平方完成し、グラフの頂点の座標を求めよ。', '頂点は (3, −4)', 'x²−6x＋5＝(x−3)²−4 と変形すると、頂点がそのまま読み取れます。'),
       'I18-40-Q08': ('単位円の上半分で、角が90°のとき対応する点はB(0, 1)。sin90° と cos90° を求めよ。', 'sin90°＝1、cos90°＝0', '円のいちばん上の点なので、高さ（sin）は1、横の位置（cos）は0です。'),
       'I23-40-Q06': ('長さ10m、傾斜角30°の坂道。高さの差を水平距離で割った値を求めよ。', '√3／3', '高さと水平距離の比は、傾斜角のタンジェント（tan30°）に等しくなります。'),
       'A12-40-Q08': ('AB＝6、AC＝8、BC＝10の直角三角形ABCの半周長sを求めよ。', 's＝12', '3辺の和 6＋8＋10＝24 の半分が半周長です。')}
esc = lambda s: html.escape(s, quote=True)
asset = lambda p: f'{p}?v={hashlib.sha256((ROOT / p.lstrip("/")).read_bytes()).hexdigest()[:10]}'
plain = lambda s: re.sub(r'(?<=[一-龯々ヶ])\[[ぁ-んァ-ヶー]+\]', '', s or '')


def clean_q(t):
    t = re.sub(r'^【[^】]*】', '', plain(t)); t = re.sub(r'^[^：。]{2,14}の演習ケース\d+：', '', t)
    t = re.sub(r'^(実務上の[^、]{2,12}、|案内文の意味を確認すると、|When checking a report, )', '', t)
    return re.sub(r'_{3,}|＿{3,}', '（　　）', t).strip()


def why(t):
    t = re.sub(r'\$([^$]*)\$', r'\1', plain(t)).replace('\n', ' '); t = re.sub(r'^正解は[「『]?[^。]{1,40}?[」』]?です。', '', t).strip()
    out = ''
    for s in re.findall(r'[^。]+。?', t):
        if out and len(out + s) > 92: break
        out += s
    return out.strip()


def samples(key):
    return [g | {'cid': COURSES[key]['id']} for g in PICKS[COURSES[key]['id']]]


def picture(g, side, cls='', alt=''):
    name = g['kind'] + ('-' + side)
    return f'<img src="/assets/quest/samples/{name}.webp" alt="{esc(alt)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} width="560" height="290" loading="lazy" decoding="async">'


def card(g, key):
    en = ' lang="en"' if key in ('h-english', 'u-eng', 'english') and not re.search('[ぁ-ん]', g['q']) else ''
    has_after = not g.get('single')
    art = f'<div class="qg-art">{picture(g, "before", alt=g["unit"] + "の問題の絵")}{picture(g, "after", "after", g["unit"] + "の解説の絵") if has_after else ""}<span class="qg-flag" aria-hidden="true">？</span></div>'
    if g['kind'] in FIX:
        q, answer, reason = FIX[g['kind']]; opts = ''
    else:
        q, reason = clean_q(g['q']), why(g['exp']); answer = plain(g['options'][g['a']])
        opts = f'<ol class="qg-opts"{en}>' + ''.join(f'<li{" data-ok" if i == g["a"] else ""}>{esc(plain(o))}</li>' for i, o in enumerate(g['options'])) + '</ol>'
    return (f'<article class="qg-card">{art}<div class="qg-text"><p class="qg-unit">{esc(plain(g["unit"]))}</p><h4{en}>{esc(q)}</h4>{opts}'
            f'<details><summary><span class="q">答えを見る</span><span class="a">とじる</span></summary><p><strong>{esc(answer)}</strong>{esc(reason)}</p></details></div></article>')


def unit_lists(key, opened=True):
    """Same markup as before (.unit-groups > details.unit-group > li > span + small) plus a picture per unit."""
    out = ''
    for i, d in enumerate(COURSES[key]['domains']):
        test = d['name'] in TESTS
        rows = ''.join(f'<li>{"" if test else f"""<img src="/assets/quest/units/{key}/{u["id"]}.webp" alt="" width="112" height="112" loading="lazy" decoding="async">"""}<span>{esc(u["name"])}</span><small>{u["q"]}問</small></li>' for u in d['units'])
        label = f'{len(d["units"])}{"テスト" if test else "単元"}'
        out += f'<details class="unit-group{" text" if test else ""}" style="--c:{COLORS[i % len(COLORS)]}"{" open" if opened and not test else ""}><summary><span>{esc(d["name"])}</span><small>{label}</small></summary><ul>{rows}</ul></details>'
    return f'<div class="unit-groups pic">{out}</div>'


def river(keys, rows=2):
    """Drifting rows of real question pictures. Decorative: the same cards are readable below."""
    per = [samples(k) for k in keys]
    pool = [g for group in zip(*[v + [None] * (6 - len(v)) for v in per]) for g in group if g and not g.get('single')]
    pool = (pool * 3)[:max(16, min(len(pool), 24))]
    lines = [pool[i::rows] for i in range(rows)]
    out = ''
    for i, line in enumerate(lines):
        tiles = ''.join(f'<span class="qg-tile">{picture(g, "before")}{picture(g, "after", "after")}</span>' for g in line)
        out += f'<div class="qg-row r{i % 3}"><div>{tiles}</div><div>{tiles}</div></div>'
    return f'<div class="qg-river" aria-hidden="true" data-qg-live>{out}</div>'


def numbers(keys, first=True):
    u, q = sum(COURSES[k]['units'] for k in keys), sum(COURSES[k]['questions'] for k in keys)
    a = f'<div><dt>教材</dt><dd data-n="{len(keys)}">{len(keys)}</dd></div>' if len(keys) > 1 else ''
    return f'<dl class="qg-nums">{a}<div><dt>単元</dt><dd data-n="{u}">{u:,}</dd></div><div><dt>問題</dt><dd data-n="{q}">{q:,}</dd></div></dl>'


def hub(group):
    keys, (name, _, color) = MEMBERS[group], GROUPS[group]
    u, q = sum(COURSES[k]['units'] for k in keys), sum(COURSES[k]['questions'] for k in keys)
    tabs = ''.join(f'<button type="button" data-qg-tab="{k}" aria-pressed="{"true" if i == 0 else "false"}"><img src="/assets/home/logo/{k}.webp" alt="" width="224" height="224" loading="lazy" decoding="async"><span>{NAMES[k]}</span><small>{COURSES[k]["units"]}単元</small></button>' for i, k in enumerate(keys))
    panels = ''
    for k in keys:
        c = COURSES[k]
        tests = f'＋試験別テスト{c["tests"]:,}' if c['tests'] else ''
        panels += (f'<section class="qg-course" id="units-{k}" data-qg-course="{k}"><header><img src="/assets/home/logo/{k}.webp" alt="" width="224" height="224" loading="lazy" decoding="async"><div><h3>{name} {NAMES[k]}</h3>'
                   f'<p><b>{c["units"]}</b>単元{tests}<b>{c["questions"]:,}</b>問</p><p><a href="{PAGE[k]}">{NAMES[k]}の学び方と教材の内容を見る</a></p></div></header><h4 class="qg-sub">こんな問題で学びます</h4><div class="qg-cards">{"".join(card(g, k) for g in samples(k))}</div>'
                   f'<h4 class="qg-sub">{NAMES[k]}の単元、ぜんぶ。</h4>{unit_lists(k)}</section>')
    return f'''<section class="qg" id="gallery" data-qg style="--g:{color}">{river(keys)}<div class="qg-wrap"><div class="qg-head"><h2>{name}の{u}単元を、<br>ぜんぶ<mark>絵</mark>で。</h2><p>考えるための絵と、答えがわかる絵。教科を選ぶと、実際の問題と、すべての単元が見られます。</p>{numbers(keys)}</div>
<div class="qg-tools"><div class="qg-tabs" role="group" aria-label="教科・教材を選ぶ">{tabs}</div><label class="qg-search" hidden><span>単元をさがす</span><input type="search" placeholder="単元名を入力" autocomplete="off"><output aria-live="polite"></output></label></div>
{panels}<p class="qg-note">{DATE_JA}確認の収録データです（無料・Pro対象を含む）。問題数は教材内の重複を除いた件数、単元の問題数は単元ごとの出題数です。利用できる範囲は教材・配信版により異なります。{"英語の試験別テスト（TOEIC・TOEFL・CET）は単元の数に含めていません。" if "english" in keys else ""}</p></div></section>'''


def single(key):
    # Courses whose samples have no answer picture (listening scenes) have nothing for the drifting row.
    drift = river([key], 1) if any(not g.get('single') for g in samples(key)) else ''
    return f'''<section class="qg" id="gallery" data-qg style="--g:{COLORS[0]}">{drift}<div class="qg-wrap"><div class="qg-head"><h2>{NAMES[key]}の問題を、<mark>絵</mark>で。</h2><p>考えるための絵と、答えがわかる絵。実際の教材の問題です。</p>{numbers([key])}</div><div class="qg-cards">{"".join(card(g, key) for g in samples(key))}</div></div></section>'''


def overview():
    """All courses at a glance, grouped by goal. Used on the home page and /quest/."""
    tabs, panels = '', ''
    for i, (g, (name, url, color)) in enumerate(GROUPS.items()):
        keys = MEMBERS[g]; u = sum(COURSES[k]['units'] for k in keys)
        tabs += f'<button type="button" data-qg-tab="{g}" aria-pressed="{"true" if i == 0 else "false"}" style="--c:{color}">{name}<small>{u:,}単元</small></button>'
        rows = ''
        for k in keys:
            c = COURSES[k]; pool = [x for d in c['domains'] if d['name'] not in TESTS for x in d['units']]; n = 12
            pick = [pool[j * len(pool) // n] for j in range(n)]
            chips = ''.join(f'<li><img src="/assets/quest/units/{k}/{x["id"]}.webp" alt="" width="112" height="112" loading="lazy" decoding="async"><span>{esc(x["name"])}</span></li>' for x in pick)
            rows += (f'<article class="qg-line"><a class="qg-line-head" href="{PAGE.get(k) or f"{url}#units-{k}"}"><img src="/assets/home/logo/{k}.webp" alt="" width="224" height="224" loading="lazy" decoding="async"><span><strong>{NAMES[k]}</strong><small>{c["units"]}単元・{c["questions"]:,}問</small></span></a>'
                     f'<ul>{chips}</ul><a class="qg-more" href="{url}#units-{k}">のこり{c["units"] - n}単元も見る<b aria-hidden="true"> →</b></a></article>')
        panels += f'<section class="qg-goal" data-qg-course="{g}" style="--c:{color}" aria-label="{name}の教材と単元"><h3>{name}</h3>{rows}</section>'
    return f'<div class="qg qg-over" data-qg data-qg-first="junior"><div class="qg-wrap"><div class="qg-tools"><div class="qg-tabs text" role="group" aria-label="目的を選ぶ">{tabs}</div></div>{panels}</div></div>'


def head_assets():
    return f'<!-- quest-gallery:assets:start --><link rel="stylesheet" href="{asset("/assets/quest/quest-gallery.css")}"><script defer src="{asset("/assets/quest/quest-gallery.js")}"></script><!-- quest-gallery:assets:end -->'


def mark(block):
    return f'<!-- quest-gallery:start -->{block}<!-- quest-gallery:end -->'


def put(text, block):
    text = re.sub(r'<!-- quest-gallery:assets:start -->.*?<!-- quest-gallery:assets:end -->', '', text, flags=re.S)
    text = text.replace('</head>', head_assets() + '</head>', 1)
    if '<!-- quest-gallery:start -->' in text:
        return re.sub(r'<!-- quest-gallery:start -->.*?<!-- quest-gallery:end -->', lambda m: mark(block), text, flags=re.S)
    at = text.index('</section>', text.index('id="main"')) + len('</section>')  # right after the hero
    return text[:at] + mark(block) + text[at:]


def transform(rel, text):
    if rel in HUBS:
        return put(text, hub(HUBS[rel]))
    text = put(text, overview_section() if rel == 'quest' else single(SINGLE[rel]))
    if rel != 'quest':
        i = text.index('<div class="unit-groups'); j = text.index('</details></div>', i) + len('</details></div>')
        text = text[:i] + unit_lists(SINGLE[rel]) + text[j:]
    return text


def overview_section():
    return f'<section class="qg qg-intro">{river(["j-science", "h-social", "u-phys", "takken", "j-social", "english"], 3)}<div class="qg-wrap"><div class="qg-head"><h2>{TOTAL["courses"]}教材、{TOTAL["units"]:,}単元。<br>ぜんぶ、<mark>絵</mark>で見られます。</h2><p>目的を選ぶと、教材と単元が見られます。</p></div></div></section>{overview()}'


def main():
    stale = []
    for rel in [*HUBS, *SINGLE]:  # /quest/ itself is composed by scripts/home/quest_page.py
        p = ROOT / rel / 'index.html'; old = p.read_text(); new = transform(rel, old)
        if new != old:
            stale.append(rel)
            if '--check' not in sys.argv: p.write_text(new)
    print('stale' if '--check' in sys.argv else 'wrote', len(stale), stale)
    raise SystemExit(bool('--check' in sys.argv and stale))


if __name__ == '__main__':
    main()
