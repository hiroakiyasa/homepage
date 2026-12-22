"""Browser checks for /car-concierge.html (local files only; outside traffic is blocked). About one minute.

  python3.13 scripts/car/validate.py [--og]     --og also redraws assets/car/og.jpg from the first screen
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
URL = f'http://127.0.0.1:{server.server_port}/car-concierge.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL, wait_until='load'); page.wait_for_timeout(500)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.cc button,.cc a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        for sel in ('.cc-road', '.cc-night', '.cc-japan'):
            p.evaluate(AT, [sel, .95]); p.wait_for_timeout(1300)
            out = p.evaluate("""s=>{const pin=document.querySelector(s+' .cc-pin').getBoundingClientRect();return [...document.querySelectorAll(s+' h2,'+s+' .cc-film,'+s+' .cc-radar,'+s+' .cc-map,'+s+' .cc-now')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.top<pin.top-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1)}).map(e=>e.className||e.tagName)}""", sel)
            check(not out, f'{w}x{h} {sel} cut off: {out}')
        p.context.close()

    p = opened(1280, 800)
    p.evaluate(AT, ['.cc-price', .5]); p.wait_for_timeout(400)
    best = lambda: p.locator('.cc-lots li').first.get_attribute('data-lot')
    r = p.locator('#cc-hours'); r.focus(); r.press('Home'); a = best(); r.press('End'); z = best(); r.press('Home'); r.press('ArrowRight'); m = best()
    check((a, m, z) == ('a', 'b', 'c'), f'cheapest place changes with the hours: {a}{m}{z}')
    p.locator('fieldset label', has=p.locator('input[value="6"]')).click(); check(p.locator('[data-time]').inner_text() == '約4時間', 'slow charger 24kWh / 6kW = 4h')
    p.locator('fieldset label', has=p.locator('input[value="90"]')).click(); check(p.locator('[data-time]').inner_text() == '約16分', 'fast charger 24kWh / 90kW = 16min')
    p.evaluate(AT, ['.cc-japan', 1]); p.wait_for_timeout(1500)
    check(p.locator('[data-n=stations]').inner_text() == '1,036' and p.locator('[data-n=roads]').inner_text() == '273', 'the map ends with every place lit')
    p.evaluate(AT, ['.cc-night', .02]); p.wait_for_timeout(900); check(p.locator('.s4').count() == 0, 'the score is hidden first')
    p.evaluate(AT, ['.cc-night', 1]); p.wait_for_timeout(1500); check(p.locator('[data-score]').inner_text() == '82' and p.locator('.s4').count() == 1, 'the score appears')
    p.evaluate(AT, ['.cc-fog', .5]); p.wait_for_timeout(1200); before = int(p.locator('.cc-fog-pct b').inner_text()); b = p.locator('.cc-fog').bounding_box()
    p.mouse.move(b['x'] + b['width'] * .5, b['y'] + 40); p.mouse.move(b['x'] + b['width'] * .95, b['y'] + 60, steps=25); p.wait_for_timeout(400)
    check(int(p.locator('.cc-fog-pct b').inner_text()) > before, 'the pointer clears the fog')
    p.evaluate("scrollBy({top:document.querySelector('.cc-stamps').getBoundingClientRect().top-160,behavior:'instant'})"); p.wait_for_timeout(1600)
    for s in p.locator('[data-stamp]').all(): s.click()
    check(p.locator('.won').count() == 1 and p.locator('[data-count]').inner_text() == '5 / 5', 'five stamps give the medal')
    p.evaluate(AT, ['.cc-flow', .5]); t = p.locator('[data-cap] b').inner_text(); p.locator('[data-go="1"]').click(); p.wait_for_timeout(1000)
    check(p.locator('[data-cap] b').inner_text() != t, 'next screen')
    p.locator('.cc-faq summary').first.click(); check(p.locator('.cc-faq details[open]').count() == 1, 'a question opens')
    p.locator('[data-motion]').click(); p.wait_for_timeout(1200); check(p.evaluate(RUNNING) == 0, 'the switch stops everything'); p.reload(); p.wait_for_timeout(900)
    check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            check(all(e.is_visible() for e in p.locator('main h2, main h3').all()), f'{name} {w}: every heading is visible')
            if 'reduced' in name: p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: still')
            p.context.close()

    if '--og' in sys.argv:
        p = opened(1200, 706); p.add_style_tag(content='.br-header{visibility:hidden}.cc-motion,.cc-bar-get,.cc-trail{display:none!important}'); p.wait_for_timeout(2600)
        p.screenshot(path=str(ROOT / 'assets/car/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
