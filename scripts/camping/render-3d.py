"""Photograph the page's own 3D studio (nothing is redrawn): build film, dive film, floor plans and cutaways.

  python3 -m http.server 8886 --bind 127.0.0.1      # in the repository root, in another terminal
  python3.13 scripts/camping/render-3d.py OUT [build|dive|plans|stills] [--quick]

PNG with transparency goes to OUT/<set>/. Then: python3.13 scripts/camping/prepare-assets.py OUT
"""
import base64, json, math, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8886/camping.html?test=1'
OUT = Path(sys.argv[1]); SETS = [a for a in sys.argv[2:] if a[0] != '-'] or ['build', 'dive', 'plans', 'stills']; QUICK = '--quick' in sys.argv

JS = r"""window.stage = (q) => { const a = hiaceAtelier; if (q.layout) { a.chooseLayout(q.layout); } if (q.step != null) a.setStep(q.step); if (q.go) document.querySelector('.scene-ribbon [data-go="' + q.go + '"]').click(); if (q.set) a.setState(q.set); };
window.tick = t => hiaceAtelier.advance(t);
window.shot = (q) => { const a = hiaceAtelier, N = a.model, R = a.renderer, step = q.step ?? 22;
 N.coastalStage.visible = false;
 for (const k of ['roof', 'walls', 'slide', 'hatch']) { const v = q[k] ?? 0; N[k].alpha = v; N[k].visible = v > .002; }
 const up = q.up ?? 0; N.roof.p[1] = up; N.frameRibs.alpha = q.ribs ?? 0; N.frameRibs.visible = (q.ribs ?? 0) > .002;
 for (const k of ['acKit', 'solarKit']) { if (N[k].visible || q.kit === 0) { N[k].visible = q.kit !== 0 && N[k].buildStage <= step; N[k].p[1] += q.kitUp ?? 0; } }
 if (q.shell !== undefined) { for (const n of N.cladding.children) { const c = n.name.includes('ceiling'), left = /wall-1-/.test(n.name); n.visible = n.buildStage <= step && (c ? q.ceil === 1 : left ? q.left === 1 : q.right !== 0); n.alpha = 1; }
  N.cladding.visible = true; N.lighting.visible = q.ceil === 1; N.roughWire.visible = step >= 5 && step < 6;
  for (const g of [N.damping, N.insulation]) for (const n of g.children) n.visible = n.buildStage <= step && step < 6 && (n.name.startsWith('roof-') ? q.ceil === 1 : true); }
 if (q.wood) { N.hatchWood.visible = N.slideWood.visible = true; N.hatchWood.alpha = N.slideWood.alpha = 1; }
 R.shadowDirty = true; R.resize(q.w, q.h, 1); R.render(N.root, { p: q.p, t: q.t, fov: q.fov, offset: 0 }, q.interior ?? 1.05, q.night ?? 0);
 return document.querySelector('.ha-canvas').toDataURL('image/png'); };
window.project = (q, pts) => { const vp = hiaceAtelier.renderer.vp; return pts.map(p => { const m = M.point(vp, p); return [m[0] / m[3] * .5 + .5, .5 - m[1] / m[3] * .5]; }); }; 0"""
GROUND = [[.95, 0, 2.6], [.95, 0, -2.65], [-.95, 0, -2.65], [-.95, 0, 2.6]]


def mix(keys, x):
    """Smooth curve through (x, value...) keys."""
    if x <= keys[0][0]: return list(keys[0][1:])
    for i, (a, b) in enumerate(zip(keys, keys[1:])):
        if x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0]); before, after = keys[max(0, i - 1)], keys[min(len(keys) - 1, i + 2)]; out = []
            for j in range(1, len(a)):
                h = b[0] - a[0]; ma = (b[j] - before[j]) / max(1e-6, b[0] - before[0]) * h; mb = (after[j] - a[j]) / max(1e-6, after[0] - a[0]) * h
                out.append((2 * u**3 - 3 * u**2 + 1) * a[j] + (u**3 - 2 * u**2 + u) * ma + (-2 * u**3 + 3 * u**2) * b[j] + (u**3 - u**2) * mb)
            return out
    return list(keys[-1][1:])


def orbit(az, el, r, t):
    a, e = math.radians(az), math.radians(el)
    return [t[0] + r * math.cos(e) * math.sin(a), t[1] + r * math.sin(e), t[2] + r * math.cos(e) * math.cos(a)]


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'])
    page = browser.new_page(viewport={'width': 1440, 'height': 900}); page.on('pageerror', lambda e: print('page error', e))
    page.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith('blob') else r.abort())
    page.goto(URL); page.wait_for_function('window.hiaceAtelier&&hiaceAtelier.snapshot().ready', timeout=90000); page.wait_for_timeout(900); page.evaluate(JS)

    def save(where, name, q, points=None):
        folder = OUT / where; folder.mkdir(parents=True, exist_ok=True)
        (folder / f'{name}.png').write_bytes(base64.b64decode(page.evaluate('q=>shot(q)', q).split(',')[1]))
        info = page.evaluate('([q,p])=>project(q,p)', [q, GROUND + (points or [])])
        (folder / f'{name}.json').write_text(json.dumps(info))

    if 'build' in SETS:
        # x is the position on the tape: a whole number means that step is finished, 22..23 closes the van.
        CAM = [(0, 148, 34, 7.7, -.35), (3, 142, 36, 7.6, -.45), (6, 150, 38, 7.3, -.55), (9, 128, 33, 6.9, -.75), (11, 150, 40, 6.9, -.8), (13, 88, 30, 6.9, 0), (16, 118, 36, 6.7, -.6),
               (17, 76, 22, 6.6, 0), (19, 66, 28, 7.0, .2), (20, 118, 34, 7.2, -.5), (21, 100, 28, 7.5, -.3), (22, 84, 24, 7.9, -.15), (23, 47, 13, 8.7, -.05)]
        SUB = 2 if QUICK else 6; END = 4 if QUICK else 16; n = 0; index = []
        def frame(x, step, close=0.0):
            global n
            az, el, r, z = mix(CAM, x); target = [0, 1.02, z]
            shell = 1 if x <= 6.2 else max(0, 1 - (x - 6.2) / 1.1) if close == 0 else min(1, close * 1.7); fall = max(0, 1 - max(0, close - .25) / .6)
            save('build', f'{n:03}', dict(step=step, w=1200, h=800, p=orbit(az, el, r, target), t=target, fov=38, shell=1, walls=shell, slide=shell, hatch=0 if close == 0 else min(1, max(0, close - .5) * 2.4), ribs=.9 if x < 6 else .9 * shell,
                 roof=0 if close < .2 else min(1, (close - .2) * 4), up=1.5 * fall**2, kitUp=.42 * (fall**2 if close else 1), ceil=1 if close > .8 else 0, left=1 if close > .6 or step >= 6 and shell > .5 else 0, wood=close > 0))
            index.append(round(x, 4)); n += 1
        page.evaluate('q=>stage(q)', {'step': 0}); page.evaluate('tick(4)'); frame(0, 0)
        for s in range(1, 23):
            page.evaluate('q=>stage(q)', {'step': s})
            for k in range(1, SUB + 1): page.evaluate('t=>tick(t)', 3.3 / SUB); frame(s - 1 + k / SUB, s)
        page.evaluate('q=>stage(q)', {'set': dict(slide=0, hatch=0, cutaway=0, bed=0, waterOpen=0, seatFold=0)})
        for k in range(1, END + 1): page.evaluate('t=>tick(t)', 4 / END); frame(22 + k / END, 22, k / END)
        (OUT / 'build/index.json').write_text(json.dumps(index)); print('build', n)

    if 'dive' in SETS:
        # Straight down on the floor plan, then down through the open roof, turning to face the back door like the owner's photograph.
        page.evaluate('q=>stage(q)', {'step': 22}); page.evaluate("stage({set:{bed:0,waterOpen:0,slide:0,hatch:0,seatFold:1}})"); page.evaluate('tick(5)')
        COUNT = 12 if QUICK else 44
        #        x   px    py    pz    heading pitch fov      heading 90 = the van's left side is up, 180 = facing the back door
        PATH = [(0, 0, 9.6, -.45, 90, -89.9, 30), (.2, 0, 9.6, -.45, 90, -89.9, 30), (.52, .02, 5.4, .75, 152, -74, 46), (.76, .05, 2.75, 1.15, 178, -41, 66), (1, .10, 1.70, .50, 181, -7, 88)]
        for i in range(COUNT):
            x = i / (COUNT - 1); px, py, pz, head, pitch, fov = mix(PATH, x); h, e = math.radians(head), math.radians(max(pitch, -89.9))
            aim = [px + math.cos(e) * math.sin(h), py + math.sin(e), pz + math.cos(e) * math.cos(h)]; inside = py < 2.15; wall = min(1, max(0, (x - .22) / .2))
            save('dive', f'{i:03}', dict(step=22, w=1200, h=900, p=[px, py, pz], t=aim, fov=fov, shell=1, walls=wall, hatch=1 if inside else 0, slide=wall, wood=wall > 0, roof=0, ribs=0, ceil=1 if inside else 0, left=1 if x > .4 else 0, kit=0),
                 [[.865, .66, -2.45], [.865, .66, 1.09], [-.865, .66, 1.09], [-.865, .66, -2.45]])
        print('dive', COUNT)

    if 'plans' in SETS:
        for name in ('owner', 'solo', 'nomad', 'couple', 'family', 'group', 'sports'):
            for time in ('day', 'night'):
                page.evaluate('q=>stage(q)', {'layout': name}); page.wait_for_timeout(1500)
                page.evaluate('q=>stage(q)', {'go': 'plan'}); page.evaluate('q=>stage(q)', {'set': dict(bed=1 if time == 'night' else 0, bunk=1 if (name, time) == ('family', 'night') else 0, cutaway=1, seatFold=1 if time == 'night' else 0)}); page.evaluate('tick(7)')
                save('plans', f'{name}-{time}', dict(step=22, w=1240, h=560, p=[-1.6, 9.0, -.12], t=[-.02, .55, -.12], fov=20, shell=1, right=0, kit=0, night=0))
        page.evaluate('q=>stage(q)', {'layout': 'owner'}); page.wait_for_timeout(600)

    if 'stills' in SETS:
        page.evaluate('q=>stage(q)', {'step': 22}); page.evaluate('tick(5)')
        t = [0, 1.02, -.55]; spots = [[-.45, 1.05, -1.7], [.6, 1.42, -1.42], [.62, 1.36, -2.1], [.37, 1.0, -1.55], [-.66, 1.86, .2]]
        save('stills', 'cutaway', dict(step=22, w=1500, h=1000, p=orbit(128, 40, 6.9, t), t=t, fov=36, shell=1, kitUp=.5), spots)
        page.evaluate('q=>stage(q)', {'step': 17}); page.evaluate('tick(5)')
        save('stills', 'heater', dict(step=17, w=1200, h=840, p=[4.3, 1.55, .95], t=[.35, .92, .15], fov=36, shell=1, walls=1, slide=1, ribs=0, left=1), [[.93, .47, -.2], [.93, .2, -.2]])
        page.evaluate('q=>stage(q)', {'step': 22}); page.evaluate("stage({set:{slide:0,hatch:0,cutaway:0}})"); page.evaluate('tick(5)')
        save('stills', 'roof', dict(step=22, w=1200, h=840, p=[4.6, 4.7, 3.9], t=[0, 1.75, -.35], fov=36, shell=1, walls=1, slide=1, hatch=1, roof=1, left=1, ceil=1, wood=True), [[0, 2.45, .3], [0, 2.35, -1.2], [0, 1.9, .3]])
    browser.close()
