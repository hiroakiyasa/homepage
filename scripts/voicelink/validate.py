"""Browser checks for /voicelink.html (local files only; outside traffic is blocked). About one minute.

  python3.13 scripts/voicelink/validate.py [--og]     --og also redraws assets/voicelink-motion/og.jpg from the first screen
"""
import http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/voicelink.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, wait=600, **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL, wait_until='load'); page.wait_for_timeout(wait)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.vl button,.vl a,.vl label,.vl summary')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        for sel, parts in (('.vl-air', '.night,.vl-switch'), ('.vl-memo', 'h2,.vl-clock,article,.vl-small')):
            p.evaluate(AT, [sel, .97]); p.wait_for_timeout(1500)
            out = p.evaluate("""([s,q])=>{const pin=document.querySelector(s+' .vl-pin').getBoundingClientRect();return [...document.querySelectorAll(s+' .vl-wrap')].flatMap(x=>[...x.querySelectorAll(q)]).filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.top<pin.top-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1)}).map(e=>e.className||e.tagName)}""", [sel, parts])
            check(not out, f'{w}x{h} {sel} cut off: {out}')
        p.evaluate(AT, ['.vl-dials', .5]); fits = []
        for i in range(20):  # every language, in both directions, stays inside the reading column
            p.locator('[data-dial=from]').press('ArrowDown'); fits.append(p.evaluate("[...document.querySelectorAll('.vl-line p')].every(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth)"))
        check(all(fits), f'{w}x{h} sentences fit'); p.context.close()

    p = opened(1440, 900)
    p.evaluate(AT, ['.vl-dials', .5]); p.wait_for_timeout(1800); say = lambda s: p.locator(f'[data-text={s}]').inner_text(); name = lambda s: p.locator(f'[data-name={s}]').inner_text()
    check((name('from'), say('from'), say('to')) == ('英語', 'Where is the station?', '駅はどこですか。'), 'starts English to Japanese')
    p.locator('[data-turn="from,1"]').click(); check(name('from').startswith('中国語') and say('from') == '车站在哪里？', 'the button turns the dial')
    p.locator('[data-swap-lang]').click(); check(name('from') == '日本語' and say('to') == '车站在哪里？', 'swap')
    p.locator('[data-dial=to]').press('End'); check(name('to') == 'ウクライナ語' and '自動' in p.locator('[data-auto]').inner_text(), 'keyboard'); p.locator('[data-dial=from]').press('End')
    check(name('from') == 'ウクライナ語' and name('to') == '日本語' and '手動' in p.locator('[data-auto]').inner_text(), 'the same language on both sides swaps them')
    p.locator('.vl-phrases label').nth(1).click(); check(say('to') == '水をください。' and say('from') == 'Води, будь ласка.', 'another sentence')
    b = p.locator('[data-dial=from]').bounding_box(); cx, cy, R = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, b['width'] * .4; was = name('from')
    p.mouse.move(cx + R, cy); p.mouse.down(); p.mouse.move(cx + R * .95, cy - R * .3, steps=5); p.mouse.move(cx + R * .8, cy - R * .6, steps=8); p.mouse.up(); p.wait_for_timeout(700); check(name('from') != was, 'dragging turns the dial')
    p.evaluate(AT, ['.vl-air', .1]); p.wait_for_timeout(900); sw = p.locator('[data-plane]'); check(sw.get_attribute('aria-checked') == 'false', 'airplane mode starts off')
    sw.click(); p.wait_for_timeout(1500); check(sw.get_attribute('aria-checked') == 'true' and p.locator('.vl-air h2').evaluate('e=>getComputedStyle(e).opacity') == '1', 'the switch brings the night'); sw.click()
    p.evaluate(AT, ['.vl-air', .9]); p.wait_for_timeout(2600); check(sw.get_attribute('aria-checked') == 'true', 'scrolling switches it on')
    cut = lambda: p.locator('.vl-air .rows').evaluate("e=>e.style.getPropertyValue('--cut')"); a = cut(); p.wait_for_timeout(5200); check(a != cut(), 'the interpretation goes on in the dark')
    p.evaluate(AT, ['.vl-face', .5]); p.wait_for_timeout(1700); p.locator('[data-seat]').click(); p.wait_for_timeout(1700); check(p.locator('.theirs').is_visible() and not p.locator('.mine').is_visible(), 'the other seat'); p.locator('[data-seat]').click(); p.wait_for_timeout(600); check(p.locator('.mine').is_visible(), 'back to my seat')
    p.evaluate(AT, ['.vl-subs', .6]); p.wait_for_timeout(700); pip = p.locator('[data-pip]'); b = pip.bounding_box()
    p.mouse.move(b['x'] + 60, b['y'] + 40); p.mouse.down(); p.mouse.move(b['x'] - 300, b['y'] + 200, steps=10); p.mouse.move(b['x'] - 560, b['y'] + 260, steps=10); p.mouse.up(); p.wait_for_timeout(800); n = pip.bounding_box(); s = p.locator('[data-stage]').bounding_box()
    check(n['x'] < s['x'] + 60 and n['y'] > b['y'] + 60, 'the window docks in the corner it was thrown to')
    for i in range(4):
        p.locator('.vl-shapes label').nth(i).click(); p.wait_for_timeout(700); n = pip.bounding_box(); check(abs(n['width'] / n['height'] - (16 / 9, 4 / 3, 1, 3 / 4)[i]) < .03 and n['y'] >= s['y'] and n['y'] + n['height'] <= s['y'] + s['height'] and pip.evaluate('e=>e.scrollHeight<=e.clientHeight+1'), f'window shape {i}')
    p.evaluate(AT, ['.vl-memo', .15]); p.wait_for_timeout(1200); check(p.locator('[data-clock]').inner_text() not in ('0:00:00', '2:00:00') and p.locator('.vl-cards article').first.evaluate('e=>getComputedStyle(e).opacity') == '0', 'the meeting runs first')
    p.evaluate(AT, ['.vl-memo', 1]); p.wait_for_timeout(1500); check(p.locator('[data-clock]').inner_text() == '2:00:00' and p.locator('.vl-cards p').first.evaluate('e=>getComputedStyle(e).opacity') == '1', 'then three notes')
    p.evaluate(AT, ['.vl-ready', 0]); [x.click() for x in p.locator('.vl-check label').all()]; check('準備ができました' in p.locator('[data-check-say]').inner_text(), 'checklist')
    p.locator('.vl-faq summary').first.click(); check(p.locator('.vl-faq details[open]').count() == 1, 'a question opens')
    p.locator('[data-motion]').click(); p.wait_for_timeout(1300); check(p.evaluate(RUNNING) == 0, 'the switch stops everything'); p.reload(); p.wait_for_timeout(900)
    check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
    p.evaluate(AT, ['.vl-dials', .5]); p.locator('[data-turn="to,1"]').click(); p.wait_for_timeout(200); check(p.locator('.vl-line.b p').is_visible(), 'the dials work without motion')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    for name_, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            check(all(e.is_visible() for e in p.locator('main h2, main h3, .vl-cards p').all()), f'{name_} {w}: everything is visible')
            if 'reduced' in name_: p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name_} {w}: still')
            p.context.close()

    # Speed: a slowed-down phone, and what the first view costs.
    ctx = browser.new_context(viewport={'width': 390, 'height': 700}, device_scale_factor=3, has_touch=True, is_mobile=True, locale='ja-JP'); ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
    p = ctx.new_page(); cdp = ctx.new_cdp_session(p); cdp.send('Network.enable'); got = [0]; cdp.on('Network.loadingFinished', lambda e: got.__setitem__(0, got[0] + e['encodedDataLength']))
    p.add_init_script("window.__cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__cls+=e.value})).observe({type:'layout-shift',buffered:true})")
    p.goto(URL, wait_until='load'); p.wait_for_timeout(2500); first = got[0]; cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4}); slow = {}
    FRAMES = "([s,a,b])=>new Promise(done=>{const r=document.querySelector(s).getBoundingClientRect(),t=scrollY+r.top-70,h=Math.max(0,r.height-innerHeight+70),g=[];let n=0,l=performance.now();const f=x=>{g.push(x-l);l=x;scrollTo({top:t+h*(a+(b-a)*n/90),behavior:'instant'});if(++n<=90)requestAnimationFrame(f);else{g.sort((p,q)=>p-q);done([g[45],g[85]])}};requestAnimationFrame(f)})"
    for s, a, b in (('.vl-hero', 0, .3), ('.vl-dials', .2, .8), ('.vl-air', .1, .8), ('.vl-face', 0, 1), ('.vl-subs', 0, 1), ('.vl-memo', .05, .95), ('.vl-end', 0, 1)):
        p.evaluate(AT, [s, a]); p.wait_for_timeout(500); slow[s] = [round(x, 1) for x in p.evaluate(FRAMES, [s, a, b])]
    cls = p.evaluate('__cls'); print('frames at 4x slower CPU [median, 95%] ms', slow, '| CLS', round(cls, 4), '| first view', first // 1024, 'KB')
    check(all(v[0] < 20 for v in slow.values()), f'frame time {slow}'); check(cls < .05, f'CLS {cls}'); check(first < 1.5e6, f'first load {first}'); ctx.close()

    if '--og' in sys.argv:
        p = opened(1200, 720, 300); p.add_style_tag(content='.br-header{visibility:hidden}.vl-motion,.vl-bar,.vl-tip{display:none!important}.vl-hero-phone .vl-phone{--pw:270px!important}'); p.evaluate("dispatchEvent(new Event('load'))"); p.wait_for_timeout(3200)
        p.screenshot(path=str(ROOT / 'assets/voicelink-motion/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
