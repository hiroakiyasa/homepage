'use strict';
/* Word Blaster page. No dependencies, no sound. The first screen is a real small game: words approach as enemies and the
   right meaning shoots them down. One rAF loop, asleep when nothing on screen moves. Nothing blinks more than twice a second. */
(() => {
  const root = document.documentElement, main = document.querySelector('.wb');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, span = (p, a, b) => clamp((p - a) / (b - a));
  const out = t => 1 - Math.pow(1 - t, 3), rnd = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
  const moving = () => root.classList.contains('mo');
  const DATA = JSON.parse($('#wb-data').textContent), A = '/assets/word-blaster-motion/';
  const INK = '#0a1540', FIRE = '#ff7a1a', SUN = '#ffd23a', ICE = '#e9f2ff';
  const track = (name, extra) => { if (typeof window.gtag === 'function') window.gtag('event', name, { app: 'word-blaster', ...extra }); };

  /* ---------- pictures and lettering ---------- */
  const art = {}, wait = [];
  const need = name => { if (!art[name]) { const i = art[name] = new Image(); i.decoding = 'async'; wait.push(new Promise(r => { i.onload = i.onerror = r; })); i.src = `${A}${name}.webp`; } return art[name]; };
  ['enemy-1', 'enemy-2', 'enemy-3', 'ship'].forEach(need);
  const ready = i => i.complete && i.naturalWidth > 0;
  const native = t => /[\uac00-\ud7a3\u0900-\u097f]/.test(t);
  const face = (t, px) => native(t) ? `900 ${px}px "Apple SD Gothic Neo","Noto Sans KR","Kohinoor Devanagari","Noto Sans Devanagari",sans-serif` : `400 ${px}px "Dela Gothic One","Hiragino Sans","Noto Sans JP",sans-serif`;
  const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const fit = (t, w, h) => { probe.font = face(t, 100); return Math.min(h, w / probe.measureText(t).width * 100); };
  const write = (c, t, x, y, px, fill, line = 0, stroke = INK) => {
    c.font = face(t, px); c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const m = c.measureText(t), dy = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2;
    if (line) { c.lineJoin = 'round'; c.lineWidth = line; c.strokeStyle = stroke; c.strokeText(t, x, y + dy); }
    c.fillStyle = fill; c.fillText(t, x, y + dy);
  };

  /* A word as small tiles, so that one word can break up and settle as another. */
  const tiles = (t, px, step) => {
    const g = probe.canvas, w = Math.ceil(px * Math.max(1.2, t.length * 1.15) / step) + 4, h = Math.ceil(px * 1.7 / step);
    g.width = w; g.height = h; write(probe, t, w / 2, h / 2, px / step, '#000');
    const d = probe.getImageData(0, 0, w, h).data, list = [];
    for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) if (d[(y * w + x) * 4 + 3] > 120) list.push([(x + .5 - w / 2) * step, (y + .5 - h / 2) * step]);
    return list;
  };
  const morph = (c, a, b, p, x, y, step, colour, spread) => {
    const n = Math.max(a.length, b.length); c.fillStyle = colour; c.beginPath();
    for (let i = 0; i < n; i++) {
      const f = a[Math.floor(i * a.length / n)], t = b[Math.floor(i * b.length / n)], r = rnd(i), e = clamp(p * 1.7 - r * .7), k = e * e * (3 - 2 * e), away = Math.sin(Math.PI * k) * spread, an = rnd(i + 9) * 6.283, s = step * (1.04 - .35 * Math.sin(Math.PI * k));
      c.rect(x + lerp(f[0], t[0], k) + Math.cos(an) * away - s / 2, y + lerp(f[1], t[1], k) + Math.sin(an) * away * .8 - s / 2, s, s);
    }
    c.fill();
  };
  const burst = (c, x, y, r, turn, fill, points = 14) => { c.beginPath(); for (let i = 0; i < points * 2; i++) { const a = i / points * Math.PI + turn, q = r * (i % 2 ? .62 + rnd(i) * .12 : .86 + rnd(i + 3) * .2); c.lineTo(x + Math.cos(a) * q * 1.25, y + Math.sin(a) * q); } c.closePath(); c.fillStyle = fill; c.fill(); };
  const plateOf = name => DATA.art[name];
  const enemy = (c, name, word, x, y, w, dim = 1, tilt = 0) => {
    const im = art[name], [iw, ih, px, py, pw, ph] = plateOf(name); if (!ready(im)) return;
    const h = w * ih / iw, cx = (px + pw / 2 - .5) * w, cy = (py + ph / 2 - .5) * h;
    c.save(); c.translate(x, y); c.rotate(tilt); c.globalAlpha = dim; c.drawImage(im, -w / 2, -h / 2, w, h);
    if (word) { const px0 = Math.max(fit(word, pw * w * .9, ph * h * .62), Math.min(24, w * .16)); write(c, word, cx, cy, px0, SUN, px0 > ph * h * .7 ? px0 * .24 : 0); }
    c.restore(); return { cx, cy, h };
  };
  const shards = (c, name, x, y, w, p, spread, fall = 0, left = -1e4, top = -1e4) => {
    const im = art[name], iw = plateOf(name)[0], ih = plateOf(name)[1], h = w * ih / iw, nx = 6, ny = 4; if (!ready(im) || p >= 1) return;
    for (let i = 0; i < nx * ny; i++) {
      const gx = i % nx, gy = Math.floor(i / nx), a = Math.atan2(gy - 1.5 + rnd(i) - .5, gx - 2.5 + rnd(i + 5) - .5), d = spread * (.5 + rnd(i + 2)) * p;
      const tx = x + ((gx + .5) / nx - .5) * w + Math.cos(a) * d, ty = y + ((gy + .5) / ny - .5) * h + Math.sin(a) * d + fall * p * p; if (tx < left || ty < top) continue;
      c.save(); c.globalAlpha = clamp((1 - p) * 2.2); c.translate(tx, ty); c.rotate((rnd(i + 7) - .5) * 7 * p); const s = 1 - p * .35;
      c.drawImage(im, gx * iw / nx, gy * ih / ny, iw / nx, ih / ny, -w / nx / 2 * s, -h / ny / 2 * s, w / nx * s, h / ny * s); c.restore();
    }
  };
  const flame = (c, x0, y0, x1, y1, q, wide) => {  // a fat hand-drawn shot, from the ship to the word
    const hx = lerp(x0, x1, q), hy = lerp(y0, y1, q), tx = lerp(x0, x1, Math.max(0, q - .6)), ty = lerp(y0, y1, Math.max(0, q - .6)), a = Math.atan2(y1 - y0, x1 - x0), nx = -Math.sin(a), ny = Math.cos(a);
    [[1.35, INK], [1, FIRE], [.55, SUN], [.24, '#fff']].forEach(([k, col]) => { const w = wide * k; c.beginPath(); c.moveTo(tx, ty); c.quadraticCurveTo(lerp(tx, hx, .7) + nx * w, lerp(ty, hy, .7) + ny * w, hx + Math.cos(a) * w * .9, hy + Math.sin(a) * w * .9); c.quadraticCurveTo(lerp(tx, hx, .7) - nx * w, lerp(ty, hy, .7) - ny * w, tx, ty); c.fillStyle = col; c.fill(); });
  };
  const craft = (c, x, y, w, tilt, glow) => {
    const im = art.ship; if (!ready(im)) return; const h = w * im.naturalHeight / im.naturalWidth;
    c.save(); c.translate(x, y); c.rotate(tilt); if (glow) { const g = h * (.32 + glow * .1); [[-.13, 1], [.13, 1]].forEach(([k]) => { c.beginPath(); c.moveTo(k * w - w * .06, h * .28); c.quadraticCurveTo(k * w, h * .3 + g * 1.7, k * w + w * .06, h * .28); c.fillStyle = FIRE; c.fill(); c.beginPath(); c.moveTo(k * w - w * .032, h * .28); c.quadraticCurveTo(k * w, h * .3 + g, k * w + w * .032, h * .28); c.fillStyle = SUN; c.fill(); }); }
    c.drawImage(im, -w / 2, -h / 2, w, h); c.restore();
  };
  const size = (canvas, limit = 2) => {
    const w = canvas.clientWidth, h = canvas.clientHeight, k = Math.min(limit, devicePixelRatio || 1, Math.sqrt(2.6e6 / Math.max(1, w * h)));
    if (canvas.width !== Math.round(w * k) || canvas.height !== Math.round(h * k)) { canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); }
    const c = canvas.getContext('2d'); c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, w, h); return [c, w, h];
  };

  /* ---------- the words shot on this page ---------- */
  const bag = new Map(), missed = new Map(), bagOut = $('[data-bag]'), sky = $('[data-sky]');
  const keep = (w, m) => {
    if (!bag.has(w)) { const li = document.createElement('li'), b = document.createElement('b'); b.textContent = w; li.append(b, m); const n = bag.size; li.style.cssText = `--x:${Math.round(4 + (n * 37 + 9) % 84)}%;--y:${Math.round(6 + (n * 29) % 40)}%;--d:${n % 5}`; if (n < 14) sky.append(li); }
    bag.set(w, m); bagOut.hidden = false; $('b', bagOut).textContent = bag.size; $('[data-end-say]').textContent = `このページで撃った単語は${bag.size}語。つづきはアプリで。`;
  };
  const row = ([w, m]) => { const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span'); b.textContent = w; s.textContent = m; li.append(b, s); return li; };
  const showMissed = () => {
    if (!missed.size) { if (!played) return; $('[data-note-h]').textContent = '撃ちもらしは、ありません'; $('[data-note-tag]').textContent = '全部命中'; $('[data-note]').replaceChildren(...[...bag].slice(-3).map(row)); $('[data-review-go]').hidden = true; return; }
    $('[data-note-h]').textContent = '撃ちもらした単語'; $('[data-note-tag]').textContent = `${missed.size}語`; $('[data-note]').replaceChildren(...[...missed].slice(-6).map(row)); $('[data-review-go]').hidden = false;
  };

  /* ---------- the first screen: a demo flight, then the game ---------- */
  const play = $('[data-play]'), stage = $('[data-stage]'), hero = $('[data-hero]'), hud = $('[data-hud]'), result = $('[data-result]'), answers = $$('[data-answers] button'), say = $('[data-say]'), next = $('[data-next]');
  const stars = Array.from({ length: innerWidth < 720 ? 46 : 80 }, (_, i) => [rnd(i) * 2 - 1, rnd(i + 200) * 2 - 1, rnd(i + 400)]);
  const DEMO = [['harvest', '収穫'], ['lluvia', '雨'], ['neige', '雪'], ['하늘', '空'], ['bridge', '橋'], ['gato', '猫']];
  let game = null, played = false, fx = [], shipX = 0, lean = 0, clock = 0, demo = { i: 0, t: .35, phase: 'aim' }, place = null, lang = 'en', paused = false, playSeen = true;
  const TIME = 60, FLIGHT = 4.4, BOSS_FLIGHT = 5;
  const mix = list => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const layout = () => {  // where the enemy ends up, how wide it gets, and where our ship waits
    const w = play.clientWidth, h = play.clientHeight, r = play.getBoundingClientRect(), top = e => e.getBoundingClientRect().top - r.top, end = e => e.getBoundingClientRect().bottom - r.top;
    if (game) { const a = end($('.wb-target')), b = top($('[data-answers]')), gap = b - a, ship = clamp(gap * .3, 60, 150); place = { x: w / 2, y: a + (gap - ship * .6) * .52, w: Math.min(w * .8, (gap - ship * .5) * 1.25, 560), sx: w / 2, sy: b - ship * .66, sw: ship * 1.45 }; }
    else if (w > 900) place = { x: w * .72, y: h * .4, w: Math.min(w * .4, h * .86, 600), sx: w * .72, sy: h - 96, sw: 210 };
    else { const a = end($('.wb-hero-top')), b = top($('.wb-hero-go')), gap = b - a; place = { x: w * .5, y: a + gap * .36, w: Math.min(w * .66, gap * .98, 400), sx: w * .5, sy: b - Math.min(130, gap * .4) * .6, sw: Math.min(130, gap * .4) }; }
    if (!shipX) shipX = place.sx;
  };
  const at = (t, i, boss) => { const k = (boss ? .62 : .42) / (1 - (boss ? .38 : .58) * t), side = (rnd(i + 31) - .5) * place.w * (boss ? .3 : 1.1); return { x: place.x + side * (1 - k), y: place.y - place.w * .2 * (1 - k), w: place.w * k * (boss ? 1.18 : 1), k }; };
  const sprite = i => `enemy-${i % 3 + 1}`;
  const current = () => game ? { word: game.q[game.i], i: game.i, boss: game.i >= game.boss, t: game.t, phase: game.phase } : { word: DEMO[demo.i % DEMO.length], i: demo.i, boss: false, t: demo.t, phase: demo.phase };
  const explode = (now, boss, last) => {
    const p = at(now.t, now.i, boss), name = boss ? 'boss' : sprite(now.i), [w, m] = now.word;
    fx.push({ t: 0, d: .5, draw: (c, q) => { const r = p.w * (.24 + out(q) * .34); c.globalAlpha = clamp((1 - q) * 2); burst(c, p.x, p.y, r, now.i, FIRE); burst(c, p.x, p.y, r * .68, now.i + .3, SUN); c.globalAlpha = 1; } });
    if (!boss || last) fx.push({ t: 0, d: .95, draw: (c, q) => shards(c, name, p.x, p.y, p.w, q, p.w * .85, p.w * .35) });
    fx.push({ t: 0, d: .8, draw: (c, q) => [...w].forEach((ch, i, all) => { const a = -Math.PI / 2 + (i - (all.length - 1) / 2) * .42, d = p.w * .7 * out(q); c.save(); c.globalAlpha = clamp((1 - q) * 2); c.translate(p.x + (i - (all.length - 1) / 2) * p.w * .08 + Math.cos(a) * d, p.y + Math.sin(a) * d + p.w * .7 * q * q); c.rotate((i % 2 ? 1 : -1) * q * 3); write(c, ch, 0, 0, p.w * .13, SUN, p.w * .03); c.restore(); }) });
    fx.push({ t: -.1, d: 1, draw: (c, q) => { const s = q < .22 ? lerp(.7, 1.08, out(q / .22)) : 1, up = q > .75 ? (q - .75) * 4 : 0; c.globalAlpha = 1 - up; write(c, m, p.x, p.y - up * 40, fit(m, place.w * .8, place.w * .26) * s, '#fff', place.w * .055); c.globalAlpha = 1; } });
  };
  const drawPlay = dt => {
    const [c, w, h] = size(stage, 1.6); if (!place) layout();
    const calmPoster = !result.hidden;
    const mo = moving(), now = current(), pos = at(now.t, now.i, now.boss), vx = place.x, vy = place.y - place.w * .12;
    if (mo) { c.strokeStyle = '#cfe2ff'; c.lineCap = 'round'; const reach = Math.max(w, h) * .75, speed = game ? .34 : .2; for (const s of stars) { s[2] -= dt * speed; if (s[2] <= .04) s[2] = 1; const k = .22 / s[2], k2 = .22 / (s[2] + .025), a = clamp((1 - s[2]) * 1.4) * .8; c.globalAlpha = a; c.lineWidth = 1 + (1 - s[2]) * 2; c.beginPath(); c.moveTo(vx + s[0] * reach * k2, vy + s[1] * reach * k2); c.lineTo(vx + s[0] * reach * k, vy + s[1] * reach * k); c.stroke(); } c.globalAlpha = 1; }
    if (game && !now.boss) for (let n = 2; n > 0; n--) { const q = game.i + n; if (q < game.boss) { const side = (rnd(q + 31) - .5) * place.w * 1.2; enemy(c, sprite(q), '', place.x + side, place.y - place.w * (.26 + n * .05), place.w * (.24 - n * .06), .7); } }
    const bob = mo ? Math.sin(clock * 2.1) * place.w * .012 : 0, tilt = mo ? Math.sin(clock * 1.3) * .035 : 0;
    if (!calmPoster && (now.phase === 'aim' || now.phase === 'fire' || now.phase === 'calm')) { const e = enemy(c, now.boss ? 'boss' : sprite(now.i), now.word[0], pos.x, pos.y + bob, pos.w, 1, tilt); if (e) aim(c, pos.x + e.cx, pos.y + e.cy + bob, pos.w * .3); }
    if (now.phase === 'out') { const q = clamp(game ? game.wait / .9 : 1); enemy(c, now.boss ? 'boss' : sprite(now.i), now.word[0], pos.x + (now.i % 2 ? 1 : -1) * place.w * q * q * 1.4, pos.y - q * place.w * .3, pos.w * (1 + q * .5), 1 - q, (now.i % 2 ? 1 : -1) * q * .5); }
    if (now.phase === 'gone' && now.boss && !(game && game.i === game.q.length - 1)) enemy(c, 'boss', '', pos.x + Math.sin(clock * 40) * 5 * (1 - clamp(game.wait * 3)), pos.y, pos.w);
    if (now.phase === 'done') { burst(c, place.x, place.y, place.w * .42, .2, FIRE); burst(c, place.x, place.y, place.w * .33, .4, SUN); write(c, now.word[1], place.x, place.y, fit(now.word[1], place.w * .6, place.w * .2), INK); }
    fx = fx.filter(f => { f.t += dt; const q = f.t / f.d; if (q >= 1) return false; if (q > 0) { c.save(); f.draw(c, q); c.restore(); } return true; });
    const goal = now.phase === 'gone' ? shipX : lerp(place.sx, pos.x, .5), before = shipX; shipX = mo ? lerp(shipX, goal, 1 - Math.pow(.02, dt)) : place.sx; lean = lerp(lean, clamp((shipX - before) * .03, -.25, .25), .15);
    if (now.phase === 'fire') { const s = game || demo; flame(c, shipX, place.sy - place.sw * .3, s.off ? pos.x + place.w * .6 : pos.x, s.off ? pos.y - place.w * .3 : pos.y, clamp(s.wait / .17), place.w * .055); }
    craft(c, shipX, place.sy + (mo ? Math.sin(clock * 1.7) * 3 : 0), place.sw, lean, mo ? 1 + Math.sin(clock * 9) * .3 : .8);
  };
  const aim = (c, x, y, r) => { c.save(); c.translate(x, y); c.rotate(moving() ? clock * .5 : 0); for (const [col, lw] of [[INK, 7], [ICE, 3]]) { c.strokeStyle = col; c.lineWidth = lw; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(0, 0, r * 1.25, i * 1.571 + .35, i * 1.571 + 1.22); c.stroke(); } } c.restore(); };

  const ask = () => {
    const [w, m] = game.q[game.i], pool = mix(game.all.filter(x => x[1] !== m)).slice(0, 3).map(x => x[1]);
    game.t = 0; game.phase = moving() ? 'aim' : 'calm'; if (!moving()) game.t = .8; game.wait = 0; game.off = false; next.hidden = true;
    const word = $('[data-word]'); word.textContent = w; word.lang = lang;
    mix([m, ...pool]).forEach((t, i) => { const b = answers[i]; b.textContent = t; b.className = ''; b.dataset.k = i + 1; b.disabled = false; });
    say.textContent = game.i === game.boss ? 'ボスが来た！' : ''; say.className = 'wb-say'; hud.classList.toggle('boss', game.i >= game.boss);
  };
  const reply = b => {
    if (!game || paused || !['aim', 'calm'].includes(game.phase)) return;
    const [w, m] = game.q[game.i], hit = b && b.textContent === m;
    answers.forEach(x => { if (x.textContent === m) x.className = 'yes'; else if (x === b) x.className = 'no'; else x.className = 'dim'; });
    say.textContent = `${w} ＝ ${m}`; say.className = `wb-say show ${hit ? 'yes' : 'no'}`;
    if (hit) { game.score++; missed.delete(w); keep(w, m); $('[data-score]').textContent = game.score; } else { missed.set(w, m); game.miss.push([w, m]); }
    if (!moving()) { game.phase = 'done'; next.hidden = false; next.textContent = game.i + 1 < game.q.length ? '次の単語へ' : '結果を見る'; layout(); next.focus({ preventScroll: true }); wake(); return; }
    game.wait = 0; game.hit = hit; if (b) { game.phase = 'fire'; game.off = !hit; } else game.phase = 'out'; wake();
  };
  const onward = () => { if (++game.i >= game.q.length || (moving() && game.left <= 0)) finish(); else { ask(); if (!moving()) layout(); } wake(); };
  const begin = (words, e) => {
    const all = DATA.game[lang].words, q = mix(words || all).slice(0, 11); paused = false; $('[data-pause]').textContent = '一時停止'; fx = [];
    result.hidden = true; hero.inert = true; play.dataset.state = 'play'; hud.hidden = false; hud.classList.toggle('calm', !moving());
    game = { all, q, i: 0, boss: words ? q.length : 8, t: 0, wait: 0, left: TIME, score: 0, miss: [], phase: 'aim' };
    $('[data-score]').textContent = '0'; $('[data-time]').textContent = TIME;
    scrollTo({ top: play.getBoundingClientRect().top + scrollY - head, behavior: 'instant' }); ask(); layout(); if (e && !e.detail) answers[0].focus({ preventScroll: true }); need('boss'); wake(); track('word_demo_start', { lang, calm: !moving() });
  };
  const leave = () => { game = null; fx = []; hud.hidden = true; hero.inert = false; play.dataset.state = 'ready'; layout(); wake(); };
  const finish = () => {
    const g = game; played = true; game = null; hud.hidden = true; play.dataset.state = 'result'; demo = { i: demo.i + 1, t: 0, phase: 'aim' }; layout();
    const n = g.score, seen = g.q.slice(0, g.i); $('[data-result-h]').textContent = n === seen.length ? '全部、撃ち落とした！' : `${n}語、撃ち落とした。`;
    $('[data-result-p]').textContent = g.miss.length ? '色のついた単語は、下の「撃ちもらした単語」からもう一度。' : 'ここで会った単語を、もう一度見ておきましょう。';
    $('[data-result-list]').replaceChildren(...seen.map(x => { const li = row(x); if (g.miss.some(y => y[0] === x[0])) li.className = 'miss'; return li; }));
    result.hidden = false; showMissed(); result.focus({ preventScroll: true }); track('word_demo_finish', { lang, score: n });
  };
  const hold = on => { if (!game || !moving() || paused === on) return; paused = on; $('[data-pause]').textContent = on ? 'つづける' : '一時停止'; hud.classList.toggle('paused', on); if (!on) wake(); };
  const stepPlay = dt => {
    if (game) {
      if (paused || !moving()) return;
      if (game.phase === 'aim') { game.left -= dt; game.t += dt / (game.i >= game.boss ? BOSS_FLIGHT : FLIGHT); if (game.t >= 1 || game.left <= 0) { game.t = Math.min(1, game.t); reply(null); } }
      else { game.wait += dt; game.left -= dt; }
      $('[data-time]').textContent = Math.max(0, Math.ceil(game.left)); $('[data-bar]').style.transform = `scaleX(${clamp(game.left / TIME)})`;
      if (game.phase === 'fire' && game.wait > .17) { if (game.hit) { const n = current(); explode(n, n.boss, game.i === game.q.length - 1); game.phase = 'gone'; } else game.phase = 'out'; game.wait = 0; }
      else if (game.phase === 'gone' && game.wait > .85 || game.phase === 'out' && game.wait > 1.15) onward();
    } else if (moving() && result.hidden) {
      if (demo.phase === 'aim') { demo.t += dt / 3; if (demo.t >= .9) { demo.phase = 'fire'; demo.wait = 0; } }
      else { demo.wait += dt; if (demo.phase === 'fire' && demo.wait > .17) { explode(current(), false); demo.phase = 'gone'; demo.wait = 0; } else if (demo.phase === 'gone' && demo.wait > 1.5) demo = { i: demo.i + 1, t: 0, phase: 'aim' }; }
    }
  };
  $('[data-start]').addEventListener('click', e => begin(null, e)); $('[data-again]').addEventListener('click', e => begin(null, e));
  $('[data-close]').addEventListener('click', () => { result.hidden = true; leave(); $('[data-start]').focus({ preventScroll: true }); });
  $('[data-review-go]').addEventListener('click', e => { const list = [...missed]; const l = Object.keys(DATA.game).find(k => DATA.game[k].words.some(w => w[0] === list[list.length - 1][0])); lang = l; begin(list.filter(m => DATA.game[l].words.some(w => w[0] === m[0])), e); });
  $('[data-quit]').addEventListener('click', () => { leave(); $('[data-start]').focus({ preventScroll: true }); }); $('[data-pause]').addEventListener('click', () => hold(!paused)); next.addEventListener('click', e => { onward(); if (game && !e.detail) answers[0].focus({ preventScroll: true }); });
  answers.forEach(b => b.addEventListener('click', () => reply(b)));
  $('[data-langs]').addEventListener('change', e => { lang = e.target.value; });
  addEventListener('keydown', e => { if (!game || !playSeen || e.metaKey || e.ctrlKey || e.altKey) return; if (/^[1-4]$/.test(e.key)) { e.preventDefault(); reply(answers[e.key - 1]); } else if (e.key === 'Escape') { e.preventDefault(); $('[data-quit]').click(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden) hold(true); else wake(); });
  new IntersectionObserver(([e]) => { playSeen = e.isIntersecting; play.classList.toggle('away', !playSeen); if (!playSeen) hold(true); wake(); }, { threshold: .15 }).observe(play);

  /* ---------- one shot, taken apart by scrolling ---------- */
  const shot = $('[data-pin=shot]'), shotCanvas = $('[data-shot]'), steps = $$('.wb-steps li'); let shotAt = -1, bits = null;
  const drawShot = p => {
    if (p === shotAt || !shotCanvas.clientWidth) return; shotAt = p;
    const [c, w, h] = size(shotCanvas, 1.6), wide = w > 900, x = w * (wide ? .69 : .5), y = h * (wide ? .43 : .64), full = wide ? Math.min(w * .44, h * .8, 640) : Math.min(w * .82, h * .44), k = .34 + .66 * out(span(p, 0, .34)), ew = full * k, name = 'enemy-2', im = art[name];
    if (!ready(im)) return; const [iw, ih, px, py, pw, ph] = plateOf(name), hit = span(p, .55, .92), cy = (py + ph / 2 - .5) * full * ih / iw, step = Math.max(3.5, full / 120), big = full * .4;
    if (!bits || bits.full !== full) { const one = fit('harvest', pw * full * .9, ph * full * ih / iw * .62); bits = { full, one, step, a: tiles('harvest', one, step), b: tiles('収穫', big, step) }; }
    c.save(); c.translate(x, y); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 + rnd(i); if (wide ? Math.cos(a) < -.35 : Math.sin(a) < -.3) continue; const r0 = full * (.62 + rnd(i + 1) * .3 + p * .25), len = full * (.1 + rnd(i + 2) * .35) * (1 - span(p, .5, .56) * .8); c.strokeStyle = i % 4 ? '#5f8dff' : SUN; c.globalAlpha = .55; c.lineWidth = 2 + rnd(i) * 3; c.beginPath(); c.moveTo(Math.cos(a) * r0, Math.sin(a) * r0 * .8); c.lineTo(Math.cos(a) * (r0 + len), Math.sin(a) * (r0 + len) * .8); c.stroke(); } c.restore(); c.globalAlpha = 1;
    if (hit > 0) { const r = full * (.2 + .34 * out(clamp(hit * 2.2))); burst(c, x, y, r, .2 + hit * .25, FIRE, 16); burst(c, x, y, r * .8, .4 + hit * .15, SUN, 16); shards(c, name, x, y, full, span(p, .55, .84), full * .9, full * .2, wide ? w * .42 : -1e4, wide ? -1e4 : $('.wb-steps').getBoundingClientRect().bottom - shotCanvas.getBoundingClientRect().top + 30); }
    if (hit <= 0) { const e = enemy(c, name, 'harvest', x, y, ew); if (p > .2 && e) aim(c, x + e.cx, y + e.cy, ew * .3 * lerp(1.7, 1, out(span(p, .2, .34)))); }
    else if (hit < 1) morph(c, bits.a, bits.b, hit, x, y + cy * (1 - hit), step, INK, full * .3);
    else write(c, '収穫', x, y, big, INK);
    const show = span(p, .3, .38) * (1 - span(p, .56, .6));
    if (show > 0) { const list = ['予報', '収穫', '影', '橋'], bw = Math.min(150, (wide ? full : w * .92) / 4 - 8), by = y + full * .5, picked = p > .44; list.forEach((t, i) => { const bx = x + (i - 1.5) * (bw + 8); c.globalAlpha = show * (picked && i !== 1 ? .4 : 1); c.beginPath(); c.roundRect(bx - bw / 2, by - 24 + (1 - out(show)) * 30 + (i === 1 && picked ? 4 : 0), bw, 48, 12); c.fillStyle = i === 1 && picked ? SUN : ICE; c.fill(); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); c.font = '800 20px "M PLUS Rounded 1c","Hiragino Sans",sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = INK; c.fillText(t, bx, by + (1 - out(show)) * 30 + (i === 1 && picked ? 5 : 1)); }); c.globalAlpha = 1; }
    const sy = h - (wide ? 80 : 34), sw = wide ? 190 : 104; if (p > .48 && p < .57) flame(c, x, sy - sw * .3, x, y, span(p, .48, .55), full * .06); craft(c, x, sy, sw, 0, .9);
    if (hit > .8) { c.globalAlpha = span(hit, .8, 1); write(c, 'harvest', x, y - full * .4, full * .085, '#fff', full * .025); c.globalAlpha = 1; }
    const s = p < .3 ? 0 : p < .48 ? 1 : 2; steps.forEach((l, i) => l.classList.toggle('now', i === s));
  };

  /* ---------- one star in ten languages ---------- */
  const starCanvas = $('[data-morph]'), starText = $('[data-star]'), picks = $$('[data-pick] button'), ladder = $('[data-ladder]'), starLive = $('.wb-langs'); let star = 0, from = 0, starP = 1, starWait = 0, chosen = false, starTiles = [];
  const starFont = () => { const w = starCanvas.clientWidth, h = starCanvas.clientHeight; return t => fit(t, w * .92, h * .78); };
  const drawStar = () => {
    if (!starCanvas.clientWidth) return; const [c, w, h] = size(starCanvas, 1.6), px = starFont(), t = DATA.star[star].word;
    if (starP >= 1) { write(c, t, w / 2, h / 2, px(t), INK); return; }
    const step = Math.max(4, w / 170), get = i => starTiles[i] || (starTiles[i] = tiles(DATA.star[i].word, px(DATA.star[i].word), step)); morph(c, get(from), get(star), starP, w / 2, h / 2, step, INK, w * .12);
  };
  const setStar = i => {
    if (i === star) return; from = star; star = i; starP = moving() ? 0 : 1; starWait = 0; const s = DATA.star[i];
    starText.textContent = s.word; starText.lang = s.code; picks.forEach((b, k) => b.setAttribute('aria-pressed', k === i)); const line = $('[data-star-say]'), l = document.createElement('span'); l.lang = s.code; l.textContent = s.word; line.replaceChildren(s.code === 'ja' ? '「star」は日本語で ' : `「星」は${s.ja}で `, l); $('[data-test]').textContent = s.test;
    ladder.replaceChildren(...s.levels.map((v, k) => { const li = document.createElement('li'); li.style.setProperty('--i', k); li.textContent = v; return li; })); wake(); drawStar();
  };
  picks.forEach((b, i) => b.addEventListener('click', () => { if (!chosen) track('word_star_pick', {}); chosen = true; $('[data-star-say]').setAttribute('aria-live', 'polite'); setStar(i); }));

  /* ---------- aim at the real play screen ---------- */
  const eye = $('[data-eye]'), spots = $$('[data-spots] button'), aimBox = $('[data-aim]'), lens = $('[data-lens]'), lensImg = $('img', lens), screen = $('.wb-screen', eye); let spot = 0, spotWait = 0, spotChosen = false;
  const setSpot = i => {
    spot = i; spotWait = 0; const b = spots[i], { x, y, w, h } = b.dataset, k = screen.clientWidth / 800, box = lensImg.parentElement, zoom = Math.min(box.clientWidth / (+w + 30), box.clientHeight / (+h + 30), 1.5);
    spots.forEach((s, n) => s.setAttribute('aria-pressed', n === i)); aimBox.style.transform = `translate(${(x - w / 2) * k}px, ${(y - h / 2) * k}px)`; aimBox.style.width = `${w * k}px`; aimBox.style.height = `${h * k}px`;
    lensImg.style.transform = `translate(${box.clientWidth / 2 - x * zoom}px, ${box.clientHeight / 2 - y * zoom}px) scale(${zoom})`; $('[data-lens-say]').innerHTML = b.innerHTML;
  };
  spots.forEach((b, i) => b.addEventListener('click', () => { spotChosen = true; setSpot(i); }));

  /* ---------- the boss, driven by scroll ---------- */
  const boss = $('[data-pin=boss]'), ship = $('[data-boss]'), hits = $$('[data-hit]'), hp = $('[data-hp]'), bossPhone = $('[data-boss-phone]');
  const drawBoss = p => {
    const k = .34 + .62 * out(span(p, 0, .5)), fall = span(p, .74, .98), n = [.36, .52, .68].filter(v => p > v).length, shake = [.36, .52, .68].reduce((a, v) => a + Math.max(0, 1 - Math.abs(p - v - .02) / .03), 0);
    ship.style.transform = `translate(-50%, -50%) translate3d(${(Math.sin(p * 260) * 9 * shake - fall * vw * .18).toFixed(1)}px, ${(fall * fall * vh * .75).toFixed(1)}px, 0) scale(${k.toFixed(3)}) rotate(${(-fall * 16).toFixed(2)}deg)`;
    hits.forEach((el, i) => el.classList.toggle('on', i < n && fall < .35)); hp.style.transform = `scaleX(${[1, .64, .3, 0][n]})`;
    $('[data-clear]').classList.toggle('on', p > .86); const q = out(span(p, .78, .95)); bossPhone.style.transform = `translate3d(0, ${((1 - q) * vh).toFixed(1)}px, 0) rotate(${(3 + (1 - q) * 10).toFixed(2)}deg)`;
  };

  /* ---------- stray words along the way ---------- */
  $$('[data-stray]').forEach(b => { b.hidden = false; b.addEventListener('click', () => {
    if (b.classList.contains('hit')) return; const word = $('b', b), w = word.textContent, m = b.dataset.stray; keep(w, m); b.classList.add('hit'); b.setAttribute('aria-label', `${w}は「${m}」`); word.lang = 'ja'; word.textContent = m; track('word_stray', { word: w });
    if (moving() && navigator.vibrate) navigator.vibrate(10);
  }); });

  /* ---------- reveal, sleeping loops ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .12 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const live = new Set();
  const sleepers = new IntersectionObserver(l => l.forEach(e => { e.target.classList.toggle('asleep', !e.isIntersecting); if (e.isIntersecting) live.add(e.target); else live.delete(e.target); wake(); }), { rootMargin: '20px' }); $$('[data-live]').forEach(el => sleepers.observe(el));

  /* ---------- the one loop ---------- */
  let vw = innerWidth, vh = innerHeight, head = 76, raf = 0, last = 0, pos = scrollY; const box = new Map();
  const measure = () => { vw = root.clientWidth; vh = innerHeight; head = parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76; [shot, boss].forEach(el => { const r = el.getBoundingClientRect(); box.set(el, [r.top + scrollY, r.height]); }); };
  const part = el => { const [t, h] = box.get(el); return Math.round(clamp((pos + head - t) / Math.max(1, h - (vh - head))) * 2000) / 2000; };
  const near = el => { const [t, h] = box.get(el); return pos > t - vh && pos < t + h; };
  const frame = now => {
    raf = 0; const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; clock += dt; let again = false; const mo = moving();
    if (playSeen && !document.hidden) { stepPlay(dt); if (!(game && paused)) drawPlay(dt); again = mo && !(game && paused); }
    if (mo) {
      const gap = scrollY - pos; pos = Math.abs(gap) < .5 ? scrollY : pos + gap * .22; if (pos !== scrollY) again = true;
      if (near(shot)) drawShot(part(shot)); if (near(boss)) drawBoss(part(boss));
      if (live.has(starLive)) { again = true; if (starP < 1) { starP = Math.min(1, starP + dt / .95); drawStar(); } else if (!chosen && (starWait += dt) > 1.9) setStar((star + 1) % DATA.star.length); }
      if (live.has(eye) && !spotChosen) { again = true; if ((spotWait += dt) > 2.6) setSpot((spot + 1) % spots.length); }
    }
    if (again && !raf) raf = requestAnimationFrame(frame);
  };
  function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  addEventListener('scroll', () => { if (moving()) wake(); }, { passive: true });
  const refresh = () => {
    measure(); pos = scrollY; shotAt = -1; bits = null; starTiles = []; starP = 1; layout(); drawStar(); setSpot(spot);
    if (moving()) { drawShot(part(shot)); drawBoss(part(boss)); }
    else { drawShot(1); steps.forEach(s => s.classList.remove('now')); [ship, bossPhone, hp].forEach(el => { el.style.transform = ''; }); $('[data-clear]').classList.remove('on'); hits.forEach(h => h.classList.remove('on')); if (!game) { fx = []; demo = { i: 0, t: .85, phase: 'aim' }; } }
    wake();
  };
  let soon = 0, lastW = innerWidth, lastH = innerHeight;
  addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - lastH) < 140) return; lastW = innerWidth; lastH = innerHeight; clearTimeout(soon); soon = setTimeout(refresh, 120); }, { passive: true });
  new ResizeObserver(measure).observe(main);

  /* ---------- motion switch: shared with the home page ---------- */
  const toggle = $('[data-motion]'), label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; toggle.classList.toggle('off', !moving()); };
  toggle.hidden = false; $('[data-start]').hidden = false; $('[data-langs]').hidden = false; label();
  toggle.addEventListener('click', () => {
    const here = $$(':scope > section').filter(s => s.getBoundingClientRect().top <= vh * .4).pop(), on = root.classList.toggle('mo');
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    if (game) leave(); label(); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY - head, behavior: 'instant' }); refresh();
  });
  root.classList.add('ready'); refresh();
  Promise.all(wait).then(refresh); addEventListener('load', refresh);
  if (document.fonts) Promise.all(['収穫harvest', 'звезда星星'].map(t => document.fonts.load('40px "Dela Gothic One"', t))).then(refresh).catch(() => { /* the system face is used */ });
})();
