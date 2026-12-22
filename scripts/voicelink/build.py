"""Build /voicelink.html (Japanese). Standard library only; running it twice gives the same file.

  python3 scripts/voicelink/build.py
The shared header, footer and analytics are kept from the existing page; this file owns <head> metadata and <main>.
"""
import html, json, re
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'voicelink.html'
A = '/assets/voicelink-motion'
V = '20261222-1'
# App Store (Japan), read on 2026-12-22.
FACTS = {'rating': '5.0', 'count': '3', 'version': '2.0.1', 'updated': '2026.10.21'}
TITLE = 'VoiceLink AI通訳｜オフラインで使える20言語の通訳アプリ・マイク無料｜TrailFusion AI'
DESC = '音声認識・翻訳・要約がiPhone・iPadの中だけで動く、20言語のリアルタイム通訳アプリ。言語のデータを一度ダウンロードすれば機内モードでも使えます。マイクでの通訳は無料、アカウント登録も広告もありません。'
OG = 'https://trailfusionai.com/assets/voicelink-motion/og.jpg'
# The 20 languages listed on the App Store. The example sentences were written for this page.
LANGS = [('ja', '日本語', 1, '駅はどこですか。', '水をください。', 'また明日。'), ('en', '英語', 1, 'Where is the station?', 'Water, please.', 'See you tomorrow.'),
         ('zh-Hans', '中国語（簡体字）', 1, '车站在哪里？', '请给我水。', '明天见。'), ('zh-Hant', '中国語（繁体字）', 1, '車站在哪裡？', '請給我水。', '明天見。'),
         ('ko', '韓国語', 1, '역이 어디예요?', '물 좀 주세요.', '내일 봐요.'), ('es', 'スペイン語', 0, '¿Dónde está la estación?', 'Agua, por favor.', 'Hasta mañana.'),
         ('fr', 'フランス語', 0, 'Où est la gare ?', "De l'eau, s'il vous plaît.", 'À demain.'), ('de', 'ドイツ語', 0, 'Wo ist der Bahnhof?', 'Wasser, bitte.', 'Bis morgen.'),
         ('it', 'イタリア語', 0, "Dov'è la stazione?", 'Acqua, per favore.', 'A domani.'), ('pt', 'ポルトガル語', 0, 'Onde fica a estação?', 'Água, por favor.', 'Até amanhã.'),
         ('ru', 'ロシア語', 0, 'Где находится вокзал?', 'Воды, пожалуйста.', 'До завтра.'), ('ar', 'アラビア語', 0, 'أين المحطة؟', 'ماء، من فضلك.', 'أراك غدًا.'),
         ('hi', 'ヒンディー語', 0, 'स्टेशन कहाँ है?', 'कृपया पानी दीजिए।', 'कल मिलते हैं।'), ('th', 'タイ語', 0, 'สถานีอยู่ที่ไหน', 'ขอน้ำหน่อย', 'เจอกันพรุ่งนี้'),
         ('tr', 'トルコ語', 0, 'İstasyon nerede?', 'Su, lütfen.', 'Yarın görüşürüz.'), ('vi', 'ベトナム語', 0, 'Nhà ga ở đâu?', 'Cho tôi xin nước.', 'Hẹn gặp lại ngày mai.'),
         ('id', 'インドネシア語', 0, 'Di mana stasiunnya?', 'Boleh minta air?', 'Sampai jumpa besok.'), ('nl', 'オランダ語', 0, 'Waar is het station?', 'Water, alstublieft.', 'Tot morgen.'),
         ('pl', 'ポーランド語', 0, 'Gdzie jest dworzec?', 'Poproszę wodę.', 'Do jutra.'), ('uk', 'ウクライナ語', 0, 'Де знаходиться вокзал?', 'Води, будь ласка.', 'До завтра.')]
PRO = [('audio', '再生中の音の通訳', '動画、ライブ配信、ビデオ通話など。iOS 27以降'), ('caption', '字幕の小窓', 'ほかのアプリの上に訳を表示'), ('voice', '訳の読み上げ', '読み上げ中は、ほかの音を小さく'),
       ('summary', '要約', '要点・決定事項・ToDoを端末内で'), ('', '議事録テンプレートと書き出し', 'Word・PDF・字幕に対応'), ('', '用語辞書', '人名や専門用語の表記をそろえる')]
WAYS = [('M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3ZM5 11a7 7 0 0 0 14 0M12 18v3', 'Siri'), ('M8 4a4 4 0 0 0 0 8h8a4 4 0 0 0 0-8ZM8 8h.01M8 14a3.5 3.5 0 0 0 0 7h8a3.5 3.5 0 0 0 0-7ZM16 17.5h.01', 'コントロールセンター'),
        ('M7 3h9a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM21 8v3', 'アクションボタン'), ('M12 3 3 8l9 5 9-5ZM3 13l9 5 9-5', 'ショートカット'), ('M8 7h8a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM9 7l.5-4h5l.5 4M9 17l.5 4h5l.5-4', 'Apple Watch')]
FAQ = [('オフラインで使えますか。', '使えます。言語モデルを一度ダウンロードすれば、文字起こしと翻訳はネット接続なしで端末内で動きます。最初のダウンロードには通信が必要です。'),
       ('話した声は、サーバーに送られますか。', '送られません。音声認識・翻訳・要約はすべてiPhone・iPadの中で行い、話した内容が端末の外に出ることはありません。'),
       ('サブスクですか。', 'マイクでの通訳は無料です。VoiceLink Proは一度きりの買い切りで、ファミリー共有に対応しています。'),
       ('動画や通話も翻訳できますか。', 'iOS 27以降で、VoiceLink Proを使えば翻訳できます。音声の取り込みを制限しているアプリでは使えません。'),
       ('どの言語に対応していますか。', '、'.join(l[1] for l in LANGS) + 'の20言語です。日本語・英語・中国語・韓国語は自動で判別し、ほかの言語は手動で選びます。'),
       ('アカウント登録は必要ですか。', '必要ありません。アプリを開いてそのまま使えます。')]


def store(place):
    return (f'<div class="stores"><a class="store" href="https://apps.apple.com/jp/app/id6746684736" data-store="apple" data-app="voicelink" data-placement="{place}">'
            '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
            '<span><small>iPhone・iPad</small><strong>App Store</strong></span></a></div>')


def live(extra, lazy):
    attr = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<div class="vl-phone{extra}"><div class="vl-screen" data-rows><img src="{A}/s-live-empty.webp" alt="" width="600" height="1304"{attr}>'
            f'<img class="rows" src="{A}/s-live.webp" alt="ライブ画面。英語・韓国語・中国語の原文の下に、日本語の訳が1文ずつ並ぶ" width="600" height="1304"{attr}></div></div>')


def body():
    ring = lambda: ''.join(f'<span data-lang="{i}" style="--i:{i}">{l[1].replace("（", " ").replace("）", "")}</span>' for i, l in enumerate(LANGS))
    arrow = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
    parts = {
        **FACTS, 'say': ''.join(f'<span style="--i:{i}">{c}</span>' for i, c in enumerate('話した声は、')),
        'live': live('', False), 'air': live(' nobar', True), 'ring_from': ring(), 'ring_to': ring(), 'up': arrow('M6 15l6-6 6 6'), 'down': arrow('M6 9l6 6 6-6'),
        'phrases': ''.join(f'<label><input type="radio" name="vl-phrase" value="{i}"{" checked" if not i else ""}><span>{t}</span></label>' for i, t in enumerate(LANGS[0][3:])),
        'pro': ''.join('<li>' + (f'<img src="{A}/c-{k}.webp" alt="" width="240" height="240" loading="lazy">' if k else '<i aria-hidden="true"></i>') + f'<div><b>{t}</b><span>{d}</span></div></li>' for k, t, d in PRO),
        'ways': ''.join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>{t}</li>' for d, t in WAYS),
        'faq': ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ),
    }
    text = (ROOT / 'scripts/voicelink/main.tmpl').read_text()
    text = re.sub(r'\{\{store:([\w-]+)\}\}', lambda m: store(m[1]), text)
    text = re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m[1]], text)
    data = json.dumps([[l[0], l[1], l[2], *l[3:]] for l in LANGS], ensure_ascii=False, separators=(',', ':'))
    text = text.replace('</main>', f'<script type="application/json" data-langs>{data}</script></main>')
    return re.sub(r'>\n\s*<', '><', text.strip())


def heading_letters(main):  # only the letters set in the heading font are requested, as one small file
    text = ''.join([m[1] for m in re.findall(r'<(h1|h2|h3|dt|b|button|p class="(?:vl-catch|day|theirs)[^>]*)[^>]*>(.*?)</(?:h1|h2|h3|dt|b|button|p)>', main, re.S)])
    text = re.sub(r'<[^>]*>', '', text) + ''.join(''.join(map(str, l)) for l in LANGS) + '準備ができました。いってらっしゃい。あとつ' + ''.join(map(chr, range(33, 127)))
    return ''.join(sorted(set(text) - {' ', '\n'}))


def head(page, main):
    e = html.escape
    page = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', page, count=1)
    for attr, value in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:image"', OG)):
        page = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(value), page, count=1)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] != 'FAQPage']
    for g in graph:
        if g['@type'] == 'WebPage':
            g.update(name=TITLE, description=DESC)
        if g['@type'] == 'MobileApplication':
            g.update(description=DESC, softwareVersion=FACTS['version'], image='https://trailfusionai.com/assets/voicelink-motion/icon.webp')
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    ld['@graph'] = graph
    page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], page, count=1, flags=re.S)
    page = re.sub(r'<!-- voicelink:start -->.*?<!-- voicelink:end -->', '', page, flags=re.S)
    mine = ('<!-- voicelink:start --><script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
            '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@900&amp;text=' + quote(heading_letters(main)) + '&amp;display=swap" rel="stylesheet">'
            f'<link rel="stylesheet" href="/assets/css/voicelink-motion.css?v={V}"><script defer src="/assets/js/voicelink-motion.js?v={V}"></script><!-- voicelink:end -->')
    return page.replace('</head>', mine + '</head>', 1)


main = body()
page = head(PAGE.read_text(), main)
page = page[:page.index('<main')] + main + page[page.index('</main>') + len('</main>'):]
PAGE.write_text(page)
print('voicelink.html', len(page) // 1024, 'KB')
