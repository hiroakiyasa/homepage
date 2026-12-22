"""Build /word-blaster.html (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/word-blaster/build.py
The shared header, footer and analytics are kept from the existing page; this file owns <head> metadata and <main>.
"""
import html, json, re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'scripts/word-blaster'
PAGE = ROOT / 'word-blaster.html'
A = '/assets/word-blaster-motion/'
V = '20261222-1'
VERSION = '1.0.3'  # App Store (Japan), read on 2026-12-22. No ratings yet, so none are shown.
TITLE = 'ワードブラスター｜無料で遊べる英単語シューティングゲーム・10言語｜TrailFusion AI'
DESC = '4つの訳から正解を選んで、飛んでくる単語を撃ち落とす無料のシューティングゲーム（広告あり）。タイピングはなく、タップだけ。英語など10言語に対応したiPhone / iPadアプリで、約1分のミニ版をこのページで遊べます。'
WORDS = json.loads((HERE / 'words.json').read_text())
ART = json.loads((HERE / 'plates.json').read_text())
# Places on the real play screen (800 x 1722): centre x, centre y, aim width, aim height, then the words.
SPOTS = [(116, 768, 236, 236, '敵の単語', '照準が合っている単語が、いまのねらい。'), (398, 1500, 780, 100, '訳のボタン', '4つの訳から正しいものを選ぶと、弾が飛ぶ。'),
         (398, 500, 310, 160, '答え合わせ', '撃った単語と意味が、その場で並ぶ。'), (398, 1592, 780, 130, 'つぎの訳', '次の選択肢を、先に見ておける。'), (400, 194, 780, 110, '残り時間とスコア', '残りの機体、時間、スコアはいつも上に。')]
MIX = [('bgm', 'BGM', '出撃の気分を上げる音楽'), ('se', '効果音', '発射と命中の手ごたえ'), ('voice', '読み上げ', '単語の発音。声は学ぶ言語ごとに選べる')]
FAQ = [('無料で遊べますか。', '基本プレイは無料です（広告あり）。一度の購入で、アプリ内の広告を削除できます。このページのミニ体験は、ダウンロードせずに無料で遊べます。'),
       ('タイピングゲームですか。', 'いいえ。文字は打ちません。飛んでくる単語を見て、4つの訳から正しいものをタップすると弾が飛ぶ、単語のシューティングゲームです。'),
       ('どの言語を学べますか。', '英語、日本語、中国語（簡体字）、ヒンディー語、スペイン語、ポルトガル語（ブラジル）、韓国語、フランス語、ドイツ語、ロシア語の10言語です。画面の言語も、この中から選べます。'),
       ('どんなレベルがありますか。', '各言語で一般的な語学レベルに対応しています。英語はCEFR A1〜C2、日本語はJLPT N5〜N1、中国語はHSK 1〜6級、韓国語はTOPIK 1〜6級が目安です。'),
       ('間違えた単語はどうなりますか。', '記録されて「復習モード」に集まり、まとめて学び直せます。'),
       ('どの端末で使えますか。', 'iPhoneとiPadで使えます。iOS / iPadOS 18.4以降が必要です。'),
       ('ここのゲームはアプリと同じですか。', '雰囲気を試すためのサイト用の体験です。単語、ステージ、点数のしくみはアプリと異なります。')]
OTHERS = [('/quest/', 'quest', '合格！クエスト', '受験・資格・語学の学習'), ('/mochi.html', 'mochi', 'もちのへや', '話せるペットと毎日を'), ('/car-concierge.html', 'car-concierge', '車旅コンシェルジュ', '車旅をひとつの地図で')]


def store(place):
    return (f'<div class="stores"><a class="store" href="https://apps.apple.com/jp/app/id6745741796" data-store="apple" data-app="word-blaster" data-placement="{place}">'
            '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
            '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a></div>')


def stray(word):
    w, h = ART['enemy-1'][:2]
    return f'<button type="button" class="wb-stray" data-stray="{WORDS["strays"][word]}" aria-label="{word}（撃つ）" hidden><img src="{A}enemy-1.webp" alt="" width="{w}" height="{h}" loading="lazy"><b lang="en">{word}</b></button>'


def body():
    star = WORDS['star']
    parts = {
        'version': VERSION, 'h_ship': ART['ship'][1], 'h_boss': ART['boss'][1], 'h_enemy2': ART['enemy-2'][1], 'h_enemy3': ART['enemy-3'][1], 'h_mistakes': 288, 'w_enemy2': ART['enemy-2'][0], 'w_enemy3': ART['enemy-3'][0],
        'langs': ''.join(f'<label><input type="radio" name="wb-lang" value="{k}"{" checked" if k == "en" else ""}><span>{v["name"]}</span></label>' for k, v in WORDS['game'].items()),
        'picks': ''.join(f'<button type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}"><b lang="{s["code"]}">{s["native"]}</b><small>{s["ja"]}</small></button>' for i, s in enumerate(star)),
        'ladder': ''.join(f'<li style="--i:{i}">{v}</li>' for i, v in enumerate(star[0]['levels'])), 'first_ja': star[0]['ja'],
        'all': ''.join(f'<li>{s["ja"]}：<span lang="{s["code"]}">{s["word"]}</span>（{s["test"]} {s["levels"][0]}〜{s["levels"][-1]}）</li>' for s in star),
        'spots': ''.join(f'<button type="button" data-x="{x}" data-y="{y}" data-w="{w}" data-h="{h}" aria-pressed="{"true" if i == 0 else "false"}"><b>{t}</b><span>{d}</span></button>' for i, (x, y, w, h, t, d) in enumerate(SPOTS)),
        'first_spot': SPOTS[0][4], 'first_spot_say': SPOTS[0][5],
        'mixers': ''.join(f'<label class="wb-ch {k}"><input type="checkbox" role="switch" checked><span class="wave" aria-hidden="true">{"".join(f"<i style=--i:{i}></i>" for i in range(14))}</span><b>{t}</b><small>{d}</small><span class="sw" aria-hidden="true"></span></label>' for k, t, d in MIX),
        'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ),
        'others': ''.join(f'<a href="{u}"><img src="/assets/brand/{k}/icon.webp" alt="" width="256" height="256" loading="lazy" decoding="async"><span><b>{t}</b><small>{d}</small></span></a>' for u, k, t, d in OTHERS),
    }
    text = (HERE / 'main.tmpl').read_text()
    text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: store(m[1]), text)
    text = re.sub(r'\{\{stray:(\w+)\}\}', lambda m: stray(m[1]), text)
    text = re.sub(r'\{\{(\w+)\}\}', lambda m: str(parts[m[1]]), text)
    data = json.dumps({'game': WORDS['game'], 'star': star, 'art': ART}, ensure_ascii=False, separators=(',', ':'))
    text = text.replace('</main>', f'<script type="application/json" id="wb-data">{data}</script></main>')
    return re.sub(r'>\n\s*<', '><', text.strip())


def display_font(main):
    """The poster face is only fetched for the characters that use it."""
    used = ''.join(re.findall(r'<(?:h[123]|b|em|strong)\b[^>]*>(.*?)</(?:h[123]|b|em|strong)>', main, re.S)) + ''.join(re.findall(r'class="wb-catch">(.*?)</p>', main, re.S))
    game = json.dumps([v['words'] for k, v in WORDS['game'].items() if k != 'ko'], ensure_ascii=False) + ''.join(s['word'] for s in WORDS['star'] if s['code'] not in ('ko', 'hi')) + ''.join(WORDS['strays'].values())
    spare = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789、。・！？〜結果全部撃ち落とした語もう一度遊ぶ出撃次のへ止める動かす待っていわかった'
    chars = ''.join(sorted({c for c in re.sub(r'<[^>]+>', '', used) + game + spare if not c.isspace() and c not in '"[]<>&\\' and not ('\uac00' <= c <= '\ud7a3') and not ('\u0900' <= c <= '\u097f')}))
    return f'https://fonts.googleapis.com/css2?family=Dela+Gothic+One&text={quote(chars)}&display=swap'


def head(page, main):
    e = html.escape
    page = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', page, count=1)
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', f'https://trailfusionai.com{A}og.jpg'), ('name="theme-color"', '#0a1540')):
        page = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(value), page, count=1)
    page = page.replace('family=M+PLUS+Rounded+1c:wght@500;700;800;900&family=Noto+Sans+JP:wght@400;500;700&', 'family=M+PLUS+Rounded+1c:wght@800&family=Noto+Sans+JP:wght@400;700&')  # only the weights this page shows
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] != 'FAQPage']
    for g in graph:
        if g['@type'] == 'WebPage': g.update(name=TITLE, description=DESC)
        if g['@type'] == 'MobileApplication': g.update(description=DESC, softwareVersion=VERSION, image='https://trailfusionai.com/assets/brand/word-blaster/icon.webp')
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    ld['@graph'] = graph
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    page = re.sub(r'<!-- wb:start -->.*?<!-- wb:end -->', '', page, flags=re.S)
    mine = ('<!-- wb:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            f'<link rel="stylesheet" href="{e(display_font(main))}"><link rel="stylesheet" href="/assets/css/word-blaster-motion.css?v={V}"><script defer src="/assets/js/word-blaster-motion.js?v={V}"></script><!-- wb:end -->')
    return page.replace('</head>', mine + '</head>', 1)


main = body()
page = head(PAGE.read_text(), main)
PAGE.write_text(page[:page.index('<main')] + main + page[page.index('</main>') + len('</main>'):])
print('word-blaster.html', len(PAGE.read_bytes()) // 1024, 'KB')
