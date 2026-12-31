#!/usr/bin/env python3
"""Androidアプリの先行テスト（Google Play のクローズドテスト）の案内 /android.html を作る。何度流しても同じ結果になる。
頭と足は support/index.html から借りる。製品版になったアプリは APPS から外し、scripts/home/data.py の google_test を google に替える。"""
import html, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
URL, OLD = 'https://trailfusionai.com/android.html', 'https://trailfusionai.com/support/'
GROUP = 'https://groups.google.com/g/gokaku-rikaquest-android-testers'
TITLE = 'Androidアプリの先行テスト参加とダウンロード方法 | TrailFusion AI'
DESC = '全日本絵巻、車旅コンシェルジュ、Reel Make、BuddyTalkなどのAndroid版を、一般公開の前に無料で使えます。Googleグループへの参加から、Google Playでのダウンロードまでの手順を案内します。'
B = '/assets/brand/'
# slug, 名前, ひとこと, アイコン, パッケージ名, 色, くわしいページ
APPS = [('car-concierge', '車旅コンシェルジュ', '休む場所、駐車料金、EV充電、次の目的地を、ひとつの地図で。', B + 'car-concierge/icon.webp', 'com.carconciege.app', '#0f7f6a', '/car-concierge.html'),
        ('zennihon-emaki', '全日本絵巻', '年を動かすと、日本の勢力図が変わる。213の合戦は3Dで。', '/assets/media/jikuu-japan/icon.webp', 'com.trailfusionai.jikuujapan', '#b3201c', '/zennihon-emaki.html'),
        ('reelmake', 'Reel Make', '写真と動画を選ぶと、AIが台本・字幕・ナレーションつきの縦動画に。', B + 'reelmake/icon.webp', 'com.reelapp.maker', '#d43d5e', '/reelmake.html'),
        ('buddytalk', 'BuddyTalk', '「Hi!」のひとことから始まる、AIとの英会話練習。', B + 'buddytalk/icon.webp', 'com.TrailFusion.GPTeachers', '#d9552f', '/buddytalk.html')]
FAQ = [('お金はかかりますか？', 'テストへの参加とダウンロードは無料です。アプリの中の有料プランや商品を買うと、通常どおり料金がかかります。'),
       ('ページが開けない、「アプリを利用できません」と出ます。', 'グループに参加したアカウントと、Google Playで使っているアカウントが同じかをご確認ください。グループに参加した直後は、反映まで時間がかかることがあります。少し待ってから、もう一度お試しください。'),
       ('なぜ、12人と14日が必要なのですか？', 'Google Playで一般公開を申請するには、アプリごとに、12人以上の方が14日間続けてテストに参加していることが条件になるためです。途中で参加をやめると、人数から外れます。'),
       ('iPhone版と同じ内容ですか？', '先行テスト版のため、iPhone版より古い内容や、動きの不安定な所が残っていることがあります。気づいたことを教えていただけると助かります。'),
       ('やめたいときは、どうすればよいですか？', '各アプリの参加ページを開くと、テストをやめるための案内が出ます。グループは、Googleグループの画面からいつでも退会できます。')]
esc = html.escape
CSS = '''
.an{--g:#0b6b3a}.an-step{margin:clamp(2.6rem,6vw,4.4rem) 0 0;scroll-margin-top:90px}.an-step>h2{display:flex;align-items:center;gap:.6em;margin:0 0 .7rem;font-size:clamp(1.5rem,3.4vw,2.2rem);line-height:1.35}
.an-step>h2 i{flex:none;display:grid;place-items:center;width:1.7em;height:1.7em;border-radius:50%;background:var(--g);color:#fff;font-style:normal;font-size:.8em}.an p{line-height:1.9;margin:0}.an-step>p{max-width:42em}
.an-btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 1.4rem;border-radius:14px;font-weight:800;text-decoration:none;background:var(--g);color:#fff!important}.an-btn.line{background:#fff;color:#14171c!important;box-shadow:inset 0 0 0 2px #14171c}
.an-step>.an-btn{margin-top:1.2rem;font-size:1.1rem;min-height:58px;padding:0 1.9rem}
.an-app{display:grid;grid-template-columns:72px 1fr;gap:.4rem 1.1rem;align-items:center;padding:1.7rem 0;border-top:1px solid #14171c26;scroll-margin-top:90px}.an-app:target{background:#fff7d6;box-shadow:0 0 0 14px #fff7d6}
.an-app img{width:72px;height:72px;border-radius:17px}.an-app h3{margin:0;font-size:1.35rem;line-height:1.4}.an-app .do{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:.7rem;align-items:center;margin-top:.7rem}.an-app .do a:last-child{padding:.8rem .4rem;font-weight:700}
@media(min-width:860px){.an-app{grid-template-columns:72px 1fr auto}.an-app .do{grid-column:auto;margin:0}}@media(max-width:520px){.an-app .do .an-btn{flex:1 1 100%}}
.an details{border-top:1px solid #14171c26}.an summary{cursor:pointer;padding:1rem 0;font-weight:800;min-height:44px}.an details p{padding:0 0 1.2rem;max-width:46em}
'''
def app(slug, name, line, icon, pkg, color, page):
    at = f'target="_blank" rel="noopener" data-store="google" data-app="{slug}"'
    return (f'<article class="an-app" id="{slug}"><img src="{icon}" alt="{name}のアイコン" width="256" height="256" loading="lazy"><div><h3>{name}</h3><p>{line}</p></div>'
            f'<div class="do"><a class="an-btn" href="https://play.google.com/apps/testing/{pkg}" {at} data-placement="android-2-optin">① テスターになる</a>'
            f'<a class="an-btn line" href="https://play.google.com/store/apps/details?id={pkg}" {at} data-placement="android-3-play">② Google Playでダウンロード</a><a href="{page}">くわしく</a></div></article>')
main = f'''<main id="tf-main"><div class="tf-container an"><nav aria-label="パンくず" class="tf-breadcrumb"><a href="/">ホーム</a><span aria-hidden="true">/</span><a href="/apps.html">アプリ一覧</a><span aria-hidden="true">/</span><span aria-current="page">Androidの先行テスト</span></nav>
<div class="tf-page-heading"><h1>Android版を、<br><span class="tf-accent">公開より先に、無料で。</span></h1><p class="tf-lead">Google Playでの一般公開に向けて、いっしょに試してくださる方を募集しています。公開には、アプリごとに12人以上の方の参加が必要です。Androidスマホで、上から順に進めてください。</p></div>
<section class="an-step" id="group"><h2><i>1</i>Googleグループに参加する</h2><p>Google Playで使っているGoogleアカウントでログインし、「グループに参加」を押します。最初の1回だけで、下のアプリすべてに使えます。</p><a class="an-btn" href="{GROUP}" target="_blank" rel="noopener" data-placement="android-1-group">Googleグループを開く</a></section>
<section class="an-step" id="apps"><h2><i>2</i>アプリをえらんで、ダウンロードする</h2><p>同じアカウントのまま、①で「テスターになる」（Become a tester）を押し、②でインストールします。①が終わる前は、②のページが表示されません。</p><div style="margin-top:1.6rem">{''.join(app(*a) for a in APPS)}</div></section>
<section class="an-step" id="keep"><h2><i>3</i>14日間、そのまま残しておく</h2><p>インストールしたら、14日間はテスターをやめずに、ときどき開いてみてください。気づいたことは <a href="mailto:trailfusionai@gmail.com?subject=Android%E7%89%88%E3%81%AE%E6%84%9F%E6%83%B3">trailfusionai@gmail.com</a> へお送りください。グループへの投稿はだれでも読めるので、個人の情報は書かないでください。</p></section>
<section class="an-step" id="faq"><h2>よくある質問</h2>{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)}</section>
<p style="margin:2.4rem 0 4rem"><a href="/quest/">合格！クエスト</a>のAndroid版は公開済みです。グループに参加しなくても、<a href="https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app" data-store="google" data-app="quest" data-placement="android-page">Google Play</a>からダウンロードできます。</p></div></main>'''
s = (ROOT / 'support/index.html').read_text()
old_t, old_d = re.search(r'<title>(.*?)</title>', s)[1], re.search(r'<meta content="([^"]*)" name="description"/>', s)[1]
head, rest = s.split('</head>', 1) if '</head>' in s else s.split('<body', 1)
ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)[1])
graph = [x for x in ld['@graph'] if x['@type'] in ('Organization', 'WebSite')] + [
    {'@type': 'WebPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'ja', 'isPartOf': {'@id': 'https://trailfusionai.com/#website'}},
    {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
    {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('ホーム', 'https://trailfusionai.com/'), ('アプリ一覧', 'https://trailfusionai.com/apps.html'), ('Androidの先行テスト', URL)])]}]
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '@@LD@@', head, count=1, flags=re.S).replace(old_t, esc(TITLE)).replace(old_d, esc(DESC)).replace(OLD, URL)
head = head.replace('@@LD@@', '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>')
sep = '</head>' if '</head>' in s else '</head><body'
rest, n = re.subn(r'<main id="tf-main">.*?</main>', lambda _: main, rest, count=1, flags=re.S); assert n == 1
(ROOT / 'android.html').write_text(head + f'<style>{CSS}</style>' + sep + rest)
print('android.html', (ROOT / 'android.html').stat().st_size)
