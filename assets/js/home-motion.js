'use strict';
/* Animated home page. No dependencies. One rAF loop that sleeps when nothing moves.
   Scroll never gets hijacked: pinned scenes are plain position:sticky, this file only writes CSS variables and classes. */
(() => {
  const root = document.documentElement;
  const $ = (s, p = document) => p.querySelector(s);
  const $$ = (s, p = document) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const moving = () => root.classList.contains('mo');
  const set = (el, k, v) => el.style.setProperty(k, v);

  /* ---------- confetti and fireworks ---------- */
  const COLORS = ['#ffcd3c', '#ff7aa2', '#5bb8f0', '#34c775', '#b49cff', '#ff8e72'];
  function particles(canvas) {
    const ctx = canvas.getContext('2d');
    let bits = [], raf = 0, last = 0;
    const step = now => {
      const dt = Math.min(.04, (now - last) / 1000 || .016); last = now;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      bits = bits.filter(b => (b.life -= dt) > 0);
      for (const b of bits) {
        b.vy += b.g * dt; b.vx *= 1 - b.drag * dt; b.vy *= 1 - b.drag * dt;
        b.x += b.vx * dt; b.y += b.vy * dt; b.r += b.spin * dt;
        ctx.save(); ctx.translate(b.x, b.y); ctx.rotate(b.r); ctx.globalAlpha = Math.min(1, b.life * 2); ctx.fillStyle = b.c;
        if (b.round) { ctx.beginPath(); ctx.arc(0, 0, b.s / 2, 0, 7); ctx.fill(); } else ctx.fillRect(-b.s / 2, -b.s / 3 * Math.abs(Math.cos(b.r * 1.7)), b.s, b.s * .66 * Math.abs(Math.cos(b.r * 1.7)) + 1);
        ctx.restore();
      }
      if (bits.length) raf = requestAnimationFrame(step); else { raf = 0; canvas.classList.remove('on'); }
    };
    return (x, y, n, opt = {}) => {
      if (!moving()) return;
      canvas.classList.add('on');
      if (canvas.width !== canvas.clientWidth || canvas.height !== canvas.clientHeight) { canvas.width = canvas.clientWidth; canvas.height = canvas.clientHeight; }
      for (let i = 0; i < n; i++) {
        const a = opt.ring ? Math.random() * 6.283 : -Math.PI / 2 + (Math.random() - .5) * 2, v = (opt.speed || 620) * (.35 + Math.random() * .65);
        bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: opt.ring ? 130 : 900, drag: opt.ring ? 2.2 : 1.1, r: Math.random() * 6, spin: (Math.random() - .5) * 14, s: opt.ring ? 6 : 8 + Math.random() * 8, round: opt.ring, life: (opt.life || 1.7) * (.6 + Math.random() * .5), c: COLORS[(Math.random() * COLORS.length) | 0] });
      }
      if (!raf) { last = performance.now(); raf = requestAnimationFrame(step); }
    };
  }
  const burst = particles($('.confetti'));
  const firework = particles($('.sky-fx'));

  /* ---------- reveal, counters, sleeping loops ---------- */
  const countUp = el => {
    const end = +el.dataset.count, t0 = performance.now(), fmt = n => Math.round(n).toLocaleString('ja-JP');
    if (!moving() || el.dataset.counted) return;
    el.dataset.counted = '1';
    const tick = now => { const p = clamp((now - t0) / 1400); el.textContent = fmt(end * (1 - Math.pow(1 - p, 4))); if (p < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  };
  const seen = new IntersectionObserver(list => list.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    setTimeout(() => e.target.classList.add('done'), 1500);
    if (e.target.dataset.count) countUp(e.target);
    $$('[data-count]', e.target).forEach(countUp);
    seen.unobserve(e.target);
  }), { rootMargin: '0px 0px -12% 0px', threshold: .08 });
  $$('[data-rise], [data-spot], [data-count]').forEach(el => seen.observe(el));
  const live = new IntersectionObserver(list => list.forEach(e => e.target.classList.toggle('asleep', !e.isIntersecting)), { rootMargin: '80px' });
  $$('.hero, [data-live], .try, .k-float, .closing').forEach(el => live.observe(el));

  /* ---------- goals deck ---------- */
  const deck = $('[data-goals]');
  if (deck) {
    const goals = $$('.goal', deck); let active = 0, timer = 0, touched = false, inView = false;
    const show = k => {
      active = k;
      goals.forEach((g, i) => {
        g.classList.toggle('on', i === k); g.classList.toggle('aside', i > k);
        const tab = $('.goal-tab', g); tab.setAttribute('aria-expanded', String(i === k)); tab.tabIndex = i === k ? -1 : 0;
      });
    };
    deck.classList.add('deck-on'); show(0);
    goals.forEach((g, i) => $('.goal-tab', g).addEventListener('click', () => { touched = true; show(i); $('.btn', g).focus({ preventScroll: true }); }));
    deck.addEventListener('pointerenter', () => { touched = true; });
    deck.addEventListener('focusin', () => { touched = true; });
    const auto = () => { clearInterval(timer); if (inView) timer = setInterval(() => { if (!touched && moving() && !document.hidden) show((active + 1) % goals.length); }, 4200); };
    new IntersectionObserver(([e]) => { inView = e.isIntersecting; auto(); }, { threshold: .45 }).observe(deck);
    const art = $('[data-goal="lang"] .goal-art'), img = art && $('img', art);
    // Greetings sit on the blank balloons of the picture, whatever the crop.
    const balloons = [[.182, .247], [.16, .53], [.815, .36]];
    const fitTalk = () => {
      if (!img) return;
      const w = art.clientWidth, h = art.clientHeight, s = Math.max(w / 1536, h / 1024), ox = (w - 1536 * s) / 2, oy = (h - 1024 * s) / 2;
      $$('.talk', art).forEach((t, i) => { t.style.left = `${ox + balloons[i][0] * 1536 * s}px`; t.style.top = `${oy + balloons[i][1] * 1024 * s}px`; });
    };
    fitTalk(); addEventListener('resize', fitTalk, { passive: true });
  }

  /* ---------- quiz ---------- */
  const quiz = $('[data-try]');
  if (quiz) {
    const cards = $$('.try-card', quiz), rika = $('.try-rika'), say = $('[data-say]'), purse = $('[data-purse]'); let coins = 0, right = 0;
    const bump = (el, text) => { if (text !== undefined) el.textContent = text; el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); };
    const go = k => {
      cards.forEach((c, i) => { c.classList.toggle('on', i === k); c.classList.toggle('gone', i < k); });
      delete rika.dataset.mood; bump(say, k === 0 ? 'まずは理科から！' : k === 1 ? 'つぎは社会だよ！' : 'さいごの1問！');
    };
    const reset = () => { cards.forEach(c => { c.classList.remove('solved'); $('.try-result', c).textContent = ''; $$('button', c).forEach(b => { b.disabled = false; b.className = ''; }); }); coins = right = 0; purse.textContent = '0'; go(0); };
    cards.forEach((card, i) => $('.try-opts', card).addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b || b.disabled) return;
      const ok = b.dataset.k === card.dataset.answer, out = $('.try-result', card);
      $$('.try-opts button', card).forEach(x => { x.disabled = true; if (x.dataset.k === card.dataset.answer) x.classList.add('ok'); });
      if (!ok) b.classList.add('no');
      card.classList.add('solved'); rika.dataset.mood = ok ? 'good' : 'bad';
      if (ok) { right++; coins += 10; bump(purse.parentElement); purse.textContent = coins; const r = b.getBoundingClientRect(); burst(r.left + r.width / 2, r.top, 90); }
      bump(say, ok ? ['せいかい！', 'すごい！', 'さすが！'][i] : 'だいじょうぶ、絵を見てみよう');
      const p = document.createElement('p'), s = document.createElement('strong'); s.textContent = ok ? '正解！' : 'おしい！'; p.append(s, out.dataset.why);
      const last = i === cards.length - 1, next = document.createElement('button'); next.type = 'button'; next.className = 'btn btn-main'; next.textContent = last ? 'もう一度' : '次の問題へ';
      next.addEventListener('click', () => { if (last) reset(); else go(i + 1); const f = $('.try-card.on .try-opts button'); if (f) f.focus({ preventScroll: true }); });
      out.replaceChildren(p, next);
      if (last) setTimeout(() => { bump(say, `${right}問正解！王国が育つよ`); if (right === 3) for (let k = 0; k < 4; k++) setTimeout(() => burst(innerWidth * (.2 + .2 * k), innerHeight * .55, 60), k * 160); }, 1300);
    }));
  }

  /* ---------- growth film: colour (top half) and transparency (bottom half) of one mp4, joined in WebGL ---------- */
  const film = $('[data-film]');
  if (film) {
    const canvas = $('canvas', film), starts = film.dataset.starts.split(',').map(Number), length = +film.dataset.length, names = film.dataset.names.split('|');
    const lv = $('[data-lv]'), lvName = $('[data-lv-name]'), bar = $('[data-lv-bar]');
    let gl, video, raf = 0, near = true, shown = 0, broken = false;
    const label = now => {
      const t = (now + .32) % length;  // she changes just before the next stage begins
      let i = starts.length - 1; while (i && starts[i] > t) i--;
      const end = i + 1 < starts.length ? starts[i + 1] : length - 1.4, n = Math.min(100, i * 10 + 1 + Math.floor(10 * clamp((t - starts[i]) / (end - starts[i]), 0, .999)));
      if (n === shown) return;
      shown = n; lv.textContent = n; lvName.textContent = names[i]; set(bar, '--p', n / 100);
    };
    const setup = () => {
      gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false });
      if (!gl) return false;
      const shader = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
      const prog = gl.createProgram();
      gl.attachShader(prog, shader(gl.VERTEX_SHADER, 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}'));
      gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, 'precision mediump float;uniform sampler2D t;varying vec2 v;void main(){float y=clamp(v.y,.002,.998)*.5;float a=smoothstep(.03,.97,texture2D(t,vec2(v.x,y+.5)).g);gl_FragColor=vec4(texture2D(t,vec2(v.x,y)).rgb*a,a);}'));
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
      gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const at = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      return true;
    };
    let last = -1;
    const draw = () => {
      raf = 0;
      if (video.paused) return;
      if (video.readyState >= 2 && video.currentTime !== last) {
        last = video.currentTime;
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video); gl.drawArrays(gl.TRIANGLES, 0, 3);
        film.classList.add('playing'); label(last);
      }
      raf = requestAnimationFrame(draw);
    };
    // Plays only while it is on screen, the tab is visible and motion is on. If the browser refuses, the still picture simply stays.
    const sync = () => {
      const on = near && moving() && !document.hidden && !broken && !(navigator.connection && navigator.connection.saveData);
      if (on && !video) {
        if (!setup()) { broken = true; return; }
        video = document.createElement('video'); Object.assign(video, { muted: true, loop: true, playsInline: true, preload: 'auto', src: film.dataset.film });
        video.setAttribute('playsinline', ''); video.setAttribute('aria-hidden', 'true'); video.tabIndex = -1; film.append(video);  // Safari may not advance a video outside the page
        video.addEventListener('playing', () => { if (!raf) raf = requestAnimationFrame(draw); });
        canvas.addEventListener('webglcontextlost', () => { broken = true; film.classList.remove('playing'); video.pause(); });
      }
      if (!video) return;
      if (on) video.play().catch(() => {}); else video.pause();
    };
    new IntersectionObserver(([e]) => { near = e.isIntersecting; sync(); }).observe(film);
    document.addEventListener('visibilitychange', sync); new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ['class'] });
  }

  /* ---------- scroll scenes ---------- */
  const u = $('[data-pin="units"]'), wallsEl = $('.walls', u), unitsEl = $('[data-units]', u), unitTotal = +unitsEl.textContent.replace(/,/g, '');
  const hs = $('[data-pin="hs"]'), hsCards = $$('.hs-card'), tabs = $$('.hs-tab');
  const k = $('[data-pin="kingdom"]'), blds = $$('.bld', k).map(el => [el, +el.dataset.at]), homes = $$('.home', k).map(el => [el, +el.dataset.at]), caps = $$('.cap', k), kPin = $('.k-pin', k);
  const coinsEl = $('[data-coins]', k), rankEl = $('[data-rank]', k);
  const spots = $$('.spot'), trail = $('.trail'), walker = $('.trail-rika'), forms = $$('.trail-rika .rika'), stage = $('[data-stage]');
  let box = {}, vh = innerHeight, vw = innerWidth, pos = scrollY, raf = 0, form = -1, stopWalk = 0, done = false;
  const measure = () => {
    vh = innerHeight; vw = innerWidth;
    const at = el => { const r = el.getBoundingClientRect(); return [r.top + scrollY, r.height]; };
    box = { u: at(u), hs: at(hs), k: at(k), total: root.scrollHeight - vh };
    $$('.drive').forEach(d => { const r = d.parentElement.getBoundingClientRect(); const s = Math.min(r.width / 560, r.height / 460); set(d, '--fit', s); d.style.left = `${(r.width - 560 * s) / 2}px`; d.style.top = `${(r.height - 460 * s) / 2}px`; });
  };
  const progress = ([top, h], y) => clamp((y - top) / Math.max(1, h - vh));
  function scenes(y) {
    if (y > box.u[0] - vh && y < box.u[0] + box.u[1]) {
      const p = progress(box.u, y), q = clamp(p / .78), z = Math.pow(9, 1 - (q * q * (3 - 2 * q)));
      set(wallsEl, '--z', z.toFixed(4)); set(wallsEl, '--near', clamp((z - 1.25) / .9).toFixed(3));
      u.classList.toggle('far', q > .66);
      unitsEl.textContent = Math.round(unitTotal * clamp((p - .5) / .34)).toLocaleString('ja-JP');
    }
    if (y > box.hs[0] - vh && y < box.hs[0] + box.hs[1]) {
      const n = hsCards.length, P = progress(box.hs, y) * n * .9999;
      hsCards.forEach((c, i) => {
        const d = P - i, fly = i === n - 1 ? 0 : clamp((d - .82) / .18), w = clamp((d - .2) / .34);
        set(c, '--s', Math.max(0, i - P + .82 > 1 ? i - P - .0 : clamp((i - P) / .18)).toFixed(3));
        set(c, '--x', (fly * fly).toFixed(3)); set(c, '--w', w.toFixed(3)); set(c, '--lo', w > 0 && w < 1 ? 1 : 0);
        c.classList.toggle('solved', w > .96); c.classList.toggle('far', i - P > 2.9 || fly >= 1);
      });
      const now = Math.min(n - 1, Math.floor(P + .08));
      tabs.forEach((t, i) => { t.classList.toggle('on', i === now); if (i === now) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); });
    }
    if (y > box.k[0] - vh && y < box.k[0] + box.k[1]) {
      const p = progress(box.k, y), q = clamp(p / .88);
      let up = 0;
      blds.forEach(([el, at]) => { const on = q >= at; if (on) up++; el.classList.toggle('up', on); });
      const cur = homes.reduce((a, [, at], i) => q >= at ? i : a, 0);
      homes.forEach(([el], i) => el.classList.toggle('now', i === cur));
      const c = q < .16 ? 0 : q < .42 ? 1 : q < .8 ? 2 : 3;
      caps.forEach((el, i) => { el.classList.toggle('now', i === c); el.classList.toggle('past', i < c); });
      coinsEl.textContent = (Math.round(q * 124) * 10).toLocaleString('ja-JP'); rankEl.textContent = 1 + Math.round(q * 98);
      set(k, '--dusk', clamp((q - .55) / .45).toFixed(2));
      const fin = q >= .82; kPin.classList.toggle('finale', fin);
      if (fin && !done) for (let i = 0; i < 7; i++) setTimeout(() => firework(vw * (.15 + Math.random() * .7), vh * (.12 + Math.random() * .3), 46, { ring: true, speed: 330, life: 1.5 }), i * 330);
      done = fin;
    }
    if (vw > 1100) spots.forEach((s, i) => { const next = spots[i + 1]; if (!next) return; const r = next.getBoundingClientRect(); if (r.top < vh && r.top > -vh) set(s, '--under', clamp((vh * .9 - r.top) / (vh * .75)).toFixed(3)); });
  }
  function companion(y, dir) {
    const r = clamp(y / box.total), next = Math.min(forms.length - 1, Math.floor(r * forms.length));
    set(trail, '--read', r.toFixed(4)); set(walker, '--rx', `${(64 + r * (vw - 208)).toFixed(1)}px`);
    if (dir) set(walker, '--dir', dir);
    if (next !== form) { forms.forEach((f, i) => f.classList.toggle('cur', i === next)); form = next; }
  }
  const frame = () => {
    const gap = scrollY - pos; pos = Math.abs(gap) < .5 ? scrollY : pos + gap * .22;
    scenes(pos); companion(pos, Math.abs(gap) > 1 ? Math.sign(gap) : 0);
    raf = pos === scrollY ? 0 : requestAnimationFrame(frame);
  };
  const wake = () => {
    if (!moving()) return;
    walker.classList.add('walking'); clearTimeout(stopWalk); stopWalk = setTimeout(() => walker.classList.remove('walking'), 180);
    if (!raf) raf = requestAnimationFrame(frame);
  };
  addEventListener('scroll', wake, { passive: true });
  const refresh = () => { measure(); pos = scrollY; if (moving()) { scenes(pos); companion(pos, 0); } };
  addEventListener('resize', refresh, { passive: true }); addEventListener('load', refresh);
  new ResizeObserver(() => measure()).observe($('main'));

  tabs.forEach((t, i) => t.addEventListener('click', e => {
    if (!moving()) return;
    e.preventDefault(); scrollTo({ top: box.hs[0] + (i + .1) / hsCards.length * (box.hs[1] - vh), behavior: 'smooth' });
  }));

  /* ---------- pointer depth ---------- */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    $$('[data-depth]').forEach(el => set(el, '--dp', el.dataset.depth));
    $('.hero').addEventListener('pointermove', e => { if (!moving()) return; set(stage, '--mx', ((e.clientX / vw - .5) * -1).toFixed(3)); set(stage, '--my', ((e.clientY / vh - .5) * -1).toFixed(3)); }, { passive: true });
    $$('[data-tilt]').forEach(el => {
      el.addEventListener('pointermove', e => { if (!moving()) return; const r = el.getBoundingClientRect(); set(el, '--ry', `${((e.clientX - r.left) / r.width - .5) * 10}deg`); set(el, '--rx', `${((e.clientY - r.top) / r.height - .5) * -10}deg`); }, { passive: true });
      el.addEventListener('pointerleave', () => { set(el, '--rx', '0deg'); set(el, '--ry', '0deg'); });
    });
  }

  /* ---------- closing celebration ---------- */
  const end = $('[data-closing]');
  new IntersectionObserver(([e], o) => { if (!e.isIntersecting) return; o.disconnect(); for (let i = 0; i < 5; i++) setTimeout(() => burst(vw * (.1 + .2 * i), vh * .9, 50, { speed: 900, life: 2.2 }), i * 140); }, { threshold: .5 }).observe(end);

  /* ---------- motion switch ---------- */
  const toggle = $('[data-motion]');
  const label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; };
  toggle.hidden = false; label();
  toggle.addEventListener('click', () => {
    // Keep the visitor in the same section: pinned scenes change height when motion is switched.
    const here = $$('main > section').filter(s => s.getBoundingClientRect().top <= vh * .4).pop();
    const on = root.classList.toggle('mo');
    root.classList.toggle('qg-still', !on);
    if (!on) { unitsEl.textContent = unitTotal.toLocaleString('ja-JP'); $$('[data-count]').forEach(el => { el.textContent = (+el.dataset.count).toLocaleString('ja-JP'); }); }
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    label(); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY, behavior: 'instant' });
    refresh();
  });
  root.classList.add('ready');
  refresh();
})();
