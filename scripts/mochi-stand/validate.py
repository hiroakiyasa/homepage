"""Checks for /mochi-stand/ with system Chrome. External traffic is blocked and the reservation server is a stand-in.
  python3.13 scripts/mochi-stand/validate.py [--shots DIR]"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]; SHOTS = Path(sys.argv[sys.argv.index('--shots') + 1]) if '--shots' in sys.argv else None; API = 'https://reserve.trailfusionai.com/v1/'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (ConnectionResetError, BrokenPipeError): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}'; problems, sent, reply = [], [], {}
def ok(c, t):
    if not c: problems.append(t)
def route(r):
    u = r.request.url
    if u.startswith(BASE): return r.continue_()
    if u.startswith(API):
        h = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type'}
        if r.request.method == 'OPTIONS': return r.fulfill(status=204, headers=h)
        sent.append((u[len(API):], json.loads(r.request.post_data))); return r.fulfill(status=reply['status'], headers=h, content_type='application/json', body=json.dumps(reply['body']))
    return r.continue_() if 'fonts.g' in u else r.abort()
def new(b, w, h, **k):
    c = b.new_context(viewport={'width': w, 'height': h}, **k); c.route('**/*', route); p = c.new_page(); p.on('pageerror', lambda e: problems.append(f'{w}: {e}')); p.on('response', lambda r: r.status >= 400 and r.url.startswith(BASE) and problems.append(f'{w}: {r.status} {r.url}')); return c, p
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    for w, h in ((1440, 900), (1024, 768), (768, 1024), (390, 844), (320, 640)):
        c, p = new(b, w, h); p.goto(BASE + '/mochi-stand/', wait_until='load'); p.locator('[data-first]').scroll_into_view_if_needed(); p.wait_for_timeout(900)
        ok(p.evaluate('document.querySelector("[data-first]").currentTime') > 0, f'{w}: first clip does not play')
        p.evaluate('async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,90))}scrollTo(0,0)}'); p.wait_for_timeout(300)
        wide = p.evaluate('()=>{const W=document.documentElement.clientWidth;return[document.documentElement.scrollWidth-W,[...document.querySelectorAll(".rl p,.rl h1,.rl h2,.rl h3,.rl button,.rl input,.rl li,.rl video")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.left>-900&&(r.left<-1||r.right>W+1)}).map(e=>e.className||e.tagName+e.textContent.slice(0,20))]}'); ok(wide[0] <= 0 and not wide[1], f'{w}: overflow {wide}')
        if SHOTS and w in (1440, 390): SHOTS.mkdir(parents=True, exist_ok=True); p.screenshot(path=str(SHOTS / f'top-{w}.png')); p.screenshot(path=str(SHOTS / f'full-{w}.png'), full_page=True)
        for x in ('privacy', 'cancel'): p.goto(f'{BASE}/mochi-stand/{x}.html'); ok(p.evaluate('document.documentElement.scrollWidth<=document.documentElement.clientWidth'), f'{w}: {x} overflow')
        c.close()
    c, p = new(b, 1280, 900); p.goto(BASE + '/mochi-stand/'); s = p.locator('#reserve-form [type=submit]'); s.click(); ok(not sent and p.evaluate('document.activeElement.id') == 'r-email', 'empty form')
    p.fill('#r-email', 'hanako@example.com'); p.select_option('#r-qty', '2'); p.locator('.rl-uses label', has_text='充電スタンド').click(); p.locator('.rl-uses label', has_text='持ち運び').click(); p.check('[name=adult]'); p.check('[name=consent]')
    reply.update(status=503, body={'ok': False, 'error': 'closed'}); s.click(); p.wait_for_selector('[data-err]:not([hidden])'); ok('受付を止めています' in p.inner_text('[data-err]') and p.input_value('#r-email') == 'hanako@example.com', 'closed message')
    token = 'a' * 64; reply.update(status=200, body={'ok': True, 'code': 'MS-7K2M9QXA', 'cancelToken': token}); n = len(sent); p.evaluate('()=>{const f=document.querySelector("#reserve-form");f.requestSubmit();f.requestSubmit()}'); p.wait_for_selector('[data-done]:not([hidden])'); ok(len(sent) == n + 1, 'double submit')
    q = sent[-1][1]; ok(q['product'] == 'mochi-stand' and q['consentVersion'] == '2027-01-01' and q['uses'] == ['charge', 'carry'] and q['quantity'] == 2, f'payload {q}')
    ok(p.inner_text('[data-code]') == 'MS-7K2M9QXA' and '/mochi-stand/cancel.html#t=' in p.get_attribute('[data-cancel]', 'href'), 'result')
    leak = p.evaluate('JSON.stringify([location.href,{...localStorage},(window.dataLayer||[]).map(a=>[...a])])'); ok('hanako' not in leak and token not in leak and 'MS-7K' not in leak and 'mochi_stand_reserve_complete' in leak, 'leak ' + leak)
    p.goto(f'{BASE}/mochi-stand/cancel.html#t={token}'); p.wait_for_timeout(200); ok('#' not in p.url, 'token stays'); reply.update(status=200, body={'ok': True}); p.click('[data-cancel-go]'); p.wait_for_function('document.querySelector("[data-cancel-say]").textContent.includes("残っていません")'); ok(sent[-1] == ('cancel', {'token': token}), 'cancel'); c.close()
    c, p = new(b, 390, 844, reduced_motion='reduce'); p.goto(BASE + '/mochi-stand/'); p.wait_for_timeout(500); ok(p.evaluate('[...document.querySelectorAll("video")].every(v=>v.paused&&v.controls)'), 'reduced motion plays'); c.close()
    c, p = new(b, 390, 844, java_script_enabled=False); p.goto(BASE + '/mochi-stand/'); ok('お問い合わせ・サポートのページ' in p.inner_text('main'), 'no JS'); c.close(); b.close()
srv.shutdown(); print('\n'.join(['FAIL'] + problems) if problems else f'PASS ({len(sent)} stand-in requests)'); sys.exit(bool(problems))
