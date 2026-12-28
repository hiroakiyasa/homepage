#!/usr/bin/env python3
"""全日本絵巻の紹介ページ /zennihon-emaki.html を作る。何度流しても同じ結果になる。
頭と足の共通部品は jikuu-japan-privacy.html から借りる。戦の一覧は battles.json（アプリの一覧から写した物）。
公開したら RELEASED にストアの URL を入れて流し直し、最後に python3 scripts/seo/llms.py。"""
import html, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
RELEASED = ''          # 例 'https://apps.apple.com/jp/app/id6845878430'
URL, M, ORG = 'https://trailfusionai.com/zennihon-emaki.html', '/assets/media/jikuu-japan/', 'https://trailfusionai.com/#organization'
YT, LIST = 'https://www.youtube.com/@VAN_OASIS', 'https://www.youtube.com/playlist?list=PLfBdPV5aDvHo'
TITLE = '全日本絵巻｜日本史の歴史地図・年表アプリ（勢力図と3D合戦）'
DESC = '縄文から現代までの日本史を、歴史地図と年表でたどるアプリ。年を指で動かすと勢力図が変わり、関ヶ原や桶狭間など213の合戦を3Dで見られます。城・古墳・文化財・近くの史跡も。iPhone・iPad向けに公開準備中。'
esc = html.escape

SHOTS = [('指で年を動かすと、日本の勢力図が変わる画面', '年表と勢力図'), ('関ヶ原の戦いを立体の地形で再現した画面', '3Dの合戦'), ('1570年の領土の移り変わりを語りつきでたどる画面', '領土の移り変わり'),
         ('土地と税の歴史を「なぜ？」でつなぐ画面', '流れでつかむ'), ('神武天皇から続く天皇の系図の画面', '人物と系図'), ('城や社寺、仏像などの文化財を写真で見る画面', '文化財'), ('いまいる場所の近くの史跡をさがす画面', '近くの史跡')]
FEATURES = [
    ('その年の勢力図が出る歴史地図', '時代の帯を指ですべらせて、好きな年で止めると、地図がその年の勢力図に変わります。縄文から明治まで225の年の移り変わりを収録し、「なぜ領土が変わったのか」を短い語りで聞けます。'),
    ('213の合戦を3Dで再現', '源平、元寇、戦国、幕末から近代まで。立体の地形の上で、軍勢の動き、きっかけ、勝敗の分かれ目、その後までを、語りと効果音つきで見られます。推定の部分は、画面に「推定」と書いています。'),
    ('城・古墳・神社・寺・文化財', '城、社寺、古墳、仏像、絵巻、刀剣などを、写真と解説で。だれが建て、何が起き、今は何が残るのかを、地図の場所からたどれます。'),
    ('人物と系図のつながり', '神武天皇から今の天皇までの系図と、人・場所・物・出来事の関係が広がる「つながり図」。武将や文化人を、点でなく線で覚えられます。'),
    ('いま行ける史跡めぐり', '現在地の近くにある史跡を近い順に出し、奈良の旅のコースは語りを聞きながら歩けます。「行った」「行きたい」や写真の記録は、端末の中だけに残ります。'),
    ('学び直しと受験の復習', '3分で読める物語、2人の人生を並べる年表、時代あてクイズ。中学・高校・大学受験で覚える508項目は、まちがえた所が日をあけてもう一度出ます。')]
SPEC = [('アプリ名', '全日本絵巻（ぜんにほんえまき）／英語表記 Zen Nihon Emaki'), ('種類', '日本史の歴史地図・年表アプリ（教育／旅行）'), ('対応', 'iPhone・iPad（iOS・iPadOS 16.4以降）'), ('公開', '公開準備中。Android版も準備中'), ('言語', '日本語'), ('あつかう時代', '旧石器・縄文から現代まで（合戦は663年の白村江の戦いから1945年まで）'),
        ('収録数', '3Dの合戦213、戦の一覧1,374件、勢力図の年225、受験の項目508、地域の調査1,744市区町村（2026年12月時点）'), ('料金', 'アプリ内課金あり。地図、すべての項目、3Dの合戦、語り、クイズは課金なしで使えます。課金で増えるのは、旅の地図を端末に保存できるコースの数です'), ('広告・登録', 'アプリに広告は入れていません（YouTubeの動画には広告が出ることがあります）。アカウント登録は不要です'), ('提供者', 'TrailFusion AI（湯浅浩章・名古屋）。App Store の販売元名は hiroaki yuasa')]
FAQ = [
    ('全日本絵巻は、どんなアプリですか？', '縄文から現代までの日本史を、歴史地図と年表でたどるiPhone・iPad向けのアプリです。年を指で動かすと、その年の勢力図に変わり、合戦、人物、文化財、史跡を同じ地図から開けます。'),
    ('戦国時代の勢力図は、年ごとに見られますか？', 'はい。領土が変わった年ごとに見られます。織田・武田・上杉・毛利・島津などの領地がどう動いたかを、理由の短い語りつきで順にたどれます。境は郡を単位にしたおおよその目安です。'),
    ('どの合戦を3Dで見られますか？', '関ヶ原の戦い、桶狭間の戦い、川中島の戦い、長篠の戦い、壇ノ浦の戦いなど213戦です。一覧はこのページの「3Dで見られる合戦」にあります。3Dがなめらかに動かない端末では、動画のある戦は自動でYouTubeの動画に替わります。'),
    ('歴史の学び直しに使えますか？', '使えます。3分ほどで読める物語と、時代をまたいで「なぜ？」でつなぐ「流れの線」から始められます。受験の範囲だけにしぼって復習することもできます。'),
    ('城めぐりや史跡めぐりに使えますか？', '使えます。現在地の近くの史跡を近い順に出します。位置情報は端末の中だけで使い、提供者へは送りません。私有地や非公開の場所もあるため、お出かけ前に所有者や自治体の案内をご確認ください。'),
    ('内容の根拠は何ですか？', '自治体や博物館などの公開資料をもとにし、各項目から元の資料を開けます。伝承、推定、異説は、分かっている事実と分けて表示します。場面の想像図にはAIで描いた絵があり、そのことを画面に書いています。'),
    ('通信がなくても使えますか？', '年表、項目の文章、勢力図は、通信がなくても見られます。合戦の3Dと動画、地図の拡大表示には通信が必要です。'),
    ('いつ公開されますか？', '公開の準備中です。公開したら、このページとYouTubeチャンネルでお知らせします。')]
ERAS = [('飛鳥・奈良・平安', -9999, 1184), ('鎌倉・南北朝・室町', 1185, 1466), ('戦国・安土桃山', 1467, 1602), ('江戸', 1603, 1867), ('明治から昭和', 1868, 9999)]

battles = json.loads((Path(__file__).parent / 'battles.json').read_text())
def era(name, a, b):
    rows = [(t, y) for t, y in battles if a <= y <= b]
    return f'<details><summary>{name}<span>{len(rows)}戦</span></summary><ul>' + ''.join(f'<li>{esc(t)}<small>{y}年</small></li>' for t, y in rows) + '</ul></details>'
listed = ''.join(era(*e) for e in ERAS)
assert listed.count('<li>') == len(battles) == 213

app = {'@type': 'MobileApplication', '@id': URL + '#app', 'name': '全日本絵巻', 'alternateName': ['Zen Nihon Emaki', 'ぜんにほんえまき'], 'url': URL, 'description': DESC, 'applicationCategory': 'EducationalApplication', 'operatingSystem': 'iOS 16.4 or later, iPadOS 16.4 or later', 'inLanguage': 'ja', 'image': 'https://trailfusionai.com' + M + 'header.webp',
       'screenshot': ['https://trailfusionai.com' + M + f'screen-{i}.webp' for i in range(1, 8)], 'featureList': [f[0] for f in FEATURES], 'publisher': {'@id': ORG}, 'about': [{'@type': 'Thing', 'name': x} for x in ('日本の歴史', '歴史地図', '戦国時代', '日本の城', '史跡')]}
if RELEASED: app |= {'installUrl': RELEASED, 'downloadUrl': RELEASED}
graph = [app, {'@type': 'WebPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'ja', 'isPartOf': {'@id': 'https://trailfusionai.com/#website'}, 'mainEntity': {'@id': URL + '#app'}},
         {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
         {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('ホーム', 'https://trailfusionai.com/'), ('アプリ一覧', 'https://trailfusionai.com/apps.html'), ('全日本絵巻', URL)])]}]

CSS = '''
.em{--ink:#241a14;--red:#b3201c;--gold:#e7c36a;--paper:#fbf5e8;color:var(--ink);background:var(--paper);line-height:1.9}
.em section{padding:clamp(3rem,7vw,5.5rem) 0}.em .in{width:min(1080px,calc(100% - 40px));margin:0 auto}
.em h1,.em h2{font-family:"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif;font-weight:700;line-height:1.35;letter-spacing:.02em;text-wrap:balance}
.em h2{font-size:clamp(1.6rem,3.6vw,2.4rem);margin:0 0 1rem}.em p{margin:0}.em a{color:var(--red);text-underline-offset:.2em}
.em .hero{position:relative;padding:0;color:#fff;background:#1c1114;isolation:isolate}
.em .hero>img{width:100%;height:clamp(430px,62vw,720px);object-fit:cover;object-position:50% 35%;display:block}
.em .hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 25%,rgba(20,10,12,.88) 82%);z-index:0}
.em .hero .in{position:absolute;left:0;right:0;bottom:clamp(1.5rem,4vw,3.2rem);z-index:1}
.em .hero h1{font-size:clamp(2.1rem,6.2vw,4.2rem);margin:0;color:#fff}.em .hero h1 small{display:block;font-size:.42em;color:var(--gold);margin-bottom:.3em}
.em .hero p{max-width:44em;margin-top:.8rem;font-size:clamp(.98rem,1.6vw,1.12rem)}
.em .go{display:flex;flex-wrap:wrap;gap:.8rem;margin-top:1.3rem;align-items:center}
.em .btn{display:inline-flex;align-items:center;min-height:48px;padding:0 1.5rem;border-radius:99px;font-weight:800;text-decoration:none;background:var(--gold);color:var(--ink)}
.em .soon{border:1.5px solid var(--gold);color:var(--gold);background:rgba(20,10,12,.4)}
.em .lead{font-size:clamp(1.05rem,1.9vw,1.25rem);max-width:42em}
.em .shots{display:flex;gap:16px;overflow-x:auto;padding:1.6rem max(20px,calc((100% - 1080px)/2)) 1rem;scroll-snap-type:x proximity}
.em .shots figure{flex:0 0 clamp(200px,23vw,250px);margin:0;scroll-snap-align:center}.em .shots img{width:100%;height:auto;border-radius:14px;display:block}.em .shots figcaption{font-size:.9rem;font-weight:700;margin-top:.5rem}
.em .feat{display:grid;gap:1.8rem 3rem;margin-top:1.6rem}@media(min-width:760px){.em .feat{grid-template-columns:1fr 1fr}}
.em .feat h3{font-size:1.15rem;font-weight:800;margin:0 0 .3rem;color:var(--red)}
.em .war{background:#1b1512;color:#f7efdc}.em .war h2{color:#fff}.em .war a{color:var(--gold)}
.em .war .pics{display:grid;gap:12px;grid-template-columns:repeat(2,1fr);margin:1.6rem 0}@media(min-width:900px){.em .war .pics{grid-template-columns:repeat(4,1fr)}}
.em .war figure{margin:0}.em .war figure img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;border-radius:10px;display:block}.em .war figcaption{font-size:.88rem;font-weight:700;margin-top:.35rem;line-height:1.5}
.em details{border-top:1px solid rgba(231,195,106,.35)}.em summary{cursor:pointer;padding:.95rem 0;font-weight:800;min-height:44px}.em summary span{margin-left:.8em;color:var(--gold);font-size:.88em}
.em .war ul{columns:2;column-gap:1.4rem;padding:0 0 1.2rem;margin:0;list-style:none;font-size:.92rem}@media(min-width:760px){.em .war ul{columns:4}}.em .war li{break-inside:avoid;padding:.12rem 0;line-height:1.6}.em .war li small{opacity:.68;margin-left:.45em}
.em dl{margin:1.2rem 0 0}.em dl div{display:grid;gap:.1rem 1.5rem;padding:.75rem 0;border-top:1px solid rgba(36,26,20,.18)}@media(min-width:700px){.em dl div{grid-template-columns:9em 1fr}}.em dt{font-weight:800}.em dd{margin:0}
.em .qa details{border-color:rgba(36,26,20,.18)}.em .qa details p{padding:0 0 1.1rem;max-width:46em}
.em .foot{display:flex;flex-wrap:wrap;gap:.6rem 1.6rem;margin-top:1.8rem;font-weight:700}
'''
cta = f'<a class="btn" href="{RELEASED}">App Store で見る</a>' if RELEASED else '<span class="btn soon">iPhone・iPad 公開準備中</span>'
pics = [('sekigahara', '関ヶ原の戦い（1600年）'), ('okehazama', '桶狭間の戦い（1560年）'), ('kawanakajima4', '川中島の戦い（1561年）'), ('dannoura', '壇ノ浦の戦い（1185年）')]
body = f'''<main class="em">
<section class="hero"><img src="{M}header.webp" alt="日本地図と武将、城、塔、縄文の家をえがいた全日本絵巻の絵" width="1920" height="823" fetchpriority="high"><div class="in"><h1><small>日本史の歴史地図・年表アプリ</small>全日本絵巻</h1><p>指をすべらせると、日本の歴史が動きだす。縄文から現代までを、勢力図と3Dの合戦でたどります。</p><div class="go">{cta}<a class="btn" href="{LIST}">合戦の動画を見る</a></div></div></section>
<section><div class="in"><h2>全日本絵巻とは</h2><p class="lead">全日本絵巻は、縄文から現代までの日本史を、1枚の歴史地図と年表でたどる iPhone・iPad 向けのアプリです。年を動かすと、その年の勢力図に変わります。同じ地図から、213の合戦の3D、人物、文化財、いまも行ける史跡へ進めます。戦国が好きな人、城めぐりをする人、歴史を学び直したい人のために作っています。</p></div>
<div class="shots" tabindex="0" role="region" aria-label="アプリの画面">{''.join(f'<figure><img src="{M}screen-{i}.webp" alt="{a}" width="600" height="1304" loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>' for i, (a, c) in enumerate(SHOTS, 1))}</div></section>
<section style="background:#fff"><div class="in"><h2>できること</h2><div class="feat">{''.join(f'<div><h3>{h}</h3><p>{p}</p></div>' for h, p in FEATURES)}</div></div></section>
<section class="war" id="battles"><div class="in"><h2>3Dで見られる合戦</h2><p>白村江の戦いから昭和の戦いまで、213戦。時代をひらくと、名前の一覧が出ます。解説の動画は <a href="{YT}">YouTube（@VAN_OASIS）</a>でも公開しています。</p><div class="pics">{''.join(f'<figure><img src="{M}battle-{n}.webp" alt="{c}の絵" width="900" height="600" loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>' for n, c in pics)}</div>{listed}</div></section>
<section><div class="in"><h2>基本の情報</h2><dl>{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in SPEC)}</dl></div></section>
<section class="qa" id="faq" style="background:#fff"><div class="in"><h2>よくある質問</h2>{''.join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))}<div class="foot"><a href="/jikuu-japan-support.html">サポート</a><a href="/jikuu-japan-privacy.html">プライバシーポリシー</a><a href="/quest/">合格！クエスト（受験の学習アプリ）</a><a href="/apps.html">アプリ一覧</a></div><p style="margin-top:1.4rem;font-size:.88rem">更新日：2026年12月29日</p></div></section>
</main>'''

base = (ROOT / 'jikuu-japan-privacy.html').read_text()
head, rest = base.split('</head>', 1)
head = re.sub(r'<style>.*?</style>', '', head, flags=re.S)
old_t, old_d = re.search(r'<title>(.*?)</title>', head)[1], re.search(r'<meta content="([^"]*)" name="description"/>', head)[1]
org = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)[1])['@graph']
keep = [x for x in org if x['@type'] in ('Organization', 'WebSite')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': keep + graph}, ensure_ascii=False) + '</script>', head, count=1, flags=re.S)
head = head.replace(old_t, esc(TITLE)).replace(old_d, esc(DESC)).replace('https://trailfusionai.com/jikuu-japan-privacy.html', URL).replace('content="https://trailfusionai.com/assets/media/jikuu-japan/icon.webp"', 'content="https://trailfusionai.com/assets/media/jikuu-japan/header.webp"')
rest = re.sub(r'<main>.*?</main>', lambda _: body, rest, count=1, flags=re.S)
assert 'class="tf-legal-content"' in rest; rest = rest.replace('class="tf-legal-content"', '', 1)      # 規約ページ用の細い幅をはずす
(ROOT / 'zennihon-emaki.html').write_text(head + f'<style>{CSS}</style></head>' + rest)
print('zennihon-emaki.html', (ROOT / 'zennihon-emaki.html').stat().st_size)
