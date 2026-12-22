'use strict';
/* Maintenance page. The 3D stage stays put while the page scrolls; this file turns the scroll position into a camera pose and a
   "look" (what is a drawing, what is real, what flows), docks the stage beside the parts list, and opens the free view.
   The page scroll is never taken over, and a hand on the 3D always wins until the page moves on. */
(() => {
  const root = document.documentElement, main = document.querySelector('.mt');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;
  const moving = () => root.classList.contains('mo');
  const world = $('.mt-world'), stage = $('.mt-stage'), view = $('.mt-view'), flow = $('.mt-flow'), box = $('.mt-box'), lensRing = $('.mt-lens'), paper = $('.mt-paper'), plate = $('[data-plate]');
  const wideQuery = matchMedia('(min-width:1100px) and (min-aspect-ratio:11/10)'), finger = matchMedia('(hover:none)');
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'maintenance_demo_use', { demo }); };
  let scene = null, wide = wideQuery.matches, mode = 'tour', now = '', toolReady = false;

  const BASE = { ghost: 0, lines: 0, scan: -3, lift: 0, open: 0, explode: 0, floor: 0, cover: 0, internal: 0, dormant: 0, power: 0, oil: 0, water: 0, intake: 0, exhaust: 0, start: 0, charge: 0, burn: 0, lens: 0 };
  const ACTS = {
    hero: { pose: { az: 56, el: 9, d: 9.5, t: [0, .92, 0] }, look: { ghost: 1, scan: 3, cover: 1, lens: 1 }, labels: [] },
    body: { pose: { az: 38, el: 15, d: 10.2, t: [0, .9, 0] }, look: { ghost: 1, floor: 1, cover: 1 }, labels: [] },
    open: { pose: { az: 50, el: 33, d: 7.4, t: [0, .95, .9] }, look: { lines: .5, lift: .95, open: 1, cover: 1 }, labels: ['engine', 'battery', 'radiator', 'transmission'] },
    crank: { pose: { az: 34, el: 14, d: 2.4, t: [0, .84, 1.43] }, look: { internal: 1, burn: 1 }, labels: [] },
    transfer: { pose: { az: 62, el: 24, d: 7.8, t: [0, .45, .1] }, look: { lines: .28, dormant: 1, power: 1 }, focus: ['transfer', 'front-shaft', 'front-diff', 'shaft', 'differential', 'transmission', 'tyres'], labels: ['transfer', 'differential', 'transmission', 'front-diff'] },
    'front-suspension': { pose: { az: 24, el: 13, d: 6.2, t: [0, .42, .7] }, look: { lines: .2, dormant: 1 }, focus: ['front-suspension', 'suspension', 'steering', 'brakes', 'tyres'], labels: ['steering', 'suspension', 'brakes'] },
    'oil-pump': { pose: { az: 62, el: 24, d: 4.1, t: [0, .74, 1.72] }, look: { dormant: 1, oil: 1, water: 1 }, focus: ['oil-pump', 'filter', 'oil-cooler', 'water-pump', 'radiator'], labels: ['filter', 'radiator', 'water-pump'] },
    'exhaust-fittings': { pose: { az: -58, el: 19, d: 7.4, t: [0, .55, -.1] }, look: { lines: .25, dormant: 1, intake: 1, exhaust: 1 }, focus: ['air', 'turbo', 'intercooler', 'manifold', 'dpr', 'exhaust', 'exhaust-valve', 'exhaust-fittings'], labels: ['turbo', 'dpr', 'exhaust', 'air'] },
    battery: { pose: { az: 78, el: 36, d: 4.3, t: [.05, .8, 1.35] }, look: { dormant: 1, start: 1 }, focus: ['battery', 'starter', 'alternator', 'belt'], labels: ['battery', 'starter', 'alternator'] },
    explode: { pose: { az: -36, el: 27, d: 8.4, t: [0, .72, .1] }, look: { open: 1, explode: 1, cover: 1 }, spread: 1.45, labels: [] },
  };
  const acts = $$('[data-act]').filter(e => ACTS[e.dataset.act]).map(el => ({ el, key: el.dataset.act, ...ACTS[el.dataset.act] }));
  const mix = { oil: 1, water: 1, intake: 1, exhaust: 1, start: 1, charge: 0 };
  const name = key => { const h = $(`[data-act="${key}"] h1, [data-act="${key}"] h2`); if (!h) return ''; const c = h.cloneNode(true); c.querySelector('small')?.remove(); return c.textContent.replace(/\s+/g, ''); };
  const tabs = $$('.mt-tabs a').map(a => ({ a, to: document.getElementById(a.hash.slice(1)) }));

  /* ---------- where the van sits on the sheet ---------- */
  let sizes = [], H = 1, W = 1, top0 = 76, dockH = 1;
  const measure = () => {
    wide = wideQuery.matches; const r = $('.mt-ruler').getBoundingClientRect(); H = r.height; W = world.clientWidth; top0 = innerHeight - H; dockH = Math.round(H * .4);
    view.style.setProperty('--dock', `${dockH}px`); main.classList.toggle('is-wide', wide);
    sizes = acts.map(a => ({ top: a.el.getBoundingClientRect().top + scrollY, h: a.el.offsetHeight }));
    const paperTop = paper.getBoundingClientRect().top + scrollY; sizes.paper = paperTop; sizes.tabs = tabs.map(t => t.to.getBoundingClientRect().top + scrollY);
    if (scene) scene.lens(null, wide ? Math.min(150, H * .19) : 78);
  };
  const areaFor = (key, e, next) => {
    if (mode === 'free') return wide ? { cx: .42, cy: .46, w: .74, h: .74 } : { cx: .5, cy: .3, w: 1, h: .5 };
    if (mode === 'dock') return wide ? { cx: .785, cy: .36, w: .41, h: .6 } : { cx: .5, cy: .19, w: 1.02, h: .58 };
    const of = k => k === 'hero' ? (wide ? { cx: .645, cy: .56, w: .66, h: .9 } : { cx: .5, cy: .77, w: 1.04, h: .66 }) : wide ? { cx: .655, cy: .5, w: .62, h: .86 } : { cx: .5, cy: .275, w: 1.04, h: .66 };
    const a = of(key), b = of(next); return Object.fromEntries(Object.keys(a).map(k => [k, lerp(a[k], b[k], e)]));
  };

  /* ---------- the tour ---------- */
  const ease = t => t * t * (3 - 2 * t);
  let lastAct = ''; const heroCopy = $('.mt-hero-copy');
  const enter = key => {
    if (key === lastAct) return; const from = lastAct; lastAct = key;
    main.dataset.now = key; plate.textContent = name(key) || '部品表と点検';
    if (!scene) return;
    if (from === 'crank') { scene.hold(null); $('[data-auto]').hidden = true; }
    if (from === 'transfer') setDrive(4);
    if (from === 'front-suspension') { scene.steer(0); $('[data-steer]').value = 0; pedal(false); }
    if (from === 'battery') { stopStart(); scene.spin(1); }
    if (key === 'battery') { resetStart(); }
  };
  const update = () => {
    const y = scrollY, line = y + top0 + H * (wide ? .5 : .62);
    let i = 0; while (i < acts.length - 1 && line >= sizes[i + 1].top) i++;
    const u = clamp((line - sizes[i].top) / sizes[i].h), next = Math.min(i + 1, acts.length - 1);
    const e = i === next ? 0 : ease(clamp((u - (i ? .66 : .72)) / (i ? .34 : .28)));
    const docked = y + top0 + (wide ? H * .55 : dockH + 2) >= sizes.paper, a = acts[i], b = acts[next];
    if (mode !== 'free') setMode(docked ? 'dock' : 'tour');
    let t = 0; sizes.tabs.forEach((v, k) => { if (y + top0 + H * .5 >= v) t = k; });
    if (tabs[t].a.getAttribute('aria-current') !== 'true') tabs.forEach((x, k) => k === t ? x.a.setAttribute('aria-current', 'true') : x.a.removeAttribute('aria-current'));
    heroCopy.style.opacity = !wide && i === 0 ? 1 - clamp(e * 4) : 1; heroCopy.style.visibility = !wide && i === 0 && e > .25 ? 'hidden' : '';
    enter(docked ? 'atlas' : e > .5 ? b.key : a.key);
    if (!scene) return;
    scene.area(areaFor(a.key, e, b.key));
    if (mode !== 'tour') return;
    const live = e > .5 ? b : a, look = {};
    for (const k in BASE) look[k] = lerp(a.look[k] ?? BASE[k], b.look[k] ?? BASE[k], e) * (mix[k] ?? 1);
    if (live.key === 'battery') look.charge = mix.charge;
    look.internal = live.look.internal ? 1 : 0;
    // The drawing turns into metal first; only then does the body lift away.
    if (a.key === 'hero') { look.scan = lerp(3, -3, clamp(e * 1.15)); look.floor = clamp(e * 2 - 1); look.ghost = 1; look.lens = 1 - clamp(e * 3); }
    if (a.key === 'body') { look.ghost = 1 - clamp(e * 2.2); look.lines = .5 * clamp(e * 3); look.open = clamp(e * 2 - 1); }
    const turn = (b.pose.az - a.pose.az + 540) % 360 - 180, sway = moving() ? (u - .4) * 9 : 0;
    scene.tour({ look, focus: live.focus || null, labels: e > .12 && e < .88 ? [] : wide ? live.labels : live.labels.slice(0, 3), spread: live.spread || 1,
      pose: { az: a.pose.az + turn * e + sway * (1 - e), el: lerp(a.pose.el, b.pose.el, e), d: lerp(a.pose.d, b.pose.d, e), t: a.pose.t.map((v, k) => lerp(v, b.pose.t[k], e)) } });
  };
  const setMode = next => {
    if (next === mode) return; const was = mode; mode = next;
    for (const m of ['tour', 'dock', 'free']) { view.classList.toggle('is-' + m, m === next); stage.classList.toggle('on-' + m, m === next); }
    if (!scene) return;
    if (next !== 'tour') {
      scene.tour(null);
      if (!toolReady && next === 'dock') { toolReady = true; scene.setView('explode'); }
    }
    if (was === 'free' || next === 'free') { scene.snap(); }
    clip();
  };
  const clip = () => { if (scene) scene.sparse = mode === 'dock' || (mode === 'free' && !wide); if (scene) scene.clip = mode === 'dock' ? (wide ? [W * .585, 60, W - 10, H - 250] : [0, 0, W, dockH]) : mode === 'free' ? null : wide ? [0, 40, W - 30, H - 20] : [0, 16, W, H * .55]; };

  let ticking = false, moved = 0, lastY = scrollY;
  addEventListener('scroll', () => {
    moved += Math.abs(scrollY - lastY); lastY = scrollY;
    if (moved > 70) { moved = 0; if (mode === 'tour') scene?.release(); }
    if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; update(); }); }
  }, { passive: true });
  const relayout = () => { measure(); clip(); update(); };
  new ResizeObserver(relayout).observe(flow); addEventListener('resize', relayout, { passive: true });

  /* ---------- the lens on the first drawing ---------- */
  let pointerAt = -1e9;
  view.addEventListener('pointermove', e => { if (mode !== 'tour' || lastAct !== 'hero' || !scene) return; const r = box.getBoundingClientRect(); pointerAt = performance.now(); scene.lens([e.clientX - r.left, e.clientY - r.top]); }, { passive: true });
  world.addEventListener('pointermove', e => { if (mode !== 'tour' || lastAct !== 'hero' || !scene || view.contains(e.target)) return; const r = box.getBoundingClientRect(); pointerAt = performance.now(); scene.lens([e.clientX - r.left, e.clientY - r.top]); }, { passive: true });
  let turnShown = -1, start = 0;
  const onframe = ({ phase, lens }) => {
    if (lastAct === 'hero' && mode === 'tour' && performance.now() - pointerAt > (finger.matches ? 1500 : 3500)) {
      const a = areaFor('hero', 0, 'hero'), s = moving() ? performance.now() / 2600 - start : -.5, k = wide ? .14 : .26;
      scene.lens([W * (a.cx - (wide ? .035 : .06) + Math.sin(s) * k), H * (a.cy + (wide ? .045 : .03) - Math.sin(s) * (wide ? .015 : .008))]);
    }
    const r = lens.r; lensRing.style.opacity = r > 6 ? 1 : 0; if (r > 6) lensRing.style.transform = `translate(${lens.x.toFixed(1)}px,${lens.y.toFixed(1)}px) scale(${(r / 100).toFixed(3)})`;
    if (lastAct === 'crank') {
      const deg = Math.round(((phase / Math.PI * 180) % 720 + 720) % 720); if (deg === turnShown) return; turnShown = deg;
      $('[data-crank]').textContent = `${deg}°`; $('[data-cam]').textContent = `${Math.round(deg / 2)}°`; $('[data-stroke]').textContent = ['吸気', '圧縮', '膨張', '排気'][Math.min(3, Math.floor(deg / 180))];
      const range = $('[data-turn]'); if ($('[data-auto]').hidden) range.value = deg;
    }
  };

  /* ---------- something to try in each system ---------- */
  $('[data-turn]').addEventListener('input', e => { scene?.hold(e.target.value / 180 * Math.PI); $('[data-auto]').hidden = false; e.target.setAttribute('aria-valuetext', `${e.target.value}度`); tried('crank'); });
  $('[data-auto]').addEventListener('click', e => { scene?.hold(null); if (!moving()) document.dispatchEvent(new CustomEvent('mt:motion', { detail: true })); e.currentTarget.hidden = true; });
  const press = (list, on) => list.forEach(b => b.setAttribute('aria-pressed', String(b === on)));
  const setDrive = n => { press($$('[data-drive]'), $(`[data-drive="${n}"]`)); scene?.twoWheel(n === 2); $('[data-drive-text]').textContent = n === 2 ? '後ろの2輪へ伝わります。' : '前後4つの車輪へ伝わります。'; };
  $$('[data-drive]').forEach(b => b.addEventListener('click', () => { setDrive(+b.dataset.drive); tried('drive'); }));
  $('[data-steer]').addEventListener('input', e => { const v = +e.target.value; scene?.steer(-v / 100 * .52); e.target.setAttribute('aria-valuetext', Math.abs(v) < 4 ? 'まっすぐ' : v < 0 ? '左' : '右'); tried('steer'); });
  const pedalButton = $('[data-pedal]');
  const pedal = on => { pedalButton.setAttribute('aria-pressed', String(on)); pedalButton.textContent = on ? 'ブレーキを離す' : 'ブレーキを踏む'; scene?.pedal(on); };
  pedalButton.addEventListener('click', () => { pedal(pedalButton.getAttribute('aria-pressed') !== 'true'); tried('brake'); });
  for (const [key, pair] of [['fluid', ['oil', 'water']], ['gas', ['intake', 'exhaust']]]) $$(`[data-${key}]`).forEach(b => b.addEventListener('click', () => {
    press($$(`[data-${key}]`), b); for (const k of pair) mix[k] = b.dataset[key] === 'both' || b.dataset[key] === k ? 1 : 0; update(); tried(key);
  }));
  let timers = [];
  const keyButton = $('[data-start]'), keyText = $('[data-start-text]');
  const stopStart = () => { timers.forEach(clearTimeout); timers = []; };
  const resetStart = () => { stopStart(); mix.start = 1; mix.charge = 0; scene?.spin(0); keyText.textContent = '12Vバッテリーから、スターターへ。'; keyButton.textContent = 'エンジンをかける'; };
  keyButton.addEventListener('click', () => {
    resetStart(); update(); tried('start'); keyButton.classList.add('on');
    timers = [[700, () => { scene?.spin(.45); keyText.textContent = 'スターターがクランクを回して、始動。'; }], [2100, () => { scene?.spin(1.4); mix.start = 0; mix.charge = 1; update(); keyButton.classList.remove('on'); keyText.textContent = 'エンジンが回ると、オルタネーターが発電します。'; keyButton.textContent = 'もう一度かける'; }]].map(([ms, f]) => setTimeout(f, ms));
  });

  /* ---------- free view: the whole window, every control ---------- */
  let opener = null; const others = () => [...document.body.children].filter(e => !e.contains(main) && e.tagName !== 'SCRIPT').concat([...main.children].filter(e => e !== world), flow, $('.mt-tabs'));
  const VIEW = { hero: 'exterior', body: 'exterior', open: 'engine', crank: 'engine', transfer: 'underbody', 'front-suspension': 'underbody', 'oil-pump': 'engine', 'exhaust-fittings': 'underbody', battery: 'engine', explode: 'explode' };
  const openFree = keep => {
    if (!scene || mode === 'free') return; opener = document.activeElement;
    if (!keep && mode === 'tour') scene.setView(VIEW[lastAct] || 'exterior');
    toolReady = true; setMode('free'); root.classList.add('mt-locked'); others().forEach(e => { e.inert = true; });
    scene.area(areaFor(), true); $('[data-free=close]').focus({ preventScroll: true }); tried('free');
  };
  const closeFree = () => {
    if (mode !== 'free') return; if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    root.classList.remove('mt-locked'); others().forEach(e => { e.inert = false; }); $('#rotate').setAttribute('aria-pressed', 'false'); scene.rotate(false); setMode('tour'); relayout(); scene.snap(); opener?.focus?.({ preventScroll: true });
  };
  $$('[data-free=open]').forEach(b => b.addEventListener('click', () => openFree(false))); $('[data-free=close]').addEventListener('click', closeFree);
  addEventListener('keydown', e => { if (e.key === 'Escape') closeFree(); });
  document.addEventListener('mt:show3d', () => { if (mode === 'tour') openFree(true); }); document.addEventListener('mt:close3d', closeFree);
  $$('[data-zoom]').forEach(b => b.addEventListener('click', () => scene?.zoom(+b.dataset.zoom)));
  $('#fullscreen').addEventListener('click', async () => {
    if (mode !== 'free') openFree(true);
    try { if (document.fullscreenElement) await document.exitFullscreen(); else if (view.requestFullscreen) await view.requestFullscreen(); } catch { /* the free view already fills the window */ }
  });

  /* ---------- one switch for all motion, shared with the other pages ---------- */
  const still = $('[data-motion]');
  const showStill = () => { still.setAttribute('aria-pressed', String(moving())); $('span', still).textContent = moving() ? '動きを止める' : '動きを再開する'; still.setAttribute('aria-label', $('span', still).textContent); };
  still.addEventListener('click', () => { const on = !moving(); root.classList.toggle('mo', on); try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ } showStill(); document.dispatchEvent(new CustomEvent('mt:motion', { detail: on })); scene?.wake(); update(); });
  showStill();

  document.addEventListener('mt:scene', e => {
    scene = e.detail;
    if (!scene) { root.classList.add('mt-no3d'); $$('.mt-shot-js').forEach(i => { i.src = i.dataset.src; i.loading = 'lazy'; i.hidden = false; }); measure(); return; }
    window.mtScene = scene; scene.onframe = onframe; start = performance.now() / 2600 + 1.1; root.classList.add('mt-3d'); const key = lastAct; lastAct = ''; mode === 'dock' && (toolReady = true, scene.setView('explode')); measure(); clip(); update(); if (key === 'battery') resetStart(); scene.snap();
  });
  $('#vehicle').addEventListener('webglcontextlost', () => { closeFree(); root.classList.add('mt-no3d'); root.classList.remove('mt-3d'); });
  measure(); update();
})();
