'use strict';
/* Mochi Stand pages. No dependencies. The form follows real-mochi.js; personal data never goes into the URL, storage or analytics. */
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
      if (r.ok) { go.hidden = true; say.textContent = '手続きが終わりました。このリンクの予約は、残っていません。もちスタンドに興味を持ってくださり、ありがとうございました。'; return; }
      go.disabled = false;
      say.textContent = { network: '通信できませんでした。電波を確かめて、もう一度押してください。', rate_limited: '続けて送信されたため、少し時間をおいてから押してください。', invalid: 'この予約は見つかりませんでした。すでに取り消されているか、リンクが途中で切れています。' }[r.error] || 'いま取り消しができません。時間をおいて、もう一度押してください。';
    });
    return;
  }
  const count = (name, extra) => { if (typeof window.gtag === 'function') window.gtag('event', name, { page: 'mochi-stand', ...extra }); };

  /* ---------- clips play only while they are on screen; with reduced motion they get controls instead ---------- */
  const still = matchMedia('(prefers-reduced-motion: reduce)'), clips = $$('[data-clip]');
  const seen = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting: on }) => { if (on && !still.matches) v.play().catch(() => { v.controls = true; }); else v.pause(); }), { threshold: .35 });
  clips.forEach(v => { v.controls = still.matches; seen.observe(v); });
  still.addEventListener('change', () => clips.forEach(v => { v.controls = still.matches; if (still.matches) v.pause(); }));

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
    const r = await post('reservations', { email: F.email.value.trim(), quantity: Number(F.quantity.value), uses: $$('[name=uses]:checked', form).map(i => i.value), note: F.note.value.trim().slice(0, 200), adult: true, consent: true, consentVersion: '2027-01-01', product: 'mochi-stand', website: F.website.value, elapsedMs: Math.round(performance.now() - born) });
    busy = false; send.disabled = false; form.removeAttribute('aria-busy'); hint.textContent = '';
    if (!r.ok || !r.code) {
      if (r.error === 'invalid_email') { bad(F.email, 'このメールアドレスは受け付けられませんでした。もう一度確かめてください。').focus(); return; }
      fail({ network: '通信できませんでした。入力はそのまま残っています。電波を確かめて、もう一度送ってください。', rate_limited: '申し込みの回数が上限に達したため、いまは受け付けられません。時間をおいて、もう一度送ってください。', invalid: '受け付けられない内容がありました。入力を確かめて、もう一度送ってください。', closed: 'いまは受付を止めています。' }[r.error] || 'いま受け付けができません。入力はそのまま残っています。時間をおいて、もう一度送ってください。'); err.focus(); return;
    }
    const done = $('[data-done]'), link = $('[data-cancel]'); $('[data-code]').textContent = r.code;
    if (r.cancelToken) { link.href = `/mochi-stand/cancel.html#t=${encodeURIComponent(r.cancelToken)}`; link.textContent = link.href; } else link.closest('p').hidden = true;
    form.reset(); form.hidden = true; done.hidden = false; done.focus(); done.scrollIntoView({ block: 'center' }); count('mochi_stand_reserve_complete');
  });
  $('[data-copy]').addEventListener('click', async () => { const text = `もちスタンド 先行予約\n受付番号：${$('[data-code]').textContent}\n取り消し：${$('[data-cancel]').href}`; let ok = true; try { await navigator.clipboard.writeText(text); } catch (e) { ok = false; } $('[data-copied]').textContent = ok ? 'コピーしました。メモなどに貼って残してください。' : 'コピーできませんでした。番号とリンクを書き写してください。'; });
})();
