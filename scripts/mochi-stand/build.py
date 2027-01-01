"""Build /mochi-stand/ (index, privacy, cancel). Standard library only; running it twice gives the same files.

  python3 scripts/mochi-stand/build.py
The frame (header, footer, styles) comes from scripts/real-mochi/build.py. Notes: docs/brand/mochi-stand.md
"""
import importlib.util, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'mochi-stand'; A = '/assets/mochi-stand/'; V = '20270101-1'; URL = 'https://trailfusionai.com/mochi-stand/'
spec = importlib.util.spec_from_file_location('real_mochi', ROOT / 'scripts/real-mochi/build.py'); rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
DAY = '2027-01-01'; DAY_JA = '2027年1月1日'
NOTE = '設計中の製品です。映像は設計データを Claude 3D Builds で動かしたイメージで、実物はまだありません。名称・外観・仕様・機能は変わることがあります。'
TITLE = 'もちスタンド｜勉強の見守り・充電・持ち運びの3つに変わるスマホ台｜先行予約'
DESC = 'もちスタンドは、iPhoneを付けて子どもの勉強を見守り、低くすると充電スタンド、閉じると板になって持ち運べるスマホスタンドです。設計中。お金のかからない先行予約を受付中です。'
USES = [('study', '子どもの勉強'), ('charge', '充電スタンド'), ('carry', '持ち運び'), ('desk', '自分の机'), ('gift', 'おくりもの'), ('other', 'そのほか')]
WAYS = [('study', '勉強の時間', '紙に書くだけ。<br>もちが、となりに。', 'iPhoneを付けて、いつもどおりノートやプリントに書きます。カメラが手元を見て、もちが次の一歩だけを声に出す。そんな使い方を目指しています。', '手元を見て教える機能は、開発予定です。', '机で勉強する子どもの横で、高く伸びたスタンドのiPhoneにもちが映っている（イメージ）'),
        ('charge', '勉強が終わったら', '低くして、<br>充電スタンド。', '頭を下げると、机や枕もとに置ける高さに。iPhoneを磁石で付けて、そのまま充電する設計です。', '磁石で付けて充電できるiPhoneを想定しています。', '低くしたスタンドに付いたiPhoneに、充電中の時計が出ている（イメージ）'),
        ('carry', '出かけるとき', 'ぱたんと閉じて、<br>一枚の板に。', '棒を縮めて閉じると、ノートの上に乗る大きさ。図書館にも、おばあちゃんの家にも持っていけます。', '大きさは、設計を進めながら決めているところです。', '閉じて板になったスタンドが、ノートの上でiPhoneと並んでいる（イメージ）')]
STUDY = [('倒れにくさ', '高く伸ばしたままiPhoneを引くと、倒れます。だから、外すときは頭を下げてから。低い位置で止まる形にして、外し方まで設計に入れています。'),
         ('棒の根元', 'いちばん力がかかるのは、棒の根元です。横から約1.5kg分の力で引いたときに耐えられるかを、計算で何度も確かめています。'),
         ('組み立て', 'はんだ付けをしなくてよい、差し込みとはめ込みの組み方を検討しています。')]
NOTYET = ['実物の試作', '手元を見て教える機能', '充電中の熱と、安全の試験', '価格・発売日・対応するiPhoneの一覧']
FAQ = [('もちスタンドは、もう買えますか？', 'まだ買えません。設計中で、実物もこれからです。先行予約をした方には、発売が決まったときに先にお知らせします。'),
       ('先行予約をすると、必ず買うことになりますか？', 'いいえ。購入の契約ではなく、お金もいただきません。価格を見てから、買うかどうかを決められます。取り消しもできます。'),
       ('価格と発売日は？', 'どちらも決まっていません。試作の結果と、予約の数を見て決めます。発売しないことになった場合も、予約した方へお知らせします。'),
       ('勉強を教える機能は、もう使えますか？', 'まだです。映像は使い方のイメージで、手元を見て教える機能は開発予定です。'),
       ('どのiPhoneで使えますか？', '磁石で付けて充電できるiPhoneを想定して設計しています。対応する機種の一覧は、実物で確かめてから発表します。'),
       ('リアルもちとは、ちがうものですか？', '別の製品です。リアルもちは話して動くロボット、もちスタンドはiPhoneを付けて使う台です。予約も別々に受け付けています。'),
       ('予約を取り消すには？', '申し込みのあとに表示される、取り消し用リンクを開いてください。リンクをなくしたときは、お問い合わせのページからご連絡ください。')]


def clip(k, alt, first=False):
    return f'<video class="ms-clip" data-clip muted loop playsinline preload="none" poster="{A}{k}.webp" width="720" height="900" aria-label="{alt}"{" data-first" if first else ""}><source src="{A}{k}.mp4" type="video/mp4"></video>'


def main():
    t = (ROOT / 'scripts/real-mochi/main.tmpl').read_text()
    form = re.search(r'<form class="rl-form".*?</form>\s*<div class="rl-done".*?</div>\n  </div>', t, re.S)[0].rsplit('</div>', 1)[0]   # same fields and words as Real Mochi
    form = form.replace('{{uses}}', ''.join(f'<label><input type="checkbox" name="uses" value="{k}"><span>{n}</span></label>' for k, n in USES)).replace('/real-mochi/', '/mochi-stand/').replace('>先行予約する<', '>もちスタンドを先行予約する<').replace('使いたい場面', 'いちばん使いたい形').replace('発売のときに先にご案内し', '発売が決まったら先にご案内し')
    ways = ''.join(f'<li><div class="ms-pic">{clip(k, alt)}</div><div><p class="rl-time">{when}</p><h3>{h}</h3><p>{p}</p><p class="rl-small">{s}</p></div></li>' for k, when, h, p, s, alt in WAYS)
    return f'''<main id="main" class="rl ms">
<section class="rl-hero" aria-labelledby="ms-title"><div class="rl-wrap rl-hero-grid"><div class="rl-hero-copy">
<nav class="rl-crumbs" aria-label="パンくず"><a href="/">ホーム</a> / <a href="/mochi.html">もちのへや</a> / <span>もちスタンド</span></nav>
<h1 id="ms-title"><span class="rl-name">もちスタンド</span>この板、<br>立ちます。</h1>
<p class="rl-lead">iPhoneを付けると、勉強のとなりに。低くすると、充電スタンドに。閉じると、持ち運べる板に。1台で3つに変わる、もちのスマホスタンドです。</p>
<p class="rl-when"><b>先行予約 受付中</b><span>設計中</span></p>
<div class="rl-actions"><a class="rl-btn" href="#reserve">先行予約する</a><a class="rl-link" href="#ways">3つの使い方を見る</a></div><p class="rl-fine">先行予約に、お金はかかりません。</p></div>
<div class="ms-hero-pic">{clip("open", "閉じた板が起き上がり、棒が伸びて、もちの顔のスタンドになる（イメージ）", True)}</div></div>
<p class="rl-wrap rl-note">{NOTE}</p></section>
<section class="ms-ways" id="ways" aria-labelledby="ms-ways-t"><div class="rl-wrap"><div class="rl-head"><h2 id="ms-ways-t">1台で、3つの顔。</h2></div><ol>{ways}</ol></div></section>
<section class="ms-study" aria-labelledby="ms-study-t"><div class="rl-wrap"><div class="rl-head"><h2 id="ms-study-t">作る前に、<br>画面の中で確かめています。</h2><p>Claude 3D Builds で設計データを動かし、力をかけ、弱い所を探しては直しています。どれも計算の上での確認で、実物の試験はこれからです。</p></div>
<dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in STUDY)}</dl>
<div class="ms-notyet"><h3>まだ、できていないこと</h3><ul>{"".join(f"<li>{x}</li>" for x in NOTYET)}</ul></div></div></section>
<section class="rl-reserve" id="reserve" aria-labelledby="rl-res-t"><div class="rl-wrap rl-res-grid"><div><h2 id="rl-res-t">先行予約</h2><p>発売が決まったら、いちばん先にお知らせします。どの使い方がほしいかも教えてください。設計に生かします。</p>
<ul class="rl-ticks"><li>いま、お金はいただきません</li><li>購入の契約ではありません</li><li>いつでも取り消せます</li></ul><p class="rl-note">{NOTE} 価格・発売日・販売する地域は、まだ決まっていません。</p></div>
<div class="rl-form-box"><noscript><p class="rl-nojs">予約フォームにはJavaScriptが必要です。使えないときは、<a href="/support/">お問い合わせ・サポートのページ</a>からご連絡ください。</p></noscript>
{form}</div></div></section>
<section class="rl-faq" aria-labelledby="rl-faq-t"><div class="rl-wrap narrow"><div class="rl-head"><h2 id="rl-faq-t">よくある質問</h2></div>{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)}<p class="rl-small">最終更新：<time datetime="{DAY}">{DAY_JA}</time></p></div></section>
<section class="rl-app" aria-labelledby="rl-app-t"><div class="rl-wrap rl-app-in"><img src="/assets/real-mochi/app-mochi.webp" alt="もちのへやの、もち" width="420" height="403" loading="lazy"><div><h2 id="rl-app-t">もちには、<br>今日から会えます。</h2><p>アプリ「もちのへや」は公開中です。ダウンロードは無料。話して動くロボット「リアルもち」も、別に先行予約を受け付けています。</p><div class="rl-actions"><a class="rl-btn" href="https://apps.apple.com/jp/app/id6826491845" data-store="apple" data-app="mochi" data-placement="mochi-stand">App Storeで見る</a><a class="rl-link" href="/real-mochi/">リアルもちを見る</a></div></div></div></section>
</main>'''


def shell(title, desc, url, body, **k):
    s = rm.shell(title, desc, url, body, **k).replace('https://trailfusionai.com/assets/real-mochi/og.jpg', f'https://trailfusionai.com{A}og.jpg')
    return s


def swap(s):   # wording of the shared privacy text, for this product
    return s.replace('リアルもちの発売のご案内', 'もちスタンドの発売についてのご案内（発売しないと決めた場合のお知らせを含みます）').replace('使いたい場面', '使いたい形').replace('リアルもち', 'もちスタンド')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    css = f'<link rel="stylesheet" href="/assets/css/mochi-stand.css?v={V}">'; js = f'<script defer src="/assets/js/mochi-stand.js?v={V}"></script>'
    page = lambda t, d, u: {**rm.webpage(t, d, u), 'dateModified': DAY}
    def crumbs(*tail):
        items = [('ホーム', 'https://trailfusionai.com/'), ('もちのへや', 'https://trailfusionai.com/mochi.html'), ('もちスタンド', URL), *tail]
        return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]}
    doc = lambda *a: rm.doc(*a).replace('<a href="/real-mochi/">リアルもち</a>', '<a href="/mochi-stand/">もちスタンド</a>')
    faq = {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    pages = {'index.html': shell(TITLE, DESC, URL, main(), extra=css + js, graph=[page(TITLE, DESC, URL), crumbs(), faq])}
    t, d, u = 'もちスタンド 先行予約の個人情報の扱い｜TrailFusion AI', 'もちスタンドの先行予約で集める情報、使う目的、保存先と期間、取り消しと削除の方法をまとめています。発売についてのご案内と希望台数の把握だけに使い、第三者へ売りません。', URL + 'privacy.html'
    pages['privacy.html'] = shell(t, d, u, doc('先行予約の<br>個人情報の扱い', '<p class="rl-lead">もちスタンドの先行予約でお預かりする情報は、発売についてのご案内と、希望台数・使いたい形の把握だけに使います。</p>' + ''.join(f'<section><h2>{h}</h2>{swap(b)}</section>' for h, b in rm.PRIVACY) + f'<p class="rl-small">制定日：<time datetime="{DAY}">{DAY_JA}</time></p>', '個人情報の扱い'), graph=[page(t, d, u), crumbs(('個人情報の扱い', u))])
    c = re.search(r"doc\('先行予約の取り消し', '''(.*?)''', '取り消し'\)", (ROOT / 'scripts/real-mochi/build.py').read_text(), re.S)[1].replace('リアルもち', 'もちスタンド').replace('/real-mochi/', '/mochi-stand/')
    pages['cancel.html'] = shell('もちスタンド 先行予約の取り消し｜TrailFusion AI', 'もちスタンドの先行予約を取り消すページです。', URL + 'cancel.html', doc('先行予約の取り消し', c, '取り消し'), index=False, extra=js, track=False)
    for name, text in pages.items():
        (OUT / name).write_text(text); print(name, len(text.encode()) // 1024, 'KB')
