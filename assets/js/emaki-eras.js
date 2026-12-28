'use strict';
/* 全日本絵巻の時代の切り替え。トップページの場面と /zennihon-emaki.html の両方で使う。
   見えている間だけ数秒ごとに次の時代へ進み、押したらそこで止まる。html.mo が無ければ自分からは動かない。 */
(() => {
  const root = document.documentElement, moving = () => root.classList.contains('mo');
  document.querySelectorAll('[data-eras]').forEach(box => {
    const tabs = [...box.querySelectorAll('button[data-era]')], keys = tabs.map(b => b.dataset.era);
    let now = 0, seen = false, held = false, timer = 0;
    const load = k => box.querySelectorAll(`[data-in="${k}"]`).forEach(el => (el.matches('[data-src],[data-srcset]') ? [el] : [...el.querySelectorAll('[data-src],[data-srcset]')]).forEach(x => {
      if (x.dataset.srcset) { x.srcset = x.dataset.srcset; delete x.dataset.srcset; }
      if (x.dataset.src) { x.src = x.dataset.src; delete x.dataset.src; }
    }));
    const show = i => {
      now = i; load(keys[i]);
      tabs.forEach((b, n) => b.setAttribute('aria-pressed', String(n === i)));
      box.querySelectorAll('[data-in]').forEach(el => el.classList.toggle('now', el.dataset.in === keys[i]));
      if (seen) load(keys[(i + 1) % keys.length]);
    };
    const tick = () => { clearInterval(timer); timer = seen && !held ? setInterval(() => { if (moving() && !document.hidden && !box.closest('.asleep')) show((now + 1) % keys.length); }, 4600) : 0; };
    tabs.forEach((b, i) => b.addEventListener('click', () => { held = true; show(i); tick(); }));
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) load(keys[(now + 1) % keys.length]); tick(); }, { threshold: .15 }).observe(box);
  });
  const still = document.querySelector('[data-still]');      // トップページには共通の停止ボタンがある
  if (still) {
    const label = () => { still.textContent = moving() ? '動きを止める' : '動かす'; };
    still.hidden = false; label();
    still.addEventListener('click', () => { const on = root.classList.toggle('mo'); label(); try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ } });
  }
  document.querySelectorAll('video[data-loop]').forEach(v => {
    let seen = false;
    const sync = () => { if (seen && moving() && !v.closest('.asleep')) v.play().catch(() => {}); else v.pause(); };
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; sync(); }, { threshold: .2 }).observe(v);
    const watch = new MutationObserver(sync); watch.observe(root, { attributes: true, attributeFilter: ['class'] });
    const scene = v.closest('.scene'); if (scene) watch.observe(scene, { attributes: true, attributeFilter: ['class'] });
  });
})();
