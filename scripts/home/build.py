"""Build the Japanese home page (/), the 合格！クエスト page (/quest/) and /quest/highschool/.

  python3 scripts/home/build.py          write
  python3 scripts/home/build.py --check  exit 1 if a committed page is stale

/ shows every app, one scene at a time. This file replaces the <main> content, the title, the description, the structured
data and the marked asset block of index.html; the shared header, business notice and footer stay as the brand scripts
wrote them. /quest/ is composed in quest_page.py. Run after the other generators. See docs/brand/home-motion.md.
"""
import json, re, sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / 'emaki')]
import eras
import quest_page as quest
from data import APP_COUNT, APPS, DATE, DATE_JA, FAQ, PURPOSES, SMALL, STORE
from kit import APPLE, GOOGLE, MOTION_FIRST, ROOT, bg, esc, pic, rating, rika, version

BASE = 'https://trailfusionai.com'
TITLE = 'TrailFusion AI｜学ぶ・話す・旅する・つくるアプリの個人スタジオ'
DESC = (f'合格！クエスト、全日本絵巻、車旅コンシェルジュ、Reel Make、VoiceLink、もちのへや、BuddyTalkなど、ひとりでつくるアプリの一覧と紹介。'
        f'App Storeで{APP_COUNT}本を公開中。すべて無料でダウンロードできます。')
BY = {a['id']: a for a in APPS}


def img(src, alt, w, h, cls='', eager=False):
    return (f'<img src="{src}" alt="{esc(alt)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} width="{w}" height="{h}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async">')


def icon(a, cls='', eager=False):
    return img(a['icon'], '', 256, 256, cls, eager)


def phone(src, alt, w, h, cls=''):
    return f'<figure class="device {cls}">{img(src, alt, w, h)}</figure>'


def wave(n, cls=''):
    return f'<span class="wave {cls}" aria-hidden="true">{"<i></i>" * n}</span>'


# ---------------------------------------------------------------- opening: the cast of every app
def opening():
    photos = ''.join(pic(f'cast/photo-{n}', eager=True, cls=f'ph{i}') for i, n in enumerate(('dough', 'shelf', 'toast')))
    parts = {'quest': rika('t03_cheer'), 'emaki': img(eras.M + 'cast.webp', '', 520, 520, eager=True), 'car': pic('cast/van', eager=True), 'reel': f'<span class="fan">{photos}<b></b></span>', 'voice': pic('cast/voicelink', eager=True),
             'mochi': pic('cast/mochi', eager=True), 'buddy': pic('cast/emily', eager=True), 'word': pic('cast/ship', eager=True)}
    cast = ''.join(f'<a class="cast c-{k}" href="#{k}" style="--i:{i};--c:{BY[k]["color"]}"><span class="body">{v}</span><span class="name"><small>{BY[k]["does"]}</small>{BY[k]["short"]}</span></a>'
                   for i, (k, v) in enumerate(parts.items()))
    title = ''.join(f'<span class="ch" style="--i:{i}">{c}</span>' for i, c in enumerate('毎日に、'))
    title += '<br class="sp">' + ''.join(f'<span class="ch" style="--i:{i + 4}">{c}</span>' for i, c in enumerate('ちいさな冒険を。'))
    return f'''<section class="hero" id="top" data-live>{bg("hero", eager=True)}<div class="hero-copy"><p class="studio">TrailFusion AI は、ひとりの親がつくる<b>アプリの個人スタジオ</b>です。</p>
<h1 aria-label="毎日に、ちいさな冒険を。"><span aria-hidden="true">{title}</span></h1>
<p class="intro">学ぶ、話す、旅する、つくる、遊ぶ。<br>暮らしの「むずかしい」と「めんどう」から生まれた{APP_COUNT}本を、App Store で公開しています。</p></div>
<nav class="lineup" aria-label="アプリの主役たち">{cast}</nav></section>'''


def index():
    chips = ''.join(f'<button type="button" data-want="{k}" aria-pressed="false">{n}</button>' for k, n in PURPOSES)
    rows = ''
    for i, a in enumerate(APPS + SMALL):
        rows += (f'<li data-for="{" ".join(a["for"])}" style="--c:{a["color"]}"><a href="#{a["id"]}">{icon(a)}<span class="i-name"><strong>{a["name"]}</strong><small>{a["os"]}</small></span>'
                 f'<span class="i-line">{a["line"]}</span><b class="i-does">{a["does"]}</b></a></li>')
    return f'''<section class="idx" id="apps"><div class="br-wrap"><div class="idx-head"><h2>いま、なにをしたい？</h2><div class="want" role="group" aria-label="目的でしぼる" hidden>{chips}</div></div>
<ol class="idx-list">{rows}</ol><p class="idx-note"><span data-want-out role="status"></span>公開数と評価は{DATE_JA}時点の App Store（日本）。<a href="/apps.html">以前の単科アプリもふくむ一覧・規約・サポート</a>・ページ更新 <time datetime="2026-12-31">2026年12月31日</time></p></div></section>'''


# ---------------------------------------------------------------- one scene per app
def stores(a, place):
    out = (f'<a class="store" href="https://apps.apple.com/jp/app/id{a["apple"]}" data-store="apple" data-app="{a["slug"]}" data-placement="{place}">{APPLE}'
           f'<span><small>{"Apple Watch" if a["slug"] == "hacking-timer" else "iPhone・iPad"}</small><strong>App Store</strong></span></a>')
    if a.get('google'):
        out += (f'<a class="store" href="https://play.google.com/store/apps/details?id={a["google"]}" data-store="google" data-app="{a["slug"]}" data-placement="{place}">{GOOGLE}'
                '<span><small>Android</small><strong>Google Play</strong></span></a>')
    if a.get('google_test'):        # クローズドテスト中：手順の節へ送る
        out += (f'<a class="store" href="{a["google_test"]}" data-app="{a["slug"]}" data-placement="{place}">{GOOGLE}'
                '<span><small>Android・先行テスト</small><strong>Google Play</strong></span></a>')
    return out


def copy(k):
    a = BY[k]
    points = ''.join(f'<li data-rise style="--i:{i}"><b>{h}</b>{t}</li>' for i, (h, t) in enumerate(a['points']))
    return f'''<div class="copy"><h2 id="h-{k}" data-rise><span class="app">{icon(a)}<span>{a["name"]}{rating(a["slug"])}</span></span>{a["title"]}</h2><p class="who" data-rise>{a["who"]}</p>
<ul class="points">{points}</ul><div class="go"><a class="more" href="{a["href"]}">{a["short"]}をくわしく見る <i aria-hidden="true">→</i></a>{stores(a, "home-scene")}</div><p class="os">{a["note"]}</p></div>'''


def scene(k, world, show, body=None):
    # The anchor sits outside the sticky section, so links land on the right place while the scenes stack up.
    return f'<span class="at" id="{k}"></span><section class="scene s-{k}" data-scene="{k}" aria-labelledby="h-{k}"><div class="world" aria-hidden="true">{world}</div><div class="br-wrap stage">{body or copy(k)}{show}</div></section>'


def van():
    """The owner's camper van, right under the list of apps."""
    links = ''.join(f'<a href="/camping.html#{k}">{t}</a>' for k, t in (('electrical', 'サブバッテリー'), ('ff-heater', 'FFヒーター'), ('roof-ac', 'エアコン'), ('bed', 'ベッド')))
    return f'''<section class="vanband" aria-labelledby="h-van"><div class="br-wrap"><div class="vb-copy"><h2 id="h-van">ハイエースを、<br>自分でキャンピングカーに。</h2><p>動く3Dと作業中の写真で、取り付け方を1手順ずつ。</p>
<a class="more" href="/camping.html">キャンピングカーを見る <i aria-hidden="true">→</i></a><nav class="vb-links" aria-label="取り付け方">{links}</nav></div>
<a class="vb-pic" href="/camping.html" tabindex="-1" aria-hidden="true">{img("/assets/camping-motion/cutaway.webp", "", 1500, 1110)}</a></div></section>'''


def s_quest():
    town = ''.join(f'<span class="bld" style="--k:{n};{quest.place(s, i, j, size)}">{pic("city/" + s)}</span>' for n, (s, i, j, size) in enumerate(quest.CITY))
    town += ''.join(f'<span class="bld" style="--k:{n + 3};{quest.place(s, i, j, 1)}">{pic("city/" + s)}</span>' for n, (s, i, j) in enumerate(quest.CITY_SMALL))
    town += f'<span class="bld" style="--k:14;{quest.place("sym_18", 4, 4, 6, .64)}">{pic("city/sym_18")}</span>'
    show = f'''<div class="show"><div class="isle" aria-hidden="true">{quest.land()}{town}</div>{phone("/assets/quest/junior-science-quiz.webp", "合格！クエストの問題画面。絵を見て答え、すぐに解説が出る", 390, 844, "ph-quest")}
<span class="buddy" aria-hidden="true">{rika("t05_cheer", lazy=True)}</span></div>'''
    return scene('quest', bg('v3-sky2', 'quest'), show)


def s_emaki():
    a = BY['emaki']
    points = ''.join(f'<li data-rise style="--i:{i}"><b>{h}</b>{t}</li>' for i, (h, t) in enumerate(a['points']))
    body = f'''<div class="copy"><h2 id="h-emaki" data-rise><span class="app">{icon(a)}<span>{a["name"]}{rating(a["slug"])}</span></span>{a["title"]}</h2><p class="who" data-rise>{a["who"]}</p>
<ul class="points">{points}</ul><div class="go"><a class="more" href="{a["href"]}">全日本絵巻の世界を見る <i aria-hidden="true">→</i></a>{stores(a, "home-scene")}</div><p class="os">{a["note"]}</p></div>'''
    show = f'''<div class="show">{eras.maps("ph-emaki")}<figure class="war-card">{eras.battle()}<figcaption>川中島の戦い（1561年）</figcaption></figure>{eras.tabs()}{eras.years()}</div>'''
    return scene('emaki', eras.worlds(), show, body).replace('data-scene="emaki"', 'data-scene="emaki" data-eras')


def s_car():
    c = '/assets/car/'
    world = (f'<i class="sun"></i>{img(c + "hill-far.webp", "", 2600, 332, "far")}{img(c + "hill-near.webp", "", 2600, 352, "near")}<div class="road"><i></i></div>'
             f'<span class="stops">{img(c + "p-michinoeki.webp", "", 383, 316)}{img(c + "p-onsen.webp", "", 360, 329)}</span><span class="van">{pic("cast/van")}</span>')
    pins = ''.join(f'<img class="pin p{n}" src="{c}pin-{n}.webp" alt="" width="170" height="170" loading="lazy" decoding="async">' for n in (1, 3, 4))
    return scene('car', world, f'<div class="show">{phone(c + "s-price.webp", "車旅コンシェルジュの地図画面。駐車場が料金の順位つきのピンで並ぶ", 640, 1391, "ph-car")}<span class="pins" aria-hidden="true">{pins}</span></div>')


def s_reel():
    cuts = [('shop', '朝5時、灯りがつく。'), ('dough', 'こねて、待つ。'), ('oven', '窯の中で、ぱちぱち。'), ('shelf', '焼きあがり！'), ('toast', 'まずは、ひとくち。')]
    film = ''.join(f'<span style="--i:{i}">{pic("cast/photo-" + n)}<b>{t}</b></span>' for i, (n, t) in enumerate(cuts))
    spread = ''.join(f'<span style="--i:{i}">{pic("cast/photo-" + n)}</span>' for i, (n, _) in enumerate(cuts))
    show = f'''<div class="show" role="img" aria-label="5枚のパン屋の写真が、字幕とナレーションのついた1本の縦動画になる見本"><div class="spread">{spread}</div><div class="reel">{film}<em>{wave(16)}</em></div>
<div class="cutbar"><i></i>{"<span></span>" * 5}</div></div>'''
    return scene('reel', '<i class="glow"></i>', show)


def s_voice():
    show = f'''<div class="show"><span class="ring" aria-hidden="true"><i></i><i></i><i></i></span>{phone("/assets/voicelink-motion/s-live.webp", "VoiceLinkのライブ画面。原文の下に日本語訳が並ぶ", 600, 1304, "ph-voice")}
<p class="heard" lang="en">{wave(7)}<span>Where is the station?</span></p><p class="said">{wave(7)}<span>駅はどこですか。</span></p></div>'''
    return scene('voice', img('/assets/voicelink-motion/clouds.webp', '', 1600, 900), show)


def s_mochi():
    show = f'''<div class="show"><figure class="card">{img("/assets/brand/mochi/shot-2.webp", "もちのへやの会話画面。もちが表情で応える", 600, 1304)}</figure>
<button type="button" class="mochi" data-mochi aria-label="もちをなでる">{pic("cast/mochi")}{pic("cast/mochi-happy", cls="happy")}</button>
<div class="talk"><span>きょうね、</span><span>うん、きかせて。</span><span>ちょっと楽になった！</span></div></div>'''
    return scene('mochi', bg('room'), show)


def s_real():
    facts = [('手のひらサイズ', '高さは約9 cm。白くて丸い体に、小さな耳と、ちょこんとした足。'), ('画面が、顔になる', 'アプリと同じ19種類の表情。まばたきも、視線も、口も動く設計です。'),
             ('体で、気持ちを伝える', '体を左右に回し、両腕を別々に動かす設計です。'), ('こちらを、向いてくれる', '足のあいだのカメラは使うときだけ顔を出し、顔のある方を向く設計です。')]
    li = ''.join(f'<li data-rise style="--i:{i}"><b>{h}</b><span>{t}</span></li>' for i, (h, t) in enumerate(facts))
    body = f'''<div class="copy"><p class="soon" data-rise>開発中・2027年 発売予定</p><h2 id="h-real" data-rise><span class="app">リアルもち</span>画面のなかの「もち」が、<br>机の上へ。</h2>
<p class="who" data-rise>「もちのへや」のもちに、体をつくっています。話しかけると、表情としぐさで応える、手のひらサイズの相棒を目指しています。</p></div>'''
    show = f'''<div class="show"><i class="lamp" aria-hidden="true"></i><picture><source media="(max-width:860px)" srcset="/assets/real-mochi/hero-m.webp"><img class="robot" src="/assets/real-mochi/hero.webp" alt="リアルもちのイメージ画像。白くて丸い体の、画面の顔が笑っている" width="1200" height="1200" loading="lazy" decoding="async"></picture><p class="made">画像は設計データから作ったイメージ</p></div>
<ul class="facts">{li}</ul><div class="next"><p><b>めざしているのは、アプリと人のあいだの相棒。</b>合格！クエストの問題をもちが声で出し、答えるといっしょに喜ぶ。そんな連携も構想しています（開発予定）。</p>
<p><b>iPhoneを付ける「もちスタンド」も、先行予約を受付中。</b>勉強の見守り・充電・持ち運びの3つに変わるスマホ台です（設計中）。<a href="/mochi-stand/">もちスタンドを見る</a></p><div class="pair"><a class="more" href="/real-mochi/">リアルもちをくわしく見る <i aria-hidden="true">→</i></a><a class="plain" href="/real-mochi/#reserve">先行予約の案内へ</a></div></div>
<p class="os">開発中の製品です。画像は設計データから作ったイメージで、名称・外観・仕様・機能・発売時期は変わることがあります。</p>'''
    return scene('real', '', show, body)


def s_buddy():
    show = f'''<div class="show"><span class="emily" aria-hidden="true">{pic("cast/emily")}</span><div class="chat" lang="en"><p class="her">Hello there! It’s a pleasure to meet you.<small lang="ja">こんにちは。お会いできてうれしいです。</small></p><p class="me">Hi, Emily!</p><p class="me two">Nice to meet you!</p></div>
{phone("/assets/buddytalk-motion/screen-1.webp", "BuddyTalkの会話練習の画面。場面と最初のひとことが示される", 720, 1565, "ph-buddy")}</div>'''
    return scene('buddy', img('/assets/buddytalk-motion/place-cafe.webp', '', 1600, 900), show)


WORDS = [('star', '星', ['地図', '名前', '夜']), ('planet', '惑星', ['収穫', '合図', '星']), ('borrow', '借りる', ['貸す', '止まる', 'ささやく']), ('ancient', '古代の', ['新しい', '静かな', '遠い'])]


def s_word():
    data = esc(json.dumps([[w, a, *o] for w, a, o in WORDS], ensure_ascii=False))
    w, a, others = WORDS[0]
    opts = ''.join(f'<button type="button">{t}</button>' for t in (others[0], a, others[1], others[2]))
    show = f'''<div class="show"><div class="game" data-game="{data}"><div class="sky"><span class="foe">{pic("cast/enemy")}<b lang="en" data-word>{w}</b></span><i class="shot"></i><i class="boom"></i><span class="ship">{pic("cast/ship")}</span></div>
<p class="ask" role="status" data-ask>この単語の意味は？ 正しい訳で、撃ち落とそう。</p><div class="opts">{opts}</div></div>
{phone("/assets/word-blaster-motion/s-play.webp", "ワードブラスターのプレイ画面。単語をのせた敵を正しい訳で撃つ", 800, 1722, "ph-word")}</div>'''
    return scene('word', '<picture><source media="(max-width:720px)" srcset="/assets/word-blaster-motion/space-m.webp">' + img('/assets/word-blaster-motion/space.webp', '', 1672, 941) + '</picture>', show)


def small():
    art = {'golem': img('/assets/brand/wood-golem/shot-2.webp', '森のウッドゴーレムのタイトル画面', 600, 1304), 'timer': img('/assets/brand/hacking-timer/shot-1.webp', 'ハッキングタイマーの設定画面。30分か1時間の間隔と、曜日・時間帯を選ぶ', 600, 1304),
           'fp': img('/assets/quest/fp-japan-atlas.webp', 'FPの図鑑ページ。6分野の全体像', 788, 1400)}
    back = {'golem': bg('forest'), 'timer': bg('timer'), 'fp': bg('money')}
    out = ''
    for a in SMALL:
        out += f'''<article class="tale t-{a["id"]}" id="{a["id"]}">{back[a["id"]]}<div><h3><span class="app">{icon(a)}<span>{a["name"]}{rating(a["slug"])}</span></span>{a["title"]}</h3><p>{a["who"]}</p>
<div class="go"><a class="more" href="{a["href"]}">くわしく見る <i aria-hidden="true">→</i></a><a class="plain" href="https://apps.apple.com/jp/app/id{a["apple"]}" data-store="apple" data-app="{a["slug"]}" data-placement="home-small">App Store</a></div><p class="os">{a["note"]}</p></div><figure>{art[a["id"]]}</figure></article>'''
    return f'<section class="tales" aria-labelledby="h-small"><div class="br-wrap"><h2 id="h-small" data-rise>ちいさなアプリも、<br class="sp">本気でつくる。</h2><div class="tale-row">{out}</div></div></section>'


# ---------------------------------------------------------------- the maker, promises, questions
def maker():
    doors = [('/about/', 'つくり手の話', '家族の中学受験と、親子の旅から始まったこと。', img('/assets/about-motion/town-on.webp', '', 1672, 941)),
             ('/camping.html', 'キャンピングカーDIY', '自分で作った車内を、3Dの間取りで。', img('/assets/camping-motion/cutaway.webp', '', 1500, 1110)),
             ('/maintenance.html', '整備', '愛車のしくみと整備の記録を、3Dで。', img('/assets/maintenance-motion/s-hero.webp', '', 960, 600))]
    cards = ''.join(f'<a class="door d{i}" href="{u}" data-rise style="--i:{i}">{im}<strong>{n}</strong><span>{t}</span></a>' for i, (u, n, t, im) in enumerate(doors))
    more = ''.join(f'<a href="{u}">{n}</a>' for u, n in (('/garage/', 'つくり手のガレージ'), ('/travel/story.html', '車旅の記録'), ('/drive-routes/', '絶景ロード図鑑'), ('/car-concierge/parking/', '全国の駐車場 料金相場'), ('/partners/', '協業のご相談')))
    return f'''<section class="maker" id="maker" aria-labelledby="h-maker"><div class="br-wrap"><div class="maker-copy"><h2 id="h-maker" data-rise>つくっているのは、<br>ひとりの親です。</h2>
<p data-rise>TrailFusion AI は、湯浅 浩章（Hiro）の個人開発スタジオ。子どもの中学受験に向き合い、親子で47都道府県・約5万kmを車で旅し、キャンピングカーも自分の手で作ってきました。自分たちが「困った」「楽しい」と思ったことを、アプリにしています。</p></div>
<div class="doors">{cards}</div><p class="maker-more">{more}</p></div></section>'''


def answers():
    names = {a['slug']: a['short'] for a in APPS + SMALL}
    rows = ''.join(f'<li><span>{names[s]}</span><time datetime="{d}">{d.replace("-", ".")}</time></li>' for d, s in sorted(((v[2], k) for k, v in STORE.items() if k in names), reverse=True)[:4])
    vows = [('自分たちが使うものから', 'まず家族で使い、気づいたことを直してから届けます。'), ('集める情報を、書く', 'すべてのアプリに、プライバシーポリシーと問い合わせ窓口があります。'), ('出したあとも、直す', f'最近の更新（App Store・{DATE_JA}確認）<ul class="updates">{rows}</ul>')]
    vow = ''.join(f'<li data-rise style="--i:{i}"><b>{h}</b><div>{t}</div></li>' for i, (h, t) in enumerate(vows))
    qa = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    return f'''<section class="answers"><div class="br-wrap"><div><h2 data-rise>安心して、<br>使ってもらうために。</h2><ol class="vows">{vow}</ol></div><div><h2 id="faq" data-rise>よくある質問</h2><div class="qa">{qa}</div></div></div></section>'''


# What each account is for; addresses come from scripts/add-social-links.mjs.
FOLLOW = [('instagram', 'Instagram', 'https://www.instagram.com/trailfusionai/', '受験の一問一答を動画で'), ('tiktok', 'TikTok', 'https://www.tiktok.com/@trailfusionai', 'すきま時間のクイズ'),
          ('x', 'X（Twitter）', 'https://x.com/trailfusionai', 'アプリの最新情報'), ('threads', 'Threads', 'https://www.threads.com/@trailfusionai', 'つくり手のひとこと'),
          ('youtube', 'YouTube', 'https://www.youtube.com/@VAN_OASIS', '車旅とものづくり')]


def ending():
    dock = ''.join(f'<a href="{a["href"]}" style="--i:{i}">{icon(a)}<span>{a["short"]}</span></a>' for i, a in enumerate(x for x in APPS + SMALL if x.get('apple')))
    sns = ''.join(f'<li><a class="tf-social-link" data-platform="{i}" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{n}の公式プロフィールを新しいタブで開く"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="/assets/icons/social.svg#{i}"/></svg></a><span><b>{n}</b>{t}</span></li>' for i, n, u, t in FOLLOW)
    return f'''<section class="ending" data-live>{bg("dawn")}<div class="br-wrap"><h2 data-rise>どれから、はじめる？</h2><p data-rise>どのアプリも、ダウンロードは無料です。</p><nav class="dock" aria-label="アプリの詳細ページ">{dock}</nav>
<div class="follow" id="follow"><h3>つづきは、SNSで。</h3><ul>{sns}</ul></div></div></section>'''


def rail():
    links = ''.join(f'<a href="#{a["id"]}" data-rail="{a["id"]}" style="--c:{a["color"]}">{icon(a)}<span>{a["short"]}</span></a>' for a in APPS)
    return (f'<nav class="rail" aria-label="アプリの場面へ移動">{links}</nav>'
            '<button type="button" class="motion-toggle" data-motion hidden><span aria-hidden="true"></span><b>動きを止める</b></button>')


# ---------------------------------------------------------------- head and page
def structured(text):
    """Organization comes from the brand scripts (address, phone) and is kept as it is; the rest describes this page."""
    old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)[1])['@graph']
    org = next(n for n in old if n['@type'] == 'Organization')
    apps = [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'MobileApplication', '@id': f'{BASE}{a["href"]}#app', 'name': a['name'], 'description': a['line'], 'url': BASE + a['href'], 'operatingSystem': a['system'],
             'applicationCategory': a['category'], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}, 'publisher': {'@id': BASE + '/#org'},
             'downloadUrl': [f'https://apps.apple.com/jp/app/id{a["apple"]}'] + ([f'https://play.google.com/store/apps/details?id={a["google"]}'] if a.get('google') else [])}}
            for i, a in enumerate(x for x in APPS + SMALL if x.get('apple'))]
    graph = [org, {'@type': 'WebSite', '@id': BASE + '/#site', 'name': 'TrailFusion AI', 'url': BASE + '/', 'inLanguage': 'ja', 'publisher': {'@id': BASE + '/#org'}},
             {'@type': 'WebPage', '@id': BASE + '/#webpage', 'url': BASE + '/', 'name': TITLE, 'description': DESC, 'inLanguage': 'ja', 'dateModified': '2026-12-31', 'isPartOf': {'@id': BASE + '/#site'}, 'about': {'@id': BASE + '/#org'}, 'mainEntity': {'@id': BASE + '/#apps'}},
             {'@type': 'ItemList', '@id': BASE + '/#apps', 'name': 'TrailFusion AI のアプリ', 'numberOfItems': len(apps), 'itemListElement': apps},
             {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in FAQ]}]
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>'


def home(text):
    body = (opening() + index() + van() + '<div class="scenes">' + s_quest() + s_emaki() + s_car() + s_reel() + s_voice() + s_mochi() + s_real() + s_buddy() + s_word() + '</div>'
            + small() + maker() + answers() + ending() + rail())
    start, end = text.index('<main id="main">') + len('<main id="main">'), text.index('<!-- tf-business-main:start -->')
    diary = re.search(r'<!-- diary:start -->.*?<!-- diary:end -->', text, re.S)      # 製作日記の囲みは scripts/real-mochi/diary.py が書く。消さずに戻す
    if diary:
        mark = '先行予約の案内へ</a></div></div>'
        assert body.count(mark) == 1
        body = body.replace(mark, mark + diary[0])
    text = text[:start] + body + text[end:]
    ld = structured(text)
    text = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: ld, text, count=1, flags=re.S)
    text = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', text, count=1)
    for key, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', BASE + '/assets/home/og.jpg')):
        text = re.sub(rf'(<meta {key} content=")[^"]*', lambda m: m[1] + value, text, count=1)
    for name in ('quest-gallery:assets', 'quest-material:assets', 'home-motion'):
        text = re.sub(rf'<!-- {name}:start -->.*?<!-- {name}:end -->', '', text, flags=re.S)
    block = (f'<!-- home-motion:start -->{MOTION_FIRST}<link rel="stylesheet" href="/assets/css/home-motion.css?v={version("assets/css/home-motion.css")}">'
             f'<script defer src="/assets/js/home-motion.js?v={version("assets/js/home-motion.js")}"></script><script defer src="/assets/js/emaki-eras.js?v={version("assets/js/emaki-eras.js")}"></script><!-- home-motion:end -->')
    return text.replace('</head>', block + '</head>', 1)


def main():
    from highschool import page
    targets = {'index.html': home((ROOT / 'index.html').read_text()), 'quest/index.html': quest.page((ROOT / 'quest/index.html').read_text()), 'quest/highschool/index.html': page()}
    stale = [p for p, t in targets.items() if not (ROOT / p).is_file() or (ROOT / p).read_text() != t]
    if '--check' in sys.argv:
        print('stale:', stale or 'none')
        raise SystemExit(bool(stale))
    for p in stale:
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_text(targets[p])
    print('wrote', stale)


if __name__ == '__main__':
    main()
