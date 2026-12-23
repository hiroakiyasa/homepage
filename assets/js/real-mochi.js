'use strict';
/* Real Mochi pages. No dependencies. The drawn face is laid over the rendered screen with a perspective transform, so one set of
   body renders can wear all 19 faces. Personal data never goes into the URL of this page, storage or analytics. */
(() => {
  const API = 'https://reserve.trailfusionai.com/v1/', root = document.documentElement, main = document.querySelector('.rl');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const post = async (path, data) => {
    const stop = new AbortController(), timer = setTimeout(() => stop.abort(), 15000);
    try {
      const r = await fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data), signal: stop.signal, credentials: 'omit', referrerPolicy: 'no-referrer' });
      const j = await r.json().catch(() => null);
      return j && r.ok && j.ok === true ? j : { ok: false, error: (j && j.error) || (r.status === 429 ? 'rate_limited' : 'server') };
    } catch (e) { return { ok: false, error: 'network' }; } finally { clearTimeout(timer); }
  };

  /* ---------- cancel page: nothing is sent until the button is pressed ---------- */
  const cancel = $('[data-cancel-page]');
  if (cancel) {
    const token = new URLSearchParams(location.hash.slice(1)).get('t') || '', go = $('[data-cancel-go]'), say = $('[data-cancel-say]');
    if (location.hash) history.replaceState(null, '', location.pathname); // keep the token out of the address bar, history and counters
    if (!/^[\w.~-]{8,512}$/.test(token)) { cancel.hidden = true; $('[data-cancel-none]').hidden = false; return; }
    go.disabled = false;
    go.addEventListener('click', async () => {
      if (go.disabled) return;
      go.disabled = true; say.textContent = '取り消しています…';
      const r = await post('cancel', { token });
      if (r.ok) { go.hidden = true; say.textContent = '予約を取り消しました。リアルもちに興味を持ってくださり、ありがとうございました。'; return; }
      go.disabled = false;
      say.textContent = { network: '通信できませんでした。電波を確かめて、もう一度押してください。', rate_limited: '続けて送信されたため、少し時間をおいてから押してください。', invalid: 'この予約は見つかりませんでした。すでに取り消されているか、リンクが途中で切れています。' }[r.error] || 'いま取り消しができません。時間をおいて、もう一度押してください。';
    });
    return;
  }
  const DATA = JSON.parse($('#rl-data').textContent), IMG = '/assets/real-mochi/';
  const moving = () => root.classList.contains('mo'), wait = ms => new Promise(r => setTimeout(r, ms));
  const count = (name, extra) => { if (typeof window.gtag === 'function') window.gtag('event', name, { page: 'real-mochi', ...extra }); };
  root.classList.add('ready');

  /* ---------- faces ---------- */
  // Transform that maps a w*h box onto four points (top-left, top-right, bottom-right, bottom-left).
  function warp(p, w, h) {
    const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = p, dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3;
    const d = dx1 * dy2 - dx2 * dy1, g = (dx3 * dy2 - dx2 * dy3) / d, k = (dx1 * dy3 - dx3 * dy1) / d;
    return `matrix3d(${[(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1].map(v => v.toFixed(8)).join()})`;
  }
  class Face {
    constructor(host, corners, face, fit) {
      this.host = host; this.corners = corners; this.fit = fit; this.el = document.createElement('div'); this.el.className = 'rl-face off'; this.el.setAttribute('aria-hidden', 'true'); host.append(this.el);
      this.set(face); this.place(); new ResizeObserver(() => this.place()).observe(host);
      new IntersectionObserver(([e]) => { this.el.classList.toggle('off', !e.isIntersecting); if (e.isIntersecting) this.place(); }, { rootMargin: '60px' }).observe(host);
    }
    set(name) { if (this.name === name) return; this.name = name; this.el.innerHTML = `<svg viewBox="0 0 320 240"><g transform="translate(0 14)">${DATA.faces[name]}</g></svg>`; }
    talk(ms = 1500) { this.el.classList.add('talk'); clearTimeout(this.t); this.t = setTimeout(() => this.el.classList.remove('talk'), ms); }
    place(c) {
      if (c) this.corners = c;
      const b = this.fit(); if (!b || !b.w) return;
      this.el.style.transform = warp(this.corners.map(([x, y]) => [b.x + x * b.w, b.y + y * b.h]), 320, 240);
    }
  }
  const plain = img => () => ({ x: img.offsetLeft, y: img.offsetTop, w: img.offsetWidth, h: img.offsetHeight });
  const heroBox = $('.rl-hero-pic'), hero = new Face(heroBox, DATA.corners.hero, 'idle', plain($('img', heroBox)));
  // object-fit: cover; the narrow picture is a crop of the wide one (560,60)-(1460,1000) of 1500x1000
  const cover = (img, px, py) => () => {
    const W = img.offsetWidth, H = img.offsetHeight, m = (img.currentSrc || img.src).includes('-m.webp'), nw = m ? 720 : 1500, nh = m ? 752 : 1000, s = Math.max(W / nw, H / nh), x = (W - nw * s) * px(m), y = (H - nh * s) * py;
    if (!m) return { x, y, w: nw * s, h: nh * s };
    const u = nw * s / 900, v = nh * s / 940; return { x: x - 560 * u, y: y - 60 * v, w: 1500 * u, h: 1000 * v };
  };
  const quizBox = $('.rl-quiz-pic'), qi = $('img', quizBox), quiz = new Face(quizBox, DATA.corners['room-study'], 'excited', cover(qi, m => m ? .5 : .75, .5));
  qi.addEventListener('load', () => quiz.place());

  /* eyes follow the pointer a little, on the first screen only */
  const heroSay = $('[data-hero-say]');
  const LINES = [['idle', 'こんにちは、もちだよ。'], ['happy', 'きょうは、なにしてた？'], ['curious', 'それ、なあに？'], ['love', 'いっしょにいると、うれしいな。'], ['wink', '2027年に、会おうね。']];
  let line = 0, heroOn = true; new IntersectionObserver(([e]) => { heroOn = e.isIntersecting; }).observe(heroBox);
  setInterval(() => { if (!moving() || !heroOn || document.hidden) return; line = (line + 1) % LINES.length; hero.set(LINES[line][0]); heroSay.textContent = LINES[line][1]; hero.talk(); }, 4200);
  if (matchMedia('(hover:hover)').matches) $('.rl-hero').addEventListener('pointermove', e => {
    if (!moving()) return; const b = heroBox.getBoundingClientRect(), x = Math.max(-1, Math.min(1, (e.clientX - b.left - b.width / 2) / 500)), y = Math.max(-1, Math.min(1, (e.clientY - b.top - b.height / 2) / 400)), s = $('svg', hero.el);
    s.style.transform = `translate(${x * 9}px,${y * 7}px)`; s.style.overflow = 'visible';
  }, { passive: true });

  /* ---------- out of the phone ---------- */
  const out = $('[data-out]'), ghost = $('.rl-ghost', out), body = $('.rl-body', out);
  let outOn = false, queued = false;
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  function leave() {
    queued = false; if (!moving()) { ghost.style.cssText = body.style.cssText = ''; return; }
    const b = out.getBoundingClientRect(), p = Math.max(0, Math.min(1, (innerHeight * .95 - b.top) / (b.height * .95))), t = ease(p), w = out.clientWidth;
    ghost.style.transform = `translate(${t * w * .46}px,${-Math.sin(p * Math.PI) * 190 + t * 70}px) scale(${.8 + t * 1.1}) rotate(${Math.sin(p * Math.PI) * 14}deg)`;
    ghost.style.opacity = p < .12 ? p / .12 : p > .72 ? Math.max(0, 1 - (p - .72) / .16) : 1;
    const q = Math.max(0, Math.min(1, (p - .7) / .2)); body.style.opacity = q; body.style.transform = `translateY(${(1 - q) * -26}px) scale(${.92 + q * .08})`;
  }
  new IntersectionObserver(([e]) => { outOn = e.isIntersecting; if (outOn) leave(); }).observe(out);
  addEventListener('scroll', () => { if (outOn && !queued) { queued = true; requestAnimationFrame(leave); } }, { passive: true });

  /* ---------- the stage ---------- */
  const stage = $('[data-stage]'), base = $('img', stage), canvas = $('canvas', stage), g = canvas.getContext('2d'), fx = $('.rl-fx', stage), say = $('[data-say]');
  const face = new Face(stage, DATA.corners.idle, 'idle', plain(base)); stage.insertBefore(face.el, fx);
  const names = ['w40', 'w45', 'w55', 'w60', 'b30', 'b35', 'b40', 'b45', 'b55', 'b60', ...[-30, -25, -20, -15, -10, -5, 5, 10, 15, 20, 25, 30].map(d => 'y' + d)], pics = { idle: base };
  let loading;
  const load = () => loading ||= Promise.all(names.map(n => { const i = new Image(); i.src = `${IMG}${n}.webp`; return i.decode().then(() => { pics[n] = i; }, () => {}); }));
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { o.disconnect(); load(); } }, { rootMargin: '700px' }).observe(stage);
  const show = n => { const p = pics[n]; if (!p) return; if (n !== 'idle' || !canvas.hidden) { canvas.hidden = false; base.style.visibility = 'hidden'; g.clearRect(0, 0, 720, 660); g.drawImage(p, 0, 0, 720, 660); } face.place(DATA.corners[n] || DATA.corners.idle); };
  const turn = (from, to) => { const a = [], s = Math.sign(to - from) * 5; for (let d = from + s; s > 0 ? d <= to : d >= to; d += s) a.push(d ? 'y' + d : 'idle'); return a; };
  const hold = (n, k) => Array(k).fill(n), swing = ['w55', 'w60', 'w60', 'w55', 'idle', 'w45', 'w45', 'idle'];
  // the numbers are the design's own range: hands 25-60 degrees, body 30 degrees each way, one axis at a time
  const MOVE = {
    wave: ['happy', 'やっほー。', [...swing, ...swing, ...swing], 'w60'],
    banzai: ['laugh', 'ばんざーい！', ['b45', 'b40', 'b35', 'b30', 'b30', 'b35', 'b40', 'b45', 'idle', 'b55', ...hold('b60', 12), 'b55', 'idle'], 'b60'],
    nod: ['listen', 'うん、うん。', ['b45', 'b40', 'b40', 'b45', 'idle', 'idle', 'b45', 'b40', 'b40', 'b45', 'idle'], 'b40'],
    left: ['curious', 'あっちかな。', [...turn(0, -30), ...hold('y-30', 12), ...turn(-30, 0)], 'y-30'],
    right: ['curious', 'こっちかな。', [...turn(0, 30), ...hold('y30', 12), ...turn(30, 0)], 'y30'],
    look: ['surprised', 'だれか、いる？', [...turn(0, -15), ...hold('y-15', 5), ...turn(-15, 15), ...hold('y15', 5), ...turn(15, 0)], 'y15'],
    pat: ['calm', 'きもちいい…。', hold('idle', 14), 'idle'],
    lift: ['surprised', 'わっ、うかんだ！', ['b55', ...hold('b60', 16), 'b55', 'idle'], 'b60'],
  };
  let run = 0;
  async function act(key) {
    const me = ++run, [f, text, frames, still] = MOVE[key];
    $$('[data-move]').forEach(b => b.classList.toggle('on', b.dataset.move === key)); mark(null); say.textContent = text; face.set(f); face.talk(900);
    if (key === 'pat') hearts(5);
    await load(); if (me !== run) return;
    const body = [base, canvas, face.el];
    if (!moving()) { show(still); await wait(1600); } else {
      if (key === 'lift') body.forEach(b => b.animate([{ translate: '0 0' }, { translate: '0 -46px', offset: .25 }, { translate: '0 -38px', offset: .7 }, { translate: '0 0' }], { duration: 1500, easing: 'ease-in-out' }));
      for (const n of frames) { if (me !== run) return; show(n); await wait(70); }
      await wait(key === 'pat' ? 900 : 260);
    }
    if (me !== run) return;
    show('idle'); face.set('idle'); mark('idle'); $$('[data-move]').forEach(b => b.classList.remove('on'));
  }
  const mark = k => $$('.rl-faces [data-face]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.face === k)));
  function hearts(n) { if (!moving()) return; for (let i = 0; i < n; i++) { const h = document.createElement('i'); h.style.cssText = `left:${32 + Math.random() * 36}%;top:${16 + Math.random() * 12}%;--r:${Math.random() * 50 - 25}deg;animation-delay:${i * 130}ms`; h.addEventListener('animationend', () => h.remove()); fx.append(h); } }
  $$('.rl-panel button').forEach(b => { b.disabled = false; });
  $('.rl-panel').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.move) act(b.dataset.move);
    else { run++; show('idle'); $$('[data-move]').forEach(x => x.classList.remove('on')); face.set(b.dataset.face); mark(b.dataset.face); say.textContent = $('span', b).textContent; if (b.dataset.face === 'talk') face.talk(2000); }
  });
  let rub = 0, last = null, calm = 0;
  stage.addEventListener('pointermove', e => {
    const b = stage.getBoundingClientRect(), y = (e.clientY - b.top) / b.height; if (y > .42 || y < .05) { last = null; return; }
    if (last) rub += Math.abs(e.clientX - last[0]) + Math.abs(e.clientY - last[1]); last = [e.clientX, e.clientY];
    if (rub > 160 && Date.now() - calm > 1600) { rub = 0; calm = Date.now(); act('pat'); }
  }, { passive: true });
  stage.addEventListener('pointerleave', () => { last = null; rub = 0; });
  stage.addEventListener('click', e => { const b = stage.getBoundingClientRect(); if ((e.clientY - b.top) / b.height < .42 && Date.now() - calm > 700) { calm = Date.now(); act('pat'); } });

  /* ---------- the camera between the feet ---------- */
  const eye = $('[data-eye]'), shut = $('[data-eye-shut]'), open = $('[data-eye-open]'), eb = $('[data-eye-btn]'), DR = ['f95', 'f76', 'f57', 'f38', 'f19', 'f0'];
  let at = 0, eyeRun = 0; const eyePics = [];
  const eyeAt = k => { at = k; if (eyePics[k]) shut.src = eyePics[k].src; };
  open.style.visibility = 'hidden'; eb.hidden = false;
  async function look(out) {
    const me = ++eyeRun, to = out ? 5 : 0; eb.setAttribute('aria-pressed', String(out)); eb.textContent = out ? 'カメラを隠す' : 'カメラを出す'; shut.alt = out ? '足のあいだからカメラが顔を出したところ' : '足のあいだのカメラが隠れているところ';
    if (!eyePics.length) DR.forEach((n, i) => { eyePics[i] = new Image(); eyePics[i].src = `${IMG}${n}.webp`; });
    await Promise.all(eyePics.map(i => i.decode().catch(() => {})));
    if (!moving()) { if (me === eyeRun) eyeAt(to); return; }
    while (at !== to && me === eyeRun) { eyeAt(at + Math.sign(to - at)); await wait(110); }
  }
  eb.addEventListener('click', () => look(eb.getAttribute('aria-pressed') !== 'true'));
  new IntersectionObserver(([e], o) => { if (e.isIntersecting && moving()) { o.disconnect(); setTimeout(() => { if (!eyeRun) look(true); }, 500); } }, { threshold: .6 }).observe(eye);
  const lift = $('[data-lift]'); new IntersectionObserver(([e]) => lift.classList.toggle('in', e.isIntersecting)).observe(lift);

  /* ---------- the sample quiz ---------- */
  const re = $('[data-quiz-re]'), ans = $('[data-quiz]'); re.textContent = 'もちに答えるつもりで、えらんでみてください。';
  $$('button', ans).forEach(b => { b.disabled = false; b.addEventListener('click', () => {
    const ok = b.dataset.a === '6'; if (ok) { $$('button', ans).forEach(x => x.classList.remove('no', 'ok')); b.classList.add('ok'); } else b.classList.add('no');
    quiz.set(ok ? 'laugh' : 'think'); quiz.talk(); re.textContent = ok ? '「せいかい！」 こん虫のあしは、胸から3対、ぜんぶで6本です。' : '「おしい。胸から、3対はえているよ。」 もういちど、どうぞ。';
  }); });

  /* ---------- motion switch, shared with the other pages ---------- */
  const sw = $('[data-motion]'), label = () => { sw.textContent = moving() ? '動きを止める' : '動かす'; };
  sw.hidden = false; label(); sw.addEventListener('click', () => { root.classList.toggle('mo'); try { localStorage.setItem('tf-motion', moving() ? 'on' : 'off'); } catch (e) {} label(); leave(); });

  /* ---------- reservation ---------- */
  const form = $('#reserve-form'), send = $('[type=submit]', form), err = $('[data-err]'), hint = $('[data-wait]'), born = performance.now(), F = form.elements; let busy = false;
  send.disabled = false;
  const bad = (el, text) => { const box = document.getElementById(el.getAttribute('aria-describedby')); el.setAttribute('aria-invalid', String(!!text)); box.textContent = text; return text ? el : null; };
  const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/;
  const checks = { email: () => bad(F.email, EMAIL.test(F.email.value.trim()) ? '' : 'メールアドレスを、name@example.com の形で入れてください。'), adult: () => bad(F.adult, F.adult.checked ? '' : '18歳以上、または保護者の方がお申し込みください。'), consent: () => bad(F.consent, F.consent.checked ? '' : '個人情報の扱いを読んで、同意にチェックを入れてください。') };
  Object.entries(checks).forEach(([k, f]) => F[k].addEventListener('input', () => { if (F[k].hasAttribute('aria-invalid')) f(); }));
  const fail = text => { err.textContent = text; err.hidden = false; };
  form.addEventListener('submit', async e => {
    e.preventDefault(); if (busy) return;
    err.hidden = true; const first = Object.values(checks).map(f => f()).find(Boolean); if (first) { first.focus(); return; }
    busy = true; send.disabled = true; form.setAttribute('aria-busy', 'true'); hint.textContent = '送信しています…';
    const r = await post('reservations', { email: F.email.value.trim(), quantity: Number(F.quantity.value), uses: $$('[name=uses]:checked', form).map(i => i.value), note: F.note.value.trim().slice(0, 200), adult: true, consent: true, consentVersion: '2026-12-23', website: F.website.value, elapsedMs: Math.round(performance.now() - born) });
    busy = false; send.disabled = false; form.removeAttribute('aria-busy'); hint.textContent = '';
    if (!r.ok || !r.code) {
      if (r.error === 'invalid_email') { bad(F.email, 'このメールアドレスは受け付けられませんでした。もう一度確かめてください。').focus(); return; }
      fail({ network: '通信できませんでした。入力はそのまま残っています。電波を確かめて、もう一度送ってください。', rate_limited: '申し込みの回数が上限に達したため、いまは受け付けられません。時間をおいて、もう一度送ってください。', invalid: '受け付けられない内容がありました。入力を確かめて、もう一度送ってください。', closed: 'いまは受付を止めています。' }[r.error] || 'いま受け付けができません。入力はそのまま残っています。時間をおいて、もう一度送ってください。'); err.focus(); return;
    }
    const done = $('[data-done]'), link = $('[data-cancel]'); $('[data-code]').textContent = r.code;
    if (r.cancelToken) { link.href = `/real-mochi/cancel.html#t=${encodeURIComponent(r.cancelToken)}`; link.textContent = link.href; } else link.closest('p').hidden = true;
    form.reset(); form.hidden = true; done.hidden = false; done.focus(); done.scrollIntoView({ block: 'center' }); count('real_mochi_reserve_complete');
  });
  $('[data-copy]').addEventListener('click', async () => { const text = `リアルもち 先行予約\n受付番号：${$('[data-code]').textContent}\n取り消し：${$('[data-cancel]').href}`; let ok = true; try { await navigator.clipboard.writeText(text); } catch (e) { ok = false; } $('[data-copied]').textContent = ok ? 'コピーしました。メモなどに貼って残してください。' : 'コピーできませんでした。番号とリンクを書き写してください。'; });
})();
