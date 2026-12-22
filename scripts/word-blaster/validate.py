"""Browser checks for /word-blaster.html (local files only; outside traffic is blocked). About three minutes.

  python3.13 scripts/word-blaster/validate.py [--og]     --og also redraws the sharing picture from the first screen
"""
import http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label); print('NG', label, flush=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/word-blaster.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"
GAME = json.loads((ROOT / 'scripts/word-blaster/words.json').read_text())['game']
FRESH = "()=>document.querySelector('[data-hud]').hidden||[...document.querySelectorAll('[data-answers] button')].every(b=>!b.className)"

for k, v in GAME.items():
    words, means = zip(*v['words']); check(len(set(words)) == len(set(means)) == 12, f'{k}: twelve words with twelve different meanings')

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL, wait_until='load'); page.wait_for_timeout(600)
        return page

    def answer(p, lang='en', ok=True, key=False):
        m = dict(map(tuple, GAME[lang]['words']))[p.locator('[data-word]').text_content()]
        texts = p.locator('[data-answers] button').all_text_contents(); i = next(i for i, t in enumerate(texts) if (t == m) == ok)
        check(len(set(texts)) == 4 and m in texts, f'four different answers with the right one: {texts}')
        p.keyboard.press(str(i + 1)) if key else p.locator('[data-answers] button').nth(i).click()

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.wb button,.wb a,.wb summary,.wb label')].filter(e=>e.offsetParent&&!e.closest('.crumbs')&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        wide = p.evaluate("""()=>[...document.querySelectorAll('.wb h2,.wb h3,.wb p,.wb li,.wb button,.wb figcaption,.wb-phone,.wb-note,.wb-lens')].filter(e=>{const r=e.getBoundingClientRect();return e.offsetParent&&r.width&&!e.closest('.wb-sky,.wb-stray')&&(r.left<-1||r.right>innerWidth+1)}).map(e=>e.className||e.textContent.slice(0,20))""")
        check(not wide, f'{w}x{h} cut at the side: {wide}')
        p.evaluate("scrollTo({top:0,behavior:'instant'})"); p.wait_for_timeout(200)
        fits = p.evaluate("""()=>{const b=document.querySelector('[data-start]').getBoundingClientRect(),t=document.querySelector('.wb-hero-top').getBoundingClientRect(),g=document.querySelector('.wb-hero-go').getBoundingClientRect();return b.bottom<=innerHeight&&t.bottom<=g.top}""")
        check(fits, f'{w}x{h} the play button is on the first screen')
        p.locator('[data-start]').click(); p.wait_for_timeout(300)
        out = p.evaluate("""()=>{const e=['.wb-hud-top','.wb-target','.wb-say','.wb-answers'].map(s=>document.querySelector(s).getBoundingClientRect());return e.every((r,i)=>r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight+1&&(!i||r.top>=e[i-1].bottom-1))&&e[3].top-e[2].bottom>90}""")
        check(out, f'{w}x{h} the game fits on one screen'); p.keyboard.press('Escape'); p.wait_for_timeout(150)
        check(p.locator('[data-hud]').is_hidden() and p.locator('[data-start]').is_visible(), f'{w}x{h} Escape leaves the game')
        for sel in ('.wb-shot', '.wb-boss'):
            p.evaluate(AT, [sel, .97]); p.wait_for_timeout(1100)
            cut = p.evaluate("""s=>{const pin=document.querySelector(s+' .wb-pin').getBoundingClientRect();return [...document.querySelectorAll(s+' h2,'+s+' .wb-steps,'+s+' .wb-hp,'+s+' .wb-phone,'+s+' .wb-clear')].filter(e=>{const r=e.getBoundingClientRect();return r.top<pin.top-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1}).map(e=>e.className||e.tagName)}""", sel)
            check(not cut, f'{w}x{h} {sel} cut off: {cut}')
        p.context.close()

    # a whole game: one miss by hand, the rest right (keys and clicks), then the missed word alone
    p = opened(1280, 800); p.locator('[data-start]').click(); n = 0
    while n < 11:
        p.wait_for_function(FRESH, timeout=9000)
        if p.locator('[data-hud]').is_hidden(): break
        p.wait_for_timeout(150); answer(p, ok=n != 1, key=n % 2 == 0); n += 1
        if n == 1:
            p.wait_for_function(FRESH); p.locator('[data-pause]').click(); t = p.locator('[data-time]').text_content(); p.wait_for_timeout(1500)
            check(p.locator('[data-time]').text_content() == t, 'pause stops the clock'); p.locator('[data-pause]').click()
    p.wait_for_selector('[data-result]:not([hidden])', timeout=9000)
    check(n == 11 and p.locator('[data-result-list] li').count() == 11 and p.locator('[data-result-list] .miss').count() == 1 and '10語' in p.locator('[data-result-h]').text_content(), 'the result lists all eleven words, one missed')
    check(p.locator('[data-bag] b').text_content() == '10', 'ten words are kept')
    p.evaluate(AT, ['.wb-review', .5]); check(p.locator('[data-note] li').count() == 1, 'the missed word is in the notebook')
    p.locator('[data-review-go]').click(); p.wait_for_timeout(400); answer(p); p.wait_for_selector('[data-result]:not([hidden])', timeout=9000)
    check(p.locator('[data-result-list] li').count() == 1 and '全部' in p.locator('[data-result-h]').text_content(), 'the missed word can be played alone'); p.locator('[data-close]').click()
    p.locator('.wb-lang label', has_text='韓国語').click(); p.locator('[data-start]').click(); p.wait_for_timeout(400)
    check(p.locator('[data-word]').text_content() in dict(map(tuple, GAME['ko']['words'])), 'another language can be chosen')
    p.evaluate(AT, ['.wb-langs', .3]); p.wait_for_timeout(500); t = p.locator('[data-time]').text_content(); p.wait_for_timeout(1500)
    check(p.locator('[data-time]').text_content() == t and p.locator('[data-pause]').text_content() == 'つづける', 'the game waits while it is off screen')
    p.locator('[data-pick] button', has_text='Deutsch').click(); p.wait_for_timeout(1300)
    check(p.locator('[data-star]').text_content() == 'Stern' and p.locator('[data-ladder] li').count() == 6 and 'Goethe' in p.locator('[data-test]').text_content(), 'the star in German')
    p.locator('[data-pick] button', has_text='日本語').click(); p.wait_for_timeout(200); check(p.locator('[data-ladder] li').first.text_content() == 'N5' and p.locator('[data-ladder] li').count() == 5, 'Japanese levels')
    p.evaluate(AT, ['.wb-eye', .4]); p.locator('[data-spots] button').nth(1).click(); check('訳のボタン' in p.locator('[data-lens-say]').text_content(), 'the lens follows the aim')
    before = int(p.locator('[data-bag] b').text_content()); p.evaluate(AT, ['.wb-stages', 0]); p.locator('[data-stray=重力]').click(force=True)
    check(int(p.locator('[data-bag] b').text_content()) == before + 1 and p.locator('[data-stray=重力] b').text_content() == '重力', 'a stray word can be shot')
    hits = []
    for f in (.1, .65, 1): p.evaluate(AT, ['.wb-boss', f]); p.wait_for_timeout(1300); hits.append((p.locator('.wb-hit.on').count(), p.locator('.wb-clear.on').count()))
    check(hits == [(0, 0), (2, 0), (0, 1)], f'the boss is hit, then falls {hits}')
    p.evaluate(AT, ['.wb-sound', .2]); p.locator('.wb-ch input').first.click(force=True); check(not p.locator('.wb-ch input').first.is_checked(), 'a sound switch turns off')
    p.locator('.wb-faq summary').first.click(); check(p.locator('.wb-faq details[open]').count() == 1, 'a question opens')
    p.locator('[data-motion]').click(); p.wait_for_timeout(1200); check(p.evaluate(RUNNING) == 0, 'the switch stops everything'); p.reload(); p.wait_for_timeout(1500)
    picture = "document.querySelector('[data-stage]').toDataURL()"
    a = p.evaluate(picture); p.wait_for_timeout(700); check(p.evaluate(RUNNING) == 0 and a == p.evaluate(picture), 'stopped motion is remembered, the canvas too')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    # unanswered words fly past, and the game still ends within about a minute
    p = opened(390, 700, has_touch=True, is_mobile=True); p.locator('[data-start]').tap(); p.wait_for_timeout(300); p.locator('[data-answers] button').first.tap(); check(p.locator('.wb-say.show').count() == 1, 'touch answers')
    p.wait_for_selector('[data-result]:not([hidden])', timeout=72000); check(p.locator('[data-result-list] .miss').count() >= 8, 'unanswered words are listed'); check(not p.js, str(p.js)); p.context.close()

    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            check(all(e.is_visible() for e in p.locator('main h1, main h2:not([data-result-h]), main h3').all()), f'{name} {w}: every heading is visible')
            if 'reduced' in name:
                p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: still')
                p.locator('[data-start]').click()
                for i in range(11):
                    p.wait_for_timeout(60 if i else 5200); answer(p); check(p.locator('[data-next]').is_visible(), f'{name}: waits for the reader'); p.locator('[data-next]').click()
                check(p.locator('[data-result]').is_visible() and '全部' in p.locator('[data-result-h]').text_content() and not p.js, f'{name} {w}: the same words without a time limit {p.js}')
            else: check(p.locator('.wb-all li').count() == 10, 'ten languages without a script')
            p.context.close()

    if '--og' in sys.argv:
        p = opened(1200, 706); p.add_style_tag(content='.br-header{visibility:hidden}.wb-dock,.wb-lang,.wb-hero .wb-fine,.wb-play .crumbs{display:none!important}'); p.evaluate("dispatchEvent(new Event('load'))"); p.wait_for_timeout(500)
        p.screenshot(path=str(ROOT / 'assets/word-blaster-motion/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
