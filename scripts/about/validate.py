"""Browser checks for /about/ (local files only; outside traffic is blocked). About two minutes.

  python3.13 scripts/about/validate.py [--perf]
inventory.json lists every text, link, picture and anchor of the page before the 2026-12-22 redesign; all must still exist.
"""
import gzip, http.server, json, re, sys, threading
from html.parser import HTMLParser
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label); print('FAIL', label)


class Page(HTMLParser):
    def __init__(self): super().__init__(); self.text, self.links, self.images, self.ids = '', [], [], []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs); self.ids += [d['id']] if 'id' in d else []
        if tag == 'a': self.links.append(d)
        if tag == 'img': self.images.append([d.get('src'), d.get('alt')])
    def handle_data(self, x): self.text += re.sub(r'\s+', '', x)


html = (ROOT / 'about/index.html').read_text(); new = Page(); new.feed(html[html.index('<main'):html.index('</main>')])
old = json.loads((ROOT / 'scripts/about/inventory.json').read_text()); found = 0
for kind, ok in (('texts', lambda t: t in new.text), ('links', lambda l: any(all(n.get(k) == v for k, v in l.items()) for n in new.links)),
                 ('images', lambda i: i in new.images), ('ids', lambda i: i in new.ids)):
    lost = [x for x in old[kind] if not ok(x)]; found += len(old[kind]) - len(lost); check(not lost, f'inventory {kind}: lost {lost}')
print('inventory kept', found, 'of', sum(len(old[k]) for k in ('texts', 'links', 'images', 'ids')))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/about/'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-90+f*Math.max(0,r.height-innerHeight+90),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, at='', **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL + at, wait_until='load'); page.wait_for_timeout(500)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,70))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].filter(i=>i.src).map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>i.getAttribute('src')&&!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('.ab-ep:not(.in),[data-draw]:not(.in)').length,small:[...document.querySelectorAll('.ab button,.ab a,.ab summary,.ab input[type=range]')].filter(e=>e.offsetParent&&e.offsetHeight<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        cut = p.evaluate("""()=>[...document.querySelectorAll('.ab h1,.ab h2,.ab h3,.ab h4,.ab-copy p,.ab blockquote,.ab .ab-btn')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline'||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.textContent.slice(0,20))""")
        check(not cut, f'{w}x{h} text cut off: {cut}'); p.context.close()

    p = opened(1280, 800); go = lambda s, f=0, t=700: (p.evaluate(AT, [s, f]), p.wait_for_timeout(t)); say = lambda s: p.locator(s).inner_text()
    check(p.locator('.ab-full[open]').count() == 0, 'texts are folded at first'); p.locator('[data-all]').click(); check(p.locator('.ab-full[open]').count() == 12, 'all texts open'); p.locator('[data-all]').click()
    go('.ab-hero', 0, 200); p.wait_for_function("document.querySelector('[data-say]').textContent.includes('こすって')"); b = p.locator('[data-sheet]').bounding_box()
    p.mouse.move(b['x'] + b['width'] * .1, b['y'] + b['height'] * .4); p.mouse.down()
    for i in range(24): p.mouse.move(b['x'] + b['width'] * (.1 + i * .034), b['y'] + b['height'] * (.68 if i % 2 else .2), steps=5)
    p.mouse.up(); p.wait_for_selector('.ab-sheet.done', timeout=9000); check(True, 'rubbing by hand brings the second line'); check('第6話' in say('[data-say]'), 'the sheet points to episode 6')
    p.locator('[data-rub]').click(); p.wait_for_function("document.querySelector('[data-say]').textContent.includes('こすって')", timeout=9000); check(p.locator('.ab-sheet.done').count() == 0, 'the sheet can be written again')
    p.wait_for_selector('.ab-sheet.done', timeout=16000); check(True, 'left alone, the eraser moves by itself')
    go('#episode-01'); [p.locator('[data-cal]').click() for _ in range(3)]; check(p.locator('[data-cal] .off').count() == 3 and say('[data-cal] i') == 'もどす', 'calendar')
    go('#episode-02', 0, 2300); a = p.locator('[data-flap]').get_attribute('aria-pressed'); p.locator('[data-flap]').click(); check(a == 'true' and p.locator('[data-flap]').get_attribute('aria-pressed') == 'false', 'flap turns by itself, then by hand')
    go('#episode-03'); p.locator('#ab-hour').focus(); p.keyboard.press('Home'); z = say('output'); p.keyboard.press('End'); check((z, say('output')) == ('午前0時', '午後11時'), f'clock {z}')
    go('#episode-04'); p.locator('.ab-tabs button').nth(2).click(); check(say('.ab-day .say') == '自分でも操作する。', 'time of day'); [x.click() for x in p.locator('.ab-checks label span').all()]; check(p.locator('.ab-checks.ok').count() == 1, 'two checks give the stamp')
    go('#episode-05', 0, 1800)
    for _ in range(5): p.locator('[data-drill] button').click(); p.wait_for_function("!document.querySelector('[data-drill] button').disabled")
    check(p.locator('.marks .on').count() == 25 and p.locator('.ab-drill.stop').count() == 1, 'the drill stops at 25')
    n = p.locator('.land .up').count(); check(n == 3, 'the first buildings rise by themselves')
    while p.locator('.ab-town.full').count() == 0: p.locator('[data-town] button').click()
    check(p.locator('.land .up').count() == 12, 'the town fills'); p.locator('[data-town] button').click(); check(p.locator('.land .up').count() == 0, 'the town can start again')
    go('#episode-07'); p.locator('[data-turnpage] [data-open]').click(); check(p.locator('.ab-turn.open').count() == 1, 'page turns'); check(p.locator('[data-voice]').is_visible(), 'voice waits for a press')
    p.locator('[data-boat]').first.click(); check('あと3つ' in say('[data-sea-say]'), 'one boat'); p.locator('[data-gather]').click(); p.wait_for_selector('.ab-sea.all'); check(True, 'all boats')
    go('#episode-09', 0, 2400); t = p.locator('.lens').evaluate('e=>e.style.transform'); p.locator('[data-spots] button').first.click(); p.wait_for_timeout(800); check(t != p.locator('.lens').evaluate('e=>e.style.transform'), 'magnifier')
    p.evaluate(AT, ['.ab-lights', 0]); p.wait_for_timeout(1500)
    glow = "()=>{const c=document.querySelector('.ab-lights canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=400)n+=d[i]>200;return n}"
    n = p.evaluate(glow); b = p.locator('.ab-lights').bounding_box()
    for i in range(30): p.mouse.move(b['x'] + b['width'] * (i % 10) / 10 + 20, b['y'] + b['height'] * (.5 + .16 * (i // 10)), steps=4)
    p.wait_for_timeout(500); check(p.evaluate(glow) > n > 0, 'the pointer lights windows')
    go('#episode-11', 0, 2000); check(p.locator('.ab-mail.open').count() == 1, 'the letter opens'); p.locator('.who button').nth(1).click(); check(p.locator('.cards div').nth(1).get_attribute('class') == 'on', 'second profile')
    ink = "()=>{const c=document.querySelector('.ab-one canvas'),d=c.getContext('2d').getImageData(0,0,c.width,Math.round(c.height*.12)).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>0;return n}"
    go('.ab-one', .02, 900); n = p.evaluate(ink); go('.ab-one', 1, 1500); check(n > 500 and p.evaluate(ink) == 0, 'ten thousand points gather into one person')
    go('.ab-origin-grid article', 0, 500); q = p.locator('[data-pleat]').first; b = q.bounding_box(); p.mouse.move(b['x'] + 8, b['y'] + 90); p.wait_for_timeout(1800); a = q.get_attribute('aria-valuenow'); p.mouse.move(b['x'] + b['width'] - 8, b['y'] + 90); p.wait_for_timeout(1800); check((a, q.get_attribute('aria-valuenow')) == ('0', '100'), f'pleats by pointer {a}')
    q.focus(); p.keyboard.press('ArrowLeft'); p.wait_for_timeout(1500); check(q.get_attribute('aria-valuenow') == '80', 'pleats by keyboard')
    go('.ab-rules'); [p.locator('[data-less]').click() for _ in range(3)]; check(p.locator('[data-maze]').get_attribute('data-n') == '3', 'maze')
    p.evaluate("scrollTo({top:document.querySelector('.ab-ways').getBoundingClientRect().top+scrollY-300,behavior:'instant'})"); p.locator('[data-album-open]').click(); p.locator('[data-turn="1"]').click(); p.keyboard.press('ArrowRight'); check(say('[data-album-no]') == '3 / 12' and 'journey-03' in p.locator('.ab-album img').get_attribute('src'), 'album'); p.keyboard.press('Escape'); check(p.locator('.ab-album[open]').count() == 0, 'album closes')
    go('#episode-08'); check(p.locator('.ab-rail').is_visible() or p.locator('.ab-next').is_visible(), 'index of episodes'); check(p.locator('.ab-thread.on').count() >= 6, 'thread')
    p.locator('[data-motion]').click(); p.wait_for_timeout(900); check(p.evaluate(RUNNING) == 0, 'the switch stops everything'); p.reload(); p.wait_for_timeout(900)
    check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered'); check(p.locator('.ab-full[open]').count() == 12, 'still page shows all texts')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    for at in ('#episode-07', '#story-voices', '#developer-story'):
        p = opened(1280, 800, at); p.wait_for_timeout(500); y = p.locator(at).bounding_box()['y']; check(40 < y < 200, f'{at} opens at {y}'); p.context.close()
    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            check(all(e.is_visible() for e in p.locator('main h2, main h3, main h4, main .ab-full p').all()), f'{name} {w}: every heading and paragraph is visible')
            if 'reduced' in name: p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0 and not p.js, f'{name} {w}: still {p.js}')
            p.context.close()

    if '--perf' in sys.argv:
        for w, h in ((1440, 900), (390, 700)):
            ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP'); p = ctx.new_page(); size = {}
            ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
            p.add_init_script("window.cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)cls+=e.value})).observe({type:'layout-shift',buffered:true})")
            weigh = lambda r: len(gzip.compress(r.body())) if '127.0.0.1' in r.url and re.search(r'/about/$|\.(css|js|svg)(\?|$)', r.url) else int(r.headers.get('content-length', 0) or 0)  # text is sent compressed, as on the real server
            seen = []; p.on('response', lambda r: seen.append(r)); p.goto(URL, wait_until='load'); p.wait_for_timeout(2500); size = {r.url: weigh(r) for r in seen}; first = sum(size.values()) / 1e6
            cdp = ctx.new_cdp_session(p); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4}); out = {}
            for s in ('.ab-hero', '#episode-01', '#episode-05', '#episode-07', '.ab-lights', '.ab-one', '.ab-origins', '.ab-founder', '.ab-contact'):
                p.evaluate(AT, [s, 0]); p.wait_for_timeout(900)
                out[s] = p.evaluate("""async()=>{const f=[];let l=performance.now();const y=scrollY;for(let i=0;i<70;i++){await new Promise(requestAnimationFrame);const n=performance.now();f.push(n-l);l=n;scrollTo({top:y+i*9,behavior:'instant'})}f.sort((a,b)=>a-b);return [f[35],f[66]].map(v=>Math.round(v*10)/10)}""")
            print(w, 'first load MB', round(first, 2), 'CLS', round(p.evaluate('cls'), 4), 'frame ms [median, 95%] at 4x slower CPU', out)
            check(first < 1.5, f'first load {first}'); check(p.evaluate('cls') < .05, 'layout shift'); check(all(v[0] < 19 for v in out.values()), f'{w} frames {out}'); ctx.close()
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
