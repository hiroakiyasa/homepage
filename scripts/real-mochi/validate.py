"""Checks for /real-mochi/ with system Chrome. External traffic is blocked and the reservation server is a stand-in.

  python3.13 scripts/real-mochi/validate.py [--shots DIR] [--og]      --og redraws assets/real-mochi/og.jpg (web fonts allowed)
"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = Path(sys.argv[sys.argv.index('--shots') + 1]) if '--shots' in sys.argv else None
API = 'https://reserve.trailfusionai.com/v1/'


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}'
problems, sent = [], []
reply = {}


def ok(cond, text):
    if not cond: problems.append(text)


def route(r):
    u = r.request.url
    if u.startswith(BASE): return r.continue_()
    if u.startswith(API):
        cors = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type'}
        if r.request.method == 'OPTIONS': return r.fulfill(status=204, headers=cors)
        sent.append((u[len(API):], json.loads(r.request.post_data)))
        if reply.get('drop'): return r.abort('internetdisconnected')
        return r.fulfill(status=reply['status'], headers=cors, content_type='application/json', body=json.dumps(reply['body']))
    if '--og' in sys.argv and 'fonts.g' in u: return r.continue_()
    return r.abort()


def watch(p, name):
    p.on('pageerror', lambda e: problems.append(f'{name}: {e}'))
    p.on('response', lambda r: r.status >= 400 and r.url.startswith(BASE) and problems.append(f'{name}: {r.status} {r.url}'))


def new(b, w, h, **k):
    c = b.new_context(viewport={'width': w, 'height': h}, **k); c.route('**/*', route); p = c.new_page(); watch(p, f'{w}{k}'); return c, p


def scroll(p):
    p.evaluate('async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,45))}scrollTo(0,0)}'); p.wait_for_timeout(250)


def fill(p):
    p.fill('#r-email', 'hanako@example.com'); p.select_option('#r-qty', '2'); p.locator('.rl-uses label', has_text='勉強').click(); p.locator('.rl-uses label', has_text='話し相手').click()
    p.fill('#r-note', 'たのしみです'); p.check('[name=adult]'); p.check('[name=consent]')


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    if '--og' in sys.argv:
        c, p = new(b, 1200, 760); p.goto(BASE + '/real-mochi/', wait_until='load'); p.evaluate('document.fonts.ready')
        p.add_style_tag(content='.br-header,.rl-motion,.rl-crumbs,.rl-actions,.rl-fine,.rl-hero .rl-note{display:none!important}.rl-hero{height:630px;padding:20px 0!important}.rl-hero .rl-wrap{width:1060px}.rl h1{font-size:66px!important}.rl-lead{font-size:20px!important}')
        p.wait_for_timeout(900); p.screenshot(path=str(ROOT / 'assets/real-mochi/og.jpg'), type='jpeg', quality=88, clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630}); c.close()
    for w, h in ((1440, 900), (1024, 768), (768, 1024), (390, 844), (320, 640)):
        c, p = new(b, w, h); size = [0]
        p.on('response', lambda r: size.__setitem__(0, size[0] + int(r.headers.get('content-length', 0))) if r.request.resource_type == 'image' and r.url.startswith(BASE) else None)
        p.goto(BASE + '/real-mochi/', wait_until='load'); p.wait_for_timeout(500)
        ok(size[0] < 500_000, f'{w}: first screen images {size[0] // 1024} KB'); print(w, 'first images', size[0] // 1024, 'KB')
        scroll(p)
        wide = p.evaluate('()=>{const W=document.documentElement.clientWidth;return[document.documentElement.scrollWidth-W,[...document.querySelectorAll(".rl p,.rl h1,.rl h2,.rl h3,.rl button,.rl input,.rl table,.rl li")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.left>-900&&(r.left<-1||r.right>W+1)}).map(e=>e.className||e.tagName+e.textContent.slice(0,20))]}')
        ok(wide[0] <= 0 and not wide[1], f'{w}: overflow {wide}')
        bad = p.evaluate('()=>[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.src.startsWith(location.origin)).map(i=>i.src)'); ok(not bad, f'{w}: broken {bad}')
        for page in ('privacy', 'cancel'):
            q = c.new_page(); watch(q, page); q.goto(f'{BASE}/real-mochi/{page}.html'); ok(q.evaluate('document.documentElement.scrollWidth<=document.documentElement.clientWidth'), f'{w}: {page} overflow'); q.close()
        if SHOTS and w in (1440, 390):
            SHOTS.mkdir(parents=True, exist_ok=True); p.evaluate('document.documentElement.classList.remove("mo");dispatchEvent(new Event("scroll"))'); p.wait_for_timeout(300); p.screenshot(path=str(SHOTS / f'full-{w}.png'), full_page=True)
        c.close()
    # play, camera, quiz
    c, p = new(b, 1280, 900); p.goto(BASE + '/real-mochi/'); p.locator('[data-stage]').scroll_into_view_if_needed(); p.wait_for_timeout(700)
    ok(p.locator('.rl-faces button').count() == 19, '19 faces')
    for k in ('wave', 'banzai', 'left', 'lift'):
        p.click(f'[data-move={k}]'); p.wait_for_timeout(650); ok(p.locator('[data-stage] canvas').is_visible(), k + ' does not draw')
        if SHOTS: p.locator('.rl-play-grid').screenshot(path=str(SHOTS / f'play-{k}.png'))
    p.click('[data-face=love]'); ok(p.get_attribute('[data-face=love]', 'aria-pressed') == 'true', 'face button')
    p.click('.rl-ans [data-a="8"]'); ok('おしい' in p.inner_text('[data-quiz-re]'), 'quiz wrong'); p.click('.rl-ans [data-a="6"]'); ok('せいかい' in p.inner_text('[data-quiz-re]'), 'quiz right')
    p.evaluate('scrollTo(0,document.body.scrollHeight)'); p.wait_for_timeout(500)
    ok(p.evaluate('document.getAnimations().filter(a=>a.playState==="running"&&a.effect.getTiming().iterations===Infinity&&a.effect.target&&a.effect.target.closest(".rl")).every(a=>{const r=a.effect.target.getBoundingClientRect();return r.bottom>-120&&r.top<innerHeight+120})'), 'animation runs off screen')
    # the form (the top page links to /real-mochi/#reserve)
    ok(p.locator('section#reserve #reserve-form').count() == 1, 'section id must stay "reserve"')
    form = p.locator('#reserve-form'); form.scroll_into_view_if_needed(); submit = p.locator('#reserve-form [type=submit]')
    submit.click(); ok(not sent and p.evaluate('document.activeElement.id') == 'r-email', 'empty form must stop at the address')
    fill(p); p.fill('#r-email', 'hanako@example'); submit.click(); ok(not sent and p.locator('#r-email-e').is_visible(), 'bad address')
    p.fill('#r-email', 'hanako@example.com')
    for name, r, word in (('400', dict(status=400, body={'ok': False, 'error': 'invalid_email'}), None), ('429', dict(status=429, body={'ok': False, 'error': 'rate_limited'}), '時間をおいて'), ('500', dict(status=500, body={'ok': False, 'error': 'server'}), '受け付けができません'), ('closed 410', dict(status=410, body={'ok': False, 'error': 'closed'}), '受付を止めています'), ('closed 503', dict(status=503, body={'ok': False, 'error': 'closed'}), '受付を止めています'), ('drop', dict(drop=1), '通信できません')):
        reply.clear(); reply.update(r); n = len(sent); submit.click(); p.wait_for_function('!document.querySelector("#reserve-form [type=submit]").disabled')
        ok(len(sent) == n + 1, name + ' not sent once'); ok(p.input_value('#r-email') == 'hanako@example.com' and p.is_checked('[name=adult]'), name + ' lost input')
        ok(p.locator('#r-email-e').is_visible() if word is None else word in p.inner_text('[data-err]'), name + ' message')
        if word is None: p.fill('#r-email', 'hanako@example.com')
    token = 'tok_abcdEFGH-1234.5678'; reply.clear(); reply.update(status=200, body={'ok': True, 'code': 'RM-7K2M9QXA', 'cancelToken': token}); n = len(sent)
    p.evaluate('()=>{const f=document.querySelector("#reserve-form");f.requestSubmit();f.requestSubmit();f.querySelector("[type=submit]").click()}'); p.wait_for_selector('[data-done]:not([hidden])')
    ok(len(sent) == n + 1, 'double submit'); body = sent[-1][1]
    ok(set(body) == {'email', 'quantity', 'uses', 'note', 'adult', 'consent', 'consentVersion', 'website', 'elapsedMs'} and body['quantity'] == 2 and body['uses'] == ['study', 'talk'] and body['website'] == '' and body['consentVersion'] == '2026-12-23' and body['elapsedMs'] > 0, f'payload {body}')
    ok(p.inner_text('[data-code]') == 'RM-7K2M9QXA' and token in p.get_attribute('[data-cancel]', 'href'), 'result'); ok(p.evaluate('document.activeElement.hasAttribute("data-done")'), 'focus on result')
    leak = p.evaluate('JSON.stringify([location.href,{...localStorage},{...sessionStorage},(window.dataLayer||[]).map(a=>[...a])])'); ok('hanako' not in leak and token not in leak and 'RM-7K' not in leak, 'personal data leaked: ' + leak); ok('real_mochi_reserve_complete' in leak, 'no completion event')
    if SHOTS: p.locator('.rl-res-grid').screenshot(path=str(SHOTS / 'done.png'))
    # cancelling
    q = c.new_page(); watch(q, 'cancel'); n = len(sent); q.goto(f'{BASE}/real-mochi/cancel.html#t={token}'); q.wait_for_timeout(300); ok(len(sent) == n, 'cancel page sends by itself'); ok('#' not in q.url and q.evaluate('location.hash') == '', 'token stays in the address')
    reply.clear(); reply.update(drop=1); q.click('[data-cancel-go]'); q.wait_for_function('document.querySelector("[data-cancel-say]").textContent.includes("通信できません")')
    reply.clear(); reply.update(status=200, body={'ok': True}); q.click('[data-cancel-go]'); q.wait_for_function('document.querySelector("[data-cancel-say]").textContent.includes("取り消しました")'); ok(sent[-1] == ('cancel', {'token': token}), 'cancel payload')
    q.reload(); ok(q.locator('[data-cancel-none]').is_visible() and not q.locator('[data-cancel-go]').is_visible(), 'cancel without token'); c.close()
    # keyboard only, from the address to the button
    c, p = new(b, 1280, 900); p.goto(BASE + '/real-mochi/'); p.focus('#r-email'); p.keyboard.type('taro@example.com'); order = []
    for _ in range(14):
        p.keyboard.press('Tab'); e = p.evaluate('()=>{const a=document.activeElement;return a.name||a.type||a.tagName}'); order.append(e)
        if e in ('adult', 'consent'): p.keyboard.press('Space')
        if e == 'submit': break
    ok('website' not in order and order[-1] == 'submit', f'tab order {order}'); reply.clear(); reply.update(status=200, body={'ok': True, 'code': 'RM-AAAAAAAA', 'cancelToken': token}); p.keyboard.press('Enter'); p.wait_for_selector('[data-done]:not([hidden])'); ok('受け付けました' in p.inner_text('[data-done-t]') and sent[-1][1]['quantity'] == 1, 'keyboard submit'); c.close()
    # reduced motion and no JavaScript
    c, p = new(b, 390, 844, reduced_motion='reduce'); p.goto(BASE + '/real-mochi/'); scroll(p); ok(p.evaluate('document.getAnimations().filter(a=>a.effect.target&&a.effect.target.closest(".rl")).length') == 0, 'reduced motion still animates'); c.close()
    c, p = new(b, 390, 844, java_script_enabled=False); p.goto(BASE + '/real-mochi/'); t = p.inner_text('main')
    for s in ('2027年 発売予定', '19種類の表情', '構想・開発予定', '設計上の予定', 'お問い合わせ・サポートのページ', '答えは6本'): ok(s in t, 'no JS: ' + s)
    if SHOTS: p.screenshot(path=str(SHOTS / 'nojs.png'), full_page=True)
    ok(p.locator('.rl-hero-pic img').is_visible(), 'no JS hero'); c.close(); b.close()
srv.shutdown()
print('\n'.join(['FAIL'] + problems) if problems else f'PASS  ({len(sent)} stand-in requests)')
sys.exit(bool(problems))
