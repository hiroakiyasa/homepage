'use strict';
/* /camping.html : the story around the 3D studio. No dependencies. The studio's own scripts are untouched; this file only
   calls its public window.hiaceAtelier (go, chooseLayout, setStep, mechanism). Scroll is never taken over: pinned scenes are
   position:sticky, and one rAF loop turns the scroll position into transforms and film frames. It sleeps when nothing moves. */
(() => {
  const root = document.documentElement, story = document.querySelector('[data-ca]'), after = document.querySelector('[data-ca-after]');
  if (!story) return;
  const $ = (s, p = document) => p.querySelector(s), $$ = (s, p = document) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), part = (v, a, b) => clamp((v - a) / (b - a));
  const moving = () => root.classList.contains('mo'), A = '/assets/camping-motion/';
  const studio = $('#hiace-atelier'), build = $('[data-build]'), dive = $('[data-dive]');
  const used = {}, tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'camping_demo_use', { demo }); };
  root.classList.add('ca-js'); root.classList.toggle('ca-on', moving());

  /* ---------- films: photographs of the studio, streamed step ends first ---------- */
  const small = Math.min(innerWidth, screen.width || innerWidth) < 760;
  class Film {
    constructor(name) { this.name = name; this.canvas = $(`[data-film="${name}"]`); this.ctx = this.canvas.getContext('2d'); this.blobs = new Map(); this.maps = new Map(); this.busy = new Set(); this.parts = {}; this.x = []; this.drawn = -1; this.want = 0; }
    load(n) { return this.parts[n] ||= this.stream(n).catch(() => { this.failed = true; }); }
    async stream(n) {
      const res = await fetch(`${A}${this.name}${small ? '-s' : ''}-${n}.film`); if (!res.ok) throw new Error(res.status);
      const reader = res.body.getReader(); let buf = new Uint8Array(0), head = null, at = 0, k = 0;
      for (;;) {
        const { done, value } = await reader.read(); if (done) break;
        const next = new Uint8Array(buf.length - at + value.length); next.set(buf.subarray(at)); next.set(value, buf.length - at); buf = next; at = 0;
        if (!head && buf.length > 4) { const len = new DataView(buf.buffer).getUint32(0, true); if (buf.length >= 4 + len) { head = JSON.parse(new TextDecoder().decode(buf.subarray(4, 4 + len))); at = 4 + len; this.x = head.x; if (this.canvas.width !== head.w) { this.canvas.width = head.w; this.canvas.height = head.h; } } }
        while (head && k < head.order.length && buf.length - at >= head.size[k]) { this.blobs.set(head.order[k], new Blob([buf.slice(at, at + head.size[k])], { type: 'image/webp' })); at += head.size[k]; k++; }
        wake();
      }
    }
    nearest(x) { let a = 0, b = this.x.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (this.x[m] <= x) a = m; else b = m; } return x - this.x[a] <= this.x[b] - x ? a : b; }
    show(x) {
      if (!this.x.length) return false;
      const i = this.want = this.nearest(x);
      for (let d = 0; d < 9; d++) for (const j of d ? [i + d, i - d] : [i]) this.decode(j);
      if (!this.maps.has(i)) for (let d = 1; d < 14; d++) { if (this.blobs.has(i - d)) { this.decode(i - d); break; } if (this.blobs.has(i + d)) { this.decode(i + d); break; } }
      let best = -1; for (const j of this.maps.keys()) if (best < 0 || Math.abs(j - i) < Math.abs(best - i)) best = j;
      if (best < 0) return false;
      if (best !== this.drawn) { this.drawn = best; this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height); this.ctx.drawImage(this.maps.get(best), 0, 0); }
      return true;
    }
    decode(j) {
      if (this.busy.size > 3 || this.busy.has(j) || this.maps.has(j) || !this.blobs.has(j)) return;
      this.busy.add(j);
      createImageBitmap(this.blobs.get(j)).then(map => {
        this.maps.set(j, map);
        while (this.maps.size > 26) { let far = j; for (const k of this.maps.keys()) if (Math.abs(k - this.want) > Math.abs(far - this.want)) far = k; this.maps.get(far).close(); this.maps.delete(far); if (far === j) break; }
      }, () => this.blobs.delete(j)).finally(() => { this.busy.delete(j); wake(); });
    }
  }
  const films = { build: new Film('build'), dive: new Film('dive') };

  /* ---------- 1. tape measure ---------- */
  const van = $('.ca-van'), lead = $('[data-lead]'), steps = $$('.ca-steps li'), prints = $$('.ca-prints figure').map(el => ({ el, a: +el.dataset.a, b: +el.dataset.b }));
  const pull = $('[data-pull]'), now = $('[data-now]'), blade = $('.ca-blade'), room = $('.ca-room'), caseEl = $('.ca-case'), LAST = 23;
  const FROM = .035, TO = .955;                          // the part of the scroll that pulls the tape
  pull.max = LAST;
  let active = -2, intro = null, snapped = false, travel = [0, 1];
  const say = n => n === 0 ? '工程0 空の荷室' : n === LAST ? '完成' : `工程${n} ${$('strong', steps[n]).textContent}`;
  const drawBuild = (x, atTop) => {
    blade.style.setProperty('--p', (x / LAST).toFixed(4)); room.style.opacity = part(x, 3, 15).toFixed(3);
    const n = x < .02 ? 0 : Math.min(LAST, Math.ceil(x - .02)), show = atTop ? -1 : n;
    const mark = n === LAST ? '完' : String(n).padStart(2, '0'); if (now.textContent !== mark) now.textContent = mark;
    if (show !== active) {
      active = show; lead.classList.toggle('off', !atTop); lead.inert = !atTop;
      steps.forEach((li, i) => li.classList.toggle('on', i === show)); prints.forEach(p => { p.el.classList.toggle('near', !atTop && n > p.a - 4 && n < p.b + 4); p.el.classList.toggle('on', show >= p.a && show <= p.b); });
      pull.value = n; pull.setAttribute('aria-valuetext', say(n));
    }
    van.style.transform = atTop && innerWidth > 1000 && x > 6 ? `translate3d(${(part(x, 6, 12) * 8.5).toFixed(2)}vw,0,0)` : ''; // while the title is still there, keep the wide side view clear of it
    if (films.build.show(x)) van.classList.add('film');
  };
  const buildScroll = n => { const span = build.offsetHeight - $('.ca-pin', build).offsetHeight; return scrollY + build.getBoundingClientRect().top - header() + span * (n <= 0 ? .02 : FROM + (TO - FROM) * (n - .04) / LAST); };
  const header = () => parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76;
  pull.addEventListener('input', () => { stopIntro(); films.build.load(2); scrollTo({ top: buildScroll(+pull.value), behavior: 'instant' }); tried('tape'); });
  const startIntro = () => { if (intro !== null || scrollY > 30 || !moving() || document.hidden) return; intro = performance.now(); wake(); };
  const stopIntro = () => { if (intro === null) intro = 0; else if (intro) intro = 0; };
  /* the tape is pulled out once by itself, the whole van appears, then it snaps back into the case */
  const introAt = t => t < 2700 ? LAST * (1 - (1 - t / 2700) ** 2.1) : t < 4100 ? LAST : LAST * clamp(1 - (t - 4100) / 330) ** 2;

  /* ---------- 2. drawing, 3D, photograph ---------- */
  const stage = [$('.ca-sheet'), $('[data-film="dive"]'), $('.ca-real')], beats = $$('.ca-dive-text li'); let beat = -1;
  const drawDive = p => {
    const x = part(p, .3, .78), box = stage[0].offsetWidth, k0 = Math.min(1, innerWidth * (small ? 1.12 : .98) / box), grow = part(x, .12, .62), s = k0 + (1 - k0) * grow * grow * (3 - 2 * grow);
    const set = (k, v) => dive.style.setProperty(k, v.toFixed(3));
    set('--s', s); dive.style.setProperty('--x', small ? '0px' : `${(-5 * (1 - grow)).toFixed(2)}vw`); dive.style.setProperty('--y', small ? `${(-13 * (1 - grow)).toFixed(2)}svh` : '0px'); set('--draw', part(p, .02, .2)); set('--film', part(p, .22, .3)); set('--ink-o', 1 - part(p, .27, .34)); set('--wipe', part(p, .82, .93));
    const b = p < .23 ? 0 : p < .55 ? 1 : p < .83 ? 2 : 3;
    if (b !== beat) { beat = b; beats.forEach((li, i) => li.classList.toggle('on', i === b)); }
    films.dive.show(x);
  };

  /* the 3D studio prepares first; our films wait for it (or for its error), so it is ready as early as before */
  const settled = fn => { if (studio.getAttribute('aria-busy') === 'false') return fn(); new MutationObserver((l, o) => { if (studio.getAttribute('aria-busy') === 'false') { o.disconnect(); fn(); } }).observe(studio, { attributes: true, attributeFilter: ['aria-busy'] }); };

  /* ---------- loop ---------- */
  const strip = $('[data-strip]'); let bx = 0, dp = 0, raf = 0, last = 0;
  const seenBox = el => { const r = el.getBoundingClientRect(); return { r, on: r.top < innerHeight && r.bottom > 0 }; };
  const frame = t => {
    raf = 0; const dt = Math.min(50, t - last || 16); last = t; let again = false; const k = 1 - Math.exp(-dt / 70);
    if (!root.classList.contains('ca-on')) return;
    const h = header(), b = seenBox(build), d = seenBox(dive), s = seenBox(strip);
    if (b.on) {
      const pin = innerHeight - h, p = clamp((h - b.r.top) / (b.r.height - pin)); let want = LAST * part(p, FROM, TO), top = p < .012;
      if (intro) { const e = t - intro; if (e < 4430) { bx = introAt(Math.max(0, e)); again = true; top = true; if (e > 4350 && !snapped) { snapped = true; caseEl.classList.add('snap'); } } else intro = 0; }
      if (!intro) { bx += (want - bx) * k; if (Math.abs(want - bx) > .004) again = true; else bx = want; }
      drawBuild(bx, top);
    }
    if (d.on) { const want = clamp((h - d.r.top) / (d.r.height - innerHeight + h)); dp += (want - dp) * k; if (Math.abs(want - dp) > .0004) again = true; else dp = want; drawDive(dp); }
    if (s.on) { const w = strip.scrollWidth - innerWidth, p = part(innerHeight - s.r.top, 0, innerHeight + s.r.height); strip.style.transform = `translate3d(${(w > 0 ? -w * p : -w / 2).toFixed(1)}px,0,0)`; }
    if (b.r.top < h - 40) films.build.load(2);
    if (d.r.top < innerHeight * 2.5 && d.r.bottom > -innerHeight) { films.dive.load(1); if (d.r.top < innerHeight * 1.2) films.dive.load(2); }
    floater(b.r, h);
    if (again) wake();
  };
  const wake = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener('scroll', () => { if (intro && scrollY > 6) stopIntro(); wake(); }, { passive: true }); addEventListener('resize', wake, { passive: true });
  addEventListener('load', () => settled(() => { if (moving()) films.build.load(1).then(() => setTimeout(startIntro, 250)); }));

  /* ---------- the way into the studio ---------- */
  const float = $('[data-float]'), button = $('[data-motion]');
  const floater = (b, h) => { const r = studio.getBoundingClientRect(); float.hidden = !(b.bottom < innerHeight * .4 && r.top > innerHeight * .8) || (small && dive.getBoundingClientRect().bottom > innerHeight * .6); button.classList.toggle('tuck', r.top < innerHeight * .5 && r.bottom > innerHeight * .6); };
  const ready = fn => { if (studio.dataset.ready === 'true') return fn(window.hiaceAtelier); if (studio.dataset.ready === 'false' && $('.launch-screen').dataset.state === 'error') return; new MutationObserver((l, o) => { if (studio.dataset.ready === 'true') { o.disconnect(); fn(window.hiaceAtelier); } }).observe(studio, { attributes: true, attributeFilter: ['data-ready'] }); };
  let opened = false;
  const goStudio = then => {
    opened = opened || !!then; stopIntro();
    const land = () => { studio.scrollIntoView({ behavior: 'instant', block: 'start' }); if (then) ready(then); $('.ha-canvas').focus({ preventScroll: true }); };
    if (!moving()) return land();
    const door = document.createElement('i'); door.className = 'ca-wipe'; door.setAttribute('aria-hidden', 'true'); document.body.append(door);
    door.animate([{ transform: 'translateX(-104%)' }, { transform: 'none' }], { duration: 300, easing: 'cubic-bezier(.6,0,.3,1)', fill: 'forwards' }).finished.then(() => { land(); return door.animate([{ transform: 'none' }, { transform: 'translateX(-104%)' }], { duration: 520, delay: 90, easing: 'cubic-bezier(.6,0,.2,1)', fill: 'forwards' }).finished; }).finally(() => door.remove());
  };
  document.addEventListener('click', e => {
    const go = e.target.closest('[data-enter]'); if (go) { e.preventDefault(); history.replaceState(null, '', '#hiace-atelier'); goStudio(); tried('enter'); return; }
    const step = e.target.closest('[data-step]'); if (step) { goStudio(a => a.setStep(+step.dataset.step)); return; }
    const board = e.target.closest('[data-board]'); if (board) { const id = board.dataset.board; goStudio(a => { a.chooseLayout(id); setTimeout(() => { if (a.snapshot().layout === id) a.go('enter'); }, 1100); }); tried('board'); }
  });
  /* arriving at the studio for the first time: the real 3D sliding door opens (only if nobody has touched anything yet) */
  studio.addEventListener('pointerdown', () => { opened = true; }, { once: true, capture: true }); studio.addEventListener('keydown', () => { opened = true; }, { once: true, capture: true });
  new IntersectionObserver((l, o) => { if (!l[0].isIntersecting) return; if (opened || !moving()) return; o.disconnect(); ready(a => setTimeout(() => { if (opened || !moving()) return; opened = true; const s = a.snapshot(); if (s.mode === 'explore' && s.view === 'exterior' && s.desired.slide < .5) a.mechanism('slide'); }, 700)); }, { threshold: .55 }).observe(studio);

  /* ---------- breakers ---------- */
  const power = $('[data-power]'), breakers = $$('[data-load]', power), show = {};
  const count = (el, to) => { const from = show[el.className + el.dataset.wh] ?? +el.textContent.replace(/,/g, ''); if (!moving()) { el.textContent = to.toLocaleString('ja-JP'); return; } const t0 = performance.now(); el.goal = to; const tick = t => { if (el.goal !== to) return; const u = clamp((t - t0) / 420); el.textContent = Math.round(from + (to - from) * (1 - (1 - u) ** 3)).toLocaleString('ja-JP'); if (u < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick); };
  const sum = () => {
    const wh = breakers.reduce((n, b) => n + (b.getAttribute('aria-pressed') === 'true' ? +b.dataset.load : 0), 0), ah = Math.ceil(wh / 12.8 / .8 / .9), f = ah / 200;
    count($('[data-wh]', power), wh); count($('[data-ah]', power), ah); $('.ca-cell', power).classList.toggle('over', f > 1); $('[data-fill]', power).style.setProperty('--f', clamp(f));
    $('[data-say]', power).textContent = !wh ? 'スイッチは、まだ全部切れています。' : f > 1 ? 'オーナー仕様の200Ahを超えました。' : `オーナー仕様の200Ahに対して、約${Math.round(f * 100)}%です。`;
  };
  breakers.forEach(b => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); sum(); tried('breakers'); }));

  /* ---------- winter and summer: the path of the air ---------- */
  const climate = $('[data-climate]'), air = $('[data-air]'), ac = air.getContext('2d'); let airOn = false, airRaf = 0;
  const FLOW = { winter: [{ c: '#ff7a2b', w: 7, n: 13, p: [[.615, .705], [.55, .66], [.49, .56], [.42, .50], [.36, .42]] }, { c: '#ff9b3d', w: 6, n: 10, p: [[.615, .70], [.58, .60], [.56, .47], [.50, .36]] }, { c: '#5d6a71', w: 6, n: 11, p: [[.645, .80], [.70, .845], [.77, .87], [.87, .885]] }],
    summer: [{ c: '#ff8a00', w: 6, n: 11, p: [[.86, .0], [.74, .15], [.62, .31]] }, { c: '#ff8a00', w: 6, n: 11, p: [[.78, .0], [.67, .14], [.56, .30]] }, { c: '#1f86d8', w: 7, n: 12, p: [[.42, .43], [.43, .52], [.50, .60], [.60, .62]] }, { c: '#1f86d8', w: 6, n: 10, p: [[.41, .43], [.38, .55], [.33, .66]] }] };
  const along = (pts, u) => { const n = pts.length - 1, i = Math.min(n - 1, Math.floor(u * n)), f = u * n - i, a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(n, i + 2)]; return [0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3)); };
  const drawAir = t => {
    airRaf = 0; const W = air.width, H = air.height; ac.clearRect(0, 0, W, H); ac.lineCap = 'round';
    for (const f of FLOW[climate.dataset.season]) for (let i = 0; i < f.n; i++) { const u = (i / f.n + (moving() ? t / 3400 : 0)) % 1, a = along(f.p, u), b = along(f.p, Math.min(1, u + .055)); ac.globalAlpha = Math.sin(u * Math.PI) * .95; ac.strokeStyle = f.c; ac.lineWidth = f.w; ac.beginPath(); ac.moveTo(a[0] * W, a[1] * H); ac.lineTo(b[0] * W, b[1] * H); ac.stroke(); }
    if (airOn && moving()) airRaf = requestAnimationFrame(drawAir);
  };
  const airWake = () => { if (!airRaf) airRaf = requestAnimationFrame(drawAir); };
  $$('[data-to]', climate).forEach(b => b.addEventListener('click', () => { climate.dataset.season = b.dataset.to; $$('[data-to]', climate).forEach(x => x.setAttribute('aria-pressed', String(x === b))); airWake(); tried('season'); }));
  new IntersectionObserver(l => { airOn = l[0].isIntersecting; if (airOn) airWake(); }).observe(climate);

  /* ---------- four things the inspector looks for ---------- */
  const eight = $('[data-eight]'), found = new Set();
  $$('[data-gear]', eight).forEach(b => b.addEventListener('click', () => { const on = !found.has(b.dataset.gear); on ? found.add(b.dataset.gear) : found.delete(b.dataset.gear); b.setAttribute('aria-pressed', String(on)); $(`[data-row="${b.dataset.gear}"]`, eight).classList.toggle('on', on); $('[data-found]', eight).textContent = found.size === 4 ? '4つ見つかりました。次は、図面と実車を合わせる番です。' : found.size ? `あと${4 - found.size}つあります。` : '車の中の＋を押すと、メモに印がつきます。'; tried('eight'); }));

  /* ---------- seven rooms ---------- */
  const plans = $('[data-plans]'), top = $('[data-top]', plans); let pick = 'owner', night = false;
  const showRoom = () => {
    $$('[data-room]', plans).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.room === pick))); $$('.ca-room-text > div', plans).forEach(d => d.classList.toggle('on', d.dataset.of === pick));
    $$('img', top).forEach(i => i.classList.toggle('on', i.dataset.of === pick && i.dataset.time === (night ? 'night' : 'day'))); top.classList.toggle('night', night); $('[data-night]', top).setAttribute('aria-pressed', String(night)); $('[data-night] span', top).textContent = night ? '昼にする' : '夜にする';
  };
  $$('[data-room]', plans).forEach(b => b.addEventListener('click', () => { pick = b.dataset.room; showRoom(); b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: moving() ? 'smooth' : 'auto' }); tried('rooms'); }));
  $('[data-night]', top).addEventListener('click', () => { night = !night; showRoom(); tried('night'); });

  /* ---------- videos ---------- */
  const player = $('[data-player]'), holder = $('[data-frame]', player);
  document.addEventListener('click', e => {
    const b = e.target.closest('.ca [data-video]'); if (!b) return; e.stopImmediatePropagation();
    const id = b.dataset.video, f = document.createElement('iframe'); f.title = b.dataset.title; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&playsinline=1&rel=0`;
    holder.replaceChildren(f); $('[data-name]', player).textContent = b.dataset.title; $('[data-yt]', player).href = `https://www.youtube.com/watch?v=${id}`; player.showModal(); tried('video');
  }, true);
  player.addEventListener('close', () => holder.replaceChildren()); player.addEventListener('click', e => { if (e.target === player || e.target.closest('[data-shut]')) { holder.replaceChildren(); player.close(); } });

  /* ---------- reveal, sleep, motion switch ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const live = new IntersectionObserver(l => l.forEach(e => e.target.classList.toggle('ca-asleep', !e.isIntersecting))); $$('[data-live]').forEach(el => live.observe(el));
  const label = () => { $('b', button).textContent = moving() ? '動きを止める' : '動きを再開'; }; button.hidden = false; label();
  button.addEventListener('click', () => {
    const at = [...document.querySelectorAll('[data-ca] > *, #hiace-atelier, #detail, [data-ca-after] > *')].find(e => e.getBoundingClientRect().bottom > innerHeight * .4), on = !moving(); // keep the reader in the same section
    root.classList.toggle('mo', on); root.classList.toggle('ca-on', on); try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch {} label(); intro = 0; active = beat = -2; strip.style.transform = '';
    if (on) { films.build.load(1); wake(); airWake(); } lead.inert = false; float.hidden = true; if (at) scrollTo({ top: scrollY + at.getBoundingClientRect().top - header(), behavior: 'instant' });
  });
  if (location.hash && location.hash !== '#hiace-atelier') intro = 0;
  if (location.hash.length > 1) requestAnimationFrame(() => { try { $(decodeURIComponent(location.hash))?.scrollIntoView({ behavior: 'instant' }); } catch {} });
  wake();
})();
