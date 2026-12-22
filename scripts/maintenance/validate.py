"""Browser checks for /maintenance.html (local files only; outside traffic is blocked). Two to three minutes.

  python3.13 scripts/maintenance/validate.py
"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
passed, failed = 0, []


def check(ok, label):
    global passed
    if ok: passed += 1
    else: failed.append(label); print('NG', label, flush=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size, daemon_threads = 256, True


server = Server(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT))); threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/maintenance.html'
KEY = 'trailfusion-hiace-maintenance-v1'
# Saved by the page before the 2026-12-22 redesign: one record of today's shape, one from the first version (no modelRevision).
CAR = json.dumps(['マイハイエース', '1gd', '4wd'], ensure_ascii=False, separators=(',', ':'))
REC = {'id': 'a1', 'vehicle': CAR, 'part': 'engine', 'date': '2026-10-02', 'km': 82000, 'action': '点検', 'result': '異常なし', 'note': '油量は上下限内', 'nextDate': '2027-04-01', 'nextKm': 87000, 'createdAt': '2026-10-02T01:00:00.000Z'}
SAVED = {'version': 1, 'modelRevision': 2, 'vehicle': {'name': 'マイハイエース', 'engine': '1gd', 'drive': '4wd'}, 'records': [REC, {**REC, 'id': 'a2', 'part': 'tyres', 'date': '2026-11-03', 'result': '要整備'}]}
OLD = {'version': 1, 'vehicle': {'name': '旅の車', 'engine': '1kd', 'drive': '2wd'}, 'records': [{**REC, 'vehicle': json.dumps(['旅の車', '1kd', '2wd'], ensure_ascii=False, separators=(',', ':'))}]}
STATE = 'mtScene.getState()'
GO = "([s,f])=>{const r=document.querySelector(s).getBoundingClientRect();scrollTo({top:scrollY+r.top-76+f*r.height,behavior:'instant'})}"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=metal'])

    def opened(w, h, saved=None, no3d=False, **kw):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', accept_downloads=True, **kw)
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.js = []; page.on('pageerror', lambda e: page.js.append(str(e)))
        if saved: page.add_init_script(f"if(!localStorage.getItem('{KEY}'))localStorage.setItem('{KEY}',{json.dumps(json.dumps(saved, ensure_ascii=False))})")
        if no3d: page.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null")
        page.goto(URL, wait_until='load')
        if kw.get('java_script_enabled', True): page.wait_for_function('document.documentElement.dataset.sceneReady', timeout=60000)
        page.wait_for_timeout(600)
        return page

    for w, h in ((320, 640), (375, 667), (430, 932), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
        p = opened(w, h)
        p.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*.8){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,40))}}")
        s = p.evaluate("""()=>({over:document.documentElement.scrollWidth-innerWidth,h1:document.querySelectorAll('h1').length,bad:[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.src.includes('127.0.0.1')).map(i=>i.src),
          small:[...document.querySelectorAll('.mt button:not(.hotspot),.mt a,.mt input,.mt select,.mt summary,.tf-local-links a')].filter(e=>e.offsetParent&&!e.closest('p')&&e.getBoundingClientRect().height<43).map(e=>e.id||e.className||e.textContent.slice(0,20)),
          tiny:[...document.querySelectorAll('.mt p,.mt small,.mt li,.mt span,.mt b,.mt strong,.mt dt')].filter(e=>e.offsetParent&&e.textContent.trim()&&!e.closest('.mt-still-btn')&&parseFloat(getComputedStyle(e).fontSize)<11).length})""")
        check(s == {'over': 0, 'h1': 1, 'bad': [], 'small': [], 'tiny': 0} and not p.js, f'{w}x{h} {s} {p.js}')
        # Every card can be read in full, and the title is inside the first screen.
        cut = p.evaluate("()=>[...document.querySelectorAll('.mt-card,.part-detail,.catalog-card,.mt-fields label')].filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.right>innerWidth+1||[...e.querySelectorAll('*')].some(c=>c.getBoundingClientRect().right>r.right+2)}).map(e=>e.className)")
        check(not cut, f'{w}x{h} cut off {cut}')
        p.evaluate("scrollTo({top:0,behavior:'instant'})"); p.wait_for_timeout(200)
        check(p.evaluate("document.querySelector('h1').getBoundingClientRect().bottom<innerHeight&&document.querySelector('#start-explore').getBoundingClientRect().bottom<innerHeight+2"), f'{w}x{h} first screen')
        p.context.close()

    p = opened(1440, 900, saved=SAVED); st = lambda: p.evaluate(STATE)
    # --- what was on the page before is still here ---
    ids = 'explore studio vehicle hotspots loading fallback retry all-pins power-flow motion-toggle engine-cutaway motion-speed motion-speed-label preview preview-title preview-text preview-guide scene-stepper scene-step-label rotate reset-view fullscreen vehicle-title vehicle-name engine-type drive-type apply-vehicle learn catalog catalog-grid guide part-search categories result-count part-list part-detail journal export-records record-form record-part record-date record-km record-action record-result record-note record-next-date record-next-km save-status record-history sources source-list announcement record-count view-label start-explore'.split()
    check(not (lost := p.evaluate("ids=>ids.filter(i=>!document.getElementById(i))", ids)), f'ids kept: {lost}')
    n = p.evaluate("()=>({views:document.querySelectorAll('.mt-views [data-view]').length,lessons:document.querySelectorAll('[data-lesson]').length,expert:document.querySelectorAll('.lesson-card details').length,catalog:document.querySelectorAll('.catalog-card').length,sources:document.querySelectorAll('#source-list a').length,cats:document.querySelectorAll('[data-category]').length,parts:document.querySelectorAll('[data-part]').length})")
    check(n == {'views': 5, 'lessons': 6, 'expert': 6, 'catalog': 33, 'sources': 17, 'cats': 7, 'parts': 54}, f'counts {n}')
    text = p.evaluate("document.querySelector('.mt').textContent")
    for need in ('モノコック構造', '注文用の完全な品番ではありません', '法定の点検整備記録簿の代替ではありません', '締付トルク、油量、学習値、交換周期は指定していません', '実車の点検は停止して実施', '全仕様の寸法・配置を保証するものではありません', '17565Aは防振吊りゴム', '保存済みの整備記録は元の車両名・仕様のまま保持', '周期を流用せず'):
        check(need in text, 'text kept: ' + need)
    # --- saved data ---
    check(p.locator('#record-count').inner_text() == '2' and p.locator('.record-entry').count() == 2 and '82,000 km' in p.locator('#record-history').inner_text(), 'saved records are read')
    check(p.evaluate(f"localStorage.getItem('{KEY}')") == json.dumps(SAVED, ensure_ascii=False), 'reading does not rewrite the saved data')
    # --- the walk ---
    p.mouse.move(900, 500); p.wait_for_timeout(700); s = st(); check(s['look']['lens'] > .9 and s['look']['scan'] > 2.9, 'first screen: drawing with a lens')
    p.locator('#start-explore').click(); p.wait_for_timeout(2600); s = st(); check(s['tour'] and s['look']['open'] > .9 and s['look']['scan'] < -2.9, f'the button opens the seats {s["look"]}')
    p.evaluate(GO, ['#a-crank', .3]); p.wait_for_timeout(1300); s = st(); check(s['internal'] and s['running'], 'engine inside')
    a = st()['phase']; p.wait_for_timeout(500); check(st()['phase'] > a, 'the engine turns')
    r = p.locator('[data-turn]'); r.focus(); r.press('Home'); p.wait_for_timeout(200); check(p.locator('[data-stroke]').inner_text() == '吸気', 'crank at 0'); r.press('End'); p.wait_for_timeout(200)
    r.evaluate("e=>{e.value=400;e.dispatchEvent(new Event('input',{bubbles:true}))}"); p.wait_for_timeout(250); check([p.locator(f'[data-{k}]').inner_text() for k in ('crank', 'cam', 'stroke')] == ['400°', '200°', '膨張'], 'crank by hand')
    p.locator('[data-auto]').click(); a = st()['phase']; p.wait_for_timeout(500); check(st()['phase'] != a, 'and back to automatic')
    p.evaluate(GO, ['#a-transfer', .3]); p.wait_for_timeout(1000); check(st()['look']['power'] > .9, 'power flows'); p.locator('[data-drive="2"]').click(); check('後ろの2輪' in p.locator('[data-drive-text]').inner_text(), '2WD'); p.locator('[data-drive="4"]').click()
    p.evaluate(GO, ['#a-front-suspension', .3]); p.wait_for_timeout(1000); p.locator('[data-steer]').evaluate("e=>{e.value=-100;e.dispatchEvent(new Event('input',{bubbles:true}))}"); p.locator('[data-pedal]').click(); p.wait_for_timeout(1400); s = st(); check(s['steer'] > .4 and s['heat'] > .2 and s['drive'] < .2, f'steer and brake {s["steer"]} {s["heat"]} {s["drive"]}')
    p.evaluate(GO, ['#a-oil-pump', .3]); p.wait_for_timeout(1200); check(st()['look']['oil'] > .9 and st()['look']['water'] > .9 and abs(st()['steer']) < .1, 'oil and water'); p.locator('[data-fluid=oil]').click(); p.wait_for_timeout(700); check(st()['look']['water'] < .1 and st()['look']['oil'] > .9, 'oil only')
    p.evaluate(GO, ['#a-exhaust-fittings', .3]); p.wait_for_timeout(1000); p.locator('[data-gas=intake]').click(); p.wait_for_timeout(700); check(st()['look']['exhaust'] < .1 and st()['look']['intake'] > .9, 'intake only')
    p.evaluate(GO, ['#a-battery', .3]); p.wait_for_timeout(1600); check(st()['drive'] < .1, 'engine waits for the starter'); p.locator('[data-start]').click(); p.wait_for_timeout(3600); s = st(); check(s['drive'] > .8 and s['look']['charge'] > .9 and 'オルタネーター' in p.locator('[data-start-text]').inner_text(), 'the engine starts')
    p.locator('.lesson-card summary').nth(5).click(); check(p.locator('.lesson-card details[open]').count() == 1, 'expert text opens')
    # --- a hand on the 3D wins, then the page takes over again ---
    p.evaluate(GO, ['#a-transfer', .3]); p.wait_for_timeout(1200); before = st()['camera']; p.mouse.move(980, 700); p.mouse.down(); p.mouse.move(760, 700, steps=8); p.mouse.up(); p.wait_for_timeout(500); s = st(); check(s['manual'] and abs(s['camera']['az'] - before['az']) > 15, 'drag turns the van')
    y = p.evaluate('scrollY'); p.mouse.wheel(0, 300); p.wait_for_timeout(900); check(p.evaluate('scrollY') > y + 200 and not st()['manual'], 'the wheel scrolls the page and the tour resumes')
    # --- free view ---
    p.locator('[data-lesson="1"]').evaluate('e=>e.click()'); p.wait_for_timeout(1200); s = st(); check(p.locator('.is-free').count() == 1 and s['active'] == 'transfer' and s['look']['power'] > .9, 'a lesson opens the free view')
    d = st()['camera']['d']; p.mouse.move(600, 450); p.mouse.wheel(0, -500); p.wait_for_timeout(500); check(st()['camera']['d'] < d - .1, 'wheel zooms there'); d = st()['camera']['d']; p.locator('[data-zoom="1.25"]').click(); p.wait_for_timeout(300); check(st()['camera']['d'] > d, 'zoom button')
    for v in ('exterior', 'engine', 'underbody', 'xray', 'explode'):
        p.locator(f'.mt-views [data-view={v}]').click(); p.wait_for_timeout(700); check(st()['view'] == v and p.locator(f'.mt-views [aria-pressed=true]').count() == 1, 'view ' + v)
    p.locator('#engine-cutaway').click(); p.wait_for_timeout(900); check(st()['internal'], 'cutaway'); p.locator('#engine-cutaway').click(); p.wait_for_timeout(400); check(not st()['internal'], 'cutaway off')
    p.locator('#power-flow').click(); p.wait_for_timeout(700); check(st()['look']['power'] > .9, 'power flow'); p.locator('#power-flow').click()
    p.locator('.mt-views [data-view=xray]').click(); p.wait_for_timeout(700); a = p.locator('.hotspot:visible').count(); p.locator('#all-pins').click(); p.wait_for_timeout(500); check(p.locator('.hotspot:visible').count() > a, 'all pins'); p.locator('#all-pins').click()
    p.locator('#motion-speed').evaluate("e=>{e.value=2;e.dispatchEvent(new Event('input',{bubbles:true}))}"); check(st()['motionSpeed'] == 2 and p.locator('#motion-speed-label').inner_text() == '2×', 'speed'); p.locator('#motion-toggle').click(); p.wait_for_timeout(1800); a = st()['phase']; p.wait_for_timeout(300); check(st()['phase'] - a < .02 and not st()['running'], 'mechanism stops'); p.locator('#motion-toggle').click()
    p.locator('#rotate').click(); a = st()['camera']['az']; p.wait_for_timeout(900); check(abs(st()['camera']['az'] - a) > .5, 'auto rotate'); p.locator('#reset-view').click(); p.wait_for_timeout(900); check(st()['view'] == 'exterior', 'reset')
    # Headless Chrome refuses real full screen ("not granted"), so check the request itself.
    p.evaluate("Element.prototype.requestFullscreen=function(){window.asked=this.className;return Promise.resolve()}"); p.locator('#fullscreen').click(); check('mt-view' in (p.evaluate('window.asked') or ''), 'full screen is requested')
    p.keyboard.press('Escape'); p.wait_for_timeout(500); check(p.locator('.is-free').count() == 0 and p.evaluate("!document.querySelector('.mt-flow').inert&&getComputedStyle(document.documentElement).overflowY!=='hidden'"), 'Esc returns to the page')
    # --- parts ---
    p.evaluate("document.querySelector('#catalog').scrollIntoView({behavior:'instant'})"); p.wait_for_timeout(900); check(p.locator('.is-dock').count() == 1, 'docked beside the lists')
    p.locator('.catalog-card').nth(15).click(); p.wait_for_timeout(1100); s = st(); check(s['active'] == 'radiator' and s['look']['dormant'] > .9 and p.locator('.detail-header h3').inner_text() == 'ラジエーター・冷却水', 'a catalogue card flies to the part')
    p.locator('.catalog-card').filter(has_text='1901').click(); p.wait_for_timeout(700); check(p.locator('#engine-type').input_value() == 'gas' and st()['active'] == 'ignition', 'petrol-only card switches the comparison'); check(json.loads(p.evaluate(f"localStorage.getItem('{KEY}')"))['vehicle']['engine'] == '1gd', 'without saving it')
    p.locator('#engine-type').select_option('1gd'); p.locator('#apply-vehicle').click(); check('保存しました' in p.locator('#vehicle-status').inner_text(), 'vehicle saved')
    p.locator('#part-search').fill('白煙'); k = p.locator('[data-part]').count(); check(0 < k < 10, f'search {k}'); p.locator('#part-search').fill('zzz'); check('一致する部品がありません' in p.locator('#part-list').inner_text(), 'no match'); p.locator('#part-search').fill('')
    p.locator('[data-category=chassis]').click(); k = p.locator('[data-part]').count(); check(0 < k < 15, f'category {k}'); p.locator('[data-part=tyres]').click(); p.wait_for_timeout(1000); check(st()['active'] == 'tyres' and '要整備' in p.locator('.detail-topline').inner_text(), 'part and its last record'); p.locator('[data-category=all]').click()
    p.locator('#next-step').click(); check(p.locator('.step.active').get_attribute('data-step-row') == '1' and p.locator('#scene-step-label').inner_text().startswith('2 / 4'), 'next step'); p.locator('#prev-step').click(); p.locator('[data-step="3"]').click(); check(p.locator('.step.active').get_attribute('data-step-row') == '3', 'step 4')
    p.locator('#play-steps').click(); p.wait_for_timeout(4900); check(p.locator('.step.active').get_attribute('data-step-row') == '1', 'steps play'); p.locator('#play-steps').click(); p.locator('#locate-part').click()
    # --- records ---
    p.locator('#record-selected').click(); check(p.locator('#record-part').input_value() == 'tyres', 'record this part')
    p.locator('#record-km').fill('83000'); p.locator('#record-next-km').fill('100'); p.locator('#record-form [type=submit]').click(); check('次回予定は' in p.locator('#save-status').inner_text(), 'next must be later'); p.locator('#record-next-km').fill('90000'); p.locator('#record-note').fill('<b>空気圧</b>'); p.locator('#record-form [type=submit]').click()
    data = json.loads(p.evaluate(f"localStorage.getItem('{KEY}')")); check(len(data['records']) == 3 and set(data['records'][2]) == set(REC) and data['version'] == 1 and data['modelRevision'] == 2 and p.locator('#record-count').inner_text() == '3' and p.locator('.record-entry b').count() == 0, 'saved in the same shape')
    with p.expect_download() as dl: p.locator('#export-records').click()
    out = json.loads(Path(dl.value.path()).read_text()); check(dl.value.suggested_filename == 'hiace-maintenance-records.json' and len(out['records']) == 3 and set(out) == {'version', 'exportedAt', 'vehicle', 'records'}, 'export')
    p.reload(); p.wait_for_function('document.documentElement.dataset.sceneReady'); check(p.locator('.record-entry').count() == 3, 'records after a reload')
    # --- one switch for motion ---
    p.locator('[data-motion]').click(); p.wait_for_timeout(1500); a = st(); p.wait_for_timeout(3200); b = st(); check(not b['running'] and b['phase'] - a['phase'] < .05, 'the switch stops the machine'); f = st()['frames']; p.wait_for_timeout(500); check(st()['frames'] == f, 'and nothing is drawn while still'); p.reload(); p.wait_for_function('document.documentElement.dataset.sceneReady'); p.wait_for_timeout(500)
    check(p.evaluate("!document.documentElement.classList.contains('mo')") and not st()['running'], 'remembered'); p.locator('[data-motion]').click(); p.wait_for_timeout(400); check(st()['running'], 'motion restarts'); check(not p.js, str(p.js)); p.context.close()

    p = opened(1280, 800, saved=OLD); check(p.locator('#vehicle-name').input_value() == '旅の車' and p.locator('#drive-type').input_value() == '4wd', 'first-version data opens as 4WD'); p.locator('#drive-type').select_option('2wd'); p.locator('#apply-vehicle').click(); check(p.locator('.record-entry').count() == 1, 'its 2WD record comes back'); p.context.close()
    p = opened(1280, 800, saved={'version': 9}); check('保存を停止しています' in p.locator('#save-status').inner_text() and json.loads(p.evaluate(f"localStorage.getItem('{KEY}')")) == {'version': 9}, 'unknown data is never overwritten'); p.context.close()
    p = opened(390, 700, has_touch=True, is_mobile=True); p.evaluate("document.querySelector('#guide').scrollIntoView({behavior:'instant'})"); p.wait_for_timeout(900); check(p.evaluate("document.querySelector('.mt-view.is-dock').getBoundingClientRect().height<innerHeight*.5"), 'phone: docked on top'); p.locator('[data-part=battery]').tap(); p.wait_for_timeout(1500)
    check(p.evaluate("(()=>{const a=document.querySelector('.part-detail').getBoundingClientRect(),b=document.querySelector('.mt-view').getBoundingClientRect();return a.top>=b.bottom-4&&a.top<innerHeight*.8})()"), 'phone: the detail appears under the 3D'); check(p.evaluate("getComputedStyle(document.querySelector('#vehicle')).touchAction") == 'pan-y', 'phone: a vertical swipe still scrolls'); check(not p.js, str(p.js)); p.context.close()

    for name, kw in (('reduced motion', {'reduced_motion': 'reduce'}), ('no JavaScript', {'java_script_enabled': False}), ('no 3D', {'no3d': True})):
        for w in (390, 1280):
            p = opened(w, 800, **kw); heads = p.locator('main h1, main h2:not(#preview-title)').all()
            check(len(heads) >= 15 and all(h.is_visible() for h in heads), f'{name} {w}: every heading is visible'); check(p.locator('.mt-card').first.is_visible(), f'{name} {w}: cards')
            if name != 'no JavaScript': check(p.evaluate('document.documentElement.scrollWidth-innerWidth') == 0, f'{name} {w}: width')
            if name == 'no JavaScript': check(p.locator('.mt-plain details').count() > 50, f'{name}: every part is written out')
            if name == 'reduced motion': f = p.evaluate(STATE)['frames']; p.wait_for_timeout(3200); f = p.evaluate(STATE)['frames']; p.wait_for_timeout(500); check(p.evaluate(STATE)['frames'] == f, f'{name} {w}: still')
            if name == 'no 3D': check(p.locator('#fallback').is_visible() and p.locator('[data-part]').count() > 40 and p.locator('.mt-shot-js').first.is_visible(), f'{name} {w}: lists and pictures work')
            p.context.close()
    browser.close()
print(passed, 'passed', failed)
sys.exit(bool(failed))
