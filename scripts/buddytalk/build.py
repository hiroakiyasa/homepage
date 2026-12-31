"""Build /buddytalk.html (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/buddytalk/build.py
The shared header, footer and analytics are kept from the existing page; this file owns <head> metadata and <main>.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'buddytalk.html'
V = '20261222-1'
A = '/assets/buddytalk-motion'
# App Store (Japan), read on 2026-12-22.
FACTS = {'rating': '5.0', 'count': '6', 'version': '2.0.1', 'updated': '2026.11.7'}
TITLE = 'BuddyTalk｜無料で500場面を話せるAI英会話アプリ・初心者向け｜TrailFusion AI'
DESC = 'AIの相手に短い返事を話すか入力して、英会話を練習するアプリ。あいさつから始まる500場面は無料。迷ったときは翻訳・単語・修正・提案が手助けします。広告なし、iPhone・iPad対応（Androidは先行テスト中）。'
OG = f'https://trailfusionai.com{A}/og.jpg'

ICONS = {'prev': 'M15 5l-7 7 7 7', 'next': 'M9 5l7 7-7 7', 'play': 'M8 5v14l11-7z', 'pause': 'M7 5h4v14H7zM14 5h4v14h-4z', 'close': 'M6 6l12 12M18 6L6 18'}
HELLOS = ['Hi, Emily!', 'Nice to meet you!', 'Um… hello!']
# The four helps, named as in the app.
HELP = {'fix': '修正', 'tr': '翻訳', 'word': '単語', 'hint': '提案'}
# id, place name, partner, partner line, reply, kind of help, help text, note
PLACES = [
    ('cafe', 'カフェ', 'f', 'What can I get you?', 'I’d like a small coffee, please.', 'tr', '何をお持ちしましょうか？', '相手の言葉の意味がわかる'),
    ('shop', 'お店', 'm', 'How can I help you?', 'Do you have a smaller size?', 'hint', 'Do you have a smaller size?<small>もっと小さいサイズはありますか？</small>', '次に言えるひとことが見つかる'),
    ('travel', '空港', 'f', 'Can I help you find something?', 'Where is exit?', 'fix', 'Where is <mark>the</mark> exit?<small>どの出口のことか伝わるときは、the をつけます。</small>', '自分の英語の直し方がわかる'),
    ('station', '駅', 'm', 'Shall we check the live departure board?', 'Yes. My train may be delayed.', 'word', 'departure board<small>発車案内板</small>', '相手が使った言葉を覚えられる'),
]
STORY = [('f', 'Emma', 'There is a star on my cup. Is it a map?', 'カップに星が描いてある。これは地図ですか？'), ('m', 'Mike', 'Yes! Walk to the blue shelf. Look under the little clock.', 'そうだよ！青い棚まで行って、小さな時計の下を見て。'),
         ('f', 'Emma', 'I can see a box, but it has no key.', '箱は見えるけれど、鍵がありません。'), ('m', 'Mike', 'You do not need a key. Say the word on your cup.', '鍵はいらないよ。カップに書いてある言葉を言ってみて。'),
         ('f', 'Emma', 'The word is welcome! Oh, there is a cookie inside!', '書いてあるのは「welcome」！わあ、中にクッキーがある！'), ('m', 'Mike', 'It is a gift for our new neighbor. Welcome to the street!', '新しいご近所さんへの贈り物だよ。この通りへようこそ！')]
# From the app's own catalog (version 2.0.1): conversation path, grammar path, stories.
COUNTS = [('course-daily', '1,090', '会話のレッスン'), ('course-grammar', '683', '文法のレッスン'), ('tab-story', '267', 'ストーリー')]
SCREENS = [('2', 'teal', '会話', 'Emily is listening.', '相手の表情を見ながら話します。達成したい目標は、いつも上に出ています。', 'エミリーが聞いている会話画面。タスクに「適切な挨拶をする」と表示'),
           ('1', 'coral', '会話の前に', 'Good morning!', '場面と、最初のひとことの例を読んでから始められます。', '「受付で朝の挨拶」の画面。最初のひとことの例は Good morning!'),
           ('3', 'sun', '3人で', 'Hi, Maya! Hi, Leo!', '2人の相手と、順番に話す場面です。', '3人のコミュニティートーク。MayaとLeoが並ぶ画面'),
           ('4', 'night', 'ストーリー', 'Is it a map?', 'せりふを聞きながら、英文と訳を読み進めます。', 'ストーリー「カップに描かれた地図」の画面'),
           ('5', 'teal', '会話レッスン', 'Do you live here too?', '20の分野を、やさしい順に進みます。', 'レッスン31「新しい隣人と知り合う」の画面'),
           ('6', 'coral', '文法レッスン', 'Subject, verb, object.', '文法の形を、短い返答の中で使ってみます。', '文法レッスン19「主語・動詞・目的語の語順」の画面')]
GOALS = ['住んでいると伝える', '名前を伝える', '近くのお店の話をする']
FIRST = 'Hi, I moved into apartment 305 yesterday. Do you live here too?'
DOCK = [('fix', 'あなたの返事のあとに、ここで直し方を伝えます。'), ('tr', 'こんにちは。昨日305号室に引っ越してきました。あなたもここにお住まいですか？'), ('word', 'moved into：〜に引っ越した<br>apartment：アパートの部屋'), ('hint', 'Yes, I do. I live on the second floor.')]
FAQ = [('英会話を初めて練習する場合、どこから始められますか？', 'コミュニティートークのレベル1〜5には、挨拶や自己紹介から始められる無料の500場面があります。声でも文字でも返事を入力できます。'),
       ('声を出せない場所でも使えますか？', '使えます。返事は文字でも入力できます。'),
       ('外出先でインターネットが使えないときも練習できますか？', '通常の会話には通信が必要です。対応する高性能な端末では、あらかじめモデルをダウンロードすればオフラインでも練習できます。'),
       ('無料版とProで、返答のヒントはどう変わりますか？', '無料版では各会話の最初の3回の返答に、言い方や単語の意味などのヒントが付きます。Proでは会話を続けても毎回ヒントを使えます。'),
       ('Androidでも使えますか？', '使えます。Android版は一般公開前の先行テスト中です。Googleグループに参加してテスターになると、Google Playから無料でダウンロードできます。手順は「Androidアプリの先行テスト」のページ（trailfusionai.com/android.html）にあります。'),
       ('案内は日本語で読めますか？', '読めます。練習する会話は英語のままで、案内や表現の意味を日本語で確認できます。言語設定は日本語を含む11種類です。')]


def store(place):
    return (f'<div class="stores"><a class="store" href="https://apps.apple.com/jp/app/id6744263274" data-store="apple" data-app="buddytalk" data-placement="{place}">'
            '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
            '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a>'
            f'<a class="store" href="/android.html#buddytalk" data-app="buddytalk" data-placement="{place}"><svg viewBox="0 0 25 28" aria-hidden="true"><path fill="#a5d4a0" d="M1 1v26l13-13Z"/><path fill="#f4d675" d="m1 1 17 10-4 3Z"/><path fill="#ec8661" d="m1 27 17-10-4-3Z"/><path fill="#fff" d="m18 11 6 3-6 3-4-3Z"/></svg><span><small>Android・先行テスト</small><strong>Google Play</strong></span></a></div>')


def icon(n):
    return f'<svg class="i-{n}" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[n]}"/></svg>'


def actor(who, name, alt):
    h = 778 if who == 'f' else 647
    return f'<div class="bt-actor" data-actor="{who}" data-name="{name}"><img src="{A}/{who}-portrait.webp" alt="{alt}" width="720" height="{h}" loading="lazy"><canvas aria-hidden="true"></canvas></div>'


def place(i, p):
    pid, name, who, line, reply, kind, text, note = p
    person = 'エミリー' if who == 'f' else 'マイケル'
    return (f'<div class="bt-place {"left" if i % 2 else "right"}" data-place="{i}"><div class="bt-place-bg" aria-hidden="true"><img src="{A}/place-{pid}.webp" alt="" width="1600" height="900" loading="lazy"></div>'
            f'{actor(who, "place" + str(i), f"{name}で話すAIの相手、{person}")}'
            f'<div class="bt-talk"><h3>{name}</h3><div class="bt-say big"><b>{"Emily" if who == "f" else "Michael"}</b><p lang="en">{line}</p></div><div class="bt-you"><p lang="en">{reply}</p></div>'
            f'<div class="bt-help {kind}"><b>{HELP[kind]}</b><p>{text}</p><i>{note}</i></div></div></div>')


def body():
    helps = {p[5]: (p[6], p[7]) for p in PLACES}
    parts = {
        **FACTS, 'first': FIRST,
        'hellos': ''.join(f'<button type="button" data-hello="{i}" lang="en">{t}</button>' for i, t in enumerate(HELLOS)),
        'places': ''.join(place(i, p) for i, p in enumerate(PLACES)),
        'stops': ''.join(f'<li>{p[1]}</li>' for p in PLACES) + '<li>手助け</li>',
        'helps': ''.join(f'<div class="bt-help {k}"><b>{t}</b><p>{helps[k][0]}</p><i>{helps[k][1]}</i></div>' for k, t in HELP.items()),
        'goals': ''.join(f'<li>{g}</li>' for g in GOALS),
        'dock': ''.join(f'<div class="bt-help {k}" data-help="{k}"><b>{HELP[k]}</b><p>{t}</p></div>' for k, t in DOCK),
        'story': ''.join(f'<li data-who="{w}"><b>{n}</b><p lang="en">{en}</p><small>{ja}</small></li>' for w, n, en, ja in STORY),
        'counts': ''.join(f'<li><img src="{A}/{k}.webp" alt="" width="320" height="320" loading="lazy"><b>{n}</b><span>{t}</span></li>' for k, n, t in COUNTS),
        'screens': ''.join(f'<figure class="bt-shot {c}" data-rise><button type="button" data-shot="{k}" aria-label="{t}の画面を大きく見る"><img src="{A}/screen-{k}.webp" alt="{alt}" width="720" height="1565" loading="lazy"></button><figcaption><b>{t}</b><span class="q" lang="en">{en}</span>{d}</figcaption></figure>' for k, c, t, en, d, alt in SCREENS),
        'wave': ''.join(f'<i style="--h:{h}"></i>' for h in (.3, .55, .9, .6, 1, .7, .4, .8, .5, .25)),
        'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ),
    }
    text = (ROOT / 'scripts/buddytalk/main.tmpl').read_text()
    text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: store(m[1]), text)
    text = re.sub(r'\{\{i:(\w+)\}\}', lambda m: icon(m[1]), text)
    text = re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m[1]], text)
    return re.sub(r'>\n\s*<', '><', text.strip())


def head(page):
    e = html.escape
    page = re.sub(r'<title>.*?</title>', lambda m: f'<title>{TITLE}</title>', page, count=1)
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', OG)):
        page = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(value), page, count=1)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] != 'FAQPage']
    for g in graph:
        if g['@type'] == 'WebPage':
            g.update(name=TITLE, description=DESC, dateModified='2026-12-23')
        if g['@type'] == 'MobileApplication':
            g.update(description=DESC, softwareVersion=FACTS['version'], image='https://trailfusionai.com/assets/brand/buddytalk/icon.webp')
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    ld['@graph'] = graph
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    # This page draws its own weight in pictures, so it asks for the display face only; body text uses the reader's own font.
    page = re.sub(r'https://fonts\.googleapis\.com/css2\?[^"]*', 'https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@800;900&display=swap', page, count=1)
    page = re.sub(r'<!-- bt:start -->.*?<!-- bt:end -->', '', page, flags=re.S)
    mine = ('<!-- bt:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            f'<link rel="stylesheet" href="/assets/css/buddytalk-motion.css?v={V}"><script defer src="/assets/js/buddytalk-motion.js?v={V}"></script><!-- bt:end -->')
    return page.replace('</head>', mine + '</head>', 1)


page = head(PAGE.read_text())
page = page[:page.index('<main')] + body() + page[page.index('</main>') + len('</main>'):]
PAGE.write_text(page)
print('buddytalk.html', len(page) // 1024, 'KB')
