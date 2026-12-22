"""Browser checks for /reelmake.html (local files only; outside traffic is blocked). About two minutes.

  python3.13 scripts/reelmake/validate.py [--og] [--perf]     --og also redraws assets/reelmake-motion/og.jpg
"""
import http.server, statistics, sys, threading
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
URL = f'http://127.0.0.1:{server.server_port}/reelmake.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"
ORDER = "[...document.querySelectorAll('[data-order] li')].map(l=>l.dataset.k).join('')"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, b=browser, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL, wait_until='load'); page.wait_for_timeout(600)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.rm button,.rm a,.rm summary')].filter(e=>e.offsetParent&&getComputedStyle(e).pointerEvents!=='none'&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        for sel, f in (('.rm-build', .4), ('.rm-build', .95), ('.rm-depth', .1), ('.rm-depth', .95)):
            p.evaluate(AT, [sel, f]); p.wait_for_timeout(1300)
            out = p.evaluate("""s=>{const pin=document.querySelector(s+' .rm-pin').getBoundingClientRect(),dock=document.querySelector('.rm-dock').getBoundingClientRect().top;
              const boxes=[...document.querySelectorAll(s+' h2,'+s+' .rm-steps li.on,'+s+' .rm-mon,'+s+' .rm-tl,'+s+' .rm-layers,'+s+' .rm-depth-note.on,'+s+' .rm-depth h2 span.on')].filter(e=>e.getBoundingClientRect().width&&!(s==='.rm-depth'&&e.tagName==='H2'));
              const cut=boxes.filter(e=>{const r=e.getBoundingClientRect();return r.top<pin.top-1||r.bottom>dock+1||r.left<-1||r.right>innerWidth+1}).map(e=>e.className||e.tagName);
              const hit=[];boxes.forEach((a,i)=>boxes.slice(i+1).forEach(b=>{const x=a.getBoundingClientRect(),y=b.getBoundingClientRect();if(x.left<y.right-4&&y.left<x.right-4&&x.top<y.bottom-4&&y.top<x.bottom-4)hit.push((a.className||a.tagName)+' x '+(b.className||b.tagName))}));return [...cut,...hit]}""", sel)
            check(not out, f'{w}x{h} {sel} {f}: {out}')
        p.context.close()

    p = opened(1280, 800)
    p.evaluate(AT, ['.rm-build', .02]); p.wait_for_timeout(900); check(p.locator('.rm-steps li.on b').inner_text() == '写真を選ぶ', 'the build starts with the photos')
    p.evaluate(AT, ['.rm-build', 1]); p.wait_for_timeout(1500)
    check(p.locator('.rm-steps li.on b').inner_text() == '1本の動画に' and p.evaluate("[...document.querySelectorAll('.rm-tk.t li,.rm-tk svg,.rm-tk.v li i')].every(e=>e.style.getPropertyValue('--o')==='1')"), 'the timeline ends full')
    p.evaluate("scrollBy({top:document.querySelector('.rm-bench-grid').getBoundingClientRect().top-90,behavior:'instant'})"); p.wait_for_timeout(900)
    a, b = p.locator('[data-order] li').nth(0).bounding_box(), p.locator('[data-order] li').nth(3).bounding_box()
    p.mouse.move(a['x'] + 30, a['y'] + 50); p.mouse.down(); p.mouse.move(b['x'] + 40, b['y'] + 54, steps=22); p.mouse.up(); p.wait_for_timeout(500)
    check(p.evaluate(ORDER) == '123045', 'dragging a photo reorders: ' + p.evaluate(ORDER))
    p.locator('[data-shift="-1"]').click(); check(p.evaluate(ORDER) == '120345', 'the button moves it back one')
    p.locator('[data-order] li').nth(0).locator('button').focus(); p.keyboard.press('ArrowRight'); check(p.evaluate(ORDER) == '210345', 'the arrow key moves it')
    p.wait_for_timeout(200); check(p.locator('[data-reel=bench] .rm-f.on').count() >= 1 and p.evaluate("[...document.querySelectorAll('[data-reel=bench] .rm-f')].findIndex(f=>f.classList.contains('on'))") == 1, 'the film plays the moved photo')
    p.locator('[data-reset]').click(); check(p.evaluate(ORDER) == '012345', 'reset')
    cap = p.locator('[data-reel=bench] .rm-cap')
    p.get_by_role('tab', name='字幕').click()
    for b in p.locator('[data-set=style]').all(): b.click(); check(cap.get_attribute('data-style') == b.get_attribute('data-v'), 'caption style')
    p.locator('[data-set=color]').nth(3).click(); check('#0a72f5' in cap.get_attribute('style'), 'caption colour')
    p.keyboard.press('Tab'); p.locator('#rm-t1').focus(); p.keyboard.press('ArrowRight'); check(p.locator('#rm-p2').is_visible() and not p.locator('#rm-p1').is_visible(), 'arrow keys change the tab')
    for b in p.locator('[data-set=motion]').all(): b.click(); check(b.get_attribute('aria-pressed') == 'true' and p.locator('[data-set=motion][aria-pressed=true]').count() == 1, 'motion')
    p.get_by_role('tab', name='切り替え').click()
    for b in p.locator('[data-set=trans]').all():
        b.click(); p.wait_for_timeout(380); n = p.locator('[data-reel=bench] .rm-f.on').count(); check(n == (1 if b.get_attribute('data-v') == 'none' else 2), f"transition {b.get_attribute('data-v')} shows {n} photos")
    p.locator('[data-speed="2"]').scroll_into_view_if_needed(); p.locator('[data-speed="2"]').click(); long = len(p.locator('[data-line]').inner_text()); p.locator('[data-speed="0"]').click(); check(len(p.locator('[data-line]').inner_text()) < long, 'a slower voice gives a shorter script')
    p.locator('[data-ratio=h]').scroll_into_view_if_needed(); p.locator('[data-ratio=h]').click(); check(p.locator('[data-frame]').get_attribute('data-r') == 'h', 'ratio')
    p.locator('[data-go="1"]').scroll_into_view_if_needed(); p.locator('[data-go="1"]').click(); p.wait_for_timeout(900); check(p.evaluate("document.querySelector('[data-film]').scrollLeft") > 100, 'next screens')
    p.locator('.rm-faq summary').first.click(); check(p.locator('.rm-faq details[open]').count() == 1, 'a question opens')
    p.locator('.rm-dock nav a').nth(8).click(); p.wait_for_timeout(1800); check(p.locator('.rm-dock nav a.now').inner_text() == '料金', 'the dock jumps to a section: ' + p.locator('.rm-dock nav a.now').inner_text())
    p.locator('[data-motion]').click(); p.wait_for_timeout(1200); check(p.evaluate(RUNNING) == 0, 'the switch stops everything')
    x = p.locator('[data-reel=hero] .rm-cap').inner_html(); p.wait_for_timeout(900); check(x == p.locator('[data-reel=hero] .rm-cap').inner_html(), 'the film stops too')
    p.reload(); p.wait_for_timeout(900); check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    p = opened(390, 780, has_touch=True)  # a finger can still scroll the page from the photos
    check(p.evaluate("getComputedStyle(document.querySelector('.rm-order button')).touchAction") == 'pan-y', 'touch'); p.context.close()

    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            check(all(e.is_visible() for e in p.locator('main h2, main h3, .rm-steps b, .rm-faq summary').all()), f'{name} {w}: every heading is visible')
            if 'reduced' in name:
                p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: still')
                p.get_by_role('tab', name='字幕').click(); p.locator('[data-v=neon]').click(); check(p.locator('[data-reel=bench] .rm-cap').get_attribute('data-style') == 'neon', f'{name} {w}: the bench still works')
            p.context.close()

    if '--perf' in sys.argv:
        for w, h in ((1440, 900), (390, 780)):
            p = opened(w, h); cdp = p.context.new_cdp_session(p); cdp.send('Network.enable'); size = [0]
            cdp.on('Network.loadingFinished', lambda e: size.__setitem__(0, size[0] + e['encodedDataLength'])); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True}); p.reload(wait_until='load'); p.wait_for_timeout(2500)
            print(w, 'first load', round(size[0] / 1e6, 2), 'MB'); check(size[0] < 1.5e6, f'{w}: first load {size[0]}')
            p.evaluate("()=>{window.cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)cls+=e.value})).observe({type:'layout-shift',buffered:true})}")
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
            for sel in ('.rm-hero', '.rm-build', '.rm-bench', '.rm-depth', '.rm-voice', '.rm-purpose', '.rm-end'):
                p.evaluate(AT, [sel, 0]); p.wait_for_timeout(700)
                t = p.evaluate("async s=>{const r=document.querySelector(s),far=Math.max(0,r.offsetHeight-innerHeight),from=scrollY,t=[];let a=await new Promise(requestAnimationFrame);const t0=a;while(a-t0<2600){scrollTo({top:from+far*(a-t0)/2600,behavior:'instant'});const b=await new Promise(requestAnimationFrame);t.push(b-a);a=b}return t}", sel)
                m, q = statistics.median(t), sorted(t)[int(len(t) * .95)]; print(' ', sel, f'median {m:.1f}ms  p95 {q:.1f}ms'); check(m < 18.5, f'{w} {sel} {m}')
            c = p.evaluate('cls'); print('  CLS', round(c, 4)); check(c < .05, f'{w} CLS {c}'); p.context.close()

    if '--og' in sys.argv:
        p = opened(1200, 706); p.add_style_tag(content='.br-header{visibility:hidden}.rm-dock{display:none!important}.rm-hero{padding:34px 0 60px!important}.rm-hero-stage{min-height:560px!important}.rm-wrap{width:calc(100% - 140px)!important}'); p.wait_for_timeout(2600)
        p.screenshot(path=str(ROOT / 'assets/reelmake-motion/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
