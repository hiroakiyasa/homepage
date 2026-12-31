"""Browser checks for the TrailFusion brand site. Local server, external traffic blocked, no analytics sent.

  python3 scripts/brand/validate.py      (needs playwright, Chrome or Chromium, WebKit)

Checks at 320/390/768/1440 px in Chromium and 390/1440 in WebKit: HTTP 200, no horizontal overflow,
images decode, one h1, no JavaScript errors. Then the interactions: mobile menu, app filters, FAQ,
store-click analytics payload, localized direct URLs, and the app catalog without JavaScript.
"""
import http.server, json, socketserver, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/tmp/brand-site-results')
OUT.mkdir(parents=True, exist_ok=True)
PAGES = ['/', '/en/', '/apps.html', '/en/apps.html', '/about/', '/garage/', '/support/', '/car-concierge.html', '/mochi.html',
         '/reelmake.html', '/en/voicelink.html', '/buddytalk.html', '/fp-quest.html', '/en/word-blaster.html', '/wood-golem.html',
         '/hacking-timer.html', '/eigo-quest.html', '/rika-quest.html', '/kokugo-quest.html',
         '/camping.html', '/en/diy/', '/reelmake-privacy.html', '/maintenance.html', '/404.html']
CAMPING_PROBE = '--camping-probe' in sys.argv
if CAMPING_PROBE:
    PAGES = ['/camping.html']
passed, errors = [], []


def check(ok, label):
    (passed if ok else errors).append(label)


def check_page_header(page, route, label, origin):
    if route == '/eigo-quest.html':
        # This legacy URL intentionally redirects to the integrated Quest course.
        destination = origin + '/quest/courses/english/'
        page.wait_for_url(destination, wait_until='load')
        header = page.locator('body > header.header')
        brand = header.locator('a.brand[href="/quest/"]')
        check(page.url == destination and header.count() == 1 and header.is_visible()
              and brand.count() == 1 and brand.is_visible()
              and brand.locator('strong').all_text_contents() == ['合格！Quest'],
              label + ' redirects to the English course with its Quest header')
    else:
        check(page.locator('header.br-header').count() == 1, label + ' brand header')


def check_home_sections(page, engine):
    """Animated home (scripts/home/build.py): required scenes, course logos and every unit tab."""
    facts = page.evaluate('''()=>({
        bare:[...document.querySelectorAll('main > section:not(.unit-book)')].filter(s=>!s.querySelector(':scope > picture.bg img')).map(s=>s.className),
        missing:['learning-goals','units','highschool','try','kingdom','apps','maker'].filter(id=>!document.getElementById(id)),
        goals:[...document.querySelectorAll('[data-goal] a.btn')].map(a=>a.getAttribute('href')),
        logos:new Set([...document.querySelectorAll('.belts li:not([aria-hidden]) img')].map(i=>i.getAttribute('src'))).size,
        unitTabs:document.querySelectorAll('.unit-book [data-qg-tab]').length})''')
    routes = {'/quest/juken/', '/quest/highschool/', '/quest/university/', '/quest/qualifications/', '/quest/languages/'}
    check(not facts['bare'] and not facts['missing'] and routes <= set(facts['goals']) and facts['logos'] >= 27 and facts['unitTabs'] == 5,
          engine + ' home scenes, five goals, 27 course logos and unit tabs ' + str(facts))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass


socketserver.ThreadingTCPServer.request_queue_size = 256  # pages load hundreds of small pictures at once
server = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_address[1]}'


def launch(pw, engine):
    if engine == 'webkit':
        return pw.webkit.launch()
    try:
        return pw.chromium.launch(channel='chrome')
    except Exception:
        return pw.chromium.launch()


def tracked_page(ctx, js_errors):
    page = ctx.new_page()
    pending = set()
    page.on('request', lambda r: pending.add(r))
    page.on('requestfinished', lambda r: pending.discard(r))
    page.on('requestfailed', lambda r: pending.discard(r))
    page.on('pageerror', lambda e: js_errors.append(str(e)))
    return page, pending


try:
    with sync_playwright() as pw:
        for engine in (['webkit'] if CAMPING_PROBE else ['chromium', 'webkit']):
            try:
                browser = launch(pw, engine)
            except Exception as error:
                if engine != 'webkit' or CAMPING_PROBE or "Executable doesn't exist" not in str(error):
                    raise
                print('WebKit is not installed on this machine: WebKit checks were NOT run', flush=True)
                continue
            ctx = browser.new_context(locale='ja-JP', reduced_motion='reduce')
            ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
            js = []
            for route in PAGES:
                for width in ([390] if CAMPING_PROBE else [320, 390, 768, 1440] if engine == 'chromium' else [390, 1440]):
                    # Layout cases are independent; keep WebKit navigation state isolated.
                    page, pending_requests = tracked_page(ctx, js)
                    page.set_viewport_size({'width': width, 'height': 900})
                    label = f'{engine} {route} {width}px'
                    print(label + ' navigation', flush=True)
                    try:
                        res = page.goto(origin + route, wait_until='load')
                    except Exception:
                        try:
                            state = page.evaluate('''()=>({readyState:document.readyState,
                                fontStatus:document.fonts.status,location:location.href})''')
                        except Exception:
                            state = {'readyState': 'unavailable'}
                        print(json.dumps({'navigation_failure': label, 'state': state,
                              'pending_requests': sorted({r.url[:240] for r in pending_requests})[:20]},
                              ensure_ascii=False), flush=True)
                        raise
                    check(res.status == 200, label + ' HTTP 200')
                    check_page_header(page, route, label, origin)
                    if route != '/404.html':
                        row = page.locator('footer nav.tf-social-footer a.tf-social-link')
                        check(row.count() == 5 and all(row.nth(i).is_visible() for i in range(5)) and page.locator('.tf-social-quick').count() == 0,
                              label + ' five SNS logos in the footer, no floating menu')
                    print(label + ' image decode', flush=True)
                    # External traffic is deliberately aborted by ctx.route above.
                    # Camping creates hidden, lazy YouTube thumbnails while rendering;
                    # waiting for decode on those blocked URLs can hang indefinitely.
                    # Take one snapshot and eagerly decode every local/embedded image.
                    # Keep the timeout, naturalWidth and all layout assertions below.
                    skipped = page.evaluate('''async () => {
                        const images = [...document.images];
                        const external = i => {
                            const src = i.currentSrc || i.getAttribute('src');
                            if (!src) return false;
                            const u = new URL(src, document.baseURI);
                            return ['http:', 'https:'].includes(u.protocol)
                                && u.origin !== location.origin;
                        };
                        const local = images.filter(i=>!external(i));
                        const pending = new Set(local);
                        local.forEach(i=>i.loading="eager");
                        let timer;
                        try {
                            await Promise.race([
                                Promise.all(local.map(i=>i.decode().catch(()=>{}).finally(()=>pending.delete(i)))),
                                new Promise((_, reject)=>{timer=setTimeout(
                                    ()=>reject(new Error('Image decode exceeded 60 seconds: ' +
                                        [...pending].map(i=>(i.currentSrc || i.getAttribute('src') || '').slice(0,180)).join(', '))),
                                    60000)})
                            ]);
                            return images.length - local.length;
                        } finally { clearTimeout(timer); }
                    }''')
                    if skipped:
                        print(label + f' external images excluded by offline policy: {skipped}', flush=True)
                    print(label + ' layout checks', flush=True)
                    st = page.evaluate('''()=>({o:document.documentElement.scrollWidth>innerWidth+1,
                        b:[...document.images].filter(i=>!i.naturalWidth&&i.src.startsWith(location.origin)).map(i=>i.getAttribute('src')),
                        h:document.querySelectorAll('h1').length})''')
                    if st['o']:
                        layout = page.evaluate('''()=>{
                            const name = e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')
                                +(typeof e.className==='string'&&e.className?'.'+e.className.trim().replace(/\\s+/g,'.'):'');
                            const documentWidth = document.documentElement.scrollWidth;
                            const clips = e=>{
                                const parents=[];
                                for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){
                                    if(['hidden','auto','scroll','clip'].includes(getComputedStyle(p).overflowX)) parents.push(name(p));
                                }
                                return parents;
                            };
                            const candidates = [...document.querySelectorAll('body *')].filter(e=>
                                !['SCRIPT','STYLE','LINK','META'].includes(e.tagName)).map(e=>{
                                const r=e.getBoundingClientRect(), s=getComputedStyle(e);
                                if(r.width<=0||r.right<=innerWidth+1) return null;
                                return {element:name(e),text:(e.innerText||'').slice(0,80),left:r.left,right:r.right,
                                    width:r.width,scrollWidth:e.scrollWidth,display:s.display,position:s.position,
                                    minWidth:s.minWidth,overflowX:s.overflowX,font:s.fontFamily,clippedBy:clips(e)};
                            }).filter(Boolean);
                            const textRanges=[], walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
                            for(let node=walker.nextNode();node;node=walker.nextNode()){
                                if(!node.textContent.trim()||['SCRIPT','STYLE'].includes(node.parentElement.tagName)) continue;
                                const range=document.createRange(); range.selectNodeContents(node);
                                const right=Math.max(0,...[...range.getClientRects()].map(r=>r.right));
                                if(right>innerWidth+1) textRanges.push({parent:name(node.parentElement),
                                    text:node.textContent.trim().slice(0,80),right,clippedBy:clips(node.parentElement)});
                            }
                            const controls=[...document.querySelectorAll('input,select,button,summary')].filter(e=>
                                e.clientWidth>0&&e.scrollWidth>e.clientWidth+1).map(e=>({element:name(e),
                                    text:(e.innerText||'').slice(0,80),clientWidth:e.clientWidth,scrollWidth:e.scrollWidth,
                                    right:e.getBoundingClientRect().right,overflowX:getComputedStyle(e).overflowX,clippedBy:clips(e)}));
                            const isolation=[], queue=[...new Set([...document.body.children,
                                ...document.querySelectorAll('main > section')])], seen=new Set();
                            while(queue.length&&seen.size<200){
                                const e=queue.shift(); if(seen.has(e)) continue; seen.add(e);
                                if(['SCRIPT','STYLE','LINK','META'].includes(e.tagName)||!e.getBoundingClientRect().width) continue;
                                const saved=e.getAttribute('style'), before=document.documentElement.scrollWidth;
                                e.style.setProperty('display','none','important');
                                const hidden=document.documentElement.scrollWidth;
                                if(saved===null) e.removeAttribute('style'); else e.setAttribute('style',saved);
                                const restored=document.documentElement.scrollWidth;
                                if(hidden<before&&restored>=before-1){
                                    isolation.push({element:name(e),before,hidden,restored,
                                        beforeContent:getComputedStyle(e,'::before').content,
                                        afterContent:getComputedStyle(e,'::after').content});
                                    queue.push(...e.children);
                                }
                            }
                            return {viewport:innerWidth,documentWidth,clientWidth:document.documentElement.clientWidth,
                                bodyClientWidth:document.body.clientWidth,afterIsolation:document.documentElement.scrollWidth,
                                unclipped:candidates.filter(e=>!e.clippedBy.length).slice(0,25),
                                clipped:candidates.filter(e=>e.clippedBy.length).slice(0,10),
                                textRanges:textRanges.filter(e=>!e.clippedBy.length).slice(0,25),controls,isolation};
                        }''')
                        print(json.dumps({'overflow': label, 'layout': layout}, ensure_ascii=False), flush=True)
                        page.screenshot(path=str(OUT / f'overflow-{engine}-{route.strip("/").replace("/", "-") or "home"}-{width}.png'), full_page=True)
                    check(not st['o'], label + ' no horizontal overflow')
                    check(not st['b'], label + ' images load ' + str(st['b'][:3]))
                    check(st['h'] >= 1, label + ' has an h1')
                    if width in (390, 1440) and route in ('/', '/en/', '/apps.html', '/garage/'):
                        page.screenshot(path=str(OUT / f'{engine}-{route.strip("/").replace("/", "-") or "home"}-{width}.png'), full_page=True)
                    page.close()
            if CAMPING_PROBE:
                browser.close()
                continue
            # Preserve the continuous user journey in a separate, tracked page.
            page, _ = tracked_page(ctx, js)
            page.set_viewport_size({'width': 390, 'height': 844})
            page.goto(origin + '/', wait_until='load')
            page.locator('.br-menu summary').click()
            check(page.locator('.br-menu').get_attribute('open') is not None, engine + ' mobile menu opens')
            page.locator('.br-menu nav a').first.click()
            page.goto(origin + '/', wait_until='load')
            page.locator('.faq summary').first.click()
            check(page.locator('.faq details').first.get_attribute('open') is not None, engine + ' FAQ expands')
            page.evaluate('window.gtag=(...a)=>{window.captured=a};document.querySelectorAll("[data-store]").forEach(a=>a.addEventListener("click",e=>e.preventDefault()))')
            page.locator('.closing [data-store="apple"]').first.click()
            ev = page.evaluate('window.captured')
            check(ev[1] == 'brand_store_click' and ev[2]['app'] == 'quest' and set(ev[2]) == {'store', 'app', 'placement', 'page_path'}, engine + ' store click sends only app metadata')
            page.goto(origin + '/apps.html', wait_until='load')
            total = page.locator('.catalog .app-grid:not(.two) .app-card').count()
            page.get_by_role('button', name='学ぶ', exact=False).first.click()
            learn = page.locator('.catalog .app-grid:not(.two) .app-card:visible').count()
            check(0 < learn < total, engine + f' filter narrows apps ({learn}/{total})')
            page.get_by_role('button', name='すべて', exact=False).first.click()
            check(page.locator('.catalog .app-grid:not(.two) .app-card:visible').count() == total, engine + ' filter resets')
            page.goto(origin + '/ko/', wait_until='load')
            check(page.url.endswith('/ko/') and page.locator('html').get_attribute('lang') == 'ko', engine + ' explicit Korean URL remains localized')
            page.goto(origin + '/', wait_until='load')
            check_home_sections(page, engine)
            page.goto(origin + '/reelmake.html', wait_until='load')
            sections = page.evaluate('''()=>[...document.querySelectorAll('main > section')].map(s=>[s.className, !!s.querySelector(':scope > picture.bg img')])''')
            check(all(has for _, has in sections), engine + ' every detail-page section has a background ' + str([c for c, h in sections if not h]))
            check(not js, engine + ' no JavaScript errors ' + str(js[:3]))
            ctx.close()
            nojs = browser.new_context(java_script_enabled=False)
            nojs.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
            p = nojs.new_page()
            p.goto(origin + '/apps.html')
            check(p.locator('.app-card:visible').count() == p.locator('.app-card').count() > 10, engine + ' all apps visible without JavaScript')
            check(p.locator('.chips').is_hidden(), engine + ' filters stay hidden without JavaScript')
            browser.close()
finally:
    server.shutdown()

result = {'passed': len(passed), 'errors': errors, 'pages': PAGES,
          'mode': 'camping_probe' if CAMPING_PROBE else 'full'}
(OUT / 'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors))
