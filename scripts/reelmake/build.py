"""Build /reelmake.html (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/reelmake/build.py
The shared header, footer and analytics are kept from the existing page; this file owns <head> metadata and <main>.
"""
import html, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'reelmake.html'
V = '20261222-1'
A = '/assets/reelmake-motion/'
# App Store (Japan), read on 2026-12-22: average 4.625 from 8 ratings.
FACTS = {'rating': '4.6', 'count': '8', 'version': '0.2.8', 'updated': '2026.12.17'}
TITLE = 'Reel Make｜写真からナレーション付き動画を自動で作るAIアプリ｜TrailFusion AI'
DESC = '写真や短い動画を選ぶと、AIが台本・ナレーション・字幕・BGMを自動で付けて、SNS向けの縦動画に仕上げるアプリ。無料で最大30秒の動画を作れます。声は最大60種類、iPhone / iPad対応。'
OG = 'https://trailfusionai.com' + A + 'og.jpg'
# The sample reel: (picture, seconds, caption, narration, alt)
CLIPS = [('shop', 5.2, '朝5時、|灯りがつく。', '朝5時。まだ暗い通りに、パン屋の灯りがつきます。', '夜明け前の通りに灯りをともすパン屋'),
         ('dough', 4.6, 'こねて、|待つ。', '生地をこねて、ふくらむまで、ゆっくり待ちます。', '粉をふった台でパン生地をこねる手'),
         ('oven', 5.2, '窯の中で、|ぱちぱち。', '石窯の中で、皮がぱちぱちと音を立てはじめました。', '赤く光る石窯の中の丸いパン'),
         ('shelf', 4.4, '焼きあがり！', '棚いっぱいに、焼きたてが並びます。', '棚に並んだ焼きたてのパン'),
         ('toast', 4.8, 'まずは、|ひとくち。', 'バターがとけたら、まずはひとくち。', 'バターをのせた厚切りトーストとコーヒー'),
         ('bag', 5.8, 'いって|らっしゃい。', '今日の一個を、持っていってください。', '紙袋に入ったバゲットを手渡すところ')]
# Labels below are the app's own (packages/shared: CAPTION_STYLES, MOTION_PRESETS, TRANSITIONS; STEP 2 colour row).
STYLES = [('hormozi', '縁取り'), ('framed', 'フレーム'), ('pill', 'ピル'), ('neon', '発光'), ('pop', 'ポップ'), ('shadow', '影'), ('solid3d', '立体'), ('gradient', 'グラデ')]
COLORS = [('#ffffff', '白'), ('#0a0e22', '紺'), ('#ff2d68', 'ピンク'), ('#0a72f5', '青'), ('#3ce0a0', '緑'), ('#ff7a00', 'オレンジ'), ('#b537f2', '紫'), ('#ffd000', '黄')]
MOTIONS = [('kenburns', 'ケンバーンズ'), ('zoomIn', 'ズームイン'), ('zoomOut', 'ズームアウト'), ('panL', '左へパン'), ('panR', '右へパン'), ('panU', '上へパン'), ('panD', '下へパン'), ('none', 'なし')]
TRANS = [('slide', 'スライド'), ('fade', 'フェード'), ('wipe', 'ワイプ'), ('zoom', 'ズーム'), ('spin', 'スピン'), ('flash', 'フラッシュ'), ('mask', 'マスク'), ('none', 'なし')]
# The ten purposes with the font, caption style and colour the app gives them (creative.ts). The words are samples.
PURPOSES = [('shippori', 'エモ・思い出', 'あの朝のこと', '太明朝とチルなBGM', 'shadow', '#d9a85c', 'shop'), ('potta', 'グルメ・カフェ', 'バター、とろける', '太丸の文字とズームイン', 'pop', '#ff7a00', 'toast'),
            ('hachi', 'ペット・キッズ', 'ころころパン', '丸ポップとコミカルなBGM', 'pill', '#ff8fb3', 'shelf'), ('rampart', 'パーティ・ナイト', '今夜は特別', 'ネオン字幕とフラッシュ', 'neon', '#3ad1ff', 'oven'),
            ('dela', 'ハイプ・挑戦', '朝5時、集合', '極太字幕とカラオケ表示', 'hormozi', '#ffd000', 'dough'), ('oldmincho', 'ラグジュアリー', 'ひと皿の時間', '風格明朝とディゾルブ', 'gradient', '#b537f2', 'toast'),
            ('mplus', '解説・ハウツー', '生地は2回こねる', '読みやすい字幕とタイプ表示', 'hormozi', '#ffd000', 'dough'), ('klee', '絶景・自然', '夜明けの通り', '楷書と静かなBGM', 'shadow', '#7fd4c1', 'shop'),
            ('dela', '商品・告知', '本日焼きたて', '極太の文字とビート同期', 'pop', '#ff2d55', 'bag'), ('maru', 'Vlog・日常', 'いつもの朝', '丸ゴシックと横パン', 'pill', '#3ce0a0', 'shelf')]
LANGS = ['日本語', 'English', 'Português', '中文', '한국어', 'Deutsch', 'Español', 'Français', 'हिन्दी', 'العربية', 'Русский', 'Türkçe', 'Tiếng Việt', 'ไทย', 'Italiano']
SCREENS = [('source', '素材を選ぶ', '写真と動画を、あわせて25個まで'), ('story', '台本を直す', '読み上げ文も字幕も、場面ごとに'), ('look', '動きを選ぶ', '切り替えやエフェクトも同じ画面で'),
           ('voice', '声を選ぶ', '話し手を試聴してから決める'), ('progress', '待つ', '画面を閉じても生成は続く'), ('result', '完成', '保存とシェアはここから'), ('post', '投稿文をコピー', 'SNSごとのタイトルと文章つき')]
FAQ = [('ナレーションは自分で録音しますか。', '録音しなくても作れます。AIが写真に合わせて台本を書き、選んだ声で読み上げます。字幕は声に合わせて表示されます。'),
       ('無料でどこまで使えますか。', 'ダウンロードは無料です。Freeでは最大30秒の動画を作れます。Proは最大45秒・1080p・透かしなし、MAXは最大90秒で、対応する長さでは4Kも選べます。'),
       ('写真だけでも動画になりますか。', 'なります。写真に寄る・横に流れるなどの動きを付けられます。「3Dズーム」と「AIモーション」はiPhone 12以降で使え、奥行きの変換は端末の中で行います。'),
       ('AIが書いた台本は直せますか。', '直せます。場面ごとに読み上げ文と字幕を書き換えられます。字幕のフォント・色・大きさ・位置も変えられます。'),
       ('選んだ写真はどこへ送られますか。', '台本づくりのために、選んだ写真や動画のコマと入力した文章を外部のAIサービスへ送ります。送り先と扱いはプライバシーポリシーに載せています。'),
       ('SNSへ勝手に投稿されませんか。', '直接投稿と予約投稿は、自分でアカウントを連携した場合だけ使えます。連携しなくても、動画の保存と投稿文のコピーができます。'),
       ('解約はどうすればよいですか。', 'ProとMAXは月額・年額の自動更新です。現在の期間が終わる24時間以上前に、App Storeのサブスクリプション設定で解約してください。価格と内容は購入画面でご確認ください。')]
PLANS = [('Free', 30, ['まずは無料で', '最大30秒']), ('Pro', 45, ['最大45秒', '1080p・透かしなし']), ('MAX', 90, ['最大90秒', '対応する長さでは4Kも'])]
TOTAL = sum(c[1] for c in CLIPS)


def wave(n, seed):
    """A still waveform: louder inside each sentence, quiet between clips."""
    out, t = [], 0
    edges = [0]
    for c in CLIPS: edges.append(edges[-1] + c[1])
    for i in range(n):
        s = i / n * TOTAL; k = next(j for j in range(6) if s < edges[j + 1] + 1e-9); u = (s - edges[k]) / CLIPS[k][1]
        env = math.sin(math.pi * min(1, max(0, (u - .05) / .85))) ** .4 if .05 < u < .9 else .05
        h = max(.08, env * (.35 + .65 * abs(math.sin(i * seed) * math.cos(i * .37 * seed + 1))))
        out.append(f'M{i * 10 + 5} {50 - h * 46:.0f}V{50 + h * 46:.0f}')
    return f'<svg viewBox="0 0 {n * 10} 100" preserveAspectRatio="none" aria-hidden="true"><path d="{"".join(out)}" fill="none" stroke="currentColor" stroke-width="5" vector-effect="none"/></svg>'


def cap(text):
    return ''.join(f'<span>{p}</span>' for p in text.split('|'))


def img(name, alt='', lazy=True, w=648, h=1152):
    return f'<img src="{A}{name}.webp" alt="{alt}" width="{w}" height="{h}"{" loading=lazy" if lazy else ""} decoding="async">'


def reel(name, lazy=True, first=0):
    frames = ''.join(f'<i class="rm-f{" on" if i == first else ""}">{img(c[0], "", lazy).replace(' decoding', ' decoding' if lazy else f' fetchpriority="{"high" if i == first else "low"}" decoding')}</i>' for i, c in enumerate(CLIPS))  # the first frame is the largest picture of the first screen
    return f'<div class="rm-reel" data-reel="{name}" role="img" aria-label="見本の動画。パン屋の朝を6枚の写真でつないだもの">{frames}<i class="rm-flash"></i><p class="rm-cap" data-style="hormozi" aria-hidden="true">{cap(CLIPS[first][2])}</p></div>'


def store(place):
    return (f'<div class="stores"><a class="store" href="https://apps.apple.com/jp/app/id6779420680" data-store="apple" data-app="reelmake" data-placement="{place}">'
            '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
            '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a></div>')


def choices(kind, items, color=False):
    return ''.join(f'<button type="button" data-set="{kind}" data-v="{k}" aria-pressed="{"true" if i == 0 else "false"}"' + (f' class="rm-sw" style="--c:{k}" aria-label="{t}"></button>' if color else
                   (f'><b class="rm-cap" data-style="{k}" aria-hidden="true">あア</b>{t}</button>' if kind == 'style' else f'><i class="rm-ic" data-ic="{k}" aria-hidden="true"><i></i></i>{t}</button>')) for i, (k, t) in enumerate(items))


def body():
    cols = ' '.join(f'{c[1]}fr' for c in CLIPS)
    parts = {
        **FACTS, 'cols': cols,
        'prints': ''.join(f'<i class="rm-print" data-print>{img(c[0], "", i > 5)}</i>' for i, c in enumerate(CLIPS)),
        'hero-prints': ''.join(f'<i class="rm-hp" style="--i:{i}">{img(CLIPS[k][0], "", False)}</i>' for i, k in enumerate((1, 4, 2, 5))),
        'ruler': ''.join(f'<span>{s}秒</span>' for s in range(0, 30, 5)),
        'clips': ''.join(f'<li><i>{img(c[0], c[4])}</i></li>' for c in CLIPS),
        'caps': ''.join(f'<li>{c[2].replace("|", "")}</li>' for c in CLIPS),
        'script': ''.join(f'<li><span>{"".join(f"<i>{ch}</i>" for ch in c[3])}</span></li>' for c in CLIPS),
        'wave': wave(150, 1.7), 'beat': ''.join(f'<path d="M{i * 8 + 4} {50 - (40 if i % 4 == 0 else 14 + i * 7 % 13)}V{50 + (40 if i % 4 == 0 else 14 + i * 7 % 13)}"/>' for i in range(120)),
        'order': ''.join(f'<li data-k="{i}"><button type="button" aria-label="{c[4]}。{i + 1}番目">{img(c[0])}<b>{i + 1}</b></button></li>' for i, c in enumerate(CLIPS)),
        'styles': choices('style', STYLES), 'colors': choices('color', COLORS, True), 'motions': choices('motion', MOTIONS), 'trans': choices('trans', TRANS),
        'bars': ''.join(f'<i style="--h:{.18 + .82 * abs(math.sin(i * 1.7) * math.cos(i * .41 + 1)):.2f};--d:{(i * 37 % 100) / 100:.2f}s"></i>' for i in range(56)),
        'langs': ''.join(f'<li>{x}</li>' for x in LANGS),
        'screens': ''.join(f'<figure data-t="{t}" data-d="{d}">{img("s-" + k, t + "の画面", True, 640, 1391)}<figcaption><b>{t}</b>{d}</figcaption></figure>' for k, t, d in SCREENS),
        'plans': ''.join(f'<li style="--s:{s}"><h3>{n}</h3><div class="rm-len"><i>{"".join("<u></u>" for _ in range(s // 5))}</i><b>{s}<small>秒</small></b></div><p>{"".join(f"<span>{x}</span>" for x in p)}</p></li>' for n, s, p in PLANS),
        'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ),
    }
    tile = lambda p: f'<li style="--c:{p[5]};--f:\'rm-{p[0]}\'">{img(p[6])}<p class="rm-cap" data-style="{p[4]}" aria-hidden="true"><span>{p[2]}</span></p><div><h3>{p[1]}</h3><small>{p[3]}</small></div></li>'
    parts['purposes'] = ''.join(f'<ul data-drift="{d}">{"".join(map(tile, PURPOSES[a:a + 5]))}</ul>' for d, a in ((1, 0), (-1, 5)))
    text = (ROOT / 'scripts/reelmake/main.tmpl').read_text()
    text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: store(m[1]), text)
    text = re.sub(r'\{\{reel:(\w+)(?::(\d))?\}\}', lambda m: reel(m[1], m[1] != 'hero', int(m[2] or 0)), text)
    text = re.sub(r'\{\{([\w-]+)\}\}', lambda m: parts[m[1]], text)
    return re.sub(r'>\n\s*<', '><', text.strip())


def head(page):
    e = html.escape
    page = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', page, count=1)
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', OG)):
        page = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(value), page, count=1)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] != 'FAQPage']
    for g in graph:
        if g['@type'] == 'WebPage': g.update(name=TITLE, description=DESC)
        if g['@type'] in ('MobileApplication', 'SoftwareApplication'): g.update(description=DESC, softwareVersion=FACTS['version'])
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    ld['@graph'] = graph
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    # One rounded weight instead of four keeps the first load small.
    page = page.replace('M+PLUS+Rounded+1c:wght@500;700;800;900&family=Noto+Sans+JP:wght@400;500;700', 'M+PLUS+Rounded+1c:wght@800&family=Noto+Sans+JP:wght@400;700')
    page = re.sub(r'<!-- reelmake:start -->.*?<!-- reelmake:end -->', '', page, flags=re.S)
    data = json.dumps([[c[1], c[2]] for c in CLIPS], ensure_ascii=False)
    mine = ('<!-- reelmake:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            f'<link rel="preload" href="{A}dela.woff" as="font" type="font/woff" crossorigin>'
            f'<link rel="stylesheet" href="/assets/css/reelmake-motion.css?v={V}"><script>window.RM_CLIPS={data}</script><script defer src="/assets/js/reelmake-motion.js?v={V}"></script><!-- reelmake:end -->')
    return page.replace('</head>', mine + '</head>', 1)


if __name__ == '__main__':
    page = head(PAGE.read_text())
    page = page[:page.index('<main')] + body() + page[page.index('</main>') + len('</main>'):]
    PAGE.write_text(page)
    print('reelmake.html', len(page.encode()) // 1024, 'KB')
