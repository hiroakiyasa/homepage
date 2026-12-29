"""Checks for the Reel Make page in all 35 languages (local files only; outside traffic is blocked). A few minutes.

First the files themselves, then every language at phone and desktop width, then the full interaction checks on the Japanese page.

  python3.13 scripts/reelmake/validate.py [--og] [--perf]     --og also redraws assets/reelmake-motion/og.jpg
"""
import html, http.server, json, re, statistics, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from locales import LOCALES, APP_LANGS, RTL, page_path, store_url

ROOT = Path(__file__).resolve().parents[2]
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label)


ORIGIN = 'https://trailfusionai.com'
HREFLANG = {'fil': 'tl'}  # the code the site's alternate links use
ref = json.loads((ROOT / 'scripts/reelmake/i18n/en.json').read_text())
sitemap, llms, llms_full = ((ROOT / n).read_text() for n in ('sitemap.xml', 'llms.txt', 'llms-full.txt'))
for code in LOCALES:
    file = ROOT / 'scripts/reelmake/i18n' / f'{code}.json'
    if not file.exists():
        check(False, f'{code}: no language file'); continue
    d = json.loads(file.read_text())
    want = set(ref) if code in APP_LANGS else set(ref) - {'clips', 'samples', 'lineShort', 'lineMore'} | {'langNote'}
    check(all('*' not in line or line.count('*') == 2 for line in d['catch'].split('\n')), f'{code}: the marked words must sit on one line')
    words = json.dumps(d, ensure_ascii=False)
    check(not re.search(r'(?<![\d,.])60(?![\d,.])', words), f'{code}: a number of voices is stated')  # it differs by language
    check(not re.search(r'ビート|拍に|[Bb]eat\b|al ritmo|no ritmo|en rythme|im Takt|a ritmo|в ритм|по ритм|비트|节拍|節拍|على الإيقاع', words), f'{code}: says something moves on the beat')
    og = 'og.jpg' if code == 'ja' else 'og-en.jpg'
    check(f'/assets/reelmake-motion/{og}?v=' in (ROOT / page_path(code).lstrip('/')).read_text() and (ROOT / 'assets/reelmake-motion' / og).is_file(), f'{code}: sharing picture {og}')
    check(want <= set(d) <= want | {'storeNote'}, f'{code}: keys missing {want - set(d)} extra {set(d) - want}')
    short = [k for k, v in ref.items() if isinstance(v, list) and k in d and len(d[k]) != len(v)]
    check(not short, f'{code}: list lengths {short}')
    page = (ROOT / page_path(code).lstrip('/')).read_text()
    url = ORIGIN + page_path(code)
    tag = re.search(r'<html[^>]*>', page)[0]
    check(f'lang="{code}"' in tag and ('dir="rtl"' in tag) == (code in RTL), f'{code}: {tag}')
    links = [dict(re.findall(r'([\w-]+)="([^"]*)"', tag)) for tag in re.findall(r'<link\b[^>]*>', page)]
    alts = {l['hreflang']: l['href'] for l in links if l.get('rel') == 'alternate' and 'hreflang' in l}
    check(set(alts) == {HREFLANG.get(c, c) for c in LOCALES} | {'x-default'} and all(alts[HREFLANG.get(c, c)] == ORIGIN + page_path(c) for c in LOCALES) and alts.get('x-default') == ORIGIN + page_path('en'), f'{code}: hreflang {len(alts)}')
    check([l['href'] for l in links if l.get('rel') == 'canonical'] == [url], f'{code}: canonical')
    for attr, value in (('name="description"', d['description']), ('property="og:title"', d['title']), ('property="og:description"', d['description'])):
        check(f'<meta {attr} content="{html.escape(value)}">' in page, f'{code}: {attr}')
    check(f'<title>{html.escape(d["title"])}</title>' in page, f'{code}: title')
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])['@graph']
    kinds = {g['@type']: g for g in graph}
    check({'MobileApplication', 'FAQPage', 'WebPage', 'BreadcrumbList'} <= set(kinds), f'{code}: structured data {set(kinds)}')
    shown = [(html.unescape(q), html.unescape(a)) for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p>(?:<p><a [^>]*>[^<]*</a></p>)?</details>', page, re.S)]
    lang = {'pt': 'pt-BR', 'zh-Hant': 'zh-Hans'}.get(code, code) if code in APP_LANGS else 'en'
    check(page.count(f'<p><a href="/reelmake-terms.html?lang={lang}">') == 1, f'{code}: the business-use answer links to the terms')
    check(all(f'href="/reelmake-{k}.html?lang={lang}"' in page for k in ('support', 'privacy', 'terms')), f'{code}: help, privacy and terms open in {lang}')
    check(('apps.apple.com/jp/developer' in page) == (code == 'ja'), f'{code}: developer page country')
    stated = [(q['name'], q['acceptedAnswer']['text']) for q in kinds.get('FAQPage', {}).get('mainEntity', [])]
    check(shown == stated and 8 <= len(shown) <= 11, f'{code}: questions on the page {len(shown)} and in structured data {len(stated)} differ')
    check(kinds.get('MobileApplication', {}).get('downloadUrl') == store_url(code), f'{code}: store link in structured data')
    # The plan table: 15, 45 and 90 seconds. Nothing may say that Free makes 30 second videos.
    check(re.findall(r'<li style="--s:(\d+)">', page) == ['15', '45', '90'], f'{code}: plan lengths')
    words = ' '.join([d['description']] + d['planFree'] + [a for _, a in shown])
    check('15' in d['planFree'][0] and not re.search(r'30|३०|٣٠', words), f'{code}: free length {d["planFree"]}')
    stores = set(re.findall(r'href="(https://apps\.apple\.com/[^"]+)"', page[page.index('<main'):page.index('</main>')]))
    check(stores == {store_url(code)} and not re.search(r'apps\.apple\.com/(cn|ru)/', page), f'{code}: store links {stores}')
    check('play.google.com' not in page and 'com.reelapp.maker' not in page, f'{code}: no Android link')
    for name, text in (('sitemap.xml', sitemap), ('llms.txt', llms), ('llms-full.txt', llms_full)):
        check(url in text, f'{code}: {name}')

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{server.server_port}'
URL = BASE + '/reelmake.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running').length"
ORDER = "[...document.querySelectorAll('[data-order] li')].map(l=>l.dataset.k).join('')"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')

    def opened(w, h, b=browser, url=URL, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        page.goto(url, wait_until='load'); page.wait_for_timeout(600)
        return page

    # Every language: nothing wider than the screen, no clipped words, no errors, readable without JavaScript.
    CLIPPED = """()=>{const out=[];
      for(const e of document.querySelectorAll('.rm button,.rm summary,.rm h2,.rm h3,.rm .rm-catch,.rm .rm-lead,.rm-steps b,.rm-steps p,.rm-uses p,.rm-lens p,.rm-lens li,.rm-tabs button,.rm-dock a,.rm .store,.rm-purpose li div')){
        const r=e.getBoundingClientRect(); if(!r.width||e.closest('.rm-bin,.rm-film,.rm-dock nav'))continue;
        if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline') out.push('wide:'+(e.className||e.tagName)+':'+e.textContent.trim().slice(0,30));
        if(r.left<-1||r.right>innerWidth+1) out.push('outside:'+(e.className||e.tagName)+':'+e.textContent.trim().slice(0,30));}
      return out}"""
    for code in LOCALES:
        for w, h in ((375, 667), (1280, 800)):
            p = opened(w, h, url=BASE + page_path(code))
            p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.7){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,30))}}")
            p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
            s = p.evaluate("()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src)})")
            check(s == {'over': 0, 'h1': 1, 'bad': []} and not p.js, f'{code} {w}: {s} {p.js}')
            clipped = p.evaluate(CLIPPED); check(not clipped, f'{code} {w}: {clipped[:6]}')
            for sel, f in (('.rm-build', .4), ('.rm-build', .95)):
                p.evaluate(AT, [sel, f]); p.wait_for_timeout(1000)
                out = p.evaluate("""()=>{const pin=document.querySelector('.rm-build .rm-pin').getBoundingClientRect(),dock=document.querySelector('.rm-dock').getBoundingClientRect().top;
                  return [...document.querySelectorAll('.rm-build h2,.rm-steps li.on,.rm-steps li.on p,.rm-build .rm-mon,.rm-tl')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.top<pin.top-1||r.bottom>dock+1||r.left<-1||r.right>innerWidth+1)}).map(e=>e.className||e.tagName)}""")
                check(not out, f'{code} {w} build {f}: {out}')
            p.context.close()
        p = opened(375, 800, url=BASE + page_path(code), java_script_enabled=False)
        check(all(e.is_visible() for e in p.locator('main h2, main h3, .rm-steps b, .rm-faq summary').all()) and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{code}: readable without JavaScript')
        p.context.close()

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
    p.locator('[data-film]').scroll_into_view_if_needed(); over = p.evaluate("(f=>f.scrollWidth>f.clientWidth+1)(document.querySelector('[data-film]'))")
    check(p.locator('[data-go="1"]').is_visible() == over and p.locator('[data-film] figure').count() == 3, 'three screens, arrows only when they do not fit')
    p.locator('.rm-faq summary').first.click(); check(p.locator('.rm-faq details[open]').count() == 1, 'a question opens')
    p.locator('.rm-dock nav a').nth(9).click(); p.wait_for_timeout(1800); check(p.locator('.rm-dock nav a.now').inner_text() == '料金', 'the dock jumps to a section: ' + p.locator('.rm-dock nav a.now').inner_text())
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

    for lang in ('ja', 'en', 'zh-Hans', 'ko', 'es', 'pt-BR', 'fr', 'de', 'it', 'ru', 'tr', 'vi', 'th', 'hi', 'ar'):
        for k in ('support', 'privacy', 'terms'):
            p = opened(375, 700, url=f'{BASE}/reelmake-{k}.html?lang={lang}')
            check(p.evaluate('document.documentElement.lang') == lang and not p.js, f'{k} opens in {lang}: {p.js}'); p.context.close()

    for code in ('ar', 'he'):  # right to left: the plan bars stay on the screen and the first screen is on the right
        p = opened(375, 800, url=BASE + page_path(code), reduced_motion='reduce')
        check(p.evaluate("[...document.querySelectorAll('.rm-len > b')].every(b=>b.getBoundingClientRect().right<=innerWidth+1)"), f'{code}: plan bars fit')
        check(p.evaluate("(f=>f[0].offsetLeft>f[1].offsetLeft)(document.querySelectorAll('[data-film] figure'))"), f'{code}: screens run right to left'); p.context.close()

    if '--og' in sys.argv:  # the sharing picture carries words: one in Japanese, one in English for everyone else
        for path, name in (('/reelmake.html', 'og.jpg'), ('/en/reelmake.html', 'og-en.jpg')):
            p = opened(1200, 706, url=BASE + path, reduced_motion='reduce')
            p.add_style_tag(content='.br-header{visibility:hidden}.rm-dock{display:none!important}.rm-hero{padding:34px 0 60px!important}.rm-hero-stage{min-height:560px!important}.rm-wrap{width:calc(100% - 140px)!important}'); p.wait_for_timeout(2600)
            p.screenshot(path=str(ROOT / 'assets/reelmake-motion' / name), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630}); p.context.close()
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
