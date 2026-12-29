'use strict';
/* Reel Make page. No dependencies. The scroll is never taken over: pinned scenes are position:sticky and this file turns the
   scroll position into transforms, classes and clip-paths. One rAF loop, asleep when nothing on screen needs it. */
(() => {
  const root = document.documentElement, main = document.querySelector('.rm'), data = main && main.querySelector('[data-page]');
  if (!data) return;
  // The words come from the page: scripts/reelmake/build.py writes them in the page's language.
  const PAGE = JSON.parse(data.textContent), CLIPS = PAGE.clips;
  // Chinese and Japanese are typed letter by letter; other languages word by word, so joined scripts stay joined.
  const pieces = text => PAGE.letters ? [...text] : text.match(/\s*\S+\s*/g) || [];
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, span = (v, a, b) => clamp((v - a) / (b - a));
  const inOut = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, out = t => 1 - Math.pow(1 - t, 3);
  const moving = () => root.classList.contains('mo');
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'reelmake_demo_use', { app: 'reelmake', demo }); };
  const TOTAL = CLIPS.reduce((s, c) => s + c[0], 0), CUT = .55;

  /* ---------- the player: six stacked photos become one film ---------- */
  const MOVE = {
    none: () => 'none', kenburns: (x, k) => `scale(${1.08 + x * .16}) translate(${(k % 2 ? -1 : 1) * lerp(2.5, -2.5, x)}%,${lerp(2, -2, x)}%)`,
    zoomIn: x => `scale(${1 + x * .3})`, zoomOut: x => `scale(${1.3 - x * .3})`,
    panL: x => `scale(1.24) translateX(${lerp(9, -9, x)}%)`, panR: x => `scale(1.24) translateX(${lerp(-9, 9, x)}%)`, panU: x => `scale(1.24) translateY(${lerp(9, -9, x)}%)`, panD: x => `scale(1.24) translateY(${lerp(-9, 9, x)}%)`,
  };
  const DARK = ['#0a0e22', '#0a72f5', '#b537f2', '#ff2d68'], PALE = ['#ffffff', '#ffd000', '#3ce0a0'];
  class Reel {
    constructor(el) {
      this.el = el; this.f = $$('.rm-f', el); this.im = this.f.map(f => $('img', f)); this.cap = $('.rm-cap', el); this.flash = $('.rm-flash', el);
      this.order = CLIPS.map((_, i) => i); this.motion = 'kenburns'; this.trans = 'slide'; this.t = 0; this.shown = -1; this.lit = -1; this.on = false; this.voice = true;
      new IntersectionObserver(([e]) => { this.on = e.isIntersecting; if (this.on) { this.im.forEach(i => { i.loading = 'eager'; }); wake(); } }, { rootMargin: '80px' }).observe(el);
    }
    style(name, color) {
      this.cap.dataset.style = name;
      Object.entries({ '--c': color, '--on': DARK.includes(color) ? '#fff' : '#0a0e22', '--dark': PALE.includes(color) ? '#0a0e22' : color }).forEach(([k, v]) => this.cap.style.setProperty(k, v));
    }
    pop() { this.cap.classList.remove('pop'); if (this.live && moving()) { void this.cap.offsetWidth; this.cap.classList.add('pop'); } }
    at(t) { let n = 0, s = 0; while (n < 5 && t >= s + CLIPS[this.order[n]][0]) s += CLIPS[this.order[n++]][0]; return [n, s]; }
    start(pos) { return this.order.slice(0, pos).reduce((s, k) => s + CLIPS[k][0], 0); }
    words(c) {
      if (c === this.shown) return; this.shown = c; this.lit = -1;
      this.cap.replaceChildren(...CLIPS[c][1].split('|').map(l => { const s = document.createElement('span'); s.append(...pieces(l).map(ch => Object.assign(document.createElement('i'), { textContent: ch }))); return s; }));
      this.chars = $$('i', this.cap); this.pop();
    }
    draw(t) {
      this.t = t = ((t % TOTAL) + TOTAL) % TOTAL;
      const [n, s] = this.at(t), c = this.order[n], len = CLIPS[c][0], next = this.order[(n + 1) % 6], left = s + len - t;
      const q = this.trans === 'none' ? 0 : inOut(clamp(1 - left / CUT)), go = MOVE[this.motion]; let flash = 0;
      this.f.forEach((f, i) => { const v = i === c || (q > 0 && i === next); if (f.classList.contains('on') !== v) f.classList.toggle('on', v); if (v) f.style.cssText = `z-index:${i === c ? 1 : 2}`; });
      this.im[c].style.transform = go((t - s + CUT) / (len + CUT), c);
      if (q > 0) {
        this.im[next].style.transform = go((CUT - left) / (CLIPS[next][0] + CUT), next); const A = this.f[c].style, B = this.f[next].style;
        if (this.trans === 'fade') B.opacity = q;
        else if (this.trans === 'slide') { A.transform = `translateX(${-q * 100}%)`; B.transform = `translateX(${(1 - q) * 100}%)`; }
        else if (this.trans === 'wipe') B.clipPath = `inset(0 0 0 ${(1 - q) * 100}%)`;
        else if (this.trans === 'zoom') { A.transform = `scale(${1 + q * 1.6})`; A.opacity = 1 - q; A.zIndex = 3; }
        else if (this.trans === 'spin') { B.transform = `rotate(${(1 - q) * -110}deg) scale(${.4 + q * .6})`; B.opacity = Math.min(1, q * 2); }
        else if (this.trans === 'mask') B.clipPath = `circle(${q * 105}%)`;
        else if (this.trans === 'flash') { B.opacity = q > .5 ? 1 : 0; flash = 1 - Math.abs(q - .5) * 2; }
      }
      if (this.fl !== flash) { this.fl = flash; this.flash.style.cssText = flash ? `opacity:${flash};z-index:5` : ''; }
      this.words(left < CUT * .4 && this.trans !== 'none' ? next : c);
      const k = this.voice && this.shown === c ? Math.round(span(t - s, .25, len * .82) * this.chars.length) : 0;
      if (k !== this.lit) { this.lit = k; this.chars.forEach((e, i) => e.classList.toggle('k', i < k)); }
    }
  }

  /* ---------- one loop ---------- */
  let raf = 0, last = 0, pos = scrollY;
  const wake = () => { if (moving() && !raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  const { hero, build, bench } = Object.fromEntries($$('[data-reel]').map(el => [el.dataset.reel, new Reel(el)]));
  hero.live = bench.live = true; hero.t = hero.start(3) + .3; hero.trans = 'zoom'; hero.style('hormozi', '#ffe14d'); build.style('hormozi', '#3ce0a0');
  function tick(now) {
    const dt = clamp((now - last) / 1000, 0, .05); last = now; let busy = false;
    if (document.hidden || !moving()) { raf = 0; return; }
    const gap = scrollY - pos; if (gap) { pos = Math.abs(gap) < .5 ? scrollY : pos + gap * (1 - Math.exp(-dt * 13)); scenes(pos); busy = true; }
    for (const r of [hero, bench]) if (r.on) { r.draw(r.t + dt * 1.7); busy = true; }
    if (sway()) busy = true;
    raf = busy ? requestAnimationFrame(tick) : 0;
  }
  document.addEventListener('visibilitychange', wake);

  /* ---------- reveal and sleeping loops ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -9% 0px', threshold: .08 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const live = new IntersectionObserver(l => l.forEach(e => e.target.classList.toggle('asleep', !e.isIntersecting)), { rootMargin: '60px' });
  $$('[data-live]').forEach(el => live.observe(el));

  /* ---------- bench: tabs ---------- */
  const tabs = $$('[role=tab]'), panels = $$('[role=tabpanel]');
  const openTab = (i, focus) => { tabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; panels[k].hidden = k !== i; }); if (focus) tabs[i].focus(); };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => openTab(i));
    t.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); openTab((i + d + 4) % 4, true); } });
  });

  /* ---------- bench: choices ---------- */
  const look = { style: 'hormozi', color: '#ffffff' }; bench.style(look.style, look.color);
  const pressed = (group, b) => $$(group).forEach(o => o.setAttribute('aria-pressed', o === b));
  $$('[data-set]').forEach(b => b.addEventListener('click', () => {
    const { set, v } = b.dataset; pressed(`[data-set=${set}]`, b); tried(set);
    if (set === 'motion') bench.motion = v;
    else if (set === 'trans') { bench.trans = v; const [n, s] = bench.at(bench.t); if (moving()) bench.t = s + CLIPS[bench.order[n]][0] - CUT - .25; }
    else { look[set] = v; bench.style(look.style, look.color); bench.pop(); }
    if (moving()) wake(); else bench.draw(bench.start(3) + 1.6);
  }));

  /* ---------- bench: order. Drag, arrow keys, or the two buttons ---------- */
  const list = $('[data-order]'), items = () => $$('li', list); let sel = null, drag = null;
  const number = () => {
    items().forEach((li, i) => { $('b', li).textContent = i + 1; const b = $('button', li); b.setAttribute('aria-label', `${i + 1}. ${b.dataset.alt}`); });
    bench.order = items().map(li => +li.dataset.k);
  };
  const glide = change => {  // the others slide over from where they were
    const was = new Map(items().map(li => [li, li.getBoundingClientRect()])); change();
    if (moving()) items().forEach(li => {
      if (drag && li === drag.li) return;
      li.classList.remove('glide'); li.style.transform = '';
      const a = was.get(li), b = li.getBoundingClientRect(); if (a.left === b.left && a.top === b.top) return;
      li.style.transform = `translate(${a.left - b.left}px,${a.top - b.top}px)`; void li.offsetWidth; li.classList.add('glide'); li.style.transform = '';
    });
    number();
  };
  const pick = li => { items().forEach(o => o.classList.toggle('sel', o === li)); sel = li; };
  const replay = from => { if (moving()) { bench.t = bench.start(from); wake(); } else bench.draw(bench.start(from) + 1.4); };
  const shift = (li, d) => { const all = items(), i = all.indexOf(li), j = clamp(i + d, 0, 5); if (i === j) return; glide(() => list.insertBefore(li, d > 0 ? all[j].nextSibling : all[j])); replay(j); tried('order'); };
  list.addEventListener('click', e => { const li = e.target.closest('li'); if (!li || (drag && drag.moved)) return; pick(li); replay(items().indexOf(li)); });
  list.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key], li = e.target.closest('li'); if (d && li) { e.preventDefault(); pick(li); shift(li, d); $('button', li).focus(); } });
  $$('[data-shift]').forEach(b => b.addEventListener('click', () => { if (!sel) pick(items()[0]); shift(sel, +b.dataset.shift); }));
  $('[data-reset]').addEventListener('click', () => { glide(() => items().sort((a, b) => a.dataset.k - b.dataset.k).forEach(li => list.append(li))); replay(0); });
  list.addEventListener('pointerdown', e => { const li = e.target.closest('li'); if (li && !e.button) drag = { li, x: e.clientX, y: e.clientY, id: e.pointerId, moved: false }; });
  addEventListener('pointermove', e => {
    if (!drag || drag.done || e.pointerId !== drag.id) return;
    const { li } = drag;
    if (!drag.moved) {
      if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 7) return;
      const r = li.getBoundingClientRect(); Object.assign(drag, { moved: true, gx: drag.x - r.left, gy: drag.y - r.top });
      li.classList.remove('glide'); li.classList.add('drag'); pick(li);
    }
    // offsetLeft/Top are the resting places: photos that are still sliding do not confuse the search.
    const r = list.getBoundingClientRect(), w = li.offsetWidth, h = li.offsetHeight, x = e.clientX - drag.gx - r.left, y = e.clientY - drag.gy - r.top;
    const over = items().find(o => o !== li && Math.abs(x - o.offsetLeft) < w * .5 && Math.abs(y - o.offsetTop) < h * .6);
    if (over) { const all = items(); glide(() => list.insertBefore(li, all.indexOf(over) > all.indexOf(li) ? over.nextSibling : over)); }
    li.style.transform = `translate(${x - li.offsetLeft}px,${y - li.offsetTop}px) scale(1.08) rotate(-2deg)`;
  });
  const drop = e => {
    if (!drag || e.pointerId !== drag.id || drag.done) return;
    const d = drag; d.done = true;
    if (d.moved) { d.li.classList.remove('drag'); if (moving()) d.li.classList.add('glide'); d.li.style.transform = ''; replay(items().indexOf(d.li)); tried('order'); }
    setTimeout(() => { if (drag === d) drag = null; }, 0);  // after the click that follows
  };
  addEventListener('pointerup', drop); addEventListener('pointercancel', drop);

  /* ---------- voice pace ---------- */
  const LINES = PAGE.lines;
  const line = $('[data-line]'); let reading = 0, pace = 1;
  const read = n => {
    pace = n; clearInterval(reading); line.textContent = LINES[n]; $('.rm-bars').style.setProperty('--sp', [.65, 1, 1.7][n]);
    if (!moving()) return;
    line.replaceChildren(...pieces(LINES[n]).map(c => Object.assign(document.createElement('i'), { textContent: c }))); const ch = [...line.children]; let i = 0;
    reading = setInterval(() => { if (i >= ch.length) clearInterval(reading); else ch[i++].className = 'k'; }, [150, 100, 62][n] * (PAGE.letters ? 1 : 2.4));
  };
  $$('[data-speed]').forEach(b => b.addEventListener('click', () => { pressed('[data-speed]', b); read(+b.dataset.speed); tried('pace'); }));
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { o.disconnect(); read(pace); } }, { threshold: .7 }).observe(line);

  /* ---------- aspect ratio ---------- */
  $$('[data-ratio]').forEach(b => b.addEventListener('click', () => { pressed('[data-ratio]', b); $('[data-frame]').dataset.r = b.dataset.ratio; tried('ratio'); }));

  /* ---------- film of screens: native scrolling ---------- */
  const film = $('[data-film]'), figs = $$('figure', film), arrows = $('.rm-nav');
  const fits = () => arrows.hidden = film.scrollWidth <= film.clientWidth + 1; fits(); addEventListener('resize', fits); addEventListener('load', fits);
  const step = d => film.scrollBy({ left: d * Math.abs(figs[1].offsetLeft - figs[0].offsetLeft) * (innerWidth > 1000 ? 2 : 1), behavior: moving() ? 'smooth' : 'instant' });
  $$('[data-go]').forEach(b => b.addEventListener('click', () => step(+b.dataset.go)));
  film.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); step(d); } });

  /* ---------- dock: the page's own timeline ---------- */
  const dock = $('[data-dock]'), segs = $$('[data-seg]'), nav = $('[data-segs]'), code = $('[data-code]'), TRACKS = ['#ff2d68', '#ffe14d', '#3ce0a0', '#b98cff'];
  const links = segs.map((s, i) => { const a = document.createElement('a'), l = document.createElement('span'); a.href = '#' + s.id; a.style.setProperty('--c', TRACKS[i % 4]); l.textContent = s.dataset.seg; a.append(document.createElement('i'), l); return a; });
  const head = document.createElement('u'); nav.append(...links, head); dock.hidden = false;
  // Section names that do not fit are left out altogether rather than shown half.
  const fitDock = () => { dock.classList.remove('bare'); dock.classList.toggle('bare', links.some(a => a.lastChild.scrollWidth > a.clientWidth)); };

  /* ---------- measuring ---------- */
  const sb = $('[data-pin=build]'), sd = $('[data-pin=depth]'), pin = $('.rm-pin', sb), prints = $$('[data-print]'), slots = $$('.rm-tk.v li i', sb), caps = $$('.rm-tk.t li', sb), svgN = $('.rm-tk.n svg'), svgM = $('.rm-tk.m svg');
  const ph = $('.rm-head i', sb), steps = $$('.rm-steps li'), script = $$('.rm-script li'), letters = script.map(li => $$('i', li));
  const layers = $$('.rm-l'), frameL = $('.rm-layers'), says = $$('.rm-depth h2 span'), note = $('.rm-depth-note'), drift = $$('[data-drift]'), bin = $('.rm-bin');
  const SPOT = [[.52, .1, -9], [.74, .04, 6], [.87, .34, -5], [.6, .43, 8], [.42, .5, -7], [.78, .62, 10]], SPOT_M = [[.02, .33, -9], [.37, .31, 5], [.71, .34, -6], [.06, .6, 7], [.4, .57, -5], [.72, .62, 9]];
  const box = new Map(); let vh = 0, vw = 0, headH = 76, total = 1, spots = [];
  const measure = () => {
    vh = innerHeight; vw = root.clientWidth; headH = parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76;
    [sb, sd, bin, ...segs].forEach(el => { const r = el.getBoundingClientRect(); box.set(el, [r.top + scrollY, r.height]); });
    total = Math.max(1, root.scrollHeight - vh); links.forEach((a, i) => a.style.setProperty('--w', Math.round(Math.sqrt(box.get(segs[i])[1]))));
    const p = pin.getBoundingClientRect(), pw = clamp(vw * .115, 92, 168); pin.style.setProperty('--pw', `${pw}px`);
    spots = slots.map((s, i) => { const r = s.getBoundingClientRect(), [x, y, a] = (vw > 720 ? SPOT : SPOT_M)[i]; return { x: x * p.width, y: y * (p.height - 64), a, tx: r.left - p.left + r.width / 2 - pw / 2, ty: r.top - p.top + r.height / 2 - pw * 7 / 9, s: r.height / (pw * 14 / 9) }; });
  };
  const part = (el, y) => { const [t, h] = box.get(el); return clamp((y + headH - t) / Math.max(1, h - (vh - headH))); };
  const near = (el, y) => { const [t, h] = box.get(el); return y > t - vh * 1.1 && y < t + h; };
  const shown = new Map(), setO = (el, v) => { v = Math.round(v * 500) / 500; if (shown.get(el) !== v) { shown.set(el, v); el.style.setProperty('--o', v); } };

  /* ---------- scroll scenes ---------- */
  const T = { pick: .13, line: .3, script: .5, voice: .64, music: .75 }, typed = [];
  function drawBuild(p) {
    prints.forEach((el, i) => {
      const s = spots[i], a = T.pick + i * .02, q = inOut(span(p, a, a + .1)), lift = Math.sin(q * Math.PI) * -46;
      el.style.transform = `translate(${lerp(s.x, s.tx, q).toFixed(1)}px,${(lerp(s.y, s.ty, q) + lift).toFixed(1)}px) scale(${lerp(1, s.s, q).toFixed(3)}) rotate(${lerp(s.a, 0, q).toFixed(2)}deg)`;
      el.style.opacity = 1 - span(q, .93, 1); setO(slots[i], out(span(p, a + .088, a + .125)));
    });
    const w = span(p, T.line + .02, T.script - .02) * 6;
    letters.forEach((l, i) => {
      const n = Math.round(clamp(w - i) * l.length); setO(caps[i], out(clamp((w - i - .55) * 2.6)));
      if (typed[i] !== n) { typed[i] = n; l.forEach((c, k) => c.classList.toggle('w', k < n)); script[i].classList.toggle('w', n > 0); }
    });
    setO(svgN, span(p, T.script + .02, T.voice - .01)); setO(svgM, span(p, T.voice + .02, T.music - .01));
    const at = p < T.pick ? 0 : p < T.line ? 1 : p < T.script ? 2 : p < T.voice ? 3 : p < T.music ? 4 : 5;
    steps.forEach((s, i) => { s.classList.toggle('on', i === at); s.classList.toggle('past', i < at); });
    // The monitor shows whatever the current step is making.
    const done = [0, span(p, T.pick, T.line), w / 6, span(p, T.script + .02, T.voice - .01), span(p, T.voice + .02, T.music - .01), span(p, T.music + .02, .985)][at], time = done * TOTAL * .999;
    build.trans = at < 4 ? 'none' : 'slide'; build.motion = at < 5 ? 'none' : 'kenburns'; build.voice = at !== 2; build.cap.style.opacity = at < 2 ? 0 : 1;
    build.draw(time); ph.style.transform = `translateX(${(time / TOTAL * 100).toFixed(2)}%)`;
    const [n] = build.at(time); script.forEach((li, i) => li.classList.toggle('now', at > 1 && i === n));
  }
  const cam = { x: 0, y: 0, tx: 0, ty: 0, p: 0 };
  function drawDepth(p) {
    cam.p = p; const open = inOut(span(p, .2, .42)) * (1 - inOut(span(p, .58, .76))), go = inOut(span(p, .7, 1)), wob = Math.sin(p * 9) * .5, k = vw > 720 ? 1 : .62;
    const ry = open * (vw > 720 ? -38 : -30) + cam.x * 7 * (1 - open * .5), rx = open * 16 - cam.y * 5;
    [[-150, 0, 1.04, 1.16], [20, 14, 1, 1.3], [210, 34, 1.03, 1.62]].forEach(([z, par, s0, s1], i) => {
      const px = (cam.x + wob * go) * -par * k, py = cam.y * -par * .5 * k + go * [0, 34, 70][i] * k;
      layers[i].style.transform = `perspective(1500px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateZ(${(z * open * k).toFixed(1)}px) translate(${px.toFixed(1)}px,${py.toFixed(1)}px) scale(${(lerp(s0, s1, go) * (1 - open * .2)).toFixed(4)})`;
      layers[i].style.setProperty('--edge', (open * .9).toFixed(2));
    });
    frameL.style.setProperty('--clip', `${(-open * 70).toFixed(1)}%`);
    const at = p < .2 ? 0 : p < .66 ? 1 : 2; says.forEach((s, i) => s.classList.toggle('on', i === at)); note.classList.toggle('on', p > .3);
  }
  function sway() {
    const dx = cam.tx - cam.x, dy = cam.ty - cam.y; if (Math.abs(dx) + Math.abs(dy) < .002) return false;
    cam.x += dx * .09; cam.y += dy * .09; if (near(sd, pos)) drawDepth(cam.p); return true;
  }
  $('[data-look]').addEventListener('pointermove', e => { if (moving()) { cam.tx = e.clientX / vw * 2 - 1; cam.ty = e.clientY / vh * 2 - 1; wake(); } }, { passive: true });
  $('[data-look]').addEventListener('pointerleave', () => { cam.tx = cam.ty = 0; wake(); });
  function drawDock(y) {
    const mid = y + headH + 40; let at = 0, u = 0;
    segs.forEach((s, i) => { const [t, h] = box.get(s), o = y >= total - 2 ? 1 : clamp((mid - t) / h); setO(links[i], o); if (mid >= t || y >= total - 2) { at = i; u = o; } });
    links.forEach((a, i) => { if (a.classList.contains('now') !== (i === at)) { a.classList.toggle('now', i === at); if (i === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); } });
    head.style.transform = `translateX(${(links[at].offsetLeft + links[at].offsetWidth * u).toFixed(1)}px)`;
    const txt = `00:${String(Math.round(clamp(y / total) * 15)).padStart(2, '0')}`; if (code.textContent !== txt) code.textContent = txt;
  }
  function scenes(y) {
    if (near(sb, y)) drawBuild(part(sb, y));
    if (near(sd, y)) drawDepth(part(sd, y));
    if (near(bin, y)) {
      const [t, h] = box.get(bin), q = clamp((y + vh * .92 - t) / (h + vh * .72));
      drift.forEach(u => { u.style.transform = `translate3d(${(-Math.max(0, u.scrollWidth - vw) * (+u.dataset.drift > 0 ? q : 1 - q)).toFixed(1)}px,0,0)`; });
    }
    drawDock(y);
  }
  addEventListener('scroll', () => { if (moving()) wake(); else drawDock(scrollY); }, { passive: true });

  const still = () => {  // every scene finished, nothing moving
    [...prints, ...layers, ...drift].forEach(el => { el.style.transform = ''; }); build.cap.style.opacity = '';
    [hero, build, bench].forEach(r => { r.voice = true; r.im.forEach(i => { i.loading = 'eager'; }); r.draw(r.start(3) + 1.9); });
    clearInterval(reading); line.textContent = LINES[pace];
  };
  const refresh = () => {
    fitDock(); measure(); pos = scrollY;
    if (moving()) { scenes(pos); hero.draw(hero.t); bench.draw(bench.t); wake(); } else { still(); drawDock(pos); }
  };
  let soon = 0, lastW = innerWidth;
  addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - vh) < 140) return; lastW = innerWidth; clearTimeout(soon); soon = setTimeout(refresh, 120); }, { passive: true });
  addEventListener('load', refresh); new ResizeObserver(() => { measure(); drawDock(pos); }).observe(main);

  /* ---------- motion switch: shared with the home page ---------- */
  const toggle = $('[data-motion]'), label = () => { $('span', toggle).textContent = moving() ? PAGE.stop : PAGE.play; };
  label();
  toggle.addEventListener('click', () => {
    const here = segs.filter(s => s.getBoundingClientRect().top <= vh * .4).pop(), on = root.classList.toggle('mo');
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    label(); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY - headH, behavior: 'instant' });
    refresh();
  });
  root.classList.add('ready'); openTab(0); refresh();
})();
