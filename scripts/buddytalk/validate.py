"""Browser checks for /buddytalk.html (local files only; outside traffic is blocked). About three minutes.

  python3.13 scripts/buddytalk/validate.py [--og]     --og also redraws assets/buddytalk-motion/og.jpg from the first screen
"""
import http.server, json, sys, threading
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
URL = f'http://127.0.0.1:{server.server_port}/buddytalk.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"
FRAMES = """()=>new Promise(done=>{const t=[];let last=performance.now(),y=scrollY;const f=n=>{t.push(n-last);last=n;y+=14;scrollTo({top:y,behavior:'instant'});t.length<120?requestAnimationFrame(f):done(t.slice(5).sort((a,b)=>a-b))};requestAnimationFrame(f)})"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(URL, wait_until='load'); page.wait_for_timeout(600)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.5){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,90))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.bt button,.bt a')].filter(e=>e.offsetParent&&!e.closest('.crumbs,.bt-safe .bt-small')&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        for i in range(5):  # each place, settled: nothing said may be cut off or lie over another line
            p.evaluate(AT, ['.bt-places', (i + .9) / 5]); p.wait_for_timeout(1500)
            out = p.evaluate("""i=>{const el=document.querySelector(`[data-place="${i}"]`),pin=document.querySelector('.bt-pin').getBoundingClientRect(),stops=document.querySelector('.bt-stops').getBoundingClientRect(),b=[...el.querySelectorAll(i<4?'.bt-say,.bt-you,.bt-help':'h2,.bt-dock,.bt-gather>p')].map(e=>[e.className||e.tagName,e.getBoundingClientRect()]),bad=[];
              b.forEach(([n,r],k)=>{if(r.top<pin.top||r.bottom>stops.top+2||r.left<0||r.right>innerWidth)bad.push(n+' out '+Math.round(r.top)+'-'+Math.round(r.bottom)+' of '+Math.round(stops.top));b.slice(k+1).forEach(([m,q])=>{if(r.bottom>q.top+1&&q.bottom>r.top+1&&r.right>q.left&&q.right>r.left)bad.push(n+' over '+m)})});return bad}""", i)
            check(not out, f'{w}x{h} place {i}: {out}')
        p.context.close()

    p = opened(1280, 800); p.wait_for_timeout(1500)
    check(p.locator('.bt-actor.hello.live').count() == 1, 'the partner is alive')
    p.locator('[data-hello="1"]').click(); p.wait_for_timeout(1500); check('Nice to meet you, too!' in p.locator('[data-hero-say] p').inner_text(), 'Emily answers the greeting')
    for path in ((0, 0, 0), (1, 1, 1), (2, 2, 2)):
        for turn, pick in enumerate(path):
            p.locator('.bt-choices button').nth(pick).click(); p.wait_for_function("n=>document.querySelectorAll('.bt-log>*').length===3+2*n&&document.querySelector('.bt-choices button')", arg=turn, timeout=9000)
        check(p.locator('[data-goal-n]').inner_text() == '3' and p.locator('.bt-done').count() == 1, f'conversation {path} reaches its three goals')
        check(('There’s a café' in p.locator('[data-help=fix]').inner_text()) == (path == (1, 1, 1)), f'the correction follows the reply {path}')
        p.locator('.again').click(); p.wait_for_timeout(300); check(p.locator('.bt-log>*').count() == 1 and p.locator('.bt-goals .ok').count() == 0, 'starts over')
    p.evaluate(AT, ['.bt-many', .5]); p.wait_for_selector('[data-draw]:not([hidden])'); p.wait_for_timeout(900)
    data = json.loads((ROOT / 'assets/buddytalk-motion/scenes.json').read_text())['scenes']; titles = {s[2]: s[0] for s in data}; check(len(data) == len(titles) == 1500, '1,500 scenes')
    title = lambda: p.locator('[data-pick-t]').inner_text()
    r = p.locator('#bt-level'); r.focus(); r.press('End'); p.wait_for_timeout(900); check(titles.get(title()) == 10 and p.locator('[data-pick-you]').is_hidden(), 'level 10 shows a Pro title only')
    r.press('Home'); p.wait_for_timeout(900); check(titles.get(title()) == 1 and p.locator('[data-pick-you]').is_visible(), 'level 1 shows its first line and reply')
    t = title(); p.locator('[data-draw]').click(); p.wait_for_timeout(400); check(title() != t and titles.get(title()) == 1, 'another scene of the same level')
    p.evaluate(AT, ['.bt-cloud', 0]); p.wait_for_timeout(900); b = p.locator('[data-cloud]').bounding_box(); p.mouse.click(b['x'] + b['width'] * .9, b['y'] + b['height'] * .42); p.wait_for_timeout(500); edge = titles.get(title(), 0)
    p.mouse.click(b['x'] + b['width'] * .5, b['y'] + b['height'] * .42); p.wait_for_timeout(500); check(edge >= 7 and titles.get(title()) == 1, f'a grain in the bubble opens its scene: {edge}')
    check(p.locator('[data-cloud]').bounding_box() == b, 'the bubble stays put while scenes change')
    p.evaluate(AT, ['.bt-story', .6]); p.wait_for_timeout(1500); check(p.locator('.bt-story-nav .playing').count() == 1, 'the story starts when it is in view')
    p.locator('.bt-story-nav [data-s="1"]').click(); n = p.locator('[data-line-n]').inner_text(); p.wait_for_timeout(300); check(p.locator('.bt-story-nav .playing').count() == 0 and p.locator('[data-lines] li.on').count() == 1 and n != '1 / 6', 'next line, by hand')
    p.locator('[data-ja]').click(); check(p.locator('.bt-caption li.on small').evaluate("e=>getComputedStyle(e).visibility") == 'hidden', 'the meaning can be hidden')
    p.locator('[data-shot="4"]').click(); check(p.locator('.bt-zoom[open]').count() == 1, 'a screen opens'); p.keyboard.press('Escape'); check(p.locator('.bt-zoom[open]').count() == 0, 'and closes')
    p.locator('[data-mode=offline]').click(); check(p.locator('.bt-flow.offline').count() == 1 and p.locator('[data-for=offline]').is_visible() and not p.locator('[data-for=cloud]').is_visible(), 'offline switch')
    p.locator('.bt-faq summary').first.click(); check(p.locator('.bt-faq details[open]').count() == 1, 'a question opens')
    p.locator('[data-motion]').click(); p.wait_for_timeout(1200); check(p.evaluate(RUNNING) == 0, 'the switch stops everything'); p.reload(); p.wait_for_timeout(1500)
    check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
    p.locator('[data-hello="0"]').click(); check('glad' in p.locator('[data-hero-say] p').inner_text(), 'the page still answers with motion off')
    p.locator('.bt-choices button').first.click(); check(p.locator('.bt-log>*').count() == 3, 'the conversation works with motion off')
    p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw); hidden = [e.text_content() for e in p.locator('main h2, main h3').all() if not e.is_visible()]
            check(hidden in ([], ['電波がない場所でも']) if 'reduced' in name else not hidden, f'{name} {w}: hidden {hidden}')
            if 'reduced' in name: p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: still')
            p.context.close()

    # Speed: first load, layout shift, and frames while scrolling with the processor slowed four times.
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, locale='ja-JP'); p = ctx.new_page(); size = []
    ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
    cdp = ctx.new_cdp_session(p); cdp.send('Network.enable'); cdp.on('Network.loadingFinished', lambda e: size.append(e['encodedDataLength'])); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    p.add_init_script("window.cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)cls+=e.value})).observe({type:'layout-shift',buffered:true})")
    p.goto(URL, wait_until='load'); p.wait_for_timeout(3500); first = sum(size) / 1e6; check(first <= 1.5, f'first load {first:.2f} MB')
    for sel, f in (('.bt-hero', 0), ('.bt-places', .15), ('.bt-places', .5), ('.bt-play', .3), ('.bt-many', 0), ('.bt-story', .3), ('.bt-end', 0)):
        p.evaluate(AT, [sel, f]); p.wait_for_timeout(1500); t = p.evaluate(FRAMES); mid, slow = t[len(t) // 2], t[int(len(t) * .95)]; print(f'  4x slower, {sel} {f}: median {mid:.1f} ms, 95% {slow:.1f} ms'); check(mid <= 18.5, f'{sel} {f}: {mid:.1f} ms')
    cls = p.evaluate('cls'); print(f'  first load {first:.2f} MB, layout shift {cls:.3f}'); check(cls < .05, f'layout shift {cls:.3f}'); ctx.close()

    if '--og' in sys.argv:
        p = opened(1200, 706); p.add_style_tag(content='.br-header{visibility:hidden}.bt-motion,.bt-bar,.bt-hero-reply,.crumbs{display:none!important}'); p.wait_for_timeout(3600)
        p.screenshot(path=str(ROOT / 'assets/buddytalk-motion/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
