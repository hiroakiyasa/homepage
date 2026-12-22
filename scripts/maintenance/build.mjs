// Build /maintenance.html (Japanese). No dependencies; running it twice gives the same file.
//   node scripts/maintenance/build.mjs
// The shared header, footer, analytics and hreflang links are kept; this file owns the page's own <head> block and <main>.
import {readFileSync, writeFileSync} from 'node:fs';
import {PARTS, SOURCES, CATEGORIES} from '../../assets/js/maintenance-data.js';
import {CATALOG, LESSONS} from '../../assets/js/maintenance-knowledge.js';

const at = p => new URL('../../' + p, import.meta.url);
const V = '20261222-1';
const PAGE = at('maintenance.html');
const ACTS = [['a-hero', '図面', ''], ['studio', '外観', ''], ['a-open', '座席の下', ''], ['a-crank', '燃焼', 'fire'], ['a-transfer', '駆動', 'power'], ['a-front-suspension', '足まわり', 'brake'], ['a-oil-pump', '油と水', 'oil'], ['a-exhaust-fittings', '吸排気', 'air'], ['a-battery', '電装', 'volt'], ['a-explode', '分解', ''], ['catalog', '部品表', ''], ['guide', '点検', ''], ['journal', '記録', '']];
const TINT = Object.fromEntries(ACTS.map(a => [a[0].slice(2), a[2]]));
const STILL = {hero: '線で描いたハイエース', body: 'ハイエースの外観', open: '座席を開けてエンジンが見えるハイエース', explode: '部品を分解して並べたハイエース'};
const still = (key, alt) => `<noscript><img class="mt-shot" src="/assets/maintenance-motion/s-${key}.webp" alt="${alt}" width="960" height="600" loading="lazy"></noscript><img class="mt-shot mt-shot-js" data-src="/assets/maintenance-motion/s-${key}.webp" alt="${alt}" width="960" height="600" hidden>`;

// One small thing to try in each system. All of them only move the teaching model.
const PLAY = {
  crank: `<div class="mt-play" data-play="crank"><label>クランクを手で回す<input type="range" min="0" max="720" value="0" step="2" data-turn aria-valuetext="0度"></label><dl><div><dt>クランク</dt><dd data-crank>0°</dd></div><div><dt>カム</dt><dd data-cam>0°</dd></div><div><dt>先頭の気筒</dt><dd data-stroke>吸気</dd></div></dl><button type="button" data-auto hidden>自動で回す</button></div>`,
  transfer: `<div class="mt-play" data-play="drive" role="group" aria-label="駆動方式を見くらべる"><div class="mt-seg"><button type="button" data-drive="4" aria-pressed="true">4WD</button><button type="button" data-drive="2" aria-pressed="false">2WD</button></div><p data-drive-text>前後4つの車輪へ伝わります。</p></div>`,
  'front-suspension': `<div class="mt-play" data-play="chassis"><label>ハンドルを切る<input type="range" min="-100" max="100" value="0" step="1" data-steer aria-valuetext="まっすぐ"></label><button type="button" class="mt-pedal" data-pedal aria-pressed="false">ブレーキを踏む</button></div>`,
  'oil-pump': `<div class="mt-play" data-play="fluid"><div class="mt-seg" role="group" aria-label="見る流れ"><button type="button" data-fluid="both" aria-pressed="true">両方</button><button type="button" data-fluid="oil" aria-pressed="false"><i class="c-oil"></i>オイル</button><button type="button" data-fluid="water" aria-pressed="false"><i class="c-water"></i>冷却水</button></div></div>`,
  'exhaust-fittings': `<div class="mt-play" data-play="gas"><div class="mt-seg" role="group" aria-label="見る流れ"><button type="button" data-gas="both" aria-pressed="true">両方</button><button type="button" data-gas="intake" aria-pressed="false"><i class="c-air"></i>吸気</button><button type="button" data-gas="exhaust" aria-pressed="false"><i class="c-exhaust"></i>排気</button></div></div>`,
  battery: `<div class="mt-play" data-play="start"><button type="button" class="mt-key" data-start>エンジンをかける</button><p data-start-text>12Vバッテリーから、スターターへ。</p></div>`,
};
const thumb = id => { const n = PARTS.findIndex(p => p.id === id); return `--x:${n % 8};--y:${Math.floor(n / 8)}`; };
const lessons = LESSONS.map((l, i) => {
  const [no, title] = l.title.split(' / ');
  return `<section class="mt-act" data-act="${l.focus}" id="a-${l.focus}"><article class="mt-card lesson-card t-${TINT[l.focus]}"><header><b>${no}</b><h2>${title}</h2></header><p>${l.basic}</p><ol class="system-flow">${l.flow.map(s => `<li>${s}</li>`).join('')}</ol>${PLAY[l.focus]}<details><summary>もう一歩深く｜機構・専門知識</summary><p>${l.expert}</p></details><button type="button" class="mt-look" data-lesson="${i}">この仕組みを3Dで見る</button></article>${still(l.focus, title + 'の3D図')}</section>`;
}).join('');
const catalog = CATALOG.map(([code, title, id, variant]) => `<button type="button" data-knowledge-part="${id}" class="catalog-card"><i class="mt-thumb" style="${thumb(id)}"></i><small>${code}<br>${variant === 'gas' ? 'ガソリン・仕様確認' : variant === 'diesel' ? 'ディーゼル' : '共通・仕様差あり'}</small><strong>${title}</strong></button>`).join('');
const link = ([name, url]) => `<a href="${url}" target="_blank" rel="noopener noreferrer"><span>${name}</span><span aria-hidden="true">↗</span></a>`;
const parts = PARTS.map(p => `<details><summary>${p.name}（${CATEGORIES[p.category]}）</summary><p>${p.description}</p><p>こんな変化に気づいたら：${p.symptoms}</p><ol>${p.steps.map(([a, b]) => `<li><b>${a}</b> ${b}</li>`).join('')}</ol><p>${p.caution}</p></details>`).join('');

const values = {lessons, catalog, parts, sources: Object.values(SOURCES).map(link).join(''), tabs: ACTS.map(([id, label, tint]) => `<a href="#${id}" class="${tint && 't-' + tint}"><span>${label}</span></a>`).join('')};
const main = readFileSync(at('scripts/maintenance/main.tmpl'), 'utf8')
  .replace(/\{\{still:([\w-]+)\}\}/g, (_, k) => still(k, STILL[k])).replace(/\{\{(\w+)\}\}/g, (_, k) => values[k]).replace(/>\s*\n\s*</g, '><').trim();

// Display type: only the glyphs the headings use.
const glyphs = [...new Set([...main.matchAll(/<(h1|h2|header|b data-plate)[^>]*>(.*?)<\/(h1|h2|header|b)>/gs)].map(m => m[2].replace(/<[^>]+>/g, '')).join('') + '0123456789')].filter(c => c.trim()).sort().join('');
const mine = '<!-- mt:start --><script>(function(d){d.classList.add("mt-js");try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>'
  + `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=BIZ+UDGothic:wght@700&amp;text=${encodeURIComponent(glyphs)}&amp;display=swap">`
  + `<link rel="stylesheet" href="/assets/css/maintenance-motion.css?v=${V}"><link rel="modulepreload" href="/assets/js/maintenance.js?v=${V}"><script defer src="/assets/js/maintenance-motion.js?v=${V}"></script><!-- mt:end -->`;
let page = readFileSync(PAGE, 'utf8');
page = page.replace(/<!-- mt:start -->.*?<!-- mt:end -->/s, '').replace(/<link href="assets\/css\/maintenance\.css" rel="stylesheet"\/>\n?/, '')
  .replace(/<script src="assets\/js\/maintenance\.js[^"]*" type="module"><\/script>/, `<script src="assets/js/maintenance.js?v=${V}" type="module"></script>`)
  .replace(/(<meta content=")[^"]*(" property="og:image"\/>)/, '$1https://trailfusionai.com/assets/maintenance-motion/og.jpg$2')
  .replace('</head>', mine + '</head>');
page = page.slice(0, page.indexOf('<main')) + main + page.slice(page.indexOf('</main>') + 7);
writeFileSync(PAGE, page);
console.log('maintenance.html', Math.round(page.length / 1024), 'KB');
