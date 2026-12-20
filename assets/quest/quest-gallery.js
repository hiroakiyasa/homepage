'use strict';
/* Tabs, unit search and counters for the illustrated unit gallery. Without this file every course is simply listed. */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const still = () => calm.matches || document.documentElement.classList.contains('qg-still');
  const live = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('qg-asleep', !e.isIntersecting)), { rootMargin: '100px' });
  document.querySelectorAll('[data-qg-live]').forEach(el => live.observe(el));
  const count = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    count.unobserve(e.target);
    if (still()) return;
    const end = +e.target.dataset.n, t0 = performance.now();
    const tick = t => { const p = Math.min(1, (t - t0) / 1300); e.target.textContent = Math.round(end * (1 - (1 - p) ** 4)).toLocaleString('ja-JP'); if (p < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }), { threshold: .6 });
  document.querySelectorAll('[data-n]').forEach(el => count.observe(el));

  document.querySelectorAll('[data-qg]').forEach(root => {
    const tabs = [...root.querySelectorAll('[data-qg-tab]')], panels = [...root.querySelectorAll('[data-qg-course]')];
    if (!tabs.length) return;
    let current = root.dataset.qgFirst || tabs[0].dataset.qgTab;
    const show = (id, pop) => {
      current = id;
      tabs.forEach(t => t.setAttribute('aria-pressed', String(t.dataset.qgTab === id)));
      panels.forEach(p => { p.hidden = p.dataset.qgCourse !== id; p.classList.toggle('qg-pop', Boolean(pop) && !p.hidden); });
    };
    const fromHash = () => { const p = panels.find(x => x.id && '#' + x.id === location.hash); if (p) { show(p.dataset.qgCourse); p.scrollIntoView(); } };
    show(current); fromHash(); addEventListener('hashchange', fromHash);
    const box = root.querySelector('.qg-search');
    tabs.forEach(t => t.addEventListener('click', () => { if (box && box.querySelector('input').value) { box.querySelector('input').value = ''; find(); } show(t.dataset.qgTab, true); }));
    function find() {
      const word = box.querySelector('input').value.trim().toLowerCase(), out = box.querySelector('output');
      let hits = 0;
      root.querySelectorAll('.unit-group').forEach(g => {
        let n = 0;
        g.querySelectorAll('li').forEach(li => { const ok = !word || li.querySelector('span').textContent.toLowerCase().includes(word); li.hidden = !ok; if (ok) n++; });
        g.hidden = !n; hits += n; if (word && n) g.open = true;
      });
      root.classList.toggle('qg-finding', Boolean(word));
      root.querySelectorAll('.qg-cards, .qg-sub').forEach(el => { el.hidden = Boolean(word); });
      if (word) panels.forEach(p => { p.hidden = !p.querySelector('.unit-group:not([hidden])'); }); else show(current);
      out.textContent = word ? `${hits}単元` : '';
    }
    if (box) { box.hidden = false; box.querySelector('input').addEventListener('input', find); }
  });
})();
