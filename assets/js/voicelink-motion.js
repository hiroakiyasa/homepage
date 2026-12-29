'use strict';
/* VoiceLink page. No dependencies. Scroll is never taken over: pinned scenes are position:sticky and this file only turns the scroll
   position into variables, classes and canvas drawing. One rAF loop; it sleeps when nothing on screen moves. */
(() => {
  const root = document.documentElement, main = document.querySelector('.vl');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
  const moving = () => root.classList.contains('mo');
  const EMBER = '255,138,61', AQUA = '24,189,168', TAU = Math.PI * 2;
  // Everything written in the page's language comes from the page (scripts/voicelink/i18n/).
  const PAGE = JSON.parse($('[data-page]').textContent), UI = PAGE.ui, rtl = root.dir === 'rtl';
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'voicelink_demo_use', { app: 'voicelink', demo }); };

  /* ---------- one loop ---------- */
  const actors = []; let raf = 0, last = 0;
  const tick = now => {
    const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; raf = 0;
    if (!moving() || document.hidden) return;
    let busy = scroller(); for (const a of actors) if (a.on) { a.draw(now / 1000, dt); busy = true; }
    if (busy) raf = requestAnimationFrame(tick);
  };
  const wake = () => { if (!raf && moving()) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  document.addEventListener('visibilitychange', wake);
  const watch = new IntersectionObserver(l => { l.forEach(e => { actors.filter(a => a.el === e.target).forEach(a => { a.on = e.isIntersecting; }); }); wake(); }, { rootMargin: '40px' });
  const actor = (el, draw) => { const a = { el, draw, on: false }; actors.push(a); watch.observe(el); return a; };
  const fit = (canvas, cap = 1.5) => {
    const k = Math.min(cap, devicePixelRatio || 1), w = canvas.clientWidth, h = canvas.clientHeight, c = canvas.getContext('2d');
    if (canvas.width !== Math.round(w * k) || canvas.height !== Math.round(h * k)) { canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); }
    c.setTransform(k, 0, 0, k, 0, 0); return [c, w, h];
  };

  /* ---------- reveal ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px', threshold: .08 });
  $$('[data-rise]').forEach(el => seen.observe(el));

  /* ---------- live screen: the real lines come back one by one ---------- */
  const CUTS = PAGE.cuts;  // where each line ends, in % from the bottom of the capture
  $$('[data-rows]').forEach(screen => {
    let n = Math.min(2, CUTS.length - 1), wait = 1.6; const rows = $('.rows', screen), show = () => rows.style.setProperty('--cut', `${CUTS[n]}%`);
    show(); actor(screen, (t, dt) => { if ((wait -= dt) > 0) return; n = (n + 1) % CUTS.length; wait = n === CUTS.length - 1 ? 4.5 : n ? 1.7 : 1; show(); });
  });

  /* ---------- the voice: strands and words flowing into the phone ---------- */
  const WORDS = PAGE.words;
  const centre = (x, t, amp) => Math.sin(x * .0062 - t * 1.5) * amp * .55 + Math.sin(x * .0141 - t * 2.3 + 1.3) * amp * .28;
  const strands = (c, x0, x1, y, t, o) => {  // o: amp(x01), n, rgb, dir (1 flows right, -1 left)
    const len = Math.abs(x1 - x0), step = Math.max(9, len / 72), s = Math.sign(x1 - x0);
    for (let i = 0; i < o.n; i++) {
      const u = i / (o.n - 1) - .5, edge = 1 - Math.abs(u) * 1.6; c.beginPath();
      for (let d = 0; d <= len + step; d += step) {
        const q = Math.min(1, d / len), a = o.amp(q), px = x0 + s * Math.min(d, len), v = y + centre(d, t, a) + u * a * 1.5 * Math.sin(d * .0088 - t * 1.1 + u * 5) + Math.sin(d * .031 - t * 5 + i) * a * .05;
        if (d) c.lineTo(px, v); else c.moveTo(px, v);
      }
      c.strokeStyle = `rgba(${o.rgb},${(.16 + edge * .5).toFixed(2)})`; c.lineWidth = i % 5 === 2 ? 2.2 : 1.1; c.stroke();
    }
  };
  const hero = $('[data-hero]'), voice = $('[data-voice]'), heroPhone = $('[data-hero-phone] .vl-phone'), wide = () => innerWidth > 860;
  let port = { x: 500, y: 400, h: 100 }, touchX = -999, touchV = 0;
  const placeVoice = () => {
    const a = hero.getBoundingClientRect(), b = heroPhone.getBoundingClientRect(), y = wide() ? Math.min(b.top - a.top + b.height * .69, a.height - 150) : Math.min(b.top - a.top + b.height * .18, a.height - 90);
    port = { x: (rtl ? a.right - b.right : b.left - a.left) + 8, y, h: wide() ? Math.min(176, (a.height - y) * .95) : 66 }; hero.style.setProperty('--flat', `${y}px`);
  };
  const drawVoice = t => {
    const [c, w, h] = fit(voice); c.clearRect(0, 0, w, h); touchV *= .96;
    const loud = q => { const x = q * port.x; return port.h * (.5 + .5 * Math.pow(Math.sin(q * 5.5 - t * 1.3) * .5 + .5, 1.4)) * Math.pow(1 - q, .6) * Math.min(1, .5 + q * 3) * (1 + touchV * Math.exp(-(((x - touchX) / 130) ** 2))) + 3 * q; };
    c.save(); if (rtl) { c.translate(w, 0); c.scale(-1, 1); }
    strands(c, -10, port.x, port.y, t, { n: wide() ? 22 : 15, rgb: EMBER, amp: loud }); c.restore();
    c.textAlign = 'center'; c.textBaseline = 'middle'; const count = wide() ? 6 : 3;
    for (let i = 0; i < count; i++) {
      const q = (i / count + t * .045) % 1, lap = Math.floor(i / count + t * .045), x = q * port.x, y = port.y + centre(x, t, loud(q)), y2 = port.y + centre(x + 8, t, loud(Math.min(1, q + 8 / port.x)));
      c.save(); c.translate(rtl ? w - x : x, y + (i % 2 ? -1 : 1) * loud(q) * .36); c.rotate(Math.atan2(y2 - y, 8) * (rtl ? -.6 : .6)); c.scale(1 - q * .6, 1 - q * .6); c.globalAlpha = Math.min(1, q * 9, (1 - q) * 5);
      c.font = `700 ${wide() ? 23 : 17}px system-ui, -apple-system, sans-serif`; c.fillStyle = '#8f3606'; c.fillText(WORDS[(i * 7 + lap * 5) % WORDS.length], 0, 0); c.restore();
    }
  };
  actor(hero, drawVoice);
  hero.addEventListener('pointermove', e => { const r = hero.getBoundingClientRect(), y = e.clientY - r.top; if (Math.abs(y - port.y) > 190) return; touchX = rtl ? r.right - e.clientX : e.clientX - r.left; touchV = Math.min(1.5, touchV + .12); tried('voice'); }, { passive: true });

  /* ---------- two dials ---------- */
  const LANGS = PAGE.langs, pick = { from: PAGE.pick[0], to: PAGE.pick[1] }, turnOf = { from: -18 * PAGE.pick[0], to: -18 * PAGE.pick[1] }, pulse = $('[data-pulse]'), lineA = $('.vl-line.a'), lineB = $('.vl-line.b');
  let run = 9, spoken = false;
  const setDial = side => {
    const d = $(`[data-dial=${side}]`), i = pick[side], now = turnOf[side], want = -18 * i; turnOf[side] = want + 360 * Math.round((now - want) / 360);
    $('.ring', d).style.setProperty('--turn', `${turnOf[side]}deg`); $$('span', d).forEach((s, k) => s.classList.toggle('on', k === i));
    d.setAttribute('aria-valuenow', i + 1); d.setAttribute('aria-valuetext', LANGS[i][1]); $(`[data-name=${side}]`).textContent = LANGS[i][1];
  };
  const speak = () => {
    const k = 3 + +$('input[name=vl-phrase]:checked').value;
    for (const side of ['from', 'to']) { const p = $(`[data-text=${side}]`), l = LANGS[pick[side]]; p.textContent = l[k]; p.lang = l[0]; p.toggleAttribute('data-rtl', l[0] === 'ar'); }
    $('[data-auto]').textContent = LANGS[pick.from][2] ? UI.auto : UI.manual;
    lineA.classList.remove('go'); lineB.classList.remove('go'); void lineA.offsetWidth; lineA.classList.add('go'); run = 0; if (!moving()) { lineB.classList.add('go'); run = 9; stillPulse(); }
  };
  const choose = (side, i) => {
    const other = side === 'from' ? 'to' : 'from', old = pick[side]; i = (i + 20) % 20; if (i === old) { setDial(side); return; }
    pick[side] = i; if (pick[other] === i) { pick[other] = old; setDial(other); }
    setDial(side); speak(); tried('dial');
  };
  const drawPulse = (t, dt) => {
    run += dt; if (run > .95) lineB.classList.add('go');
    const [c, w, h] = fit(pulse), g = c.createLinearGradient(0, 0, w, 0), head = clamp((run - .1) / 1.3) * 1.5 - .25; c.clearRect(0, 0, w, h);
    g.addColorStop(0, `rgb(${EMBER})`); g.addColorStop(.42, `rgb(${EMBER})`); g.addColorStop(.58, `rgb(${AQUA})`); g.addColorStop(1, `rgb(${AQUA})`); c.strokeStyle = g; c.lineCap = 'round'; c.lineWidth = 3;
    for (let x = 4; x < w; x += 8) { const q = x / w, near = Math.exp(-(((q - head) / .17) ** 2)), v = 2 + 34 * near * (.35 + .65 * Math.abs(Math.sin(x * .41 + t * 9) * Math.sin(x * .13 + 1))); c.beginPath(); c.moveTo(x, h / 2 - v); c.lineTo(x, h / 2 + v); c.stroke(); }
  };
  const stillPulse = () => { run = .75; drawPulse(1, 0); run = 9; };
  actor(pulse, drawPulse);
  $$('[data-turn]').forEach(b => b.addEventListener('click', () => { const [s, d] = b.dataset.turn.split(','); choose(s, pick[s] + +d); }));
  $('[data-swap-lang]').addEventListener('click', () => { [pick.from, pick.to] = [pick.to, pick.from]; setDial('from'); setDial('to'); speak(); tried('dial'); });
  $$('input[name=vl-phrase]').forEach(i => i.addEventListener('change', speak));
  $$('[data-dial]').forEach(d => {
    const side = d.dataset.dial, ring = $('.ring', d); let hold = null;
    const angle = e => { const r = d.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2) * 180 / Math.PI; };
    d.addEventListener('keydown', e => { const k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); choose(side, pick[side] + k); } else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); choose(side, e.key === 'Home' ? 0 : 19); } });
    d.addEventListener('pointerdown', e => { hold = { a: angle(e), from: turnOf[side], now: turnOf[side], moved: 0, lang: e.target.closest('[data-lang]') }; if (e.pointerType !== 'touch') d.setPointerCapture(e.pointerId); });
    d.addEventListener('pointermove', e => {
      if (!hold || e.pointerType === 'touch') return; let g = angle(e) - hold.a; g -= 360 * Math.round(g / 360); hold.moved = Math.max(hold.moved, Math.abs(g)); if (hold.moved < 2) return;
      d.classList.add('held'); hold.now = hold.from + g; ring.style.setProperty('--turn', `${hold.now}deg`);
    });
    const drop = e => {
      if (!hold) return; const h = hold; hold = null; d.classList.remove('held'); if (e.type === 'pointercancel') { setDial(side); return; }
      if (h.moved >= 2) { turnOf[side] = h.now; choose(side, ((Math.round(-h.now / 18) % 20) + 20) % 20); } else if (h.lang) choose(side, +h.lang.dataset.lang);
    };
    d.addEventListener('pointerup', drop); d.addEventListener('pointercancel', drop);
  });
  setDial('from'); setDial('to');
  new IntersectionObserver(([e]) => { if (e.isIntersecting && !spoken) { spoken = true; speak(); } }, { threshold: .4 }).observe($('.vl-read'));

  /* ---------- airplane mode ---------- */
  const air = $('[data-pin=air]'), airPin = $('.vl-pin', air), radio = $('[data-radio]'), plane = $('[data-plane]'); let off = false, power = 1, side = 0;
  const seed = i => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
  const NODES = [[.06, .16], [.33, .07], [.62, .12], [.93, .2], [.97, .62], [.8, .93], [.47, .95], [.14, .86], [.02, .5]], SHIPS = Array.from({ length: 84 }, (_, i) => ({ a: i % 9, b: (i * 4 + 2 + i % 3) % 9, o: seed(i), s: .1 + seed(i + 200) * .16, y: 0, v: 0, k: seed(i + 90) }));
  const drawRadio = (t, dt) => {
    power = clamp(power + (off ? -dt * 1.05 : dt * 1.8)); const [c, w, h] = fit(radio, 1.25); c.clearRect(0, 0, w, h); if (!power) return;
    c.lineWidth = 1.6;
    NODES.forEach(([x, y], i) => { for (let k = 0; k < 4; k++) { const q = (t * .16 + k / 4 + i * .17) % 1, r = 14 + q * Math.min(w, h) * .4; c.strokeStyle = `rgba(${i % 3 ? '70,96,180' : i % 2 ? '24,170,152' : '232,110,40'},${((1 - q) * .42 * power).toFixed(3)})`; c.beginPath(); c.arc(x * w, y * h, r, 0, TAU); c.stroke(); } });
    SHIPS.forEach((p, i) => {
      if (off) { p.v += 900 * dt * (.5 + p.k); p.y += p.v * dt; } else { p.y = 0; p.v = 0; p.o = (p.o + dt * p.s) % 1; }
      const [ax, ay] = NODES[p.a], [bx, by] = NODES[p.b], x = lerp(ax, bx, p.o) * w, y = lerp(ay, by, p.o) * h + p.y, g = Math.atan2((by - ay) * h, (bx - ax) * w), l = 9 + p.k * 20;
      c.strokeStyle = `rgba(${i % 3 ? '50,76,160' : i % 2 ? '16,150,134' : '220,96,26'},${(.8 * power).toFixed(3)})`; c.lineWidth = 2.6; c.beginPath(); c.moveTo(x, y); c.lineTo(x - Math.cos(g) * l, y - Math.sin(g) * l); c.stroke();
    });
  };
  const fly = on => {
    if (on === off) return; off = on; const r = plane.getBoundingClientRect(), a = airPin.getBoundingClientRect();
    airPin.style.setProperty('--sx', `${Math.round((rtl ? r.left + 50 : r.right - 50) - a.left)}px`); airPin.style.setProperty('--sy', `${Math.round(r.top + r.height / 2 - a.top)}px`);
    airPin.classList.toggle('off', on); plane.setAttribute('aria-checked', on); $('[data-plane-say]').textContent = on ? UI.airOn : UI.airOff;
  };
  plane.addEventListener('click', () => { fly(!off); tried('airplane'); });
  actor(airPin, drawRadio);

  /* ---------- the table ---------- */
  const face = $('[data-face]'), seat = $('[data-seat]'), turn = $('.turn', face); let seats = 0;
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { face.classList.add('came'); o.disconnect(); } }, { threshold: .45 }).observe($('[data-table]'));
  const sit = () => { seats++; const there = seats % 2 === 1; face.classList.add('came'); face.classList.toggle('turned', there); turn.style.setProperty('--t', `${seats * 180}deg`); seat.setAttribute('aria-pressed', there); $('span', seat).textContent = there ? UI.back : UI.seat; $('.mine', face).ariaHidden = there; $('.theirs', face).ariaHidden = !there; tried('seat'); };
  seat.addEventListener('click', sit);

  /* ---------- caption window ---------- */
  const TALK = PAGE.talk;
  const stage = $('[data-stage]'), pip = $('[data-pip]'), pipText = $('[data-pip-text]'), heard = $('[data-heard]'); let line = 0, lineAt = 0, lag = 0, corner = [1, 0], grab = null;
  actor(stage, (t, dt) => {
    lineAt += dt; if (lineAt > 4.2) { lineAt = 0; lag = .7; line = (line + 1) % TALK.length; heard.textContent = TALK[line][0]; }
    if (lag > 0 && (lag -= dt) <= 0) { pipText.textContent = TALK[line][1]; fitPip(); pipText.classList.remove('new'); void pipText.offsetWidth; pipText.classList.add('new'); }
  });
  new IntersectionObserver(([e]) => stage.classList.toggle('asleep', !e.isIntersecting)).observe(stage);
  const fitPip = () => {  // a long sentence gets smaller letters rather than leaving the small window
    pipText.style.fontSize = '';
    for (let f = parseFloat(getComputedStyle(pipText).fontSize); f > 11 && pip.scrollHeight > pip.clientHeight + 1;) pipText.style.fontSize = `${--f}px`;
  };
  const room = () => { const g = wide() ? 24 : 12, foot = $('.vl-heard').offsetHeight + (wide() ? 14 : 8); return [g, g, stage.clientWidth - pip.offsetWidth - g, stage.clientHeight - pip.offsetHeight - g - foot]; };
  const movePip = (x, y) => { pip.style.setProperty('--x', `${x}px`); pip.style.setProperty('--y', `${y}px`); };
  const dock = () => { const [x0, y0, x1, y1] = room(); movePip(corner[0] ? x1 : x0, corner[1] ? Math.max(y0, y1) : y0); };
  pip.addEventListener('pointerdown', e => { const r = pip.getBoundingClientRect(), s = stage.getBoundingClientRect(), b = stage.clientLeft; grab = { dx: e.clientX - r.left, dy: e.clientY - r.top, l: s.left + b, t: s.top + b, x: r.left - s.left - b, y: r.top - s.top - b, vx: 0, vy: 0 }; pip.setPointerCapture(e.pointerId); pip.classList.add('held'); });
  pip.addEventListener('pointermove', e => { if (!grab) return; const x = e.clientX - grab.l - grab.dx, y = e.clientY - grab.t - grab.dy; grab.vx = lerp(grab.vx, x - grab.x, .5); grab.vy = lerp(grab.vy, y - grab.y, .5); grab.x = x; grab.y = y; movePip(x, y); });
  const letGo = () => { if (!grab) return; const g = grab, [x0, y0, x1, y1] = room(); grab = null; pip.classList.remove('held'); corner = [+(g.x + g.vx * 9 > (x0 + x1) / 2), +(g.y + g.vy * 9 > (y0 + y1) / 2)]; dock(); tried('caption'); };
  pip.addEventListener('pointerup', letGo); pip.addEventListener('pointercancel', letGo);
  pip.addEventListener('keydown', e => { const m = { ArrowLeft: [0, 0], ArrowRight: [0, 1], ArrowUp: [1, 0], ArrowDown: [1, 1] }[e.key]; if (!m) return; e.preventDefault(); corner = m[0] ? [corner[0], m[1]] : [m[1], corner[1]]; dock(); });
  $$('input[name=vl-shape]').forEach(i => i.addEventListener('change', () => { pip.style.setProperty('--r', i.value); const cut = pip.style.transition; pip.style.transition = 'none'; const w = pip.offsetWidth; void w; fitPip(); dock(); pip.style.transition = cut; tried('caption'); }));

  /* ---------- two hours of voice turn into lines of text ---------- */
  const memo = $('[data-pin=memo]'), memoPin = $('.vl-pin', memo), tape = $('[data-tape]'), cards = $('.vl-cards'), clock = $('[data-clock]'), clockSay = $('[data-clock-say]'), N = 210; let bars = [], memoAt = -1;
  const STARS = [38, 96, 171];
  const layTape = () => {
    const o = memoPin.getBoundingClientRect(), rows = [];
    $$('p', cards).forEach(p => { const r = document.createRange(); r.selectNodeContents(p); const tone = p.parentElement === cards.firstElementChild ? EMBER : '62,230,208'; [...r.getClientRects()].forEach(b => rows.push({ x: b.left - o.left, y: b.top - o.top + b.height / 2, w: b.width, tone })); });
    const all = rows.reduce((s, r) => s + r.w, 0), w = memoPin.clientWidth, c = cards.getBoundingClientRect(), mid = c.top - o.top + c.height * .45; let row = 0, x = 0; const seg = all / N;
    bars = Array.from({ length: N }, (_, i) => {
      if (row < rows.length - 1 && x + seg * .5 > rows[row].w) { x = 0; row++; }
      const r = rows[row], talk = Math.pow(Math.abs(Math.sin(i * .19) * Math.sin(i * .043 + .6)), .6), b = { x: w * (.03 + .94 * i / (N - 1)), y: mid, h: 6 + talk * (30 + seed(i) * Math.min(230, c.height * .8)), tx: r.x + Math.min(x + seg / 2, r.w - 3), ty: r.y, l: seg * .84, tone: r.tone, d: seed(i + 31) * .35 };
      x += seg; return b;
    });
  };
  const drawMemo = p => {
    if (Math.abs(p - memoAt) < .0008) return; memoAt = p; const [c, w, h] = fit(tape); c.clearRect(0, 0, w, h);
    const told = clamp(p / .34), words = clamp((p - .74) / .12), fold = clamp((p - .38) / .36), sec = Math.round(told * 7200);
    cards.style.setProperty('--card', clamp((p - .42) / .14).toFixed(3)); memo.style.setProperty('--words', words.toFixed(3));
    clock.textContent = `${Math.floor(sec / 3600)}:${String(Math.floor(sec / 60) % 60).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`; clockSay.textContent = told < 1 ? UI.clockTalk : fold < 1 ? UI.clockSum : UI.clockDone;
    if (words >= 1) return; c.lineCap = 'round';
    bars.forEach((b, i) => {
      const born = clamp(told * N - i, 0, 6) / 6; if (!born) return; const f = ease(clamp((fold - b.d) / .65)), x = lerp(b.x, b.tx, f), y = lerp(b.y, b.ty, f) - Math.sin(f * Math.PI) * 46 * (b.d - .1), half = lerp(b.h * born, b.l, f) / 2, g = Math.PI / 2 * (1 - f), dx = Math.cos(g) * half, dy = Math.sin(g) * half;
      c.strokeStyle = `rgba(${f > .5 ? b.tone : i % 7 ? '185,196,228' : EMBER},${((.55 + .4 * f) * (1 - words)).toFixed(3)})`; c.lineWidth = lerp(Math.min(3, w / N * .6), 6, f); c.beginPath(); c.moveTo(x - dx, y - dy); c.lineTo(x + dx, y + dy); c.stroke();
    });
    STARS.forEach(i => { const b = bars[i], on = clamp((told * N - i) / 8), a = on * (1 - clamp(fold * 3)); if (!a) return; const y = b.y - b.h / 2 - 26; c.fillStyle = `rgba(255,214,74,${a.toFixed(3)})`; c.beginPath(); for (let k = 0; k < 10; k++) { const r = (k % 2 ? 6 : 14) * (1.5 - .5 * on), g = k * Math.PI / 5 - Math.PI / 2; c.lineTo(b.x + Math.cos(g) * r, y + Math.sin(g) * r); } c.fill(); });
  };

  /* ---------- checklist ---------- */
  const check = $('[data-check]'), boxes = $$('input', check), say = $('[data-check-say]');
  boxes.forEach(b => b.addEventListener('change', () => { const n = boxes.filter(x => x.checked).length; $('.track', check).style.setProperty('--p', n / 3); say.textContent = n < 3 ? UI.left.replace('{n}', 3 - n) : UI.done; tried('checklist'); }));
  $('.track', check).style.setProperty('--p', 0);

  /* ---------- end: two voices meet ---------- */
  const end = $('[data-end]'), meet = $('[data-meet]'), meetAt = $('[data-meet-at]'); let my = 200, mx = 700;
  const placeMeet = () => { const a = end.getBoundingClientRect(), b = meetAt.getBoundingClientRect(); mx = b.left - a.left + b.width / 2; my = b.top - a.top + b.height / 2; };
  const drawMeet = t => { const [c, w, h] = fit(meet); c.clearRect(0, 0, w, h); const n = wide() ? 16 : 11, amp = q => (wide() ? 120 : 56) * Math.pow(1 - q, .7) * (.55 + .45 * Math.sin(q * 6 - t * 1.4)) + 3; strands(c, -10, mx - 40, my, t, { n, rgb: EMBER, amp }); strands(c, w + 10, mx + 40, my, t + 3, { n, rgb: AQUA, amp }); };
  actor(end, drawMeet);

  /* ---------- scroll ---------- */
  const get = $('[data-get]'); let vh = innerHeight, head = 76, pos = scrollY; const box = new Map();
  const measure = () => { vh = innerHeight; head = parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76; [air, memo, hero, end].forEach(el => { const r = el.getBoundingClientRect(); box.set(el, [r.top + scrollY, r.height]); }); };
  const part = (el, y) => { const [t, h] = box.get(el); return clamp((y + head - t) / Math.max(1, h - (vh - head))); };
  const near = (el, y) => { const [t, h] = box.get(el); return y > t - vh && y < t + h; };
  const scenes = y => {
    if (near(air, y)) { const now = part(air, y) > .4 ? 1 : 0; if (now !== side) { side = now; fly(!!now); } } else { side = y > box.get(air)[0] ? 1 : 0; fly(!!side); }
    if (near(memo, y)) drawMemo(part(memo, y));
  };
  const scroller = () => { const gap = scrollY - pos; if (!gap) return false; pos = Math.abs(gap) < .5 ? scrollY : pos + gap * .22; scenes(pos); return pos !== scrollY; };
  const sticky = y => { const [t, h] = box.get(hero), covers = el => { const [a, b] = box.get(el); return y + vh * .6 > a && y + vh * .7 < a + b; }; get.classList.toggle('off', y < t + h * .7 || y + vh * .8 > box.get(end)[0] || (moving() && (covers(air) || covers(memo)))); };
  addEventListener('scroll', () => { sticky(scrollY); wake(); }, { passive: true });
  const still = () => { drawVoice(2); stillPulse(); drawMeet(2); lineA.classList.add('go'); lineB.classList.add('go'); fly(true); };
  // A long translation keeps each big line whole and stays above the line at the foot of the first screen.
  const heroK = hero.style.getPropertyValue('--k') || '1';
  const fitHero = () => {
    if (root.lang === 'ja') return;
    const out = $('.vl-out', hero), small = $('.vl-small', out), flat = $('.vl-flat span', hero);
    hero.style.setProperty('--k', heroK); out.style.zoom = '';
    if (!matchMedia('(min-width: 861px)').matches) return;
    const wraps = () => $$('.vl-catch', hero).some(e => e.offsetHeight > parseFloat(getComputedStyle(e).lineHeight) * 1.5);
    const hits = () => flat.offsetWidth && small.getBoundingClientRect().bottom > flat.getBoundingClientRect().top - 4;
    for (let k = +heroK; k > .55 && (wraps() || hits());) hero.style.setProperty('--k', (k *= .94).toFixed(3));
    for (let z = 1; z > .7 && hits();) out.style.zoom = (z -= .04);
  };
  // A longer language can be taller than a pinned scene: that scene is then drawn a little smaller, so nothing is cut off.
  const squeeze = () => {
    if (root.lang === 'ja') return;
    // The line beside the clock changes as the meeting runs: measure with the longest one.
    const beside = $('[data-clock-say]'), said = beside.textContent;
    beside.textContent = [UI.clockEnd, UI.clockTalk, UI.clockSum, UI.clockDone].reduce((a, b) => (b.length > a.length ? b : a));
    for (const [el, inner, parts] of [[air, '.vl-air-grid', '.night,.vl-switch'], [memo, '.vl-memo-in', 'h2,.vl-clock,article,.vl-small']]) {
      const pin = $('.vl-pin', el), box = $(inner, el); box.style.zoom = '';
      if (getComputedStyle(pin).position !== 'sticky') continue;
      for (let i = 0, z = 1; i < 8; i++) {
        const r = $$(parts, el).map(e => e.getBoundingClientRect()).filter(r => r.height), a = pin.getBoundingClientRect();
        const top = Math.min(...r.map(x => x.top)), low = Math.max(...r.map(x => x.bottom));
        if (top >= a.top && low <= a.top + pin.clientHeight) break;
        box.style.zoom = (z = Math.max(.55, z * .92));
      }
    }
    beside.textContent = said;
  };
  const refresh = () => {
    placeVoice(); fitHero(); squeeze(); fitPip(); measure(); placeVoice(); placeMeet(); dock(); pos = scrollY; memoAt = -1; $('[data-tip]').hidden = !moving();
    if (moving()) { layTape(); scenes(pos); wake(); } else still();
    sticky(pos);
  };
  let soon = 0, lastW = innerWidth;
  addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - vh) < 140) return; lastW = innerWidth; clearTimeout(soon); soon = setTimeout(refresh, 120); }, { passive: true });
  addEventListener('load', refresh); if (document.fonts) document.fonts.ready.then(refresh); new ResizeObserver(measure).observe(main);

  /* ---------- motion switch: shared with the home page ---------- */
  const toggle = $('[data-motion]'), label = () => { $('b', toggle).textContent = moving() ? UI.stop : UI.play; };
  toggle.hidden = false; get.hidden = false; label();
  toggle.addEventListener('click', () => {
    const here = $$(':scope > section').filter(s => s.getBoundingClientRect().top <= vh * .4).pop(), on = root.classList.toggle('mo');
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    label(); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY - head, behavior: 'instant' });
    refresh();
  });
  root.classList.add('ready'); refresh();
})();
