"""Browser checks for the animated home and the illustrated Quest pages (about one minute, local only).

  python3.13 scripts/home/validate.py      needs playwright and Chrome; outside traffic is blocked
Each screen size and the click-through run in their own process, side by side.
"""
import http.server, json, os, subprocess, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'docs/quest/unit-gallery.json').read_text())
PAGES = ['/', '/quest/', '/quest/highschool/', '/quest/juken/', '/quest/university/', '/quest/qualifications/', '/quest/languages/',
         '/quest/juken/science/', '/quest/juken/kokugo/', '/quest/courses/english/', '/quest/courses/takken/', '/quest/university/math-ia/']
SIZES = [(320, 640), (375, 667), (768, 1024), (1024, 768), (1440, 900)]
passed, errors = [], []


def check(ok, label):
    (passed if ok else errors).append(label)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256
    daemon_threads = True

    def handle_error(self, *a):
        pass


ORIGIN = sys.argv[2] if len(sys.argv) > 2 else ''
# Nothing but this machine resolves, so analytics and stores are never contacted.
ARGS = ['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1']


def context(browser, **kw):
    return browser.new_context(locale='ja-JP', **kw)


def finish():
    print(json.dumps([len(passed), errors], ensure_ascii=False), flush=True)
    os._exit(0)  # closing Chrome with hundreds of decoded images can stall


def layouts(w, h, half):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', args=ARGS)
        ctx = context(browser, viewport={'width': w, 'height': h})
        page, js = ctx.new_page(), []
        page.on('pageerror', lambda e: js.append(str(e)))
        for route in PAGES[half::2]:
            js.clear()
            label = f'{route} {w}x{h}'
            check(page.goto(ORIGIN + route, wait_until='load').status == 200, label + ' 200')
            page.evaluate('''async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.8){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,45))}
                for(const e of document.querySelectorAll('[data-rise]:not(.in)')){if(!e.offsetParent)continue;e.scrollIntoView({block:'center',behavior:'instant'});for(let n=0;n<15&&!e.classList.contains('in');n++)await new Promise(r=>setTimeout(r,80))}}''')
            page.evaluate("[...document.images].forEach(i=>i.loading='eager')")
            page.evaluate('Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))')
            st = page.evaluate('''()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,
                bad:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src')),
                unseen:[...document.querySelectorAll('[data-rise]')].filter(e=>e.offsetParent&&!e.closest('[hidden]')&&!e.classList.contains('in')).length})''')
            check(st['over'] <= 1 and st['h1'] == 1 and not st['bad'] and not st['unseen'] and not js, f'{label} layout {st} {js[:2]}')
            page.goto('about:blank')
        finish()


def actions(_):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', args=ARGS)
        ctx = context(browser, viewport={'width': 1280, 'height': 800}, service_workers='block')
        page = ctx.new_page()
        page.goto(ORIGIN + '/', wait_until='load')
        page.locator('.film.playing').wait_for(timeout=15000)
        first = page.locator('[data-lv]').inner_text()
        page.wait_for_function("v=>document.querySelector('[data-lv]').textContent!==v", arg=first, timeout=8000)
        check(page.evaluate('''()=>{const c=document.querySelector('.film canvas'),g=c.getContext('webgl'),d=new Uint8Array(4);return g!==null&&c.width===720&&g.getError()===0}'''), 'the growth film plays and the level counts up')
        check(page.locator('.g-stairs li').count() == 10, 'ten growth steps')
        for tab in page.locator('[data-goal] .goal-tab').all():
            tab.evaluate('e=>e.click()')
            check(tab.evaluate("e=>e.closest('[data-goal]').classList.contains('on')"), 'goal opens ' + tab.inner_text().replace('\n', ' '))
        page.locator('#try').scroll_into_view_if_needed()
        answered = 0
        for _ in range(3):
            page.locator('.try-card.on .try-opts button').first.click()
            page.locator('.try-card.on .try-result button').wait_for(timeout=4000)
            answered += 1
            page.locator('.try-card.on .try-result button').click()
            page.wait_for_timeout(500)
        check(answered == 3, 'three sample questions can be answered')
        toggle = page.locator('.motion-toggle')
        toggle.click()
        check(not page.evaluate("document.documentElement.classList.contains('mo')"), 'motion can be stopped')
        check(page.locator('.film.playing').count() == 1 and page.locator('.film canvas').evaluate('e=>getComputedStyle(e).opacity') in '01', 'the film keeps its last picture')
        page.reload(wait_until='load')
        check(page.locator('.film.playing').count() == 0 and page.locator('.film img').is_visible(), 'a still picture is shown when motion is off')
        check(not page.evaluate("document.documentElement.classList.contains('mo')"), 'stopped motion is remembered')
        page.wait_for_timeout(900)
        check(page.evaluate("document.getAnimations().filter(a=>a.playState==='running').length") == 0, 'nothing keeps moving when stopped')
        page.locator('.motion-toggle').click()
        check(page.evaluate("document.documentElement.classList.contains('mo')"), 'motion can be restarted')
        page.goto(ORIGIN + '/quest/highschool/', wait_until='load')
        tabs = page.locator('[data-qg-tab]')
        check(tabs.count() == 5, 'five high-school subjects')
        for i in range(5):
            tabs.nth(i).click()
            check(page.locator('[data-qg-course]:visible').count() == 1 and page.locator('[data-qg-course]:visible .unit-groups li').count() > 40, f'subject {i} lists its units')
        card = page.locator('[data-qg-course]:visible details.qg-card, [data-qg-course]:visible .qg-card details').first
        card.locator('summary').first.click()
        check(card.get_attribute('open') is not None, 'a question shows its answer')
        page.locator('.qg-search input').fill('関数')
        found = page.locator('.unit-groups li:visible').count()
        check(0 < found < 40, f'unit search narrows to {found}')
        page.locator('.qg-search input').fill('')
        check(page.locator('[data-qg-course]:visible').count() == 1, 'clearing the search returns to one subject')
        page.goto(ORIGIN + '/quest/university/#units-u-bio', wait_until='load')
        check(page.locator('#units-u-bio').is_visible(), 'a course link opens its tab')
        # every unit is really listed with a picture
        for route, keys in (('/quest/juken/', 'j-'), ('/quest/highschool/', 'h-'), ('/quest/university/', 'u-')):
            page.goto(ORIGIN + route, wait_until='load')
            want = sum(c['units'] for k, c in DATA['courses'].items() if k.startswith(keys))
            got = page.locator('.unit-groups.pic li img').count()
            check(got == want, f'{route} lists {got}/{want} illustrated units')
        for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
            ctx = context(browser, viewport={'width': 390, 'height': 844}, **kw)
            page = ctx.new_page()
            for route in ('/', '/quest/highschool/'):
                page.goto(ORIGIN + route, wait_until='load')
                hidden = [t for t in page.locator('main h2').all() if not t.is_visible()] if name == 'no JavaScript' else []
                check(page.locator('h1').is_visible() and not hidden, f'{name}: {route} headings visible')
                if name == 'reduced motion':
                    page.wait_for_timeout(900)
                    check(page.evaluate("document.getAnimations().filter(a=>a.playState==='running').length") == 0, f'{name}: {route} is still')
        finish()


if len(sys.argv) > 2:
    part = sys.argv[1]
    try:
        actions(None) if part == 'actions' else layouts(*map(int, part.split('x')))
    except Exception as e:
        errors.append(part + ' ' + repr(e)[:600])
        finish()

server = Server(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_address[1]}'
procs = {p: subprocess.Popen([sys.executable, __file__, p, origin], stdout=subprocess.PIPE, text=True) for p in [f'{w}x{h}x{half}' for w, h in SIZES for half in (0, 1)] + ['actions']}
for part, proc in procs.items():
    try:
        n, bad = json.loads(proc.communicate(timeout=110)[0].strip().splitlines()[-1])
        errors += bad
        passed += [part] * n
    except Exception as e:
        proc.kill()
        errors.append(f'{part} did not finish: {e!r}'[:300])
print(json.dumps({'passed': len(passed), 'errors': errors}, ensure_ascii=False, indent=1), flush=True)
raise SystemExit(bool(errors))
