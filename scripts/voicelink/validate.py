"""Browser checks for the VoiceLink page in every translated language (local files only; outside traffic is blocked).

  python3.13 scripts/voicelink/validate.py [--og] [--shots DIR] [ja en ...]     About one minute per language.
--og also redraws each language's picture for sharing from its first screen (run build.py again after the first time).
--shots saves full-page pictures at 390 and 1440 for looking at.
A language without i18n/<code>.json keeps its old page and is skipped.
"""
import http.server, re, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
import build, check as translations
from locales import LOCALES, RTL, page_path, store_url

ROOT = Path(__file__).resolve().parents[2]
ARGS = sys.argv[1:]
SHOTS = Path(ARGS.pop(ARGS.index('--shots') + 1)) if '--shots' in ARGS else None
CODES = [a for a in ARGS if not a.startswith('--')] or [c for c in LOCALES if (translations.I18N / f'{c}.json').exists()]
KANA = re.compile('[\u3041-\u309f\u30a1-\u30fa\u30fc-\u30ff]')
JAPANESE = re.compile('[\u3041-\u30ff\u4e00-\u9fff]')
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
ORIGIN = f'http://127.0.0.1:{server.server_port}'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"
# Words that sit past the sides of the screen (cut off without making the page scroll).
SIDES = """()=>[...document.querySelectorAll('main :is(h1,h2,h3,p,dt,dd,li,summary,button,figcaption,label>span,.vl-links a)')]
  .filter(e=>!e.closest('.vl-dial,.vl-bar,.vl-motion')&&e.checkVisibility({visibilityProperty:true}))
  .flatMap(e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),out=[];for(let n;n=w.nextNode();){if(!n.textContent.trim()||n.parentElement.closest('legend'))continue;const r=document.createRange();r.selectNodeContents(n);
    if([...r.getClientRects()].some(b=>b.width&&(b.left<-1||b.right>innerWidth+1)))out.push(n.textContent.slice(0,30))}return out})"""
# The words of the first screen must not run into the phone (the empty half of a full-width comma does not count).
CLEAR = """()=>{const p=document.querySelector('.vl-hero-phone .vl-phone').getBoundingClientRect();return [...document.querySelectorAll('.vl-hero :is(.vl-catch,.vl-lead,.vl-small,.stores,h1)')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);
  const gap=/[、。，]$/.test(e.textContent)?parseFloat(getComputedStyle(e).fontSize)/2:0;return [...r.getClientRects()].some(b=>b.width&&b.left<p.right-2&&b.right-gap>p.left+2&&b.top<p.bottom-2&&b.bottom>p.top+2)}).map(e=>e.className||e.tagName)}"""
# Everything a reader or a search engine gets, except what is deliberately written in another language.
WORDS = """()=>{const out=[document.title];document.querySelectorAll('meta[content]').forEach(m=>out.push(m.content));document.querySelectorAll('script[type="application/ld+json"]').forEach(s=>out.push(s.textContent));
  const w=document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);for(let n;n=w.nextNode();){const e=n.parentElement;if(!e.closest('script,style,[lang|=ja]:not(html)'))out.push(n.textContent)}
  document.querySelectorAll('main [alt],main [aria-label],main [aria-valuetext]').forEach(e=>['alt','aria-label','aria-valuetext'].forEach(a=>e.getAttribute(a)&&out.push(e.getAttribute(a))));return out.join('\\n')}"""
FRAMES = "([s,a,b])=>new Promise(done=>{const r=document.querySelector(s).getBoundingClientRect(),t=scrollY+r.top-70,h=Math.max(0,r.height-innerHeight+70),g=[];let n=0,l=performance.now();const f=x=>{g.push(x-l);l=x;scrollTo({top:t+h*(a+(b-a)*n/90),behavior:'instant'});if(++n<=90)requestAnimationFrame(f);else{g.sort((p,q)=>p-q);done([g[45],g[85]])}};requestAnimationFrame(f)})"


def context(browser, **kw):
    ctx = browser.new_context(**kw)
    ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
    return ctx


def run(browser, code):
    page_ = build.Page(code)
    url, names, app, t = ORIGIN + page_path(code), page_.names, build.APP, page_.text
    locale = {'ja': 'ja-JP', 'zh-Hans': 'zh-CN', 'zh-Hant': 'zh-TW', 'pt': 'pt-BR', 'fil': 'fil-PH'}.get(code, code)

    def ck(ok, label):
        check(ok, f'{code}: {label}')

    def opened(w, h, wait=600, **kw):
        page = context(browser, viewport={'width': w, 'height': h}, locale=locale, **kw).new_page()
        page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(url, wait_until='load'); page.wait_for_timeout(wait)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.vl button,.vl a,.vl label,.vl summary')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        ck(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        p.evaluate("scrollTo({top:0,behavior:'instant'})"); p.wait_for_timeout(900)
        out = p.evaluate(CLEAR); ck(not out, f'{w}x{h} the first screen runs into the phone: {out}')
        p.evaluate("document.querySelectorAll('.vl details').forEach(d=>d.open=true)")
        out = p.evaluate(SIDES); ck(not out, f'{w}x{h} words past the sides: {out}')
        p.evaluate("document.querySelectorAll('.vl details').forEach(d=>d.open=false)")
        for sel, parts in (('.vl-air', '.night,.vl-switch'), ('.vl-memo', 'h2,.vl-clock,article,.vl-small')):
            p.evaluate(AT, [sel, .97]); p.wait_for_timeout(1500)
            out = p.evaluate("""([s,q])=>{const pin=document.querySelector(s+' .vl-pin').getBoundingClientRect();return [...document.querySelectorAll(s+' .vl-wrap')].flatMap(x=>[...x.querySelectorAll(q)]).filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.top<pin.top-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1)}).map(e=>e.className||e.tagName)}""", [sel, parts])
            ck(not out, f'{w}x{h} {sel} cut off: {out}')
        p.evaluate(AT, ['.vl-dials', .5]); fits = []
        for i in range(20):  # every language, in both directions, stays inside the reading column
            p.locator('[data-dial=from]').press('ArrowDown'); fits.append(p.evaluate("[...document.querySelectorAll('.vl-line p')].every(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth)"))
        ck(all(fits), f'{w}x{h} sentences fit'); p.context.close()

    p = opened(1440, 900)
    ck(p.evaluate("[document.documentElement.lang,document.documentElement.dir||'ltr']") == [code, 'rtl' if code in RTL else 'ltr'], 'language and direction')
    links = p.locator('a[data-app=voicelink]').evaluate_all("x=>x.map(a=>a.getAttribute('href'))")
    ck(len(links) == 3 and all(a == store_url(code) for a in links), f'store links {links}')
    ck(p.locator('main a[href^="/voicelink-privacy.html"]').count() == 1 and p.locator('main a[href^="/voicelink-support.html"]').count() == 1, 'policy and support links')
    ck(p.locator('.vl-faq summary').all_text_contents() == [q for q, _ in page_.faq()], 'the questions shown are the ones in the structured data')
    everything = p.content()
    ck(all((t(k) in everything or t(k).replace("'", '&#x27;') in everything) == build.RELEASED_210 for k in ('subs.trial', 'memo.trial', 'plan.trial', 'notes.speechTold', 'faq.device.told', 'faq.data.q')),
       'the 2.1.0 sentences follow the release switch')
    if code != 'ja':
        left = KANA.findall(p.evaluate(WORDS)); ck(not left, f'Japanese left in the page: {"".join(left)[:60]}')
    # What the dials should show, worked out the same way the page does it.
    pick = dict(zip(('from', 'to'), page_.pick))

    def choose(side, i):
        other = 'to' if side == 'from' else 'from'; old = pick[side]; i %= 20
        if i != old:
            pick[side] = i
            if pick[other] == i: pick[other] = old

    p.evaluate(AT, ['.vl-dials', .5]); p.wait_for_timeout(1800); say = lambda s: p.locator(f'[data-text={s}]').inner_text(); name = lambda s: p.locator(f'[data-name={s}]').inner_text()
    shows = lambda k=0: all(name(s) == names[pick[s]] and say(s) == app[pick[s]][2 + k] for s in pick)
    auto = lambda: p.locator('[data-auto]').inner_text() == t('dials.auto' if app[pick['from']][1] else 'dials.manual')
    ck(shows() and auto(), 'the first pair')
    ck(code not in build.CODES or build.CODES[pick['to']] == code, 'the page language is the translation side')
    p.locator('[data-turn="from,1"]').click(); choose('from', pick['from'] + 1); ck(shows() and auto(), 'the button turns the dial')
    p.locator('[data-swap-lang]').click(); pick['from'], pick['to'] = pick['to'], pick['from']; ck(shows(), 'swap')
    p.locator('[data-dial=to]').press('End'); choose('to', 19); ck(shows() and auto(), 'keyboard')
    p.locator('[data-dial=from]').press('End'); choose('from', 19)
    ck(shows() and auto() and pick['from'] == 19, 'the same language on both sides swaps them')
    p.locator('.vl-phrases label').nth(1).click(); ck(shows(1), 'another sentence')
    b = p.locator('[data-dial=from]').bounding_box(); cx, cy, R = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, b['width'] * .4; was = name('from')
    p.mouse.move(cx + R, cy); p.mouse.down(); p.mouse.move(cx + R * .95, cy - R * .3, steps=5); p.mouse.move(cx + R * .8, cy - R * .6, steps=8); p.mouse.up(); p.wait_for_timeout(700); ck(name('from') != was, 'dragging turns the dial')
    p.evaluate(AT, ['.vl-air', .1]); p.wait_for_timeout(900); sw = p.locator('[data-plane]'); ck(sw.get_attribute('aria-checked') == 'false' and p.locator('[data-plane-say]').text_content() == t('air.off'), 'airplane mode starts off')
    sw.click(); p.wait_for_timeout(1500); ck(sw.get_attribute('aria-checked') == 'true' and p.locator('.vl-air h2').evaluate('e=>getComputedStyle(e).opacity') == '1' and p.locator('[data-plane-say]').text_content() == t('air.on'), 'the switch brings the night'); sw.click()
    p.evaluate(AT, ['.vl-air', .9]); p.wait_for_timeout(2600); ck(sw.get_attribute('aria-checked') == 'true', 'scrolling switches it on')
    cut = lambda: p.locator('.vl-air .rows').evaluate("e=>e.style.getPropertyValue('--cut')"); a = cut(); p.wait_for_timeout(5200); ck(a != cut(), 'the interpretation goes on in the dark')
    p.evaluate(AT, ['.vl-face', .5]); p.wait_for_timeout(1700); p.locator('[data-seat]').click(); p.wait_for_timeout(1700); ck(p.locator('.theirs').is_visible() and not p.locator('.mine').is_visible(), 'the other seat'); p.locator('[data-seat]').click(); p.wait_for_timeout(600); ck(p.locator('.mine').is_visible(), 'back to my seat')
    p.evaluate(AT, ['.vl-subs', .6]); p.wait_for_timeout(700); pip = p.locator('[data-pip]'); b = pip.bounding_box(); s = p.locator('[data-stage]').bounding_box()
    # Throw the window towards the far bottom corner, whichever side it starts on.
    way = -1 if b['x'] + b['width'] / 2 > s['x'] + s['width'] / 2 else 1
    p.mouse.move(b['x'] + 60, b['y'] + 40); p.mouse.down(); p.mouse.move(b['x'] + way * 300, b['y'] + 200, steps=10); p.mouse.move(b['x'] + way * 560, b['y'] + 260, steps=10); p.mouse.up(); p.wait_for_timeout(800); n = pip.bounding_box(); s = p.locator('[data-stage]').bounding_box()
    ck((n['x'] < s['x'] + 60 if way < 0 else n['x'] + n['width'] > s['x'] + s['width'] - 60) and n['y'] > b['y'] + 60, 'the window docks in the corner it was thrown to')
    for i in range(4):
        p.locator('.vl-shapes label').nth(i).click(); p.wait_for_timeout(700); n = pip.bounding_box(); ck(abs(n['width'] / n['height'] - (16 / 9, 4 / 3, 1, 3 / 4)[i]) < .03 and n['y'] >= s['y'] and n['y'] + n['height'] <= s['y'] + s['height'] and pip.evaluate('e=>e.scrollHeight<=e.clientHeight+1'), f'window shape {i}')
    p.evaluate(AT, ['.vl-memo', .15]); p.wait_for_timeout(1200); ck(p.locator('[data-clock]').inner_text() not in ('0:00:00', '2:00:00') and p.locator('.vl-cards article').first.evaluate('e=>getComputedStyle(e).opacity') == '0', 'the meeting runs first')
    p.evaluate(AT, ['.vl-memo', 1]); p.wait_for_timeout(1500); ck(p.locator('[data-clock]').inner_text() == '2:00:00' and p.locator('.vl-cards p').first.evaluate('e=>getComputedStyle(e).opacity') == '1', 'then three notes')
    p.evaluate(AT, ['.vl-ready', 0]); [x.click() for x in p.locator('.vl-check label').all()]; ck(p.locator('[data-check-say]').text_content() == t('ready.done'), 'checklist')
    p.locator('.vl-faq summary').first.click(); ck(p.locator('.vl-faq details[open]').count() == 1, 'a question opens')
    p.locator('[data-motion]').click(); p.wait_for_timeout(1300); ck(p.evaluate(RUNNING) == 0 and p.locator('[data-motion] b').text_content() == t('motion.play'), 'the switch stops everything'); p.reload(); p.wait_for_timeout(900)
    ck(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
    p.evaluate(AT, ['.vl-dials', .5]); p.locator('[data-turn="to,1"]').click(); p.wait_for_timeout(200); ck(p.locator('.vl-line.b p').is_visible(), 'the dials work without motion')
    p.locator('[data-motion]').click(); ck(p.evaluate("document.documentElement.classList.contains('mo')"), 'motion restarts'); ck(not p.js, str(p.js)); p.context.close()

    for name_, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw)
            ck(all(e.is_visible() for e in p.locator('main h2, main h3, .vl-cards p').all()), f'{name_} {w}: everything is visible')
            if 'reduced' in name_: p.wait_for_timeout(600); ck(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name_} {w}: still')
            p.context.close()

    if code not in ('ja', 'en'):
        return
    # Speed: a slowed-down phone, and what the first view costs.
    ctx = context(browser, viewport={'width': 390, 'height': 700}, device_scale_factor=3, has_touch=True, is_mobile=True, locale=locale)
    p = ctx.new_page(); cdp = ctx.new_cdp_session(p); cdp.send('Network.enable'); got = [0]; cdp.on('Network.loadingFinished', lambda e: got.__setitem__(0, got[0] + e['encodedDataLength']))
    p.add_init_script("window.__cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__cls+=e.value})).observe({type:'layout-shift',buffered:true})")
    p.goto(url, wait_until='load'); p.wait_for_timeout(2500); first = got[0]; cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4}); slow = {}
    for s, a, b in (('.vl-hero', 0, .3), ('.vl-dials', .2, .8), ('.vl-air', .1, .8), ('.vl-face', 0, 1), ('.vl-subs', 0, 1), ('.vl-memo', .05, .95), ('.vl-end', 0, 1)):
        p.evaluate(AT, [s, a]); p.wait_for_timeout(500); slow[s] = [round(x, 1) for x in p.evaluate(FRAMES, [s, a, b])]
    cls = p.evaluate('__cls'); print(code, 'frames at 4x slower CPU [median, 95%] ms', slow, '| CLS', round(cls, 4), '| first view', first // 1024, 'KB')
    ck(all(v[0] < 20 for v in slow.values()), f'frame time {slow}'); ck(cls < .05, f'CLS {cls}'); ck(first < 1.5e6, f'first load {first}'); ctx.close()


def og(browser, code):
    ctx = context(browser, viewport={'width': 1200, 'height': 720})
    p = ctx.new_page(); p.goto(ORIGIN + page_path(code), wait_until='load'); p.wait_for_timeout(300)
    p.add_style_tag(content='.br-header{visibility:hidden}.vl-motion,.vl-bar,.vl-tip,.vl-flat{display:none!important}.vl-hero-phone .vl-phone{--pw:270px!important}'); p.evaluate("dispatchEvent(new Event('load'))"); p.wait_for_timeout(3200)
    out = ROOT / 'assets/voicelink-motion' / ('og.jpg' if code == 'ja' else f'l/{LOCALES[code][0]}/og.jpg')
    p.screenshot(path=str(out), type='jpeg', quality=86 if code == 'ja' else 80, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630}); ctx.close()


def shots(browser, code):
    SHOTS.mkdir(parents=True, exist_ok=True)
    for w, h in ((390, 844), (1440, 900)):
        ctx = context(browser, viewport={'width': w, 'height': h}, reduced_motion='reduce')
        p = ctx.new_page(); p.goto(ORIGIN + page_path(code), wait_until='load'); p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.wait_for_timeout(1500)
        p.add_style_tag(content='.vl-motion,.vl-bar{display:none!important}'); p.screenshot(path=str(SHOTS / f'{code}-{w}.png'), full_page=True); ctx.close()


skipped = [c for c in CODES if not (translations.I18N / f'{c}.json').exists()]
for c in CODES:
    if c not in skipped:
        for problem in translations.problems(c):
            check(False, problem)
check(not JAPANESE.search((ROOT / 'assets/js/voicelink-motion.js').read_text()), 'Japanese text left in voicelink-motion.js')
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for code in CODES:
        if code in skipped:
            continue
        before = len(failed)
        run(browser, code)
        if '--og' in sys.argv:
            og(browser, code)
        if SHOTS:
            shots(browser, code)
        print(code, 'OK' if len(failed) == before else failed[before:], flush=True)
    browser.close()
if skipped:
    print('no translation file, skipped:', ', '.join(skipped))
print(passed, 'passed', failed)
sys.exit(bool(failed))
