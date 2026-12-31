#!/usr/bin/env python3
"""全日本絵巻の紹介ページ /zennihon-emaki.html を作る。何度流しても同じ結果になる。
頭と足の共通部品は jikuu-japan-privacy.html から借りる。戦の一覧は battles.json（アプリの一覧から写した物）。
公開したら RELEASED にストアの URL を入れて流し直し、最後に python3 scripts/seo/llms.py。"""
import hashlib, html, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import eras
ROOT = Path(__file__).resolve().parents[2]
RELEASED = 'https://apps.apple.com/jp/app/id6845878430'      # 2026-12-31 公開
# Android は Google Play のクローズドテスト中。製品版になったら ANDROID の節をストアの直リンクだけに替える
GROUP, OPTIN, PLAY = 'https://groups.google.com/g/gokaku-rikaquest-android-testers', 'https://play.google.com/apps/testing/com.trailfusionai.jikuujapan', 'https://play.google.com/store/apps/details?id=com.trailfusionai.jikuujapan'
URL, M, ORG = 'https://trailfusionai.com/zennihon-emaki.html', '/assets/media/jikuu-japan/', 'https://trailfusionai.com/#organization'
YT, LIST = 'https://www.youtube.com/@VAN_OASIS', 'https://www.youtube.com/playlist?list=PLfBdPV5aDvHo'
TITLE = '全日本絵巻｜日本史の歴史地図・年表アプリ（勢力図と3D合戦）'
DESC = '縄文から現代までの日本史を、歴史地図と年表でたどるアプリ。年を指で動かすと勢力図が変わり、関ヶ原や桶狭間など213の合戦を3Dで見られます。城・古墳・文化財・近くの史跡も。iPhone・iPadで無料ダウンロード。Androidは先行テストで無料。'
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
SPEC = [('アプリ名', '全日本絵巻（ぜんにほんえまき）／英語表記 Zen Nihon Emaki'), ('種類', '日本史の歴史地図・年表アプリ（教育／旅行）'), ('対応', 'iPhone・iPad（iOS・iPadOS 16.4以降）、Android（先行テスト版）'), ('公開', '2026年12月に App Store で公開。Android版は Google Play の先行テスト中'), ('言語', '日本語'), ('あつかう時代', '旧石器・縄文から現代まで（合戦は663年の白村江の戦いから1945年まで）'),
        ('収録数', '3Dの合戦213、戦の一覧1,374件、勢力図の年225、受験の項目508、地域の調査1,744市区町村（2026年12月時点）'), ('料金', 'ダウンロード無料・アプリ内課金あり。地図、すべての項目、3Dの合戦、語り、クイズは課金なしで使えます。課金で増えるのは、旅の地図を端末に保存できるコースの数です'), ('広告・登録', '広告はありません。アカウント登録は不要です'), ('提供者', 'TrailFusion AI（湯浅浩章・名古屋）。App Store の販売元名は hiroaki yuasa')]
FAQ = [
    ('全日本絵巻は、どんなアプリですか？', '縄文から現代までの日本史を、歴史地図と年表でたどるアプリです。iPhone・iPadと、Android（先行テスト版）で使えます。年を指で動かすと、その年の勢力図に変わり、合戦、人物、文化財、史跡を同じ地図から開けます。'),
    ('戦国時代の勢力図は、年ごとに見られますか？', 'はい。領土が変わった年ごとに見られます。織田・武田・上杉・毛利・島津などの領地がどう動いたかを、理由の短い語りつきで順にたどれます。境は郡を単位にしたおおよその目安です。'),
    ('どの合戦を3Dで見られますか？', '関ヶ原の戦い、桶狭間の戦い、川中島の戦い、長篠の戦い、壇ノ浦の戦いなど213戦です。一覧はこのページの「3Dで見られる合戦」にあります。重い端末では、兵の数と細かさを自動で下げて見せます。'),
    ('歴史の学び直しに使えますか？', '使えます。3分ほどで読める物語と、時代をまたいで「なぜ？」でつなぐ「流れの線」から始められます。受験の範囲だけにしぼって復習することもできます。'),
    ('城めぐりや史跡めぐりに使えますか？', '使えます。現在地の近くの史跡を近い順に出します。位置情報は端末の中だけで使い、提供者へは送りません。私有地や非公開の場所もあるため、お出かけ前に所有者や自治体の案内をご確認ください。'),
    ('内容の根拠は何ですか？', '自治体や博物館などの公開資料をもとにし、各項目から元の資料を開けます。伝承、推定、異説は、分かっている事実と分けて表示します。場面の想像図にはAIで描いた絵があり、そのことを画面に書いています。'),
    ('通信がなくても使えますか？', '年表、項目の文章、勢力図は、通信がなくても見られます。合戦の3D、地図の拡大表示には通信が必要です。'),
    ('どこからダウンロードできますか？', 'iPhone・iPadは、App Storeから無料でダウンロードできます。このページの「App Storeでダウンロード」から開けます。Androidは、先行テストに参加すると、Google Playから無料でダウンロードできます。地図、3Dの合戦、語り、クイズは課金なしで使えます。'),
    ('Androidでも使えますか？', '使えます。いまは一般公開前の先行テスト中です。Googleグループに参加し、テスターになると、Google Playから無料でダウンロードできます。手順は、このページの「Android版のダウンロード」にあります。'),
    ('Google Playのページが開けません。', 'Googleグループに参加したアカウントと、Google Playで使っているアカウントが同じかをご確認ください。グループに参加した直後は、反映まで時間がかかることがあります。少し待ってから、もう一度お試しください。')]
ERAS = [('飛鳥・奈良・平安', -9999, 1184), ('鎌倉・南北朝・室町', 1185, 1466), ('戦国・安土桃山', 1467, 1602), ('江戸', 1603, 1867), ('明治から昭和', 1868, 9999)]

battles = json.loads((Path(__file__).parent / 'battles.json').read_text())
def period(name, a, b):
    rows = [(t, y) for t, y in battles if a <= y <= b]
    return f'<details><summary>{name}<span>{len(rows)}戦</span></summary><ul>' + ''.join(f'<li>{esc(t)}<small>{y}年</small></li>' for t, y in rows) + '</ul></details>'
listed = ''.join(period(*e) for e in ERAS)
assert listed.count('<li>') == len(battles) == 213

app = {'@type': 'MobileApplication', '@id': URL + '#app', 'name': '全日本絵巻', 'alternateName': ['Zen Nihon Emaki', 'ぜんにほんえまき'], 'url': URL, 'description': DESC, 'applicationCategory': 'EducationalApplication', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}, 'operatingSystem': 'iOS 16.4 or later, iPadOS 16.4 or later', 'inLanguage': 'ja', 'image': 'https://trailfusionai.com' + M + 'hero.webp',
       'screenshot': ['https://trailfusionai.com' + M + f'screen-{i}.webp' for i in range(1, 8)], 'featureList': [f[0] for f in FEATURES], 'publisher': {'@id': ORG}, 'about': [{'@type': 'Thing', 'name': x} for x in ('日本の歴史', '歴史地図', '戦国時代', '日本の城', '史跡')]}
if RELEASED: app |= {'installUrl': RELEASED, 'downloadUrl': RELEASED}
graph = [app, {'@type': 'WebPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'ja', 'isPartOf': {'@id': 'https://trailfusionai.com/#website'}, 'mainEntity': {'@id': URL + '#app'}},
         {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
         {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('ホーム', 'https://trailfusionai.com/'), ('アプリ一覧', 'https://trailfusionai.com/apps.html'), ('全日本絵巻', URL)])]}]

CSS = '''
.em{--mincho:"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif;--ink:#241a14;--red:#b3201c;--gold:#e7c36a;--night:#160c12;--paper:#fbf5e8;color:var(--ink);background:var(--paper);line-height:1.9;overflow:clip}
.em section{position:relative;padding:clamp(3.5rem,8vw,7rem) 0}.em .in{width:min(1180px,calc(100% - 48px));margin:0 auto}
.em h1,.em h2,.em h3{font-family:var(--mincho);font-weight:700;line-height:1.35;letter-spacing:.02em;text-wrap:balance;word-break:auto-phrase}
.em h2{font-size:clamp(1.9rem,4.4vw,3.4rem);margin:0 0 1rem}.em p{margin:0}.em a{color:var(--red);text-underline-offset:.2em}
.em .dark{background:var(--night);color:#f3e9d5}.em .dark h2,.em .dark h3{color:#fff}
.em .hero{padding:0;color:#fff;background:var(--night);isolation:isolate;min-height:min(900px,calc(100svh - 76px));display:grid;align-items:center;overflow:clip}
.em .hero:before{display:none}.em .still{position:absolute;right:20px;bottom:20px;min-height:44px;padding:0 1.1rem;border-radius:99px;border:1px solid #e7c36a99;background:#160c12cc;color:#f8eed6;font-weight:700;font-size:.85rem;cursor:pointer}.em .hero picture{position:absolute;inset:0;z-index:-2}.em .hero picture img{width:100%;height:100%;object-fit:cover;object-position:72% 50%}
.mo .em .hero picture img{animation:era-in 14s cubic-bezier(.2,.7,.2,1) both}@keyframes era-in{from{transform:scale(1.09)}to{transform:none}}
.em .hero:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,#160c12d9 0,#160c128c 34%,#160c1200 62%),linear-gradient(#160c1200 72%,#160c12)}
.em .hero h1{font-size:clamp(3.1rem,8.6vw,7.6rem);line-height:1.16;margin:0;color:#fff;text-shadow:0 4px 30px #000a}.em .hero h1 small{display:block;font-size:clamp(1rem,1.7vw,1.35rem);letter-spacing:.06em;color:var(--gold);margin-bottom:.7em}
.em .hero p{max-width:25em;margin-top:1.1rem;font-size:clamp(1.05rem,1.6vw,1.3rem);text-shadow:0 1px 12px #000}
.em .go{display:flex;flex-wrap:wrap;gap:.8rem;margin-top:1.7rem;align-items:center}
.em .btn{display:inline-flex;align-items:center;min-height:54px;padding:0 1.8rem;border-radius:99px;font-weight:800;text-decoration:none;background:var(--gold);color:var(--ink)}
.em .soon{border:1.5px solid var(--gold);color:var(--gold);background:#160c1299}
.em .lead{font-size:clamp(1.05rem,1.8vw,1.3rem);max-width:40em}
.em .numbers{display:grid;grid-template-columns:repeat(2,1fr);gap:1.6rem 1rem;margin:2.6rem 0 0}@media(min-width:760px){.em .numbers{grid-template-columns:repeat(4,1fr)}}
.em .numbers dt{font-size:.98rem;font-weight:700}.em .numbers dd{margin:0;font:700 clamp(2.4rem,5vw,4rem)/1.1 var(--mincho);color:var(--red)}.em .numbers div{display:flex;flex-direction:column-reverse;gap:.3rem;padding:0;border:0}
@@.em .time{padding:0;isolation:isolate;overflow:clip;color:#fff;background:var(--night)}.em .time .art{position:absolute;inset:0;z-index:-2}
.em .time:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,#160c12e0 0,#160c12b0 34%,#160c1226 62%,#160c1200 80%),linear-gradient(#160c12 0,#160c1200 12%,#160c1200 84%,#160c12)}
.em .time .in{min-height:min(940px,100svh);display:grid;grid-template-columns:1.15fr minmax(230px,320px);gap:clamp(2rem,7vw,7rem);align-items:center;padding:5rem 0}
.em .time h2{color:#fff;text-shadow:0 2px 18px #000a}.em .time .lead{max-width:30em;text-shadow:0 1px 10px #000}.em .era-says{margin:1.8rem 0 1.4rem}.em .era-says p{font-size:clamp(1rem,1.4vw,1.15rem);text-shadow:0 1px 10px #000}.em .era-says b{display:block;font-size:clamp(3rem,7vw,5.6rem);line-height:1.15}
.em .era-tabs{max-width:560px}
.em .field{padding-top:0;background:var(--night)}.em .film{position:relative;overflow:clip}.em .film video{display:block;width:100%;height:clamp(420px,64vw,820px);object-fit:cover}
.em .film:after{content:"";position:absolute;inset:0;background:linear-gradient(#160c12 0,#160c1200 22%,#160c1200 45%,#160c12)}.em .film .in{position:absolute;left:0;right:0;bottom:clamp(1rem,4vw,3.5rem);z-index:1}.em .film h2{font-size:clamp(2.2rem,6vw,5rem);margin:0 0 .4rem;text-shadow:0 3px 24px #000}.em .film small{display:block;opacity:.85;margin-top:.7rem;font-size:.85rem}
.em .tale{display:grid;gap:1.4rem clamp(2rem,5vw,4.5rem);align-items:center}.em .tale+.tale{margin-top:clamp(3rem,7vw,6rem)}.em .tale img{width:100%;height:auto;display:block;border-radius:20px}.em .tale h3{font-size:clamp(1.55rem,3vw,2.5rem);margin:0 0 .7rem}
@media(min-width:860px){.em .tale{grid-template-columns:1.45fr 1fr}.em .tale:nth-child(even) .pic{order:2}.em .tale:nth-child(even){grid-template-columns:1fr 1.45fr}}
@media(max-width:860px){.em .hero{min-height:calc(100svh - 76px);align-items:end;padding-bottom:3.2rem}.em .hero picture img{object-position:50% 0}.em .hero:after{background:linear-gradient(#160c1200 38%,#160c12d0 72%,#160c12)}
.em .time .in{grid-template-columns:1fr;gap:1.4rem;padding:4rem 0 3.4rem;min-height:0}.em .time:after{background:linear-gradient(#160c12 0,#160c12a6 14%,#160c1266 50%,#160c12)}.em .time .era-phone{width:min(250px,66%);margin:0 auto}.em .era-art img{object-position:50% 50%}.em .era-tabs button{font-size:15px}.em .era-says{margin:1rem 0}}
.em .shots{display:flex;gap:16px;overflow-x:auto;padding:1.6rem max(20px,calc((100% - 1080px)/2)) 1rem;scroll-snap-type:x proximity}
.em .shots figure{flex:0 0 clamp(200px,23vw,250px);margin:0;scroll-snap-align:center}.em .shots img{width:100%;height:auto;border-radius:14px;display:block}.em .shots figcaption{font-size:.9rem;font-weight:700;margin-top:.5rem}
.em .war{background:var(--night);color:#f7efdc;padding-top:clamp(1.5rem,3vw,2.5rem)!important}.em .war a{color:var(--gold)}
.em .war .pics{display:grid;gap:12px;grid-template-columns:repeat(2,1fr);margin:1.6rem 0}@media(min-width:900px){.em .war .pics{grid-template-columns:repeat(4,1fr)}}
.em .war figure{margin:0}.em .war figure img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;border-radius:10px;display:block}.em .war figcaption{font-size:.88rem;font-weight:700;margin-top:.35rem;line-height:1.5}
.em details{border-top:1px solid rgba(231,195,106,.35)}.em summary{cursor:pointer;padding:.95rem 0;font-weight:800;min-height:44px}.em summary span{margin-left:.8em;color:var(--gold);font-size:.88em}
.em .war ul{columns:2;column-gap:1.4rem;padding:0 0 1.2rem;margin:0;list-style:none;font-size:.92rem}@media(min-width:760px){.em .war ul{columns:4}}.em .war li{break-inside:avoid;padding:.12rem 0;line-height:1.6}.em .war li small{opacity:.68;margin-left:.45em}
.em .spec{margin:1.2rem 0 0}.em .spec div{display:grid;gap:.1rem 1.5rem;padding:.75rem 0;border-top:1px solid rgba(36,26,20,.18)}@media(min-width:700px){.em .spec div{grid-template-columns:9em 1fr}}.em .spec dt{font-weight:800}.em .spec dd{margin:0}
.em .qa details{border-color:rgba(36,26,20,.18)}.em .qa details p{padding:0 0 1.1rem;max-width:46em}
.em .droid{list-style:none;margin:2.4rem 0 0;padding:0;display:grid;gap:2.2rem clamp(1.6rem,3.5vw,3rem)}@media(min-width:900px){.em .droid{grid-template-columns:repeat(3,1fr)}}
.em .droid li{display:flex;flex-direction:column;align-items:flex-start;border-top:2px solid var(--gold);padding-top:1.1rem}.em .droid b.no{font:700 2.6rem/1 var(--mincho);color:var(--gold)}.em .droid h3{font-size:1.45rem;margin:.6rem 0 .4rem}.em .droid p{margin-bottom:1.2rem}.em .droid .btn{margin-top:auto;padding:0 1.4rem}
.em .btn{color:var(--ink)}.em .btn.soon{color:var(--gold)}.em .tips{margin:2.4rem 0 0;padding-left:1.2em;max-width:46em}.em .tips li{margin:.4rem 0}.em #android{scroll-margin-top:76px}
.em .foot{display:flex;flex-wrap:wrap;gap:.6rem 1.6rem;margin-top:1.8rem;font-weight:700}
'''
CSS = CSS.replace('@@', eras.CSS)
cta = f'<a class="btn" href="{RELEASED}" data-store="apple" data-app="zennihon-emaki" data-placement="emaki-hero">App Storeでダウンロード（無料）</a>' if RELEASED else '<span class="btn soon">iPhone・iPad 公開準備中</span>'
droid = '<a class="btn soon" href="#android">Android版をダウンロード（無料）</a>'
def step(n, title, text, url, label, place): return f'<li><b class="no">{n}</b><h3>{title}</h3><p>{text}</p><a class="btn" href="{url}" target="_blank" rel="noopener" data-store="google" data-app="zennihon-emaki" data-placement="{place}">{label}</a></li>'
android = f'''<section class="dark" id="android" aria-labelledby="h-android"><div class="in"><h2 id="h-android">Android版のダウンロード</h2><p class="lead">一般公開の前に、先行テストとして無料で使えます。どなたでも参加できます。スマホで、上から順に進めてください。</p><ol class="droid">{
step(1, 'Googleグループに参加', 'Google Playで使っているGoogleアカウントでログインし、「グループに参加」を押します。', GROUP, 'Googleグループを開く', 'android-1-group')}{
step(2, 'テスターになる', '同じアカウントのまま参加ページを開き、「テスターになる」（Become a tester）を押します。', OPTIN, '参加ページを開く', 'android-2-optin')}{
step(3, 'Google Playでダウンロード', 'Google Playが開いたら、「インストール」を押します。1と2が終わる前は、ページが表示されません。', PLAY, 'Google Playを開く', 'android-3-play')}</ol><ul class="tips"><li>製品版の公開には、12人以上の方に14日間続けて参加していただく必要があります。インストール後は14日間そのまま残して、ときどき開いていただけると助かります。</li><li>ページが開けないときは、3つとも同じGoogleアカウントかをご確認ください。参加の反映に時間がかかることもあります。</li><li>グループに参加すると、<a href="/android.html" style="color:var(--gold)">車旅コンシェルジュなど、ほかのAndroidアプリ</a>も先行テストで使えます。</li><li>グループへの投稿は、だれでも読めます。個人の情報は書かず、お困りのときは<a href="/jikuu-japan-support.html" style="color:var(--gold)">サポート</a>へご連絡ください。</li></ul></div></section>'''
pics = [('sekigahara', '関ヶ原の戦い（1600年）'), ('okehazama', '桶狭間の戦い（1560年）'), ('kawanakajima4', '川中島の戦い（1561年）'), ('dannoura', '壇ノ浦の戦い（1185年）')]
TALES = [('feat-people', '赤い糸でつながる、時代の違う人びとの想像図', 3), ('feat-treasure', '仏像、土器、刀、屏風が光に浮かぶ想像図', 2), ('feat-walk', '城あとの道を歩く親子と、かつての武者の行列の想像図', 4)]
SAID = {3: '点の暗記が、線になる。', 2: '宝物の「なぜ」を知る。', 4: '読んだあと、会いに行く。'}
COUNT = [('225', '勢力図の年'), ('213', '3Dの合戦'), ('1,374', '戦の一覧'), ('508', '受験で覚える項目')]
body = f'''<main class="em">
<section class="hero"><picture><source media="(max-width:860px)" srcset="{M}hero-m.webp"><img src="{M}hero.webp" alt="海の上に広がる絵巻物から、縄文から明治までの日本の景色が立ち上がる絵" width="1672" height="941" fetchpriority="high"></picture><div class="in"><h1><small>日本史の歴史地図・年表アプリ</small>全日本絵巻</h1><p>指をすべらせると、日本の歴史が動きだす。縄文から現代までを、勢力図と3Dの合戦でたどります。</p><div class="go">{cta}{droid}<a href="{LIST}" style="color:#fff;font-weight:700">合戦の動画を見る</a></div></div></section>
<section class="time" data-eras aria-labelledby="h-time"><div class="art" aria-hidden="true">{eras.worlds()}</div><div class="in"><div><h2 id="h-time">時代をえらぶ。<br>日本が、変わる。</h2><p class="lead">年を動かすと、その年の勢力図に。なぜ領土が変わったのかは、短い語りで聞けます。</p>{eras.years()}{eras.tabs()}</div>{eras.maps()}</div><button type="button" class="still" data-still hidden>動きを止める</button></section>
<section><div class="in"><h2>全日本絵巻とは</h2><p class="lead">全日本絵巻は、縄文から現代までの日本史を、1枚の歴史地図と年表でたどるアプリです。iPhone・iPad と、Android（先行テスト版）で使えます。年を動かすと、その年の勢力図に変わります。同じ地図から、213の合戦の3D、人物、文化財、いまも行ける史跡へ進めます。戦国が好きな人、城めぐりをする人、歴史を学び直したい人のために作っています。</p><dl class="numbers">{''.join(f'<div><dt>{t}</dt><dd>{n}</dd></div>' for n, t in COUNT)}</dl></div></section>
<section class="field dark"><div class="film">{eras.battle()}<div class="in"><h2>213の合戦を、<br>戦場のまんなかで。</h2><p class="lead">軍勢の動き、きっかけ、勝敗の分かれ目。立体の地形の上で、語りと効果音つきで見られます。推定の部分は、画面に「推定」と書いています。</p><small>映像：川中島の戦い（1561年）の3D再現</small></div></div></section>
<section class="war" id="battles"><div class="in"><h3 style="font-size:clamp(1.4rem,2.6vw,2rem);margin:0 0 .4rem;color:#fff">3Dで見られる合戦</h3><p>白村江の戦いから昭和の戦いまで、213戦。時代をひらくと、名前の一覧が出ます。解説の動画は <a href="{YT}">YouTube（@VAN_OASIS）</a>でも公開しています。</p><div class="pics">{''.join(f'<figure><img src="{M}battle-{n}.webp" alt="{c}の絵" width="900" height="600" loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>' for n, c in pics)}</div>{listed}</div></section>
<section><div class="in">{''.join(f'<div class="tale"><div class="pic"><img src="{M}{f}.webp" alt="{alt}" width="1254" height="706" loading="lazy" decoding="async"></div><div><h3>{SAID[i]}</h3><p><b>{FEATURES[i][0]}</b></p><p>{FEATURES[i][1]}</p></div></div>' for f, alt, i in TALES)}</div></section>
<section style="background:#fff"><div class="in"><h2>学び直しも、受験も。</h2><p class="lead">{FEATURES[5][1]}</p></div>
<div class="shots" tabindex="0" role="region" aria-label="アプリの画面">{''.join(f'<figure><img src="{M}screen-{i}.webp" alt="{a}" width="600" height="1304" loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>' for i, (a, c) in enumerate(SHOTS, 1))}</div></section>
{android}
<section><div class="in"><h2>基本の情報</h2><dl class="spec">{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in SPEC)}</dl></div></section>
<section class="qa" id="faq" style="background:#fff"><div class="in"><h2>よくある質問</h2>{''.join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))}<div class="go">{cta.replace('emaki-hero', 'emaki-bottom')}<a class="btn" href="#android">Android版をダウンロード（無料）</a></div><div class="foot"><a href="/jikuu-japan-support.html">サポート</a><a href="/jikuu-japan-privacy.html">プライバシーポリシー</a><a href="/quest/">合格！クエスト（受験の学習アプリ）</a><a href="/apps.html">アプリ一覧</a></div><p style="margin-top:1.4rem;font-size:.88rem">背景と読みものの絵は、AIで描いた想像図です。地図の画面は開発中に撮ったものをふくみます。<br>更新日：2026年12月31日</p></div></section>
</main>'''

VER = hashlib.sha256((ROOT / 'assets/js/emaki-eras.js').read_bytes()).hexdigest()[:10]
MOTION = '<script>try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("mo")}catch(e){}</script>'
base = (ROOT / 'jikuu-japan-privacy.html').read_text()
head, rest = base.split('</head>', 1)
head = re.sub(r'<style>.*?</style>', '', head, flags=re.S)
old_t, old_d = re.search(r'<title>(.*?)</title>', head)[1], re.search(r'<meta content="([^"]*)" name="description"/>', head)[1]
org = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)[1])['@graph']
keep = [x for x in org if x['@type'] in ('Organization', 'WebSite')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': keep + graph}, ensure_ascii=False) + '</script>', head, count=1, flags=re.S)
head = head.replace(old_t, esc(TITLE)).replace(old_d, esc(DESC)).replace('https://trailfusionai.com/jikuu-japan-privacy.html', URL).replace('content="https://trailfusionai.com/assets/media/jikuu-japan/icon.webp"', 'content="https://trailfusionai.com/assets/media/jikuu-japan/og.jpg"')
rest = re.sub(r'<main>.*?</main>', lambda _: body, rest, count=1, flags=re.S)
assert 'class="tf-legal-content"' in rest; rest = rest.replace('class="tf-legal-content"', '', 1)      # 規約ページ用の細い幅をはずす
(ROOT / 'zennihon-emaki.html').write_text(head + f'<style>{CSS}</style>{MOTION}<script defer src="/assets/js/emaki-eras.js?v={VER}"></script></head>' + rest)
print('zennihon-emaki.html', (ROOT / 'zennihon-emaki.html').stat().st_size)
