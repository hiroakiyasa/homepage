"""Pictures taken from the page's own 3D model: the parts list, the first-screen poster and the stills used without 3D.

  python3.13 scripts/maintenance/capture.py [--og]      needs Chrome and Pillow; writes assets/maintenance-motion/
"""
import base64, functools, http.server, io, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/maintenance-motion'
COLS, SIZE = 8, 152


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
png = lambda url: Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGBA')

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=metal'])

    def opened(w, h, still=True):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ja-JP', reduced_motion='reduce' if still else 'no-preference')
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or 'fonts.g' in r.request.url else r.abort())
        page = ctx.new_page(); page.goto(f'http://127.0.0.1:{server.server_port}/maintenance.html')
        page.wait_for_function("document.documentElement.dataset.sceneReady==='true'", timeout=60000); page.wait_for_timeout(1200)
        return page

    page = opened(1440, 900)
    hide = '.br-header,.mt-hero-copy,.mt-card,.mt-tabs,.mt-open,.mt-still-btn,.mt-plate,.mt-frame,.tf-local-links{visibility:hidden!important}'
    page.add_style_tag(content=hide)
    # The poster is the canvas alone, so the sheet behind it stays live CSS.
    page.evaluate("scrollTo(0,document.querySelector('.mt-world').offsetTop-76)"); page.wait_for_timeout(900)
    clear = page.add_style_tag(content='html,body,.mt,.mt-view{background:none!important}.mt-view::before,.mt-lens{display:none!important}')
    shot = Image.open(io.BytesIO(page.screenshot(omit_background=True, clip={'x': 0, 'y': 76, 'width': 1440, 'height': 824}))).convert('RGBA')
    shot.save(OUT / 'poster.webp', quality=78, method=6)
    clear.evaluate('e=>e.remove()')
    for key in page.evaluate("[...document.querySelectorAll('[data-act]')].filter(e=>e.querySelector('.mt-shot')).map(e=>e.dataset.act)"):
        page.evaluate("k=>{const r=document.querySelector(`[data-act='${k}']`).getBoundingClientRect();scrollTo(0,scrollY+r.top-76+(k==='hero'?0:r.height*.25))}", key); page.wait_for_timeout(700)
        raw = page.screenshot(clip={'x': 500, 'y': 170, 'width': 900, 'height': 562.5})
        Image.open(io.BytesIO(raw)).convert('RGB').resize((960, 600)).save(OUT / f's-{key}.webp', quality=72, method=6)

    ids = page.evaluate("import('/assets/js/maintenance-data.js').then(m=>m.PARTS.map(p=>p.id))")
    sheet = Image.new('RGBA', (COLS * SIZE, -(-len(ids) // COLS) * SIZE))
    for i, part in enumerate(ids):
        sheet.paste(png(page.evaluate('([id,s])=>mtScene.portrait(id,s)', [part, SIZE * 2])).resize((SIZE, SIZE), Image.LANCZOS), (i % COLS * SIZE, i // COLS * SIZE))
    sheet.save(OUT / 'parts.webp', quality=80, method=6)

    if '--og' in sys.argv:
        page = opened(1200, 706, still=False); page.add_style_tag(content='.br-header,.tf-local-links{display:none!important}.mt-stage{top:0!important}.mt-tabs,.mt-open,.mt-still-btn,.mt-tip,.mt-go,.mt-plate{display:none!important}.mt-hero-copy{top:0!important;height:630px!important}')
        page.mouse.move(700, 390); page.wait_for_timeout(1600); page.screenshot(path=str(OUT / 'og.jpg'), type='jpeg', quality=86, clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630})
    browser.close()
print(sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB', len(ids), 'parts')
