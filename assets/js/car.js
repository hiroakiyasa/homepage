'use strict';
/* Car Concierge page. No dependencies. Scroll is never taken over: pinned scenes are position:sticky and this file
   only turns the scroll position into transforms, classes and canvas drawing. One rAF loop, asleep when nothing moves. */
(() => {
  const root = document.documentElement, main = document.querySelector('.cc');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;
  const moving = () => root.classList.contains('mo');
  const comma = n => Math.round(n).toLocaleString('ja-JP');
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'car_demo_use', { app: 'car-concierge', demo }); };

  /* ---------- reveal and sleeping loops ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px', threshold: .08 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const live = new IntersectionObserver(l => l.forEach(e => e.target.classList.toggle('asleep', !e.isIntersecting)), { rootMargin: '60px' });
  $$('[data-hero], [data-live], [data-pin]').forEach(el => live.observe(el));

  /* ---------- hero phone: one screen pushes the next ---------- */
  const shots = $$('[data-swap] img'); let shot = 0;
  shots.forEach(i => { i.loading = 'eager'; });
  setInterval(() => {
    if (!moving() || document.hidden || $('[data-hero]').classList.contains('asleep')) return;
    const next = (shot + 1) % shots.length;
    if (!shots[next].complete) return;
    shots.forEach((s, i) => { s.classList.toggle('was', i === shot); s.classList.toggle('on', i === next); });
    shot = next;
  }, 3600);

  /* ---------- price example ---------- */
  const price = $('[data-price]'), hoursIn = $('input', price), hoursOut = $('[data-hours]', price), list = $('ol', price), lots = $$('li', price);
  const HOURS = [.5, 1, 2, 3, 5, 8, 12];
  const FEE = { a: h => Math.ceil(h * 4) * 100, b: h => Math.ceil(h) * 330, c: () => 700 };
  const showPrice = () => {
    const h = HOURS[+hoursIn.value], label = h < 1 ? '30分' : `${h}時間`;
    hoursOut.textContent = label; hoursIn.setAttribute('aria-valuetext', label); hoursIn.style.setProperty('--v', `${+hoursIn.value / 6 * 100}%`);
    const fees = new Map(lots.map(li => [li, FEE[li.dataset.lot](h)])), top = Math.max(...fees.values());
    const before = new Map(lots.map(li => [li, li.getBoundingClientRect().top]));
    const order = [...lots].sort((x, y) => fees.get(x) - fees.get(y));
    if (order.some((li, i) => list.children[i] !== li)) list.append(...order);
    order.forEach((li, i) => {
      li.classList.toggle('best', i === 0); $('.rank', li).textContent = i + 1; $('[data-yen]', li).textContent = comma(fees.get(li)); $('.bar i', li).style.setProperty('--p', Math.max(.06, fees.get(li) / top));
    });
    if (moving()) order.forEach(li => {
      const d = before.get(li) - li.getBoundingClientRect().top;
      if (Math.abs(d) > 1) li.animate([{ transform: `translateY(${d}px)` }, { transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.23,1,.32,1)' });
    });
  };
  hoursIn.addEventListener('input', () => { showPrice(); tried('price'); });
  showPrice();

  /* ---------- charging example ---------- */
  const ev = $('[data-ev]'), target = $('#cc-target'), CAR = { kwh: 40, from: 20, kmPerKwh: 6 };
  const showCharge = () => {
    const to = +target.value, kw = +$('input[name=kw]:checked', ev).value, energy = CAR.kwh * (to - CAR.from) / 100, min = Math.round(energy / kw * 60);
    $('[data-target]', ev).textContent = $('[data-pct]', ev).textContent = `${to}%`;
    $('[data-time]', ev).textContent = min < 60 ? `約${min}分` : `約${Math.floor(min / 60)}時間${min % 60 ? `${min % 60}分` : ''}`;
    $('[data-km]', ev).textContent = `約${Math.round(energy * CAR.kmPerKwh)}km`;
    $('.cc-batt', ev).style.setProperty('--b', to / 100); target.style.setProperty('--v', `${(to - 30) / 70 * 100}%`);
    $('.flow', ev).style.animationDuration = `${kw > 60 ? .5 : kw > 20 ? .9 : 2.6}s`;
  };
  ev.addEventListener('input', () => { showCharge(); tried('charge'); });
  showCharge();

  /* ---------- Japan, drawn from the real places in the app ---------- */
  const map = $('[data-japan]'), mapCanvas = $('canvas', map), nStations = $('[data-n=stations]'), nRoads = $('[data-n=roads]');
  let japan = null, mapAt = -1;
  const drawMap = want => {
    const p = Math.round(want * 400) / 400;
    if (!japan || p === mapAt) return;
    const w = Math.round(map.clientWidth * Math.min(2, devicePixelRatio || 1)), k = w / japan.w;
    if (!w) return;
    mapAt = p;
    if (mapCanvas.width !== w) { mapCanvas.width = w; mapCanvas.height = Math.round(japan.h * k); }
    const c = mapCanvas.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, mapCanvas.width, mapCanvas.height); c.setTransform(k, 0, 0, k, 0, 0);
    const front = lerp(japan.h + 10, -160, p), { dots, roads } = japan; let lit = 0, litRoads = 0;
    c.globalCompositeOperation = 'lighter';
    for (const [x, y] of dots) {
      if (y < front) { c.globalAlpha = .3; c.fillStyle = '#9fb4ff'; c.fillRect(x - 1.5, y - 1.5, 3, 3); continue; }
      const fresh = clamp(1 - (y - front) / 90); lit++;
      c.globalAlpha = .5; c.drawImage(japan.glow, x - 13, y - 13, 26, 26);
      c.globalAlpha = 1; c.fillStyle = fresh > 0 ? '#fff' : '#a5f0dc'; c.beginPath(); c.arc(x, y, 1.9 + fresh * 2.4, 0, 7); c.fill();
    }
    c.lineCap = c.lineJoin = 'round';
    for (const r of roads) {
      const q = clamp((r.base - front - 20) / 110);
      if (!q) continue;
      litRoads++;
      c.beginPath(); c.moveTo(r.p[0], r.p[1]);
      const n = Math.max(2, Math.ceil(r.p.length / 2 * q)); for (let i = 1; i < n; i++) c.lineTo(r.p[i * 2], r.p[i * 2 + 1]);
      c.globalAlpha = .3; c.strokeStyle = '#ff9d2e'; c.lineWidth = 8; c.stroke(); c.globalAlpha = 1; c.strokeStyle = '#ffdf87'; c.lineWidth = 2.6; c.stroke();
    }
    nStations.textContent = comma(japan.stations * lit / dots.length); nRoads.textContent = comma(japan.count * litRoads / roads.length);
  };
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return; o.disconnect();
    fetch('/assets/car/japan.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
      const glow = document.createElement('canvas'); glow.width = glow.height = 52;
      const g = glow.getContext('2d'), f = g.createRadialGradient(26, 26, 0, 26, 26, 26); f.addColorStop(0, '#5fe0c0aa'); f.addColorStop(1, '#5fe0c000'); g.fillStyle = f; g.fillRect(0, 0, 52, 52);
      const dots = []; for (let i = 0; i < d.s.length; i += 2) dots.push([d.s[i], d.s[i + 1]]);
      japan = { w: d.w, h: d.h, stations: d.stations, count: d.roads, dots, glow, roads: d.r.map(p => ({ p, base: Math.max(...p.filter((_, i) => i % 2)) })) };
      map.classList.add('drawn'); mapAt = -1; if (moving()) scenes(scrollY); else drawMap(1);
    }).catch(() => { /* the still picture of the same map stays */ });
  }, { rootMargin: '1200px' }).observe(map);

  /* ---------- fog that clears where you drive ---------- */
  const fog = $('[data-fog]'), fogCanvas = $('canvas', fog), fogCtx = fogCanvas.getContext('2d', { willReadFrequently: true }), fogVan = $('.cc-fog-van', fog), pct = $('b', fog), hint = $('[data-fog-hint]');
  const ROUTE = [[-.06, .86], [.1, .8], [.24, .66], [.36, .72], [.5, .62], [.62, .47], [.74, .55], [.86, .44], [1.08, .4]];
  const FW = 600, rubs = []; let FH = 300, drove = 0, fogReady = false, countSoon = 0, rubbing = false;
  const along = t => {  // Catmull-Rom curve through the route
    const n = ROUTE.length - 1, s = clamp(t) * n, i = Math.min(n - 1, Math.floor(s)), u = s - i, [a, b, c, d] = [i - 1, i, i + 1, i + 2].map(k => ROUTE[clamp(k, 0, n)]);
    return [0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u * u * u));
  };
  const count = () => {
    clearTimeout(countSoon); countSoon = setTimeout(() => {
      const d = fogCtx.getImageData(0, 0, FW, FH).data; let open = 0, all = 0;
      for (let i = 3; i < d.length; i += 4 * 37) { all++; open += 1 - Math.min(1, d[i] / 200); }
      pct.textContent = Math.round(open / all * 100);
    }, 60);
  };
  const hole = (x, y, r) => { const g = fogCtx.createRadialGradient(x, y, r * .35, x, y, r); g.addColorStop(0, '#000'); g.addColorStop(1, '#0000'); fogCtx.fillStyle = g; fogCtx.fillRect(x - r, y - r, r * 2, r * 2); };
  const drawFog = () => {
    const c = fogCtx, R = FH * .3; c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, FW, FH);
    c.fillStyle = '#d5dcee'; c.globalAlpha = .94; c.fillRect(0, 0, FW, FH); c.fillStyle = '#fff'; c.globalAlpha = .1;
    for (let i = 0; i < 26; i++) for (let k = 1; k < 5; k++) { c.beginPath(); c.ellipse((i * 137) % FW, (i * 71) % FH, (90 + i % 4 * 22) * k / 4, (18 + i % 3 * 9) * k / 4, 0, 0, 7); c.fill(); }
    c.globalAlpha = 1; c.globalCompositeOperation = 'destination-out';
    for (let i = 0, n = Math.floor(drove * 60); i <= n; i++) { const [x, y] = along(i / 60); hole(x * FW, y * FH, R); }
    rubs.forEach(([x, y]) => hole(x * FW, y * FH, FH * .22));
    if (drove > .01) {
      c.globalCompositeOperation = 'source-over'; c.lineCap = c.lineJoin = 'round'; c.beginPath();
      for (let i = 0; i <= 80; i++) { const [x, y] = along(drove * i / 80); if (i) c.lineTo(x * FW, y * FH); else c.moveTo(x * FW, y * FH); }
      c.strokeStyle = '#ffb01f80'; c.lineWidth = 11; c.stroke(); c.strokeStyle = '#fff3c4'; c.lineWidth = 4; c.stroke();
    }
    const [x, y] = along(drove), [x2, y2] = along(Math.min(1, drove + .02));
    fogVan.style.transform = `translate(${(x * fog.clientWidth - fogVan.offsetWidth * .5).toFixed(1)}px, ${(y * fog.clientHeight - fogVan.offsetHeight * .92).toFixed(1)}px) rotate(${(Math.atan2((y2 - y) * FH, (x2 - x) * FW + .001) * .4).toFixed(3)}rad)`;
    fogVan.style.setProperty('--rot', `${Math.round(drove * 2600)}deg`); count();
  };
  const setupFog = () => {
    FH = Math.round(FW * fog.clientHeight / Math.max(1, fog.clientWidth));
    if (fogCanvas.width !== FW || fogCanvas.height !== FH) { fogCanvas.width = FW; fogCanvas.height = FH; }
    fogReady = true; fog.classList.add('fogged'); hint.hidden = false; drawFog();
  };
  const rub = e => {
    if (!fogReady || (e.pointerType !== 'mouse' && !rubbing)) return;
    const b = fogCanvas.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height, last = rubs[rubs.length - 1];
    if (last && Math.hypot(last[0] - x, last[1] - y) < .02) return;
    rubs.push([x, y]); if (rubs.length > 900) rubs.shift();
    fogCtx.globalCompositeOperation = 'destination-out'; hole(x * FW, y * FH, FH * .22); count(); tried('fog');
  };
  fog.addEventListener('pointerdown', e => { rubbing = true; rub(e); }); fog.addEventListener('pointermove', rub, { passive: true });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => fog.addEventListener(n, () => { rubbing = false; }));

  /* ---------- confetti ---------- */
  const confetti = $('.cc-confetti'); let bits = [], bitRaf = 0, bitLast = 0;
  const burst = (x, y, n) => {
    if (!moving()) return;
    const c = confetti.getContext('2d'); confetti.classList.add('on'); confetti.width = innerWidth; confetti.height = innerHeight;
    for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (Math.random() - .5) * 2.6, v = 260 + Math.random() * 620; bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: Math.random() * 6, w: (Math.random() - .5) * 14, s: 7 + Math.random() * 7, t: 1 + Math.random(), c: ['#ffc23c', '#c8322f', '#0f766e', '#7fd4f0', '#fff'][i % 5] }); }
    const fall = now => {
      const dt = Math.min(.04, (now - bitLast) / 1000 || .016); bitLast = now; c.clearRect(0, 0, confetti.width, confetti.height); bits = bits.filter(b => (b.t -= dt) > 0);
      for (const b of bits) { b.vy += 950 * dt; b.vx *= 1 - dt; b.x += b.vx * dt; b.y += b.vy * dt; b.r += b.w * dt; const f = Math.abs(Math.cos(b.r * 1.7)); c.save(); c.translate(b.x, b.y); c.rotate(b.r); c.globalAlpha = Math.min(1, b.t * 2); c.fillStyle = b.c; c.fillRect(-b.s / 2, -b.s * f / 3, b.s, b.s * f * .66 + 1); c.restore(); }
      if (bits.length) bitRaf = requestAnimationFrame(fall); else { bitRaf = 0; confetti.classList.remove('on'); }
    };
    if (!bitRaf) { bitLast = performance.now(); bitRaf = requestAnimationFrame(fall); }
  };

  /* ---------- notebook ---------- */
  const book = $('[data-book]'), stamps = $$('[data-stamp]'), say = $('[data-say]'), left = $('.cc-page.left');
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { book.classList.add('open'); o.disconnect(); } }, { threshold: .35 }).observe(book);
  const tally = () => {
    const n = stamps.filter(s => s.classList.contains('in')).length;
    $('[data-count]').textContent = `${n} / 5`; $('.cc-bar').style.setProperty('--p', n / 5);
    if (n < 5) { say.textContent = `あと${5 - n}つで、メダルがもらえます。`; return; }
    book.classList.add('won'); say.textContent = 'コンプリート！';
    const r = $('.cc-medal').getBoundingClientRect(); burst(r.left + r.width / 2, r.top + r.height / 2, 120);
  };
  stamps.forEach(b => b.addEventListener('click', () => {
    if (b.classList.contains('in')) return;
    b.classList.add('in'); b.setAttribute('aria-pressed', 'true'); left.classList.remove('hit'); setTimeout(() => left.classList.add('hit'), 150);
    if (navigator.vibrate && moving()) navigator.vibrate(12);
    tally(); tried('stamp');
  }));

  /* ---------- screens: native scrolling, turned in depth ---------- */
  const flow = $('[data-flow]'), figs = $$('figure', flow), cap = $('[data-cap]'); let cur = -1, flowRaf = 0;
  $('.cc-flow-nav').hidden = false;
  const pitch = () => figs[1].offsetLeft - figs[0].offsetLeft;
  const turn = () => {
    flowRaf = 0;
    const at = flow.scrollLeft / pitch(), now = clamp(Math.round(at), 0, figs.length - 1);
    figs.forEach((f, i) => { const d = clamp(i - at, -3, 3), a = Math.abs(d); f.style.transform = moving() ? `perspective(1400px) translateX(${(-d * 34).toFixed(1)}px) translateZ(${(-a * 110).toFixed(1)}px) rotateY(${(-clamp(d, -1, 1) * 32).toFixed(2)}deg)` : ''; f.style.zIndex = 10 - Math.round(a); });
    if (now !== cur) { cur = now; const b = document.createElement('b'); b.textContent = figs[now].dataset.t; cap.replaceChildren(b, figs[now].dataset.d); }
  };
  const showScreen = i => flow.scrollTo({ left: pitch() * clamp(i, 0, figs.length - 1), behavior: moving() ? 'smooth' : 'instant' });
  flow.addEventListener('scroll', () => { if (!flowRaf) flowRaf = requestAnimationFrame(turn); }, { passive: true });
  $$('[data-go]').forEach(b => b.addEventListener('click', () => showScreen((cur + +b.dataset.go + figs.length) % figs.length)));
  figs.forEach((f, i) => f.addEventListener('click', () => showScreen(i)));
  flow.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); showScreen(cur + d); } });

  /* ---------- scroll scenes ---------- */
  const road = $('[data-pin=road]'), stops = $$('[data-stop]'), strip = $('.cc-stops'), card = $('.cc-now'), lands = $$('[data-speed]', road).map(el => [$('i', el), +el.dataset.speed, el]), dash = $('.cc-street i', road), roadVan = $('.cc-road-van');
  const jp = $('[data-pin=japan]'), night = $('[data-pin=night]'), steps = $$('.cc-steps li'), nightPin = $('.cc-pin', night), score = $('[data-score]'), radar = $('[data-radar]'), shape = radar.getAttribute('points').split(' ').map(p => p.split(',').map(Number));
  const trail = $('.cc-trail > div'), trailVan = $('.van', trail), clock = $('b', trail), clocks = $$('[data-clock]'), get = $('[data-get]'), end = $('[data-end]'), hero = $('[data-hero]');
  const box = new Map(); let vh = innerHeight, vw = innerWidth, head = 76, total = 1, step = 460, pos = scrollY, raf = 0, stopAt = -1, lit = 0, dir = 1;
  const measure = () => {
    vh = innerHeight; vw = root.clientWidth; head = parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76;
    [road, jp, night, fog, ...clocks].forEach(el => { const r = el.getBoundingClientRect(); box.set(el, [r.top + scrollY, r.height]); });
    total = Math.max(1, root.scrollHeight - vh); step = clamp(vw * .42, 300, 560); strip.style.setProperty('--step', `${step}px`);
  };
  const part = (el, y) => { const [t, h] = box.get(el); return clamp((y + head - t) / Math.max(1, h - (vh - head))); };
  const near = (el, y) => { const [t, h] = box.get(el); return y > t - vh && y < t + h; };
  const showStop = i => {
    if (i === stopAt) return; stopAt = i;
    stops.forEach((s, k) => s.classList.toggle('on', k === i));
    ['h3', 'p', 'small'].forEach((tag, k) => { card.children[k].textContent = $(tag, stops[i]).textContent; });
    card.classList.remove('flip'); void card.offsetWidth; card.classList.add('flip');
  };
  const drawRadar = q => { radar.setAttribute('points', shape.map(([x, y]) => `${(x * q).toFixed(1)},${(y * q).toFixed(1)}`).join(' ')); score.textContent = Math.round(82 * q); };
  function scenes(y) {
    if (near(road, y)) {
      const x = part(road, y) * (stops.length - 1) * step;
      strip.style.transform = `translate3d(${(vw / 2 - step / 2 - x).toFixed(1)}px,0,0)`;
      lands.forEach(([i, s, el]) => { i.style.transform = `translate3d(${(-(x * s) % (i.clientWidth - el.clientWidth)).toFixed(1)}px,0,0)`; });
      dash.style.transform = `translate3d(${(-x % 120).toFixed(1)}px,0,0)`;
      roadVan.style.setProperty('--rot', `${(x / (roadVan.offsetWidth * .15 * Math.PI) * 360).toFixed(1)}deg`);
      showStop(Math.round(x / step));
    }
    if (near(jp, y)) drawMap(clamp(part(jp, y) / .85));
    if (near(night, y)) {
      const p = part(night, y), at = p < .3 ? 0 : p < .58 ? 1 : 2, q = clamp((p - .64) / .18);
      [.08, .3, .55, .64].forEach((v, i) => nightPin.classList.toggle(`s${i + 1}`, p > v)); steps.forEach((s, i) => s.classList.toggle('now', i === at));
      if (q !== lit) { lit = q; drawRadar(1 - Math.pow(1 - q, 3)); }
    }
    if (fogReady && near(fog, y)) {
      const [t, h] = box.get(fog), q = clamp((y + vh * .82 - t) / (h + vh * .42));
      if (Math.abs(q - drove) > .003) { drove = q; drawFog(); }
    }
  }
  const companion = y => {
    const at = clocks.filter(c => box.get(c)[0] <= y + vh * .5).pop() || clocks[0];
    trail.style.setProperty('--x', `${(lerp(...(vw > 720 ? [170, vw - 390] : [8, vw - 50]), clamp(y / total))).toFixed(1)}px`); trail.style.setProperty('--rot', `${Math.round(y * .9)}deg`); trailVan.style.setProperty('--dir', dir);
    trail.parentElement.classList.toggle('busy', at === hero || at === road || at === end);
    if (clock.textContent !== at.dataset.clock) clock.textContent = at.dataset.clock;
  };
  const sticky = y => { const [t, h] = box.get(hero); get.classList.toggle('off', y < t + h * .7 || y + vh * .75 > box.get(end)[0] || (vw <= 720 && moving() && [road, jp, night].some(el => { const [a, b] = box.get(el); return y + vh * .5 > a && y + vh * .8 < a + b; }))); };
  const frame = () => {
    const gap = scrollY - pos; pos = Math.abs(gap) < .5 ? scrollY : pos + gap * .2; if (Math.abs(gap) > 2) dir = Math.sign(gap);
    scenes(pos); companion(pos); raf = pos === scrollY ? 0 : requestAnimationFrame(frame);
  };
  addEventListener('scroll', () => { sticky(scrollY); if (moving() && !raf) raf = requestAnimationFrame(frame); }, { passive: true });
  const still = () => {  // every scene finished, nothing moving
    [strip, dash, ...lands.map(l => l[0])].forEach(el => { el.style.transform = ''; });
    drawRadar(1); lit = 1; mapAt = -1; drawMap(1); fogCtx.clearRect(0, 0, FW, FH); fog.classList.remove('fogged'); fogReady = false; hint.hidden = true;
  };
  const refresh = () => {
    measure(); pos = scrollY; stopAt = -1; mapAt = -1; lit = -1;
    if (moving()) { setupFog(); scenes(pos); companion(pos); } else still();
    turn(); sticky(pos);
  };
  let soon = 0, lastW = innerWidth;
  addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - vh) < 140) return; lastW = innerWidth; clearTimeout(soon); soon = setTimeout(refresh, 120); }, { passive: true });
  addEventListener('load', refresh); new ResizeObserver(measure).observe(main);
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { end.classList.add('away'); o.disconnect(); } }, { threshold: .3 }).observe(end);

  /* ---------- pointer tilt (mouse only) ---------- */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) $$('[data-tilt]').forEach(el => {
    const lean = (x, y) => { el.style.setProperty('--ry', `${x}deg`); el.style.setProperty('--rx', `${y}deg`); };
    el.addEventListener('pointermove', e => { if (!moving()) return; const r = el.getBoundingClientRect(); lean(((e.clientX - r.left) / r.width - .5) * 8, ((e.clientY - r.top) / r.height - .5) * -8); }, { passive: true });
    el.addEventListener('pointerleave', () => lean(0, 0));
  });

  /* ---------- motion switch: shared with the home page ---------- */
  const toggle = $('[data-motion]'), label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; };
  toggle.hidden = false; get.hidden = false; label();
  toggle.addEventListener('click', () => {
    const here = $$(':scope > section').filter(s => s.getBoundingClientRect().top <= vh * .4).pop(), on = root.classList.toggle('mo');
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    label(); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY - head, behavior: 'instant' });
    refresh();
  });
  root.classList.add('ready'); refresh();
  flow.scrollTo({ left: pitch() * 3, behavior: 'instant' });
})();
