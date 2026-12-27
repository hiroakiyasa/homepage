"""Browser checks for /camping.html (local files only; outside traffic is blocked). About three minutes; needs a GPU for the real 3D.

  python3.13 scripts/camping/validate.py [--og]     --og also redraws assets/camping-motion/og.jpg

BASE is the page as it was before the story was added. Everything a reader could do there must still be there.
"""
import hashlib, http.server, json, re, subprocess, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]; BASE = '8f7e1032'
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label); print('NG', label, flush=True)


# ---- 1. inventory: nothing from the old page is missing
GONE = {'ONE VAN. A WORLD OF POSSIBILITIES.', '空と海のあいだに、', 'もうひとつの、わが家。', '扉を開けば、木のぬくもり。', '自分たちでつくる、自由な車旅。', ' class="primary" data-go="enter"', ' class="text-button" data-play="tour"', 'ドアを開けて、乗り込む', 'この内装のツアーを楽しむ', '制作ガイド'}  # the second title page, taken away at the owner's request
strip = lambda s: re.sub(r'(<script\b[^>]*>).*?(</script>)', r'\1\2', s, flags=re.S)
old_raw = subprocess.run(['git', 'show', f'{BASE}:camping.html'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.replace('threads.com/@shevchenkofun', 'threads.com/@trailfusionai').replace('海へ連れ出す、わが家。', '私のハイエース。'); new_raw = (ROOT / 'camping.html').read_text()
old, new = strip(old_raw), strip(new_raw); items = 0
for what, pattern in (('link', r'<a\b[^>]*href="([^"]+)"'), ('id', r'\bid="([^"]+)"'), ('button', r'<button\b([^>]*)>'), ('select option', r'(<option[^>]*>[^<]*)'), ('meta', r'(<meta\b[^>]*>)'), ('head link', r'(<link\b[^>]*>)'), ('image', r'<img\b[^>]*src="([^"]+)"')):
    for item in sorted(set(re.findall(pattern, old))):
        if re.search(r'"(?:og:(?:image|title|description)|description)"', item): continue  # rewritten on purpose (scripts/seo/pages.py)
        if 'camping-guide.html' in item or item in GONE: continue  # the old guide became the installation chapters on 2026-12-27
        items += 1; check(item in new, f'missing {what}: {item[:120]}')
words = lambda s: {t.strip() for t in re.split(r'<[^>]+>', re.sub(r'<style.*?</style>', '', s, flags=re.S)) if len(t.strip()) > 1}
for text in sorted(words(old[old.index('<body'):]) - GONE): items += 1; check(text in new, f'missing text: {text[:60]}')
code = lambda s: {k: re.search(rf'<script id="{k}"[^>]*>(.*?)</script>', s, re.S)[1] for k in ('hiace-launch', 'hiace-model', 'hiace-worker', 'hiace-app')}
# The model was rebuilt from the owner's drawing and footage on 2026-12-27, so the scripts are locked by hash; their steps, rooms and headlines must stay.
lock = json.loads((ROOT / 'scripts/camping/studio.sha256.json').read_text()); check({k: hashlib.sha256(v.encode()).hexdigest() for k, v in code(new_raw).items()} == lock, 'the four studio scripts match studio.sha256.json')
def told(s):
    m = code(s)['hiace-model']; steps = json.JSONDecoder().raw_decode(m[m.index('const BUILD_STEPS=') + 18:])[0]
    return [{k: x[k] for k in ('id', 'title', 'headline', 'description', 'risk', 'sources')} for x in steps], re.search(r'const LAYOUTS=\[\n(.*?)\n\];', m, re.S)[1]
check(told(old_raw) == told(new_raw), 'the 23 steps and the seven rooms are the same')
check(not any(t in new_raw for t in ('空と海のあいだに', 'camping-guide')), 'the second title page and the old guide are gone')
sys.path.insert(0, str(Path(__file__).parent)); import install
for g in install.GUIDES:
    check(f'id="{g["id"]}"' in new and all(st[0] in new for st in g['steps']), f'guide {g["id"]}')
    for i, st in enumerate(g['steps'], 1): check(all((ROOT / install.A[1:] / n).exists() for n in [f'{g["pic"]}-{i}.webp'] + ([f'photo-{st[2]}.webp'] if st[2] else [])), f'pictures of {g["id"]} {i}')
used = set(re.findall(r'/install/([\w-]+\.webp)', new)); have = {f.name for f in (ROOT / install.A[1:]).glob('*.webp')}; check(used == have, f'unused or missing pictures {used ^ have}')
print('inventory', items, 'items', flush=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith('/__old.html'):
            body = old_raw.encode(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
        else: super().do_GET()


class Server(http.server.ThreadingHTTPServer): request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/camping.html'
AT = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*Math.max(0,r.height-innerHeight+76),behavior:'instant'})}"
RUNNING = "document.getAnimations().filter(a=>a.playState==='running'&&a.effect.target&&a.effect.target.closest('.ca,.ca-motion,.ca-float')).length"
READY = "document.querySelector('#hiace-atelier').dataset.ready==='true'"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'])

    def opened(w, h, path='', init='', **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', **kw)
        ctx.route('**/*', lambda r: r.continue_() if any(k in r.request.url for k in ('127.0.0.1', 'fonts.g', 'blob:')) else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        if init: page.add_init_script(init)
        page.goto(URL + path if not path.startswith('/') else URL.replace('/camping.html', path), wait_until='load'); page.wait_for_timeout(400); return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h); p.wait_for_function(READY, timeout=60000)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.7){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,70))}}")
        p.evaluate("[...document.images].forEach(i=>i.loading='eager')"); p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          unseen:document.querySelectorAll('[data-rise]:not(.in)').length,small:[...document.querySelectorAll('.ca button,.ca a:not(p a,li a[href^="#reg"]),.ca-motion')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.className||e.textContent)})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'unseen': 0, 'small': []} and not p.js, f'{w}x{h} {s} {p.js}')
        for sel, at in (('.ca-build', .0), ('.ca-build', .5), ('.ca-build', .99), ('.ca-dive', .3), ('.ca-dive', .99)):
            p.evaluate(AT, [sel, at]); p.wait_for_timeout(1100)
            out = p.evaluate("""s=>{const pin=document.querySelector(s+' .ca-pin').getBoundingClientRect();return [...document.querySelectorAll(s+' .ca-lead:not(.off) h1,'+s+' .ca-lead:not(.off) .ca-btn,'+s+' .ca-steps .on,'+s+' .ca-prints .on,'+s+' .ca-case,'+s+' .ca-dive-text')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.top<pin.top-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+6)}).map(e=>e.className||e.tagName)}""", sel)
            check(not out, f'{w}x{h} {sel} {at} cut off: {out}')
            hit = p.evaluate("""s=>{const q=x=>{const e=document.querySelector(s+' '+x);return e&&e.getBoundingClientRect()},a=q('.ca-steps .on')||q('.ca-lead:not(.off)'),bad=[];for(const k of ['.ca-case','.ca-prints .on']){const b=q(k);if(a&&b&&a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom)bad.push(k)}return bad}""", sel)
            check(not hit, f'{w}x{h} {sel} {at} text overlaps {hit}')
        p.context.close()

    # ---- 2. the story
    p = opened(1280, 800); p.wait_for_function("document.querySelector('[data-now]').textContent==='完'", timeout=60000); check(True, 'the tape is pulled out once by itself'); p.wait_for_timeout(3800)
    check(p.locator('[data-now]').inner_text() == '00' and p.locator('.ca-lead').is_visible(), 'and snaps back to the empty van')
    pull = p.locator('[data-pull]')
    for n in (1, 9, 14, 22, 23):
        pull.evaluate("(e,n)=>{e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}))}", n); p.wait_for_timeout(1300)
        check(p.locator('.ca-steps li.on').get_attribute('data-n') == str(n) and p.locator('.ca-steps li.on').count() == 1, f'the tape goes to step {n}')
    pull.focus(); pull.press('Home'); p.wait_for_timeout(1300); check(p.locator('.ca-steps li.on').get_attribute('data-n') == '0' or p.locator('.ca-lead').is_visible(), 'Home key'); pull.press('ArrowRight'); p.wait_for_timeout(900); check(p.locator('.ca-steps li.on').get_attribute('data-n') == '1', 'arrow key')
    for at, n in ((.1, 0), (.45, 1), (.7, 2), (.99, 3)):
        p.evaluate(AT, ['.ca-dive', at]); p.wait_for_timeout(900); check(p.evaluate("[...document.querySelectorAll('.ca-dive-text li')].findIndex(e=>e.classList.contains('on'))") == n, f'dive beat {n}')
    check(p.evaluate("getComputedStyle(document.querySelector('.ca-real')).clipPath").startswith('inset(0px 0%') or 'inset(0px' in p.evaluate("getComputedStyle(document.querySelector('.ca-real')).clipPath"), 'the photograph is uncovered')
    p.evaluate(AT, ['.ca-power', 0]); p.wait_for_timeout(500)
    for b in p.locator('[data-load]').all(): b.click()
    p.wait_for_timeout(700); check(p.locator('[data-wh]').inner_text() == '2,054' and p.locator('[data-ah]').inner_text() == '223', 'six loads = 2,054Wh / 223Ah'); p.locator('[data-load]').nth(2).click(); p.wait_for_timeout(700); check(p.locator('[data-wh]').inner_text() == '1,334', 'without the fridge = 1,334Wh')
    for way, dim in (('out', None), ('batt', '.chg'), ('both', None)):
        p.locator(f'[data-way={way}]').click(); p.wait_for_timeout(200); check(p.locator('[data-flow]').get_attribute('data-flow') == way and p.locator(f'[data-say-way={way}]').is_visible() and p.locator('[data-say-way]:visible').count() == 1 and p.locator('[data-way][aria-pressed=true]').count() == 1, f'electricity {way}')
        if dim: check(p.evaluate("s=>getComputedStyle(document.querySelector('.ca-flow-map '+s)).opacity", dim) == '0.35', f'{way} dims {dim}')
    for plug in ('inv', 'grid'):
        p.locator(f'[data-plug={plug}]').click(); p.wait_for_timeout(200); check(p.locator('[data-flow]').get_attribute('data-socket') == plug and p.locator('[data-flow]').get_attribute('data-flow') == 'both' and p.locator('[data-say-plug]:visible').count() == 1 and p.evaluate("()=>['inv','grid'].map(k=>getComputedStyle(document.querySelector('.ca-flow-map .f.'+k)).opacity).join()") == ('1,0' if plug == 'inv' else '0,1'), f'outlets from {plug}')
    for b in p.locator('[data-gear]').all(): b.click()
    check(p.locator('.ca-form li.on').count() == 4 and '4つ' in p.locator('[data-found]').inner_text(), 'four pieces of equipment'); p.locator('[data-gear]').first.click(); check(p.locator('.ca-form li.on').count() == 3, 'and undo')
    for room in ('solo', 'nomad', 'couple', 'family', 'group', 'sports', 'owner'):
        p.locator(f'[data-room={room}]').click(); check(p.locator('.ca-top img.on').get_attribute('data-of') == room and p.locator('.ca-room-text .on').get_attribute('data-of') == room, f'room {room}')
    p.locator('[data-night]').click(); check(p.locator('.ca-top img.on').get_attribute('data-time') == 'night', 'night'); p.locator('[data-night]').click()
    for i in range(p.locator('.ca [data-video]').count()):
        b = p.locator('.ca [data-video]').nth(i)
        want = b.get_attribute('data-video'); b.click(); check(want in (p.locator('[data-frame] iframe').get_attribute('src') or '') and p.locator('[data-player]').is_visible(), f'video {want}'); p.locator('[data-shut]').click(); check(p.locator('[data-frame] iframe').count() == 0, 'closing stops it')

    # ---- 3. every way into the studio, then every control of the studio, compared with the old page
    STATE = "(()=>{const s=hiaceAtelier.snapshot();return {mode:s.mode,step:s.step,layout:s.layout,view:s.view,walk:s.walkMode,zone:s.zone,desired:Object.fromEntries(Object.entries(s.desired).map(([k,v])=>[k,+v.toFixed(2)]))}})()"
    p.wait_for_function(READY, timeout=60000)
    p.locator('#electrical > .ca-more [data-step]').click(); p.wait_for_timeout(1500); s = p.evaluate(STATE); check((s['mode'], s['step']) == ('build', 14), 'from the story to step 14 in 3D')
    p.evaluate(AT, ['.ca-plans', .3]); p.locator('[data-room=nomad]').click(); p.locator('.ca-room-text .on [data-board]').click(); p.wait_for_timeout(3200); s = p.evaluate(STATE); check((s['layout'], s['view']) == ('nomad', 'enter') and abs(p.evaluate("document.querySelector('#hiace-atelier').getBoundingClientRect().top") - 76) < 4, f'board the chosen room {s}')
    check(p.locator('.ca-wipe').count() == 0 and not p.js, f'the door is gone {p.js}'); p.context.close()
    p = opened(1280, 800); p.locator('.ca-lead [data-enter]').click(); p.wait_for_timeout(700); check(abs(p.evaluate("document.querySelector('#hiace-atelier').getBoundingClientRect().top") - 76) < 4, 'one press from the first screen to the studio')
    p.wait_for_function(READY, timeout=60000); p.wait_for_timeout(2500); check(p.evaluate("hiaceAtelier.snapshot().desired.slide") == 1, 'the sliding door opens for a first visitor'); p.context.close()

    def drive(path):
        q = opened(1280, 800, path, init="localStorage.setItem('tf-motion','off')"); q.wait_for_function(READY, timeout=60000); log = []
        q.evaluate("document.querySelector('#hiace-atelier').scrollIntoView({behavior:'instant'})")
        def do(name, script): q.evaluate(script); q.wait_for_timeout(60); log.append((name, q.evaluate(STATE)))
        click = lambda sel: f"document.querySelector('#hiace-atelier {sel}').click()"
        for room in ('owner', 'solo', 'nomad', 'couple', 'family', 'group', 'sports', 'owner'):
            do(f'layout {room}', click(f'.choice-scroll [data-layout={room}]')); q.wait_for_function(f"hiaceAtelier.snapshot().layout==='{room}'&&hiaceAtelier.snapshot().view==='plan'")
            for go in q.evaluate("[...document.querySelectorAll('#scene-picker [data-go]')].map(b=>b.dataset.go)"):
                do(f'{room} {go}', click(f'#scene-picker [data-go={go}]'))
                for m in q.evaluate("[...document.querySelectorAll('.mechanism-dock [data-mechanism],.control-grid [data-mechanism],.interior-spot[data-mechanism]')].map(b=>b.dataset.mechanism)"): do(f'{room} {go} {m}', click(f'[data-mechanism={m}]'))
        for v in q.evaluate("[...document.querySelectorAll('#more-camera option')].map(o=>o.value).filter(Boolean)"): do(f'camera {v}', f"(()=>{{const s=document.querySelector('#more-camera');s.value='{v}';s.dispatchEvent(new Event('change',{{bubbles:true}}))}})()")
        do('build', click('.mode-switch [data-mode=build]'))
        for n in range(23): do(f'step {n}', f"(()=>{{const s=document.querySelector('#stage-select');s.value='{n}';s.dispatchEvent(new Event('change',{{bubbles:true}}))}})()")
        for a in ('prev', 'next', 'replay', 'play', 'play'): do(a, click(f'.build-selector [data-play={a}]'))
        do('explore', click('.mode-switch [data-mode=explore]'))
        for a in ('home', 'spin', 'spin', 'walk', 'walk', 'expand', 'expand'): do(a, click(f'.canvas-tools [data-play={a}]'))
        for name, sel in (('tour', '[data-play=tour]'), ('enter', '.hotspots [data-go=enter]' if path == '' else '.hero-copy [data-go=enter]'), ('hot slide', '[data-hotspot=slide]'), ('hot rear', '[data-hotspot=rear]')): do('home', click('.canvas-tools [data-play=home]')); do(name, click(sel))
        details = []
        for key in ('scene', 'power', 'registration', 'media', 'foundation', 'furniture', 'climate', 'budget'):
            q.evaluate(f"""(()=>{{const b=document.querySelector('.summary-navigation [data-summary={key}]');if(b)b.click();else{{const s=document.querySelector('#more-summary');s.value='{key}';s.dispatchEvent(new Event('change',{{bubbles:true}}))}}}})()"""); details.append(q.evaluate("document.querySelector('#detail').textContent+document.querySelectorAll('#detail a,#detail button,#detail img').length"))
        q.evaluate("document.querySelector('.help-button').click()"); details.append(q.evaluate("document.querySelector('#help-dialog').open")); errors = q.js; q.context.close(); return log, details, errors
    was, is_ = drive('/__old.html'), drive('')
    ADDED = {'hood', 'jack'}; extra = lambda name: name.split()[-1] in ADDED or name in ('camera engine', 'camera underfloor')  # the only two mechanisms and two cameras added since BASE
    plus = {name: s for name, s in is_[0] if extra(name)}; bare = lambda log: [(name, {**s, 'desired': {k: v for k, v in s['desired'].items() if k not in ADDED}}) for name, s in log if not extra(name)]
    check(plus['camera engine']['desired']['hood'] == 1 and plus['camera underfloor']['desired']['jack'] == 1, 'the seat tips up and the van is raised'); check(dict(is_[0])['home']['desired']['hood'] == 0 == dict(is_[0])['home']['desired']['jack'], 'and both come back')
    was, is_ = (bare(was[0]), *was[1:]), (bare(is_[0]), *is_[1:])
    same = sum(a == b for a, b in zip(was[0], is_[0])); print('studio operations', len(was[0]), 'same', same, flush=True)
    check(len(was[0]) == len(is_[0]) and same == len(was[0]), f'studio operations differ: {[a[0] for a, b in zip(was[0], is_[0]) if a != b][:6]}'); check(was[1] == is_[1], 'the eight explanations and the guide are the same'); check(not is_[2], str(is_[2]))

    # walking, turning, zooming, small screens, light quality, no WebGL
    p = opened(1280, 800, '#hiace-atelier'); p.wait_for_function(READY, timeout=60000); p.wait_for_timeout(500); cam = lambda: p.evaluate('JSON.stringify(hiaceAtelier.snapshot().camera)')
    p.evaluate("hiaceAtelier.go('enter')"); p.wait_for_timeout(6200); p.locator('.walk-toggle').click(); a = cam(); p.keyboard.down('w'); p.wait_for_timeout(700); p.keyboard.up('w'); check(cam() != a, 'W walks forward')
    b = p.locator('.ha-canvas').bounding_box(); x, y = b['x'] + b['width'] * .5, b['y'] + b['height'] * .45; a = cam(); p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 160, y, steps=8); p.mouse.up(); check(cam() != a, 'dragging looks around'); a = cam(); p.mouse.wheel(0, -240); p.wait_for_timeout(300); check(cam() != a, 'the wheel zooms after a click'); check(not p.js, str(p.js)); p.context.close()
    p = opened(1280, 800, '?quality=light#hiace-atelier'); p.wait_for_function(READY, timeout=60000); check(p.evaluate('hiaceAtelier.snapshot().quality') == 'light', 'light quality by address'); p.context.close()
    p = opened(1280, 800, init="localStorage.setItem('hiace-render-quality','light')"); p.wait_for_function(READY, timeout=60000); check(p.evaluate('hiaceAtelier.snapshot().quality') == 'light', 'the saved quality is still read'); p.context.close()
    p = opened(1280, 800, init='window.__HIACE_TEST_NO_WEBGL__=true'); p.wait_for_timeout(2500); check(p.locator('.launch-screen').get_attribute('data-state') == 'error' and p.locator('.ca-lead h1').is_visible() and p.locator('#detail-panel').text_content() != '', 'without WebGL the story and the explanations remain'); pull = p.locator('[data-pull]'); pull.evaluate("e=>{e.value=9;e.dispatchEvent(new Event('input',{bubbles:true}))}"); p.wait_for_timeout(1400); check(p.locator('.ca-steps li.on').get_attribute('data-n') == '9', 'and the tape works'); p.context.close()
    p = opened(1280, 800, init="const f=fetch;window.fetch=(u,...a)=>String(u).includes('.film')?Promise.reject(new Error('offline')):f(u,...a)"); p.wait_for_timeout(1500); check(p.locator('.ca-empty').is_visible() and not p.js, f'films missing: the first photo stays {p.js}'); p.context.close()
    for anchor in ('hiace-atelier', 'install', 'electrical', 'registration', 'foundation', 'furniture', 'ff-heater', 'roof-ac', 'costs', 'layouts', 'why', 'base-car', 'interior', 'galley', 'bed', 'light', 'registration-range'):
        p = opened(1280, 800, f'#{anchor}'); p.wait_for_timeout(700); y = p.evaluate("i=>document.getElementById(i).getBoundingClientRect().top", anchor); check(-60 < y < 420, f'#{anchor} lands at {y}'); p.context.close()

    for tail, want in (('', '#install'), ('#ff-heater', '#ff-heater'), ('#roadmap', '#ca-h1')):
        p = opened(1280, 800, f'/camping-guide.html{tail}'); p.wait_for_timeout(900); check(p.url.endswith(f'/camping.html{want}'), f'old guide{tail} goes to {p.url}'); p.context.close()

    # ---- 4. motion switch, reduced motion, no JavaScript
    p = opened(1280, 800); p.evaluate(AT, ['.ca-plans', .1]); p.wait_for_timeout(900); p.locator('[data-motion]').click(); p.wait_for_timeout(900); check(p.evaluate(RUNNING) == 0 and abs(p.evaluate("document.querySelector('.ca-plans').getBoundingClientRect().top")) < 900, 'the switch stops everything and keeps the place'); p.reload(); p.wait_for_timeout(900)
    check(p.evaluate(RUNNING) == 0 and p.evaluate("!document.documentElement.classList.contains('mo')"), 'stopped motion is remembered'); p.locator('[data-motion]').click(); check(p.evaluate("document.documentElement.classList.contains('ca-on')"), 'motion restarts'); check(not p.js, str(p.js)); p.context.close()
    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False})):
        for w in (390, 1280):
            p = opened(w, 844, **kw); hidden = [e.inner_text() for e in p.locator('.ca h1, .ca h2, .ca .ca-steps h3, .ca .ca-prints figure, .ca .ca-dive-text li').all() if not e.is_visible()]
            check(not hidden, f'{name} {w}: hidden {hidden[:4]}'); check(p.locator('.ca-steps li').count() == 24, 'all steps')
            if 'reduced' in name: p.wait_for_timeout(600); check(p.evaluate(RUNNING) == 0 and p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: still')
            p.context.close()

    if '--og' in sys.argv:
        p = opened(1200, 706); p.add_style_tag(content='.br-header,.tf-local-links{visibility:hidden}.ca-motion,.ca-float,.ca-tape,.ca-go{display:none!important}.ca-on .ca-van{top:50%!important}'); p.wait_for_timeout(9000)
        p.screenshot(path=str(ROOT / 'assets/camping-motion/og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 76, 'width': 1200, 'height': 630})
    browser.close()
print(passed, 'passed', len(failed), 'failed'); sys.exit(bool(failed))
