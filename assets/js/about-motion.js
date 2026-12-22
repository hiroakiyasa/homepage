'use strict';
/* /about/ : a maker's cutting table. No dependencies. Scrolling is never taken over; the one pinned scene is position:sticky.
   One rAF loop follows the scroll and sleeps when nothing changes. No sound unless the reader presses the button. */
(() => {
  const root = document.documentElement, main = document.querySelector('.ab');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
  const moving = () => root.classList.contains('mo');
  const show = (...l) => l.forEach(e => { e.hidden = false; });
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'about_toy_use', { app: 'about', demo }); };
  const ink = getComputedStyle(main).getPropertyValue('--hand');
  root.classList.add('ready');

  /* ---------- the sheet: 「勉強しなさい」 is written, rubbed out, and 「もう1問！」 takes its place ---------- */
  const sheet = $('[data-sheet]'), [kid, lead, dust] = ['kid', 'lead', 'dust'].map(k => $(`[data-c=${k}]`)), pencil = $('[data-pencil]'), eraser = $('[data-eraser]'), say = $('[data-say]'), rubBtn = $('[data-rub]');
  let W = 0, H = 0, dpr = 1, job = 0, state = 'blank', cells = new Set(), all = 1, last = null, idle = 0, box = null;
  const place = (el, x, y, r) => { el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${r}deg)`; };
  const holdPencil = (x, y, r = -52) => place(pencil, x, y - pencil.offsetHeight / 2, r);
  const holdEraser = (x, y, r = -16) => place(eraser, x - eraser.offsetWidth * .12, y - eraser.offsetHeight * .5, r);
  const rest = () => { if (W < 600) { holdPencil(W * .3, H * .77, -4); holdEraser(W * .8, H * .64, 12); } else { holdPencil(W * .62, H * .87, -6); holdEraser(W * .83, H * .74, 12); } };
  const line = (text, size, font) => { const c = lead.getContext('2d'); c.font = `${size}px ${font}`; return c.measureText(text).width / dpr; };
  const fit = (text, font, share, tall) => { const at = line(text, 100 * dpr, font); return Math.min(W * share / at * 100, H * tall); };
  const plate = (text, size, font, colour, x, y, rough) => {  // the finished word, kept off screen; writing uncovers it
    const c = document.createElement('canvas'); c.width = kid.width; c.height = kid.height; const g = c.getContext('2d');
    g.font = `${size * dpr}px ${font}`; g.textBaseline = 'middle'; g.fillStyle = colour; g.strokeStyle = colour; g.lineJoin = 'round';
    let cx = x * dpr; const chars = [];
    for (const [i, ch] of [...text].entries()) {
      const w = g.measureText(ch).width, dy = Math.sin(i * 2.3) * size * .02 * dpr;
      g.save(); g.translate(cx + w / 2, y * dpr + dy); g.rotate(Math.sin(i * 1.7) * .025); g.fillText(ch, -w / 2, 0); if (rough > 1) { g.lineWidth = size * .035 * dpr; g.strokeText(ch, -w / 2, 0); } g.restore();
      chars.push([cx / dpr, w / dpr]); cx += w;
    }
    g.globalCompositeOperation = 'destination-out'; let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const n = Math.min(9000, W * H / 26); for (let i = 0; i < n; i++) { g.globalAlpha = .25 + rnd() * .4; g.fillRect(rnd() * c.width, rnd() * c.height, 1 + rnd() * 2.2 * dpr, 1 + rnd() * dpr); }
    return { c, chars, size, y };
  };
  const write = (canvas, p, speed, done) => {  // the tip runs in a zigzag over each letter and uncovers what it passes
    const g = canvas.getContext('2d'), mine = ++job, tip = [], S = p.size;
    p.chars.forEach(([x, w]) => { for (let k = 0; k <= 6; k++) tip.push([x + (k % 2 ? w * .98 : w * .02), p.y - S * .56 + S * 1.12 * k / 6, k === 0]); });
    g.strokeStyle = g.createPattern(p.c, 'no-repeat'); g.lineWidth = S * .42 * dpr; g.lineCap = 'round'; g.lineJoin = 'round';
    let i = 0, u = 0, before = performance.now();
    const step = now => {
      if (mine !== job) return;
      let go = Math.min(50, now - before) / 1000 * speed; before = now;
      while (go > 0 && i < tip.length - 1) {
        const [ax, ay] = tip[i], [bx, by, jump] = tip[i + 1], len = jump ? .5 : 1, d = Math.min(go, (1 - u) * len); const v = u + d / len;
        if (!jump) { g.beginPath(); g.moveTo(lerp(ax, bx, u) * dpr, lerp(ay, by, u) * dpr); g.lineTo(lerp(ax, bx, v) * dpr, lerp(ay, by, v) * dpr); g.stroke(); }
        u = v; go -= d; if (u >= .999) { i++; u = 0; }
      }
      const a = tip[i], b = tip[Math.min(i + 1, tip.length - 1)]; holdPencil(lerp(a[0], b[0], u), lerp(a[1], b[1], u), -50 + Math.sin(i + u * 3) * 3);
      if (i < tip.length - 1) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  };
  const strict = () => { const font = ink, s = fit('勉強しなさい', font, W < 600 ? .84 : .76, .46), w = line('勉強しなさい', s * dpr, font); return [s, (W - w) / 2 + W * .015, H * .45, font]; };
  const clearAll = () => [kid, lead, dust].forEach(c => { const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, c.width, c.height); });
  const size = () => { W = sheet.clientWidth; H = sheet.clientHeight; dpr = Math.min(2, devicePixelRatio || 1); [kid, lead, dust].forEach(c => { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); }); };
  const more = () => { const font = "'Ab Yomogi', " + ink, s = fit('もう1問！', font, .7, .56), w = line('もう1問！', s * dpr, font); return plate('もう1問！', s, font, '#c8321f', (W - w) / 2 - W * .05, H * .47, 2); };
  const ready4rub = () => { state = 'written'; rest(); say.textContent = '消しゴムで、こすってみてください。'; rubBtn.textContent = '消しゴムで消す'; clearTimeout(idle); if (moving()) idle = setTimeout(() => { if (state === 'written' && !sheet.closest('.asleep')) autoRub(); }, 4200); };
  const begin = () => {
    clearTimeout(idle); job++; size(); clearAll(); sheet.classList.remove('done'); cells = new Set(); last = null;
    const [s, x, y, font] = strict(), p = plate('勉強しなさい', s, font, '#4c4c55', x, y, 1), end = p.chars[5]; box = [x, y - s * .5, end[0] + end[1] - x, s]; all = 22 * 5;
    if (!moving()) { lead.getContext('2d').drawImage(p.c, 0, 0); ready4rub(); return; }
    state = 'writing'; say.textContent = ''; rubBtn.textContent = '消しゴムで消す'; rest(); write(lead, p, 26, ready4rub);
  };
  const finish = () => {
    if (state === 'done') return; state = 'done'; clearTimeout(idle); sheet.classList.remove('rubbing');
    const g = lead.getContext('2d'); g.globalCompositeOperation = 'destination-out'; g.globalAlpha = 1;
    const wipe = () => { g.fillStyle = '#000'; g.fillRect(0, 0, lead.width, lead.height); };
    const p = more(), over = () => { say.textContent = '息子から順位の報告が来るようになった。その話は、第6話に。'; rubBtn.textContent = 'もう一度書く'; };
    if (!moving()) { wipe(); kid.getContext('2d').drawImage(p.c, 0, 0); sheet.classList.add('done'); rest(); over(); return; }
    let n = 0; const fade = () => { g.fillStyle = '#0003'; g.fillRect(0, 0, lead.width, lead.height); if (++n < 26) requestAnimationFrame(fade); else wipe(); }; fade();
    rest(); say.textContent = '';
    write(kid, p, 24, () => { sheet.classList.add('done'); rest(); over(); });
  };
  const rubAt = (x, y) => {
    const g = lead.getContext('2d'), r = Math.max(24, eraser.offsetHeight * .36); g.globalCompositeOperation = 'destination-out'; g.globalAlpha = .62; g.lineWidth = r * 2 * dpr; g.lineCap = 'round'; g.strokeStyle = '#000';
    const from = last || [x, y]; g.beginPath(); g.moveTo(from[0] * dpr, from[1] * dpr); g.lineTo(x * dpr + .1, y * dpr); g.stroke();
    const far = Math.hypot(x - from[0], y - from[1]), n = Math.max(1, Math.ceil(far / 12));
    for (let i = 0; i <= n; i++) for (const o of [-.6, 0, .6]) { const u = (lerp(from[0], x, i / n) - box[0]) / box[2], v = (lerp(from[1], y, i / n) + o * r - box[1]) / box[3]; if (u >= 0 && u < 1 && v >= 0 && v < 1) cells.add(Math.floor(u * 22) * 5 + Math.floor(v * 5)); }
    if (far > 5 && (W > 600 || Math.random() < .3)) {  // rubbings
      const d = dust.getContext('2d'); d.setTransform(dpr, 0, 0, dpr, 0, 0); d.strokeStyle = ['#8d8d92', '#b9b8b4', '#6f6f77'][cells.size % 3]; d.lineWidth = 1.6 + Math.random() * 1.8; d.lineCap = 'round';
      const cx = x + (Math.random() - .5) * r * 2.6, cy = y + r * (.4 + Math.random() * .9), a = Math.random() * 3; d.beginPath(); d.moveTo(cx, cy); d.quadraticCurveTo(cx + 4 * Math.cos(a), cy + 5, cx + (5 + Math.random() * 8) * Math.cos(a), cy + 5 * Math.sin(a)); d.stroke();
    }
    last = [x, y]; if (cells.size / all > .8) finish();
  };
  const autoRub = () => {
    if (state === 'done') { begin(); return; }
    if (state === 'writing') { job++; const [s, x, y, font] = strict(); lead.getContext('2d').drawImage(plate('勉強しなさい', s, font, '#4c4c55', x, y, 1).c, 0, 0); }
    clearTimeout(idle); if (!moving()) { finish(); return; }
    state = 'auto'; last = null; rest(); const mine = ++job, t0 = performance.now(), T = 2300, turns = 15;
    const step = now => {
      if (mine !== job || state !== 'auto') return;
      const t = Math.min(1, (now - t0) / T), z = t * turns, k = Math.floor(z), f = k % 2 ? 1 - (z - k) : z - k, x = box[0] + box[2] * clamp(t * 1.06 - .02 + (f - .5) * .05), y = box[1] + box[3] * lerp(-.02, 1.02, f);
      rubAt(x, y); holdEraser(x, y, -16 + (f - .5) * 10); if (t < 1) requestAnimationFrame(step); else finish();
    };
    requestAnimationFrame(step);
  };
  const at = e => { const b = sheet.getBoundingClientRect(), a = 1.1 * Math.PI / 180, dx = e.clientX - (b.left + b.width / 2), dy = e.clientY - (b.top + b.height / 2); return [dx * Math.cos(a) - dy * Math.sin(a) + W / 2, dx * Math.sin(a) + dy * Math.cos(a) + H / 2]; };
  dust.addEventListener('pointerdown', e => { if (state === 'done' || state === 'writing') return; job++; state = 'hand'; clearTimeout(idle); last = null; sheet.classList.add('rubbing'); dust.setPointerCapture(e.pointerId); const p = at(e); rubAt(...p); if (state === 'hand') holdEraser(...p); tried('eraser'); });
  dust.addEventListener('pointermove', e => { if (state === 'hand' && sheet.classList.contains('rubbing')) { const p = at(e); rubAt(...p); if (state === 'hand') holdEraser(...p); } else if (state === 'written' && e.pointerType === 'mouse') { clearTimeout(idle); holdEraser(...at(e)); } }, { passive: true });
  ['pointerup', 'pointercancel'].forEach(n => dust.addEventListener(n, () => { sheet.classList.remove('rubbing'); last = null; if (state === 'hand') ready4rub(); }));
  rubBtn.addEventListener('click', () => { autoRub(); tried('eraser'); });
  show($('[data-foot]'));
  Promise.all([document.fonts.load(`600 40px 'Ab Klee'`, '勉強しなさい'), document.fonts.load(`40px 'Ab Yomogi'`, 'もう1問！')]).catch(() => { /* the fallback hand is used */ }).then(begin);

  /* ---------- reading: closed until asked, always in the page ---------- */
  const texts = $$('.ab-full'), allBtn = $('[data-all]');
  const openAll = on => { texts.forEach(d => { d.open = on; }); allBtn.setAttribute('aria-pressed', on); allBtn.textContent = on ? '本文をとじる' : '12話の本文をすべて開く'; };
  if (moving()) openAll(false); else openAll(true);
  show($('[data-ways]')); allBtn.addEventListener('click', () => { openAll(allBtn.getAttribute('aria-pressed') !== 'true'); tried('read-all'); });
  addEventListener('beforeprint', () => openAll(true));

  /* ---------- seen / asleep ---------- */
  const eps = $$('.ab-ep');
  const seen = new IntersectionObserver(l => l.forEach(e => { if (!e.isIntersecting) return; const t = e.target; t.classList.add('in', 'rise'); setTimeout(() => t.classList.remove('rise'), 1300); seen.unobserve(t); t.dispatchEvent(new Event('seen')); }), { rootMargin: '0px 0px -18% 0px', threshold: .12 });
  [...eps, ...$$('[data-draw]')].forEach(el => seen.observe(el));
  const live = new IntersectionObserver(l => l.forEach(e => e.target.classList.toggle('asleep', !e.isIntersecting)), { rootMargin: '40px' });
  $$('[data-live], .ab-sea').forEach(el => live.observe(el));

  /* ---------- 1 tear-off calendar, 2 flap, 3 clock, 4 day and checks ---------- */
  const cal = $('[data-cal]'), leaves = $$('span', cal); let leaf = 0;
  const tear = () => { if (leaf >= leaves.length - 1) { leaves.forEach(l => l.classList.remove('off')); leaf = 0; } else leaves[leaf++].classList.add('off'); $('i', cal).textContent = leaf >= leaves.length - 1 ? 'もどす' : 'めくる'; };
  cal.addEventListener('click', () => { tear(); tried('calendar'); });
  const flap = $('[data-flap]'); const turnFlap = () => flap.setAttribute('aria-pressed', flap.getAttribute('aria-pressed') !== 'true'); flap.addEventListener('click', () => { turnFlap(); tried('flap'); });
  eps[1].addEventListener('seen', () => { if (moving()) setTimeout(() => { if (!used.flap) turnFlap(); }, 1700); });
  const hour = $('#ab-hour'), hourOut = $('output', eps[2]), dio3 = $('[data-dio]', eps[2]);
  const setHour = h => { dio3.style.setProperty('--h', `${h * 30}deg`); dio3.style.setProperty('--m', `${h * 360}deg`); dio3.style.setProperty('--dark', clamp((Math.abs(h - 11.5) - 4.5) / 4.5) * .86); };
  const showHour = () => { const h = +hour.value; setHour(h); hourOut.textContent = `${h < 12 ? '午前' : '午後'}${h % 12}時`; hour.setAttribute('aria-valuetext', hourOut.textContent); };
  hour.addEventListener('input', () => { hour.touched = 1; showHour(); tried('clock'); });
  eps[2].addEventListener('seen', () => { if (!moving()) return; const t0 = performance.now(); setHour(0); const run = now => { if (hour.touched) return; const t = clamp((now - t0 - 700) / 2100); setHour(10 * (1 - Math.pow(1 - t, 3))); if (t < 1) requestAnimationFrame(run); }; requestAnimationFrame(run); });
  const day = $('[data-day]'), tabs = $$('.ab-tabs button', day); let dayAt = -1, dayTimer = 0;
  const setDay = i => { dayAt = i; const b = tabs[i]; day.classList.add('lit'); day.style.setProperty('--sx', `${b.dataset.x}%`); day.style.setProperty('--sy', `${b.dataset.y}%`); tabs.forEach(t => t.setAttribute('aria-pressed', t === b)); $('.say', day).textContent = b.dataset.t; };
  tabs.forEach((b, i) => b.addEventListener('click', () => { clearInterval(dayTimer); setDay(i); tried('day'); }));
  eps[3].addEventListener('seen', () => { if (!moving()) return; setDay(0); let n = 0; dayTimer = setInterval(() => { if (++n > 2 || !moving()) { clearInterval(dayTimer); return; } setDay(n); }, 2600); });
  const checks = $('[data-checks]'); checks.addEventListener('change', () => { checks.classList.toggle('ok', $$('input', checks).every(i => i.checked)); tried('checks'); });

  /* ---------- 5 the drill that stops, 6 the town that grows ---------- */
  const drill = $('[data-drill]'), marks = $$('.marks i', drill), drillSay = $('p', drill), drillBtn = $('[data-more]', drill); let solved = 0;
  const drillText = ['まずは5問。', 'もう5問。', '次は、なんのため？', 'ちょっと飽きてきた。', '20〜30問で、手が止まった。'];
  const showDrill = n => { marks.forEach((m, i) => { m.classList.toggle('on', i < n); m.style.animationDelay = ''; }); drill.classList.toggle('stop', n >= 25); drillBtn.textContent = n >= 25 ? 'はじめから' : '5問とく'; };
  drillBtn.addEventListener('click', () => {
    tried('drill'); if (solved >= 25) { solved = 0; drill.classList.remove('go'); showDrill(0); drillSay.textContent = '問題も解説も、次の単元もあるのに。'; return; }
    drill.classList.add('go'); const from = solved; solved += 5; drillSay.textContent = drillText[solved / 5 - 1]; if (!moving()) { showDrill(solved); return; }
    const goal = solved, gap = 70 + from * 9; drillBtn.disabled = true; for (let k = 1; k <= 5; k++) setTimeout(() => { showDrill(from + k); if (k === 5) { drillBtn.disabled = false; showDrill(goal); } }, gap * k);  // every round feels slower
  });
  const town = $('[data-town]'), homes = $$('[data-b]', town), townSay = $('.ab-row p', town), townBtn = $('[data-more]', town), PER = 3; let built = 0;
  const grow = n => { homes.forEach((h, i) => { h.style.setProperty('--d', i >= built && i < n ? `${(i - built) * .11}s` : '0s'); h.classList.toggle('up', i < n); }); built = n; const full = n >= homes.length; town.classList.toggle('full', full); townSay.textContent = n ? `${n / PER * 5}問で、${n}つ目の建物。${full ? '次は、何が建つだろう。' : ''}` : '解くほど、街が大きくなる。'; townBtn.textContent = full ? '更地にもどす' : '5問とく'; };
  townBtn.addEventListener('click', () => { town.touched = 1; tried('town'); grow(built >= homes.length ? 0 : built + PER); });

  /* ---------- 7 page turn and voice, 8 boats ---------- */
  const page = $('[data-turnpage]'), openBtn = $('[data-open]', page), voiceBtn = $('[data-voice]', page); let voice = null; show(openBtn, voiceBtn);
  openBtn.addEventListener('click', () => { const on = page.classList.toggle('open'); openBtn.textContent = on ? '問題にもどる' : 'めくって、理由を見る'; tried('page'); });
  voiceBtn.addEventListener('click', () => {
    if (!voice) { voice = new Audio('/assets/quest/learning-microscope-voice.m4a'); ['ended', 'pause'].forEach(n => voice.addEventListener(n, () => { voiceBtn.textContent = '読み上げを聞く'; })); }
    if (!voice.paused) { voice.pause(); voice.currentTime = 0; return; }
    voice.play().then(() => { voiceBtn.textContent = '読み上げを止める'; }).catch(() => { voiceBtn.textContent = '再生できませんでした'; }); tried('voice');
  });
  const sea = $('[data-sea]'), boats = $$('[data-boat]', sea), gather = $('[data-gather]'), seaSay = $('[data-sea-say]'); show(gather);
  const sail = b => { b.style.setProperty('--to', `${sea.clientWidth * .74 - b.offsetLeft}px`); b.classList.add('home'); const left = boats.filter(x => !x.classList.contains('home')).length; sea.classList.toggle('all', !left); seaSay.textContent = left ? `入口は、あと${left}つに分かれています。` : 'ひとつの入口から、選べるようになりました。'; gather.textContent = left ? 'ひとつにまとめる' : 'もう一度うかべる'; };
  boats.forEach(b => b.addEventListener('click', () => { sail(b); tried('boats'); }));
  gather.addEventListener('click', () => { tried('boats'); if (sea.classList.contains('all')) { boats.forEach(b => b.classList.remove('home')); sea.classList.remove('all'); seaSay.textContent = '教科ごとに分かれていた入口を、ひとつに。'; gather.textContent = 'ひとつにまとめる'; } else boats.filter(b => !b.classList.contains('home')).forEach((b, i) => setTimeout(() => sail(b), moving() ? i * 260 : 0)); });

  /* ---------- 9 magnifier ---------- */
  const look = $('[data-look]'), lens = $('.lens', look), chart = $('svg', look), copy = chart.cloneNode(true), ZOOM = 1.75; copy.querySelector('defs').remove(); lens.append(copy); show(lens, $('[data-spots]')); let eye = [.25, .62], eyeTo = [.25, .62], eyeRaf = 0;
  const drawLens = () => { const w = look.clientWidth, h = look.clientHeight, r = lens.offsetWidth / 2, x = eye[0] * w, y = eye[1] * h, top = chart.getBoundingClientRect().top - look.getBoundingClientRect().top; copy.style.width = `${w}px`; lens.style.transform = `translate(${(x - r).toFixed(1)}px, ${(y - r).toFixed(1)}px)`; copy.style.transform = `translate(${(r - x * ZOOM).toFixed(1)}px, ${(r - (y - top) * ZOOM).toFixed(1)}px) scale(${ZOOM})`; };
  const follow = () => { eye = eye.map((v, i) => lerp(v, eyeTo[i], .2)); drawLens(); eyeRaf = Math.hypot(eye[0] - eyeTo[0], eye[1] - eyeTo[1]) > .001 ? requestAnimationFrame(follow) : 0; };
  const lookAt = (x, y) => { eyeTo = [clamp(x, .08, .92), clamp(y, .2, .85)]; if (!moving()) { eye = eyeTo; drawLens(); } else if (!eyeRaf) eyeRaf = requestAnimationFrame(follow); };
  const onChart = b => { const l = look.getBoundingClientRect(), c = chart.getBoundingClientRect(); return [(c.left - l.left + b.dataset.x / 700 * c.width) / l.width, (c.top - l.top + b.dataset.y / 290 * c.height) / l.height]; };
  const peer = e => { const b = look.getBoundingClientRect(); lookAt((e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height); tried('lens'); };
  look.addEventListener('pointermove', peer, { passive: true }); look.addEventListener('pointerdown', peer);
  $$('[data-spots] button').forEach(b => b.addEventListener('click', () => { lookAt(...onChart(b)); tried('lens'); }));
  eps[8].addEventListener('seen', () => { if (moving()) setTimeout(() => { if (!used.lens) lookAt(...onChart($('[data-spots]').lastElementChild)); }, 1500); });

  /* ---------- 10 lights in the paper town ---------- */
  const lights = $('[data-lights]'), night = $('canvas', lights); let wins = null, lamp = null, lightRaf = 0, view = null;
  const mapTown = () => { if (!wins) return; const w = lights.clientWidth, h = lights.clientHeight, d = Math.min(1.5, devicePixelRatio || 1), k = Math.max(w / wins.w, h / wins.h); night.width = Math.round(w * d); night.height = Math.round(h * d); view = { k, d, ox: (w - wins.w * k) / 2, oy: h - wins.h * k }; wins.list.forEach(b => { b.drawn = -1; }); drawLights(); };
  const drawLights = () => {
    lightRaf = 0; if (!view) return; const g = night.getContext('2d'), { k, d, ox, oy } = view; let busy = false;
    for (const b of wins.list) {
      if (b.now !== b.goal) { b.now = moving() ? Math.min(b.goal, b.now + .07) : b.goal; busy = busy || b.now !== b.goal; }
      if (b.now === b.drawn) continue; b.drawn = b.now; const m = 16, x = b.x - m, y = b.y - m, w = b.w + m * 2, h = b.h + m * 2, X = (x * k + ox) * d, Y = (y * k + oy) * d;
      g.clearRect(X, Y, w * k * d, h * k * d); g.globalAlpha = b.now; g.drawImage(lamp, x, y, w, h, X, Y, w * k * d, h * k * d); g.globalAlpha = 1;
    }
    if (busy) lightRaf = requestAnimationFrame(drawLights);
  };
  const lit = test => { if (!wins) return; let n = 0; wins.list.forEach((b, i) => { if (!b.goal && test(b, i)) { b.goal = 1; n++; } }); if (n && !lightRaf) lightRaf = requestAnimationFrame(drawLights); };
  const touchTown = e => { if (!view) return; const r = lights.getBoundingClientRect(), x = (e.clientX - r.left - view.ox) / view.k, y = (e.clientY - r.top - view.oy) / view.k, near = 52 / view.k; lit(b => Math.hypot(b.x + b.w / 2 - x, b.y + b.h / 2 - y) < near); tried('lights'); };
  lights.addEventListener('pointermove', touchTown, { passive: true }); lights.addEventListener('pointerdown', touchTown);
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return; o.disconnect(); lamp = new Image(); lamp.src = '/assets/about-motion/town-on.webp';
    Promise.all([fetch('/assets/about-motion/town.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }), lamp.decode()]).then(([d]) => { wins = { w: d.w, h: d.h, list: d.windows.map(([x, y, w, h], i) => ({ x, y, w, h, now: 0, goal: 0, drawn: -1, turn: (i * 37 % 96) / 96 })) }; mapTown(); if (!moving()) lit(() => true); else tick(); }).catch(() => { /* the unlit town stays */ });
  }, { rootMargin: '900px' }).observe(lights);

  /* ---------- 11 letter ---------- */
  const mail = $('[data-mail]'), mailBtn = $('[data-open]', mail), who = $$('.tabs button', mail), cards = $$('.cards div', mail); show(mailBtn);
  const letter = $('.sheet', mail), raise = () => { const p = letter.lastElementChild, c = letter.parentElement; letter.style.setProperty('--up', `${Math.round(c.clientHeight * .05 - letter.offsetTop - p.offsetTop - p.offsetHeight)}px`); };  // the last line clears the envelope
  const openMail = on => { raise(); mail.classList.toggle('open', on); mailBtn.textContent = on ? '手紙をしまう' : '手紙をひらく'; };
  mailBtn.addEventListener('click', () => { openMail(!mail.classList.contains('open')); tried('letter'); }); who.forEach((b, i) => b.addEventListener('click', () => { who.forEach((x, k) => { x.setAttribute('aria-pressed', k === i); cards[k].classList.toggle('on', k === i); }); tried('profiles'); }));
  eps[10].addEventListener('seen', () => { if (moving()) setTimeout(() => { if (!used.letter) openMail(true); }, 1100); });

  /* ---------- 12 ten thousand points become one person ---------- */
  const one = $('[data-one]'), sky = $('canvas', one), N = 10000; let pts = null, oneAt = -1, frameData = null;
  const drawOne = p => {
    if (!pts || p === oneAt) return; oneAt = p; const w = sky.width, h = sky.height, g = sky.getContext('2d'); if (!w) return;
    if (!frameData || frameData.width !== w || frameData.height !== h) { frameData = g.createImageData(w, h); frameData.buf = new Uint32Array(frameData.data.buffer); }
    const buf = frameData.buf; buf.fill(0); const s = Math.min(h * .74, w * .94 / 1.1667), L = (w - s * 1.1667) / 2, T = h * .56 - s / 2, dot = Math.max(2, Math.round(s / 235));
    for (let i = 0; i < N; i++) {
      const t = ease(clamp((p * 1.5 - pts.lag[i] * .5))), swirl = Math.sin(t * Math.PI), a = pts.ang[i] + t * 2.2;
      const x = lerp(pts.fx[i] * w, L + pts.x[i] * s * 1.1667, t) + Math.cos(a) * swirl * s * .16, y = lerp(pts.fy[i] * h, T + pts.y[i] * s, t) + Math.sin(a) * swirl * s * .12, v = lerp(.4 + pts.lag[i] * .4, Math.min(1, pts.v[i] * 1.15 + .08), t) * 255 | 0;
      const X = x | 0, Y = y | 0; if (X < 0 || Y < 0 || X >= w - dot || Y >= h - dot) continue; const c = (v << 24) | (170 << 16) | (226 << 8) | 255;
      for (let j = 0; j < dot; j++) for (let k = 0; k < dot; k++) buf[(Y + j) * w + X + k] = c;
    }
    g.putImageData(frameData, 0, 0); one.classList.add('drawn');
  };
  const sizeOne = () => { const pin = sky.parentElement, d = Math.min(innerWidth < 800 ? 1.6 : 1, devicePixelRatio || 1); sky.width = Math.round(pin.clientWidth * d); sky.height = Math.round(pin.clientHeight * d); oneAt = -1; if (!pts) return;
    const cols = Math.max(20, Math.round(Math.sqrt(N * sky.width / sky.height))), rows = Math.ceil(N / cols); for (let i = 0; i < N; i++) { const q = pts.q[i]; pts.fx[i] = (q % cols + .5 + (pts.lag[i] - .5) * .8) / cols; pts.fy[i] = (Math.floor(q / cols) + .5 + (pts.ang[i] / 6.28 - .5) * .8) / rows; } };
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return; o.disconnect();
    fetch('/assets/about-motion/one.bin').then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => {
      const xy = new Uint16Array(b, 0, N * 2), v = new Uint8Array(b, N * 4, N), f = () => new Float32Array(N); pts = { x: f(), y: f(), v: f(), fx: f(), fy: f(), lag: f(), ang: f(), q: f() }; 
      for (let i = 0; i < N; i++) { const q = (i * 7919) % N; pts.x[i] = xy[i * 2] / 65535; pts.y[i] = xy[i * 2 + 1] / 65535; pts.v[i] = v[i] / 255; pts.q[i] = q; pts.lag[i] = Math.random(); pts.ang[i] = Math.random() * 6.28; }
      sizeOne(); if (moving()) tick(); else drawOne(1);
    }).catch(() => { one.classList.remove('drawn'); });
  }, { rootMargin: '900px' }).observe(one);

  /* ---------- pleated pictures ---------- */
  const pleats = $$('[data-pleat]').map(el => {
    const [a, b] = $$('img', el), n = innerWidth < 780 ? 8 : 12, cap = el.nextElementSibling; el.style.setProperty('--n', n); let cut = false;
    const o = { el, cap, v: -1, hand: null, back: 0, cut: () => { if (cut) return; cut = true; for (let i = 0; i < n; i++) { const s = document.createElement('span'); s.className = 's'; s.style.setProperty('--i', i); for (const [k, im] of [['a', a], ['b', b]]) { const f = document.createElement('i'); f.className = k; f.style.backgroundImage = `url(${im.getAttribute('src')})`; s.append(f); } el.append(s); } el.classList.add('cut'); } };
    const drag = e => { const r = el.getBoundingClientRect(); clearTimeout(o.back); o.hand = clamp((e.clientX - r.left) / r.width * 1.24 - .12); tick(); tried('pleat'); };
    el.addEventListener('pointermove', drag, { passive: true }); el.addEventListener('pointerdown', drag); el.addEventListener('pointerleave', () => { o.back = setTimeout(() => { o.hand = null; tick(); }, 900); });
    el.tabIndex = 0; el.setAttribute('role', 'slider'); el.setAttribute('aria-label', `${$('span', cap).textContent}から${cap.lastElementChild.textContent}へ`); el.setAttribute('aria-valuemin', 0); el.setAttribute('aria-valuemax', 100);
    el.addEventListener('keydown', e => { const d = { ArrowRight: .2, ArrowUp: .2, ArrowLeft: -.2, ArrowDown: -.2 }[e.key]; if (!d) return; e.preventDefault(); o.hand = clamp((o.hand ?? o.v) + d); if (moving()) tick(); else setPleat(o, o.hand); });
    return o;
  });
  const setPleat = (o, v) => { if (v === o.v) return; o.cut(); o.v = v; const t = (v * 2 - 1) * Math.PI / 4, A = Math.cos(Math.PI / 4 + t), B = Math.cos(Math.PI / 4 - t), a = A / (A + B), k = 9 * (1 - Math.abs(v * 2 - 1)), s = o.el.style; s.setProperty('--a', a.toFixed(4)); s.setProperty('--b', (1 - a).toFixed(4)); s.setProperty('--ka', `${k.toFixed(2)}deg`); s.setProperty('--kb', `${(-k).toFixed(2)}deg`); s.setProperty('--fold', (1 - Math.abs(v * 2 - 1)).toFixed(2)); o.cap.style.setProperty('--v', v.toFixed(3)); o.el.setAttribute('aria-valuenow', Math.round(v * 100)); };
  pleats.forEach(o => { const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); if (o.v < 0) setPleat(o, moving() ? 0 : .5); } }, { rootMargin: '500px' }); io.observe(o.el); });
  show($('[data-pleat-hint]'));

  /* ---------- maze ---------- */
  const maze = $('[data-maze]'), less = $('[data-less]'); show(less); maze.dataset.n = 0;
  less.addEventListener('click', () => { const n = (+maze.dataset.n + 1) % 4; maze.dataset.n = n; less.textContent = n === 3 ? '迷路にもどす' : '迷いを減らす'; tried('maze'); });

  /* ---------- the red thread: from the spool, pin to pin ---------- */
  const story = $('.about-story'); let threads = [], woven = 0;
  const weave = () => {
    const s = story.getBoundingClientRect(), pins = $$('.ab-pinhead').map(p => { const r = p.getBoundingClientRect(); return [r.left + r.width / 2 - s.left, r.top + r.height * .62 - s.top, p.closest('.ab-ep')]; }), spool = $('.ab-spool').getBoundingClientRect();
    const list = [[spool.left + spool.width * .9 - s.left, spool.bottom - s.top - 4, null], ...pins];
    while (threads.length < pins.length) { const v = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); v.setAttribute('class', 'ab-thread'); v.setAttribute('aria-hidden', 'true'); p.setAttribute('pathLength', '1'); v.append(p); story.prepend(v); threads.push(v); }
    threads.forEach((v, i) => {
      const [ax, ay] = list[i], [bx, by, ep] = list[i + 1], x = Math.min(ax, bx), y = Math.min(ay, by), w = Math.abs(bx - ax) + 1, h = Math.abs(by - ay) + 1; v.ep = ep; v.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
      const X = q => (q - x).toFixed(1), Y = q => (q - y).toFixed(1), edge = i % 2 ? s.width - 14 : 14, far = by - ay > 420;
      $('path', v).setAttribute('d', far ? `M${X(ax)} ${Y(ay)}C${X(ax)} ${Y(ay + 90)} ${X(edge)} ${Y(ay + 60)} ${X(edge)} ${Y(lerp(ay, by, .45))}S${X(bx + (edge - bx) * .4)} ${Y(by - 60)} ${X(bx)} ${Y(by)}` : `M${X(ax)} ${Y(ay)}Q${X((ax + bx) / 2)} ${Y(Math.max(ay, by) + 54)} ${X(bx)} ${Y(by)}`);
    });
  };
  const weaveSoon = () => { clearTimeout(woven); woven = setTimeout(weave, 160); };
  const pull = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) threads.forEach(v => { if (v.ep === e.target) v.classList.add('on'); }); }), { rootMargin: '0px 0px -8% 0px' });

  /* ---------- scroll ---------- */
  const cello = $('[data-cello]'), rail = $('[data-rail]'), knots = $$('a', rail), next = $('[data-next]'); let pos = scrollY, raf = 0, vh = innerHeight, now = -1;
  const where = () => {
    const mid = vh * .5; let i = -1; eps.forEach((e, k) => { if (e.getBoundingClientRect().top < mid) i = k; }); const s = story.getBoundingClientRect(), off = s.top > mid || s.bottom < vh * .9 || i < 0;
    rail.classList.toggle('off', off); next.classList.toggle('off', off || i >= 11); if (i === now || i < 0) return; now = i; knots.forEach((a, k) => { a.classList.toggle('now', k === i); if (k === i) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    $('b', next).textContent = `${i + 1} / 12`; next.setAttribute('href', `#episode-${String(Math.min(12, i + 2)).padStart(2, '0')}`);
  };
  function frame() {
    const gap = scrollY - pos; pos = Math.abs(gap) < .5 ? scrollY : pos + gap * .22; const shift = scrollY - pos; let busy = pos !== scrollY;
    const top = el => el.getBoundingClientRect().top + shift;
    for (const o of pleats) { const r = o.el.getBoundingClientRect(), y = r.top + shift; if (r.bottom < -200 || r.top > vh + 300) continue; const goal = o.hand ?? ease(clamp((vh * .74 - y) / (vh * .52))), v = o.v < 0 ? goal : o.hand === null ? goal : lerp(o.v, goal, .22); setPleat(o, Math.abs(v - goal) < .01 ? goal : v); if (o.v !== goal) busy = true; }
    const t1 = top(one), h1 = one.offsetHeight; if (t1 < vh && t1 + h1 > 0) { const p = clamp((76 - t1) / Math.max(1, h1 - vh + 76) * 1.12); one.style.setProperty('--p', p.toFixed(3)); drawOne(Math.round(p * 400) / 400); }
    if (wins) { const t = top(lights), q = clamp((vh * .7 - t) / (lights.offsetHeight * .9)) * .72; if (q > 0) lit(b => b.turn < q); }
    const c = cello.getBoundingClientRect(); if (c.top < vh && c.bottom > 0) cello.style.setProperty('--p', ease(clamp((vh * .95 - c.top - shift) / (vh * .55))).toFixed(3));
    for (const d of dios) { const r = d.getBoundingClientRect(); if (r.bottom > 0 && r.top < vh && !d.held) d.style.setProperty('--py', clamp((r.top + r.height / 2) / vh * 2 - 1, -1, 1).toFixed(2)); }
    raf = busy ? requestAnimationFrame(frame) : 0;
  }
  function tick() { if (moving() && !raf) raf = requestAnimationFrame(frame); }
  const dios = $$('[data-dio]');
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) dios.forEach(d => { d.addEventListener('pointermove', e => { if (!moving()) return; const r = d.getBoundingClientRect(); d.held = 1; d.style.setProperty('--px', ((e.clientX - r.left) / r.width * 2 - 1).toFixed(2)); d.style.setProperty('--py', ((e.clientY - r.top) / r.height * 2 - 1).toFixed(2)); }, { passive: true }); d.addEventListener('pointerleave', () => { d.held = 0; d.style.setProperty('--px', 0); }); });
  let whereRaf = 0; addEventListener('scroll', () => { tick(); if (!whereRaf) whereRaf = requestAnimationFrame(() => { whereRaf = 0; where(); }); }, { passive: true });

  /* ---------- the 12 pictures as an album ---------- */
  const album = $('[data-album]'), links = $$('[data-poster]'), pic = $('img', album); let shown = 0;
  const turn = (i, dir = 1) => { shown = (i + 12) % 12; const im = $('img', links[shown]); pic.style.animation = 'none'; pic.src = links[shown].getAttribute('href'); pic.alt = im.alt; pic.style.setProperty('--from', `${dir * 60}px`); void pic.offsetWidth; pic.style.animation = ''; $('[data-album-no]').textContent = `${shown + 1} / 12`; $('[data-album-cap]').textContent = $('figcaption', links[shown].closest('figure')).firstChild.textContent.trim(); };
  const openAlbum = i => { turn(i); album.showModal(); tried('album'); };
  links.forEach((a, i) => a.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button || !album.showModal) return; e.preventDefault(); openAlbum(i); }));
  $('[data-album-open]').addEventListener('click', () => openAlbum(0)); $$('[data-turn]', album).forEach(b => b.addEventListener('click', () => turn(shown + +b.dataset.turn, +b.dataset.turn)));
  $('[data-close]').addEventListener('click', () => album.close()); album.addEventListener('click', e => { if (e.target === album) album.close(); }); album.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) turn(shown + d, d); });

  /* ---------- still and moving ---------- */
  const still = () => { drawOne(1); lit(() => true); pleats.forEach(o => { if (o.v >= 0) setPleat(o, o.hand ?? .5); }); cello.style.setProperty('--p', 1); eps.forEach(e => e.classList.add('in')); showHour(); };
  const toggle = $('[data-motion]'), label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; };
  const start = () => { solved = moving() ? 0 : 25; showDrill(solved); drillSay.textContent = moving() ? '問題も解説も、次の単元もあるのに。' : drillText[4]; town.touched ? 0 : grow(moving() ? 0 : homes.length); if (moving()) { leaves.forEach(l => l.classList.remove('off')); leaf = 0; } };
  toggle.addEventListener('click', () => { const on = root.classList.toggle('mo'); try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ } label(); clearInterval(dayTimer); refresh(); begin(); start(); });
  const refresh = () => { vh = innerHeight; pos = scrollY; sizeOne(); mapTown(); drawLens(); raise(); weave(); where(); if (moving()) tick(); else still(); };
  eps[5].addEventListener('seen', () => { if (moving()) setTimeout(() => { if (!town.touched) grow(PER); }, 1300); });
  show(rail, next, toggle); label(); showHour(); start(); refresh(); eps.forEach(e => pull.observe(e));
  new ResizeObserver(weaveSoon).observe(story);
  let soon = 0, lastW = innerWidth; addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - vh) < 140) return; const wide = innerWidth !== lastW; lastW = innerWidth; clearTimeout(soon); soon = setTimeout(() => { refresh(); if (wide) begin(); }, 140); }, { passive: true });
  addEventListener('load', () => { refresh(); if (location.hash.length > 1) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ behavior: 'instant' }); } });
})();
