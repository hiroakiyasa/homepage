'use strict';
/* Home page. No dependencies. Scenes stack with plain position:sticky; this file writes a few CSS variables and classes,
   and its scroll work runs once per frame only while the page scrolls. */
(() => {
  const root = document.documentElement;
  const $ = (s, p = document) => p.querySelector(s);
  const $$ = (s, p = document) => [...p.querySelectorAll(s)];
  const moving = () => root.classList.contains('mo');
  const scenes = $$('.scene').map(el => ({ el, at: el.previousElementSibling, h: 0 }));

  /* ---------- entrances ---------- */
  const seen = new IntersectionObserver(list => list.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const live = new IntersectionObserver(list => list.forEach(e => e.target.classList.toggle('asleep', !e.isIntersecting)), { rootMargin: '60px' });
  $$('[data-live]').forEach(el => live.observe(el));
  // The pictures of a scene start when its show area comes into view.
  const shows = new IntersectionObserver(list => list.forEach(e => { if (e.isIntersecting) { e.target.closest('.scene').classList.add('on'); shows.unobserve(e.target); } }), { threshold: .2 });
  scenes.forEach(s => shows.observe($('.show', s.el)));

  /* ---------- stacking, progress, rail ---------- */
  const rail = $('.rail'), marks = $$('[data-rail]');
  let raf = 0, vh = innerHeight;
  const frame = () => {
    raf = 0;
    const tops = scenes.map(s => s.at.getBoundingClientRect().top);
    let cur = -1;
    scenes.forEach((s, i) => {
      const next = i + 1 < scenes.length ? tops[i + 1] : scenes[i].el.parentElement.getBoundingClientRect().bottom;
      s.covered = next <= 1;
      if ((s.covered || tops[i] < vh - s.h - 40) && !s.passed) { s.passed = true; $$('[data-rise]', s.el).forEach(el => el.classList.add('in')); s.el.classList.add('on'); } // skipped by a fast scroll
      const visible = tops[i] < vh && !s.covered;
      s.el.classList.toggle('asleep', !visible);
      if (visible && moving()) s.el.style.setProperty('--p', Math.min(1, Math.max(0, (vh - tops[i]) / (vh + s.h))).toFixed(4));
      if (tops[i] < vh * .5 && next > vh * .5) cur = i;
    });
    rail.classList.toggle('show', cur >= 0);
    marks.forEach((a, i) => { a.classList.toggle('cur', i === cur); if (i === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  };
  const ask = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const measure = () => {
    vh = innerHeight;
    // A scene taller than the window scrolls to its end before the next one slides over it.
    scenes.forEach(s => { s.h = s.el.offsetHeight; s.el.style.setProperty('--top', Math.min(0, vh - s.h) + 'px'); });
    ask();
  };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', measure);
  const sizes = new ResizeObserver(measure);
  scenes.forEach(s => sizes.observe(s.el));
  // Tabbing back into a scene that another one covers brings it into view again.
  document.addEventListener('focusin', e => { const s = scenes.find(x => x.covered && x.el.contains(e.target)); if (s) scrollTo({ top: s.at.getBoundingClientRect().top + scrollY, behavior: 'instant' }); });

  /* ---------- purpose filter ---------- */
  const want = $('.want'), rows = $$('.idx-list li'), out = $('[data-want-out]');
  want.hidden = false;
  want.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const on = b.getAttribute('aria-pressed') !== 'true';
    $$('button', want).forEach(x => x.setAttribute('aria-pressed', String(x === b && on)));
    let n = 0;
    rows.forEach(r => { const hit = !on || r.dataset.for.split(' ').includes(b.dataset.want); r.classList.toggle('off', !hit); n += hit; });
    out.textContent = on ? `「${b.textContent}」に合うのは${n}つです。` : '';
  });

  /* ---------- pet the mochi ---------- */
  const mochi = $('[data-mochi]'); let calm = 0;
  mochi.addEventListener('click', () => { mochi.classList.remove('pet'); void mochi.offsetWidth; mochi.classList.add('pet'); clearTimeout(calm); calm = setTimeout(() => mochi.classList.remove('pet'), 1800); });

  /* ---------- shoot the meaning ---------- */
  const game = $('[data-game]'), words = JSON.parse(game.dataset.game), say = $('[data-ask]', game), word = $('[data-word]', game), opts = $$('.opts button', game);
  let round = 0, busy = false;
  const deal = () => {
    const [w, answer, ...others] = words[round % words.length], list = [...others]; list.splice((round * 2 + 1) % 4, 0, answer);
    word.textContent = w; opts.forEach((b, i) => { b.textContent = list[i]; b.className = ''; }); game.classList.remove('hit'); busy = false;
  };
  $('.opts', game).addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || busy) return;
    const [w, answer] = words[round % words.length];
    if (b.textContent !== answer) { b.className = 'no'; say.textContent = 'おしい！ もう一度ねらってみよう。'; return; }
    busy = true; b.className = 'yes'; game.classList.add('hit'); say.textContent = `命中！ ${w} は「${answer}」。`;
    setTimeout(() => { round++; deal(); }, 1500);
  });

  /* ---------- motion switch ---------- */
  const toggle = $('[data-motion]');
  const label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; };
  toggle.hidden = false; label();
  toggle.addEventListener('click', () => {
    const on = !moving(); root.classList.toggle('mo', on); root.classList.toggle('qg-still', !on); label(); measure();
    try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
  });

  root.classList.add('ready');
  measure();
})();
