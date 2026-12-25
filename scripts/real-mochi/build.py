"""Build /real-mochi/ (index, privacy, cancel). Standard library only; running it twice gives the same files.

  python3 scripts/real-mochi/build.py
Header and footer come from /mochi.html, so run this last after scripts/brand/build.py. How it works: docs/brand/real-mochi.md
"""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from faces import DEFS, FACES, svg  # noqa: E402

ROOT = HERE.parents[1]; OUT = ROOT / 'real-mochi'; A = '/assets/real-mochi/'; V = '20261223-3'; URL = 'https://trailfusionai.com/real-mochi/'
API = 'https://reserve.trailfusionai.com/v1/'
NOTE = '開発中の製品です。画像は設計データから作ったイメージで、名称・外観・仕様・機能・発売時期は変わることがあります。'
TITLE = 'リアルもち｜話して動く手のひらサイズの相棒ロボット｜2027年発売予定'
DESC = 'リアルもちは、iPhoneアプリ「もちのへや」のもちが体を持つ、高さ約9cmの相棒ロボット。19種類の表情と手のしぐさで、見て、聞いて、話します。2027年発売予定、開発中。お金のかからない先行予約を受付中です。'
MOVES = [('wave', '手をふる'), ('banzai', 'ばんざい'), ('nod', 'うなずく'), ('left', '左を向く'), ('right', '右を向く'), ('look', 'きょろきょろ'), ('pat', 'なでる'), ('lift', '持ち上げる')]
USES = [('study', '勉強'), ('talk', '話し相手'), ('family', '家族で'), ('desk', '仕事の机'), ('gift', 'おくりもの'), ('other', 'そのほか')]
DAY = [('morning', '朝', '「おはよう」に、手で返事。', '声をかけると、顔を向けて手をふります。朝ごはんのテーブルにも、ちょこんと。', '朝のテーブルにいるリアルもち'),
       ('desk', '昼', '机のすみに、ちょこんと。', 'ふだんは、まばたきしながらそこにいるだけ。話しかけると、こちらを向きます。', '仕事の机にいるリアルもち'),
       ('living', '帰宅', '「ただいま」の、つづきを聞く。', '今日あったことを話すと、うれしい話にはいっしょに笑い、しょんぼりした話には、しんぱいそうな顔をします。', '夕方のリビングで笑っているリアルもち'),
       ('night', '夜', '「おやすみ」で、ねむい顔。', '一日の終わりに、ひとことだけ。電源を切りたいときは、右足で本体の電源ごと切れる設計です。', '夜のベッドサイドで眠そうなリアルもち')]
SAFE = [('顔を見つけるための映像', '本体の中だけで使い、外へ出さない設計です。同意して登録した家族だけを、本体の中で見分けます。'), ('声の録音', '保存しない設計です。'), ('見せた物の写真', 'あなたが操作したときだけ、iPhoneへ送る設計です。'),
        ('カメラ', '使わないときは、足のあいだに隠れます。'), ('消音と電源', '消音は画面とタッチで切り替え、画面に「消音中」と出し続けます。確実に切りたいときは、右足で本体の電源ごと切ります。')]
HARD = [('大きさ', '高さ約9cm。手のひらサイズの白くて丸い体'), ('顔', '画面。19種類の表情、まばたき、視線、口の動き'), ('動き', '体を左右へ約30度ずつ。右手・左手は別々に動く'), ('目', '足のあいだのカメラ。使うときだけ顔を出す'), ('耳と声', 'マイクとスピーカー'),
        ('さわる', '頭のタッチ、持ち上げ・ゆれを感じるセンサー'), ('電源', '電池を内蔵。右足が電源スイッチ'), ('充電', 'Qi2の置くだけ充電（充電パッドは市販品を使う想定）')]
SOFT = [('会話', 'iPhoneアプリ「もちのへや」とWi-Fiでつながって話す'), ('表情としぐさ', '会話の気持ちに合わせてアプリが選ぶ'), ('iPhoneがないとき', 'まばたき、なでた反応、あいさつなど簡単な反応'), ('更新', '後からソフトを更新し、表情やしぐさを増やせる設計'), ('アプリ連携', '合格！クエストの問題を声で出す、予定の声かけなど（構想・開発予定）')]
FAQ = [('リアルもちは、いつ発売されますか？', '2027年の発売を予定しています。月や日は決まっていません。開発の状況によって変わることがあります。'),
       ('価格はいくらですか？', 'まだ決まっていません。決まったら、先行予約をした方へ先にお知らせします。'),
       ('先行予約をすると、必ず買うことになりますか？', 'いいえ。購入の契約ではなく、お金もいただきません。価格を見てから、買うかどうかを決められます。取り消しもできます。'),
       ('使うのに、iPhoneは必要ですか？', '会話には、アプリ「もちのへや」を入れたiPhoneが必要になる設計です。まばたき、なでた反応、あいさつなどの簡単な反応は、iPhoneがなくても動く予定です。'),
       ('子どもも使えますか？', '小学生からを考えて作っています。先行予約は、18歳以上の方か、保護者の方がお申し込みください。'),
       ('合格！クエストの問題を、もう出せますか？', 'まだです。構想・開発予定の段階で、内容と時期は決まっていません。'),
       ('カメラやマイクが心配です。', 'カメラは使うときだけ顔を出します。顔を見つけるための映像は本体の中だけで使い、声の録音は保存しない設計です。確実に切りたいときは、右足で本体の電源ごと切れます。'),
       ('予約を取り消すには？', '申し込みのあとに表示される、取り消し用リンクを開いてください。リンクをなくしたときは、お問い合わせのページからご連絡ください。')]
MO = '<script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'


def room(key, alt):
    return f'<picture><source media="(max-width:720px)" srcset="{A}room-{key}-m.webp" width="720" height="752"><img src="{A}room-{key}.webp" alt="{alt}" width="1500" height="1000" loading="lazy" decoding="async"></picture>'


def table(name, rows):
    return f'<table><caption>{name}（設計上の予定）</caption><tbody>' + ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows) + '</tbody></table>'


def main():
    parts = {'A': A, 'note': NOTE,
             'moves': ''.join(f'<button type="button" data-move="{k}" disabled>{t}</button>' for k, t in MOVES),
             'faces': ''.join(f'<button type="button" data-face="{k}" aria-pressed="{"true" if k == "idle" else "false"}" disabled>{re.sub("<defs>.*?</defs>", "", svg(k)).replace("<svg ", "<svg aria-hidden=true ", 1)}<span>{t}</span></button>' for k, (t, _) in FACES.items()),
             'answers': ''.join(f'<button type="button" data-a="{n}" disabled>{n}本</button>' for n in (4, 6, 8, 10)),
             'day': ''.join(f'<li class="d-{k}"><div class="rl-day-pic">{room(k, alt + "（イメージ）")}</div><div class="rl-day-t"><p class="rl-time">{t}</p><h3>{h}</h3><p>{p}</p></div></li>' for k, t, h, p, alt in DAY),
             'safe': ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in SAFE), 'specs': table('ハード', HARD) + table('ソフト', SOFT),
             'uses': ''.join(f'<label><input type="checkbox" name="uses" value="{k}"><span>{t}</span></label>' for k, t in USES),
             'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)}
    t = (HERE / 'main.tmpl').read_text()
    t = re.sub(r'\{\{room:(\w+)\|([^}]+)\}\}', lambda m: room(m[1], m[2]), t)
    t = re.sub(r'\{\{([\w-]+)\}\}', lambda m: parts[m[1]], t)
    t = re.sub(r'>\n\s*<', '><', t.strip())
    faces = json.dumps({k: v[1] for k, v in FACES.items()}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    corners = json.loads((HERE / 'corners.json').read_text())
    return t.replace('</main>', f'<svg width="0" height="0" class="rl-defs" aria-hidden="true">{DEFS}</svg><script type="application/json" id="rl-data">{{"faces":{faces},"corners":{json.dumps(corners, separators=(",", ":"))}}}</script></main>')


def shell(title, desc, url, body, index=True, extra='', graph=None, track=True):
    e = html.escape; src = (ROOT / 'mochi.html').read_text()
    header = re.search(r'<header class="br-header">.*?</header>', src, re.S)[0]
    header = re.sub(r'<a class="lang".*?</a>', '', header)
    footer = src[src.index('<footer class="br-footer">'):]
    org = next(g for g in json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)[1])['@graph'] if g['@type'] == 'Organization')
    ld = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": [org] + graph}, ensure_ascii=False)}</script>' if graph else ''
    ga = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-S57KSMSB8Y"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","G-S57KSMSB8Y");</script>' if track else '<meta name="referrer" content="no-referrer">'
    og = f'https://trailfusionai.com{A}og.jpg'
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta name="robots" content="{"index,follow,max-image-preview:large" if index else "noindex,follow"}"><meta name="theme-color" content="#fff3e4">
<meta property="og:type" content="website"><meta property="og:site_name" content="TrailFusion AI"><meta property="og:locale" content="ja_JP"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icons/trailfusion.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/quest/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@800&family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/brand.css?v=20261025-2"><script defer src="/assets/js/brand.js?v=20261025-2"></script><link rel="stylesheet" href="/assets/css/real-mochi.css?v={V}">{extra}
{ld}{ga}<link rel="stylesheet" href="/assets/css/social-nav.css?v=20261220" data-tf-social-styles></head><body class="br"><a class="skip" href="#main">本文へスキップ</a>{header}{body}{footer}'''


def crumbs(*tail):
    items = [('ホーム', 'https://trailfusionai.com/'), ('もちのへや', 'https://trailfusionai.com/mochi.html'), ('リアルもち', URL), *tail]
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]}


def webpage(name, desc, url):
    return {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': name, 'description': desc, 'inLanguage': 'ja', 'dateModified': '2026-12-23', 'publisher': {'@id': 'https://trailfusionai.com/#org'}, 'isPartOf': {'@type': 'WebSite', '@id': 'https://trailfusionai.com/#site', 'name': 'TrailFusion AI', 'url': 'https://trailfusionai.com/'}}


def doc(h1, body, page):
    return f'<main id="main" class="rl rl-doc"><div class="rl-wrap narrow"><nav class="rl-crumbs" aria-label="パンくず"><a href="/">ホーム</a> / <a href="/real-mochi/">リアルもち</a> / <span>{page}</span></nav><h1>{h1}</h1>{body}</div></main>'


PRIVACY = [('集める項目', '<ul><li>メールアドレス</li><li>希望する台数</li><li>使いたい場面（選んだとき）</li><li>ひとこと（書いたとき）</li><li>18歳以上または保護者であること、この文書への同意、申し込みの日時、受付番号</li></ul><p>お名前、住所、年齢、お子さんの情報、支払いの情報は聞きません。</p>'),
           ('使う目的', '<p>リアルもちの発売のご案内と、希望台数の把握だけに使います。</p>'),
           ('保存先', '<p>Cloudflare, Inc. のデータベースに保存します。同社は米国の事業者で、情報が日本の外のサーバーで扱われる場合があります。</p>'),
           ('第三者への提供', '<p>売りません。法令で求められた場合を除き、保存を任せる上記の事業者のほかには渡しません。</p>'),
           ('保存する期間', '<p>発売のご案内が終わってから6か月以内、または2028年12月31日の、どちらか早い日までに削除します。</p>'),
           ('取り消し・削除の方法', '<p>申し込みのあとに表示される取り消し用リンクから、いつでも取り消せます。リンクをなくしたとき、内容の確認・訂正・削除をご希望のときは、下の連絡先へお知らせください。</p>'),
           ('IPアドレス', '<p>IPアドレスそのものは保存しません。連続した送信を防ぐため、IPアドレスから作った照合用の値と送信の回数を、予約とは別に保存します。この記録は、日付が変わったあと、次に申し込みを受け付けたときに消します。</p>'),
           ('アクセスの計測', '<p>サイトの利用状況の計測には Google Analytics を使っています。メールアドレスなど、フォームに書いた内容は計測へ送りません。くわしくは<a href="/privacy-policy.html">サイトのプライバシーポリシー</a>をご覧ください。</p>'),
           ('連絡先', '<p>TrailFusion AI（個人事業主：湯浅 浩章）<br><a href="mailto:trailfusionai@gmail.com">trailfusionai@gmail.com</a><br><a href="/business/">事業者情報・お問い合わせ</a></p>')]


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    faq = {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    js = f'<script defer src="/assets/js/real-mochi.js?v={V}"></script>'
    pages = {'index.html': shell(TITLE, DESC, URL, main(), extra=MO + js, graph=[webpage(TITLE, DESC, URL), crumbs(), faq])}
    t, d, u = 'リアルもち 先行予約の個人情報の扱い｜TrailFusion AI', 'リアルもちの先行予約で集める情報、使う目的、保存先と期間、取り消しと削除の方法をまとめています。発売のご案内と希望台数の把握だけに使い、第三者へ売りません。', URL + 'privacy.html'
    pages['privacy.html'] = shell(t, d, u, doc('先行予約の<br>個人情報の扱い', '<p class="rl-lead">リアルもちの先行予約でお預かりする情報は、発売のご案内と希望台数の把握だけに使います。</p>' + ''.join(f'<section><h2>{h}</h2>{b}</section>' for h, b in PRIVACY) + '<p class="rl-small">制定日：<time datetime="2026-12-23">2026年12月23日</time></p>', '個人情報の扱い'), graph=[webpage(t, d, u), crumbs(('個人情報の扱い', u))])
    pages['cancel.html'] = shell('リアルもち 先行予約の取り消し｜TrailFusion AI', 'リアルもちの先行予約を取り消すページです。', URL + 'cancel.html', doc('先行予約の取り消し', '''<div data-cancel-page><p class="rl-lead">下のボタンを押すと、リアルもちの先行予約を取り消します。元に戻せません。</p><div class="rl-actions"><button type="button" class="rl-btn" data-cancel-go disabled>予約を取り消す</button><a class="rl-link" href="/real-mochi/">取り消さずに戻る</a></div><p class="rl-wait" data-cancel-say role="status"></p></div>
<div data-cancel-none hidden><p class="rl-lead">取り消し用の情報が見つかりません。</p><p>申し込みのあとに表示されたリンクを、最後まで省かずに開いてください。リンクをなくしたときは、<a href="/support/">お問い合わせ・サポート</a>から、申し込みに使ったメールアドレスと「先行予約の取り消し」とお知らせください。</p></div><noscript><p>取り消しにはJavaScriptが必要です。<a href="/support/">お問い合わせ・サポート</a>からもご連絡いただけます。</p></noscript>''', '取り消し'), index=False, extra=js, track=False)
    for name, text in pages.items():
        (OUT / name).write_text(text); print(name, len(text.encode()) // 1024, 'KB')
