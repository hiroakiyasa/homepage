"""Photograph the installed equipment in the page's own 3D studio: one overview and one picture per step.

  python3 -m http.server 8898 --bind 127.0.0.1      # in the repository root, in another terminal
  python3.13 scripts/camping/render-install.py [name ...]        --sheet FILE also writes a contact sheet

Writes assets/camping-motion/install/*.webp and, for the labels on the overviews, scripts/camping/install-spots.json.
The part being fitted in a step is painted orange; parts that come later are hidden.
"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'assets/camping-motion/install'; SPOTS = Path(__file__).with_name('install-spots.json')
args = sys.argv[1:]; sheet = args.pop(args.index('--sheet') + 1) if '--sheet' in args else None; only = [a for a in args if a != '--sheet']
STAGE = re.search(r'JS = r"""(.*?)"""', Path(__file__).with_name('render-3d.py').read_text(), re.S)[1]
KIT = r"""window.fit=(q)=>{const N=hiaceAtelier.model,on=new Set(q.on||[]),hot=new Set(q.hot||[]),hex=h=>[0,2,4].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
 const nodes={...N.kit};for(const n of N.acKit.children)if(n.name==='kit-acbody'||n.name==='kit-acinner')nodes[n.name.slice(4)]=n;
 for(const k in nodes){const n=nodes[k],c=hot.has(k)?hex('ff6a00'):q.paint?.[k]?hex(q.paint[k]):null;n.visible=q.on?on.has(k)||hot.has(k):k!=='achole';n.alpha=1;
  for(const g of n.gpu||[]){g.mat0||=g.mat;g.mat=c&&!g.mat0.emit?{...g.mat0,color:c,texMix:0}:g.mat0;}}
 N.lighting.alpha=q.dark?0:1;
 for(const g of window.tinted||[])g.mat=g.mat0;window.tinted=[];const walk=(n,part)=>{if(!part||n.name.includes(part))for(const g of n.gpu||[]){if(g.mat.emit&&n.name.indexOf('light')<0)continue;g.mat0||=g.mat;g.mat={...g.mat0,color:hex('ff6a00'),texMix:0};tinted.push(g);}for(const c of n.children)walk(c,part);};
 for(const k of q.tint||[]){const[a,b]=k.split(':');if(N[a])walk(N[a],b);}
 window.gone=(q.hide||[]).filter(k=>N[k]&&N[k].visible);for(const k of window.gone)N[k].visible=false;};0"""
E_ = ['battery', 'fuse', 'cutoff', 'box', 'cable', 'dcdc', 'inverter', 'charger', 'relay', 'acrelay']; H = ['hole', 'heater', 'fuel', 'pump', 'intake', 'exhaust', 'warm', 'panel']
COUNTER = ['woodwork', 'water', 'stove', 'laptop', 'sinkLid', 'heaterKit']
DECK = ['bedLift', 'bedTop', 'deck', 'workSlide', 'bedSlide', 'workCushion', 'backCushion', 'nightMattress']
BED = dict(step=15, p=[.62, 1.95, -.50], t=[-.50, .76, -.90], fov=30, left=0, kit=0, hide=DECK + ['bedFixed', 'middleDrawer'])
STEPCAM = dict(step=17, p=[2.0, 1.45, .62], t=[.72, .56, -.18], fov=27, kit=0, slide=0); UNDER = dict(step=17, p=[.60, -.95, .02], t=[.60, .42, -.27], fov=24, kit=0)
ROOF = dict(step=18, p=[1.75, 3.75, 1.75], t=[0, 2.28, .02], fov=30, roof=1, walls=1, slide=1, hatch=1, left=1, ceil=1, wood=True); INSIDE = dict(step=18, p=[.25, 1.25, -1.0], t=[0, 2.2, .15], fov=50, roof=1, walls=1, slide=1, hatch=1, left=1, ceil=1, wood=True)
CARGO = dict(p=[3.1, 4.4, -5.4], t=[0, .95, -.75], fov=30, walls=0)
BEDCAM = dict(p=[1.9, 2.55, -.05], t=[-.35, .92, -1.42], fov=36, left=0, kit=0, hide=COUNTER)
SHOTS = {
    # overviews: w, h, and the points that get a label
    'electrical': dict(BED, w=1500, h=940, p=[.66, 1.98, -.62], t=[-.50, .74, -.90], fov=30, points=dict(battery=[-.52, .88, -1.17], fuse=[-.735, .92, -1.065], cutoff=[-.59, .83, -.96], box=[-.27, .72, -.955], dcdc=[-.765, .82, -.85], inverter=[-.38, .742, -.80], charger=[-.60, .715, -.665], relay=[-.33, .72, -.655], acrelay=[-.18, .73, -.735])),
    'heater': dict(STEPCAM, w=1500, h=940, p=[2.45, .50, 1.05], t=[.70, .72, -.13], fov=38, paint=dict(warm='ff7a2b', exhaust='6b5f57', intake='2f7fd6', fuel='e0a800', pump='e0a800'), walls=0, points=dict(heater=[.80, .56, -.05], warm=[.60, .74, -.38], exhaust=[.79, .31, .33], intake=[.70, .345, -.42], pump=[.585, .42, -.243], panel=[.69, 1.25, -.44])),
    'aircon': dict(ROOF, w=1500, h=940, p=[2.4, 3.55, 2.5], t=[0, 2.0, -.35], fov=34, points=dict(acbody=[0, 2.43, .25], acseal=[.41, 2.29, .3], acwire=[.33, 2.31, -.47], solar=[0, 2.36, -1.3])),
    # heater
    'heater-1': dict(STEPCAM, p=[1.65, 1.45, .28], t=[.78, .42, -.14], fov=22, on=[], hot=['hole']), 'heater-2': dict(STEPCAM, on=['hole'], hot=['heater']),
    'heater-3': dict(UNDER, on=['heater'], hot=['fuel']), 'heater-4': dict(UNDER, on=['heater', 'fuel'], hot=['pump']), 'heater-5': dict(UNDER, on=['heater', 'fuel', 'pump'], hot=['intake']), 'heater-6': dict(UNDER, on=['heater', 'fuel', 'pump', 'intake'], hot=['exhaust'], p=[.70, -1.0, .50], t=[.68, .42, .06], fov=36),
    'heater-7': dict(STEPCAM, on=H[:6], hot=['warm']), 'heater-8': dict(STEPCAM, p=[1.75, 1.75, .95], t=[.66, 1.02, -.42], fov=26, on=H[:7], hot=['panel']),
    # electrical
    'electrical-1': dict(BED, tint=['bedFixed'], step=14, p=[.95, 2.35, -.35], fov=32, on=[], hide=DECK + ['middleDrawer'] + COUNTER), 'electrical-2': dict(BED, on=[], hot=['battery', 'fuse']), 'electrical-3': dict(BED, on=['battery', 'fuse', 'cable'], hot=['cutoff', 'box']),
    'electrical-4': dict(BED, on=['battery', 'fuse', 'cable', 'cutoff', 'box'], hot=['dcdc']), 'electrical-5': dict(ROOF, tint=['solarKit'], step=18, p=[2.3, 4.2, 1.1], t=[0, 2.2, -.95], fov=30, kit=1), 'electrical-6': dict(BED, on=E_[:6], hot=['inverter']),
    'electrical-7': dict(BED, on=E_[:7], hot=['charger', 'relay']), 'electrical-8': dict(BED, on=E_[:9], hot=['acrelay']), 'electrical-9': dict(tint=['switchPanel'], step=15, p=[.55, 1.62, .95], t=[-.62, 1.80, .10], fov=34, kit=0, ceil=0, left=0),
    # roof air conditioner
    'aircon-1': dict(ROOF, on=[], hot=['acbody']), 'aircon-2': dict(INSIDE, on=[], hot=['acinner'], fov=36), 'aircon-3': dict(INSIDE, step=18, ceil=0, on=[], hot=[], ribs=1),
    'aircon-4': dict(ROOF, p=[1.2, 3.75, 1.3], t=[0, 2.28, .12], on=[], hot=['achole']), 'aircon-5': dict(ROOF, p=[1.2, 3.75, 1.3], t=[0, 2.28, .12], hot=['achole'], on=[]), 'aircon-6': dict(ROOF, on=['achole'], hot=['acbody']),
    'aircon-7': dict(ROOF, on=['acbody'], hot=['acseal']), 'aircon-8': dict(ROOF, p=[1.5, 3.0, -1.3], t=[.12, 2.28, -.15], fov=30, on=['acbody', 'acseal'], hot=['acwire']), 'aircon-9': dict(INSIDE, on=['acbody', 'acseal', 'acwire'], hot=['acinner'], fov=44),
    # floor and boards
    'floor-1': dict(tint=['damping'], hide=['floorCover', 'subfloor'], step=3, dark=1, p=[.1, 1.0, -2.2], t=[0, 1.75, .4], fov=66, walls=1, roof=1, slide=1, ceil=1, left=1), 'floor-2': dict(CARGO, tint=['floorCover'], step=2), 'floor-3': dict(CARGO, tint=['insulation', 'roughWire'], step=4, left=1, walls=0, ceil=0), 'floor-4': dict(INSIDE, tint=['cladding:ceiling'], step=6, p=[.05, 1.45, .75], t=[0, 1.62, -2.2], fov=70, kit=0),
    # bed
    'bed-1': dict(BEDCAM, tint=['bedFixed'], step=10), 'bed-2': dict(BEDCAM, tint=['bedSlide', 'workSlide'], step=11, set=dict(bed=1, beddingHide=1, seatFold=1)), 'bed-3': dict(BEDCAM, tint=['frontDeck'], step=15, set=dict(bed=1, lift=1, beddingHide=1, seatFold=1)), 'bed-4': dict(BEDCAM, tint=['bunkA', 'bunkRail'], step=20, set=dict(bed=1, bunk=1, lift=0, beddingHide=0, seatFold=1), p=[2.9, 3.1, .5], fov=36),
    # lights, sound, picture
    'light-1': dict(CARGO, tint=['roughWire'], step=5, p=[2.6, 4.2, 1.9], t=[0, 1.7, -.7], fov=36, ribs=.5), 'light-2': dict(INSIDE, tint=['lighting'], step=6, p=[.0, 1.1, .95], t=[0, 2.1, -1.0], fov=66, kit=0), 'light-3': dict(INSIDE, tint=['avShelf'], step=13, p=[.12, 1.62, -.55], t=[0, 1.86, 1.2], fov=46, kit=0, hide=['rearSeat']), 'light-4': dict(INSIDE, tint=['monitor'], step=13, set=dict(cinema=1), p=[.12, 1.62, -.55], t=[0, 1.80, 1.2], fov=46, kit=0, hide=['rearSeat']),
    # counter, water, fridge
    'water-1': dict(tint=['woodwork'], step=9, p=[-1.75, 2.35, -.45], t=[.55, 1.05, -1.45], fov=36, right=0, left=1), 'water-2': dict(tint=['water'], step=9, set=dict(waterOpen=1), p=[-.95, 1.55, -2.05], t=[.62, 1.02, -2.15], fov=36, right=0, left=1), 'water-3': dict(tint=['fridge', 'fridgeLid'], step=19, p=[.9, 2.55, -.1], t=[0, 1.28, 1.45], fov=32, kit=0, ceil=0, left=0, hide=['avShelf', 'monitor', 'upperCabinets', 'switchPanel']),
}
RESET = dict(slide=0, hatch=0, cutaway=1, bed=0, waterOpen=0, seatFold=0, lift=0, bunk=0, cinema=0, beddingHide=0, jack=0, hood=0)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'])
    page = browser.new_page(viewport={'width': 1440, 'height': 900}); page.on('pageerror', lambda e: print('page error', e))
    page.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith('blob') else r.abort())
    page.goto('http://127.0.0.1:8898/camping.html?test=1'); page.wait_for_function('window.hiaceAtelier&&hiaceAtelier.snapshot().ready', timeout=90000); page.wait_for_timeout(700); page.evaluate(STAGE); page.evaluate(KIT)
    OUT.mkdir(parents=True, exist_ok=True); spots = json.loads(SPOTS.read_text()) if SPOTS.exists() else {}; cells = []
    for name, shot in SHOTS.items():
        if only and not any(name == o or name.startswith(o + '-') for o in only): continue
        q = dict(w=960, h=640, shell=1); q.update(shot)
        page.evaluate("for(const k of window.gone||[])hiaceAtelier.model[k].visible=true"); page.evaluate('q=>stage(q)', {'step': q['step']}); page.evaluate('q=>stage(q)', {'set': {**RESET, **q.get('set', {})}}); page.evaluate('for(let i=0;i<4;i++)tick(5)'); page.evaluate('q=>fit(q)', q)
        im = Image.open(io.BytesIO(base64.b64decode(page.evaluate('q=>shot(q)', q).split(',')[1]))).convert('RGBA'); im.save(OUT / f'{name}.webp', quality=82, method=6)
        if 'points' in q: spots[name] = dict(zip(q['points'], [[round(v, 4) for v in p] for p in page.evaluate('([q,p])=>project(q,p)', [q, list(q['points'].values())])]))
        bg = Image.new('RGBA', im.size, '#e9e4d8'); bg.alpha_composite(im); bg = bg.convert('RGB'); bg.thumbnail((460, 310)); ImageDraw.Draw(bg).text((5, 5), name, fill='red'); cells.append(bg)
    SPOTS.write_text(json.dumps(spots, indent=1) + '\n'); browser.close()
if sheet:
    o = Image.new('RGB', (4 * 464, -(-len(cells) // 4) * 312), 'white')
    for i, c in enumerate(cells): o.paste(c, (i % 4 * 464, i // 4 * 312))
    o.save(sheet, quality=88)
print(len(cells), 'pictures')
