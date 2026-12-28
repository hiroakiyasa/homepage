"""時代の切り替えの部品。トップページ（scripts/home/build.py）と紹介ページ（scripts/emaki/build.py）で使う。
地図の画面はアプリ 1.0.1(19) を撮った物、背景の絵は画像生成（指示書は prompts/）。動きは assets/js/emaki-eras.js。"""
M = '/assets/media/jikuu-japan/'
ERAS = [('asuka', '飛鳥', 701, '大宝律令ができた年。都は大和の藤原京。'), ('heian', '平安', 1159, '平治の乱の年。奥州では、藤原氏が平泉に都を築く。'), ('sengoku', '戦国', 1560, '桶狭間の戦いの年。信長、信玄、元就が国を競う。'),
        ('edo', '江戸', 1867, '大政奉還の年。二百六十年つづいた江戸の世が終わる。'), ('meiji', '明治', 1871, '廃藩置県の年。藩がなくなり、県が生まれる。')]
EMPTY = 'src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" '      # まだ読み込まない絵の仮の中身
START = 2      # はじめは戦国


def worlds():
    out = ''
    for i, (k, *_) in enumerate(ERAS):
        d = '' if i == START else 'data-'
        e = '' if i == START else EMPTY
        out += (f'<picture class="era-art{" now" if i == START else ""}" data-in="{k}"><source media="(max-width:860px)" {d}srcset="{M}era-{k}-m.webp">'
                f'<img {e}{d}src="{M}era-{k}.webp" alt="" width="1672" height="941"{" loading=" + chr(34) + "lazy" + chr(34) if i == START else ""} decoding="async"></picture>')
    return out


def maps(cls=''):
    out = ''
    for i, (k, n, y, _) in enumerate(ERAS):
        d = '' if i == START else 'data-'
        e = '' if i == START else EMPTY
        out += f'<img class="{"now" if i == START else ""}" data-in="{k}" {e}{d}src="{M}map-{k}.webp" alt="{n}時代、{y}年の勢力図を出したアプリの画面" width="640" height="1391"{" loading=" + chr(34) + "lazy" + chr(34) if i == START else ""} decoding="async">'
    return f'<figure class="era-phone {cls}">{out}</figure>'


def tabs():
    return '<div class="era-tabs" role="group" aria-label="時代をえらぶ">' + ''.join(f'<button type="button" data-era="{k}" aria-pressed="{"true" if i == START else "false"}">{n}<small>{y}年</small></button>' for i, (k, n, y, _) in enumerate(ERAS)) + '</div>'


def years():
    return '<div class="era-says">' + ''.join(f'<p class="{"now" if i == START else ""}" data-in="{k}"><b>{y}年</b>{t}</p>' for i, (k, _, y, t) in enumerate(ERAS)) + '</div>'


def battle(cls=''):
    return f'<video class="{cls}" data-loop muted loop playsinline preload="none" poster="{M}battle-loop.webp" width="800" height="450" aria-label="川中島の戦いを3Dで再現した映像"><source src="{M}battle-loop.mp4" type="video/mp4"></video>'


CSS = '''
.era-art{position:absolute;inset:0;opacity:0;transition:opacity 1.1s ease}.era-art.now{opacity:1}.era-art img{width:100%;height:100%;object-fit:cover;object-position:70% 50%;display:block}
.mo .era-art.now img{animation:era-drift 9s ease-out both}@keyframes era-drift{from{transform:scale(1.06)}to{transform:none}}
.era-phone{position:relative;margin:0;aspect-ratio:640/1391;padding:0;border-radius:13%/6%;background:#120d10;border:7px solid #120d10;overflow:hidden;box-shadow:0 30px 60px #0009}
.era-phone img{position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .8s ease}.era-phone img.now{opacity:1}
.era-tabs{display:flex;gap:6px;background:#160d12b8;border:1px solid #e7c36a66;border-radius:20px;padding:6px}
.era-tabs button{flex:1 1 0;min-width:0;min-height:54px;border:0;border-radius:15px;background:none;color:#f8eed6;font:800 17px/1.2 var(--mincho);cursor:pointer;padding:6px 4px;transition:background .25s,color .25s}
.era-tabs button small{display:block;font-size:12px;font-weight:600;opacity:.82;margin-top:3px}.era-tabs button:hover{background:#ffffff1f}.era-tabs button[aria-pressed=true]{background:#e7c36a;color:#241a14}
.era-tabs button:focus-visible{outline:3px solid #fff;outline-offset:2px}
.era-says{display:grid}.era-says p{grid-area:1/1;opacity:0;visibility:hidden;transition:opacity .5s}.era-says p.now{opacity:1;visibility:visible}.era-says b{color:#f0cf7c;margin-right:.7em;font-family:var(--mincho);font-size:1.25em}
'''
