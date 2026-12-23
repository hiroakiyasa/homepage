#!/usr/bin/env node
// Generate the /car-concierge/parking/ landing pages from data/parking-areas/{areas,landmarks}.json.
//
// Legal constraint: pages show area-level aggregates only. Never render individual parking
// names, rate tables or rate wording here (the rate data is partly third-party sourced).
//
// Only <title>, description, robots, og:title/description, JSON-LD and <main> are rewritten. The
// shared header, footer, counters and scripts in the existing HTML are maintained by other scripts
// and are kept byte for byte; a brand-new page copies them from the index page.
//
// Usage: node scripts/parking-areas/build-pages.mjs [--check]   (--check writes nothing)

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const DOMAIN = 'https://trailfusionai.com';
const BASE_PATH = '/car-concierge/parking/';
const APP_STORE_URL = 'https://apps.apple.com/jp/app/id6751795223';
const HOUR_LABELS = ['〜200円', '201〜300円', '301〜400円', '401〜600円', '601円〜'];
const NEARBY_LIMIT = 12;
const NEARBY_KM = 40;
const PLACES_OPEN = 12;
// Day the wording or figures of these pages last changed. Shown on the page and used as
// dateModified; it is not the day the fees were aggregated (areas/landmarks generatedAt).
const PAGE_UPDATED = '2026-12-23';

const readData = (name) => JSON.parse(readFileSync(join(ROOT, 'data', 'parking-areas', name), 'utf8'));
const data = readData('areas.json');
const landmarks = readData('landmarks.json');
const { national } = data;
if (data.generatedAt !== landmarks.generatedAt) throw new Error('areas.json and landmarks.json were computed on different days');

// The 123 lots filed under 石井町 sit on one fallback point: their positions could not be read and
// they belong to several cities (found 2026-12-23). They are nearly all of 徳島県 too, so both
// pages keep their URL but show a correction instead of figures.
const WITHDRAWN_AREAS = new Set(['36341']);
const WITHDRAWN_PREFS = new Set(['36']);
const areas = data.areas.filter((a) => !WITHDRAWN_AREAS.has(a.code));
const prefectures = data.prefectures.filter((p) => !WITHDRAWN_PREFS.has(p.prefCode));
const areaByCode = new Map(areas.map((a) => [a.code, a]));

// ---- Formatting ------------------------------------------------------------------------------

const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const yen = (v) => (v == null ? '—' : `${v.toLocaleString('ja-JP')}円`);
const num = (v) => (v ?? 0).toLocaleString('ja-JP');
const pctText = (v) => (v == null ? '—' : `${Math.round(v)}%`);
const dateJa = (iso) => {
  const [y, m, d] = iso.split('-').map(Number);
  return `${y}年${m}月${d}日`;
};

const prefByCode = new Map(prefectures.map((p) => [p.prefCode, p]));
// Names that other prefectures also use need the prefecture to be clear.
const AMBIGUOUS = new Set(['13102', '13103', '13117', '13206']);
// 浜松市 reorganised its wards on 2024-01-01; the boundaries used here predate that.
const RENAMED = new Map([['22131', '浜松市中央区（旧中区）']]);
const displayName = (a) => RENAMED.get(a.code) ?? (AMBIGUOUS.has(a.code) ? `${a.pref}${a.name}` : a.name);
const areaPath = (a) => `${BASE_PATH}${a.prefSlug}/${a.code}/`;
const prefPath = (p) => `${BASE_PATH}${p.prefSlug}/`;
const byHour = (x, y) => x.stats.hour.median - y.stats.hour.median || x.stats.day.median - y.stats.day.median || x.code.localeCompare(y.code);

// "東村山市と昭島市の300円": every name that shares the lowest or highest figure, not just one.
function extreme(list, value, label, pick) {
  const target = pick(...list.map(value));
  const names = list.filter((x) => value(x) === target).map(label);
  const text = names.length === 1 ? names[0] : names.length === 2 ? names.join('と') : `${names.slice(0, 2).join('、')}など${names.length}か所`;
  return `${text}の${yen(target)}`;
}

// ---- Page shell --------------------------------------------------------------------------------

const only = (html, re, value, what, path) => {
  if ((html.match(new RegExp(re.source, `${re.flags}g`)) ?? []).length !== 1) throw new Error(`${path}: expected exactly one ${what}`);
  return html.replace(re, () => value);
};

const relOf = (path) => join(path.slice(1), 'index.html');
const indexHtml = readFileSync(join(ROOT, relOf(BASE_PATH)), 'utf8');

function page({ path, title, description, robots = 'index, follow, max-image-preview:large', crumbs, extra = [], body }) {
  const file = join(ROOT, relOf(path));
  let html = existsSync(file) ? readFileSync(file, 'utf8') : indexHtml.replaceAll(`"${DOMAIN}${BASE_PATH}"`, `"${DOMAIN}${path}"`);
  const url = DOMAIN + path;
  const ldRe = /<script type="application\/ld\+json">([\s\S]*?)<\/script>/;
  const shared = JSON.parse(ldRe.exec(html)[1])['@graph'].filter((n) => ['Organization', 'WebSite'].includes(n['@type']));
  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      ...shared,
      {
        '@type': 'WebPage', '@id': `${url}#webpage`, url, name: title, description, inLanguage: 'ja',
        dateModified: PAGE_UPDATED, isPartOf: { '@id': `${DOMAIN}/#website` }, publisher: { '@id': `${DOMAIN}/#organization` },
      },
      {
        '@type': 'BreadcrumbList',
        itemListElement: crumbs.map(([name, p], i) => ({ '@type': 'ListItem', position: i + 1, name, item: DOMAIN + p })),
      },
      ...extra,
    ],
  };
  html = only(html, /<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`, '<title>', path);
  html = only(html, /<meta content="[^"]*" name="description"\/>/, `<meta content="${esc(description)}" name="description"/>`, 'description', path);
  html = only(html, /<meta content="[^"]*" name="robots"\/>/, `<meta content="${robots}" name="robots"/>`, 'robots', path);
  html = only(html, /<meta content="[^"]*" property="og:title"\/>/, `<meta content="${esc(title)}" property="og:title"/>`, 'og:title', path);
  html = only(html, /<meta content="[^"]*" property="og:description"\/>/, `<meta content="${esc(description)}" property="og:description"/>`, 'og:description', path);
  html = only(html, ldRe, `<script type="application/ld+json">${JSON.stringify(jsonLd).replace(/</g, '\\u003c')}</script>`, 'JSON-LD', path);
  return only(html, /<main id="tf-main">[\s\S]*<\/main>/, `<main id="tf-main">\n${body}\n</main>`, '<main>', path);
}

const breadcrumbHtml = (crumbs) =>
  `<nav aria-label="パンくず" class="tf-breadcrumb">${crumbs
    .map(([name, p], i) =>
      i === crumbs.length - 1 ? `<span aria-current="page">${esc(name)}</span>` : `<a href="${p}">${esc(name)}</a><span aria-hidden="true">/</span>`,
    )
    .join('')}</nav>`;

const section = (kicker, heading, inner, tone = '') =>
  `<section class="tf-section${tone ? ` ${tone}` : ''}"><div class="tf-container"><div class="tf-section-head"><div><span class="tf-kicker">${kicker}</span><h2>${heading}</h2></div></div>${inner}</div></section>`;

// ---- Reusable blocks ---------------------------------------------------------------------------

function statTiles(stats) {
  const tile = (cls, label, value, note) =>
    `<div class="pa-stat${cls ? ` ${cls}` : ''}"><small>${label}</small><b>${value}</b><p>${note}</p></div>`;
  const money = (v) => (v == null ? '—' : `${num(v)}<span>円</span>`);
  return `<div class="pa-stats">
${tile('lead', '平日昼に1時間（中央値）', money(stats.hour.median), `${num(stats.hour.n)}件を安い順に並べた真ん中の料金です。`)}
${tile('cheap', '1時間・安い方から25%', money(stats.hour.p25), 'この金額以下の駐車場が、4分の1あります。')}
${tile('', '24時間（中央値）', money(stats.day.median), `平日10時から翌10時まで。安い方から25%は${yen(stats.day.p25)}以下。`)}
${tile('', '夜18時〜翌8時（中央値）', money(stats.night.median), `安い方から25%は${yen(stats.night.p25)}以下。`)}
${tile('', '最大料金がある駐車場', stats.maxShare == null ? '—' : `${Math.round(stats.maxShare)}<span>%</span>`, '料金表に「最大○円」の設定がある割合。')}
${stats.nightMaxCount == null ? tile('', '掲載エリア', `${areas.length}<span>エリア</span>`, `収録${data.definitions.thresholds.minCoinParking}件以上の市区町村・区。`) : tile('', '夜間最大がある駐車場', `${num(stats.nightMaxCount)}<span>件</span>`, '夕方〜夜に始まる時間帯の上限料金がある件数。')}
</div>`;
}

const datesLine = `<p class="pa-dates">料金の集計日 <time datetime="${data.generatedAt}">${dateJa(data.generatedAt)}</time><span aria-hidden="true">／</span>ページの更新日 <time datetime="${PAGE_UPDATED}">${dateJa(PAGE_UPDATED)}</time></p>`;

function mixList(stats) {
  const items = [
    ['平面のコインパーキング', stats.structure.flat],
    ['自走式立体', stats.structure.multiStorey],
    ['タワー式・機械式', stats.structure.mechanical],
    ['無料駐車場', stats.otherSpots.free],
    ['RVパーク', stats.otherSpots.rvPark],
    ['キャンプ場', stats.otherSpots.camp],
    ['EV充電スポット', stats.evChargers],
    ['道の駅', stats.michiNoEki],
  ].filter(([, v]) => v > 0);
  return `<div class="pa-mix">${items.map(([k, v]) => `<div><span>${k}</span><b>${num(v)}件</b></div>`).join('')}</div>`;
}

function compareText(value, base) {
  if (value == null || !base) return '';
  const ratio = value / base;
  return ratio >= 1.12 ? '高め' : ratio <= 0.88 ? '低め' : '同程度';
}
const compare = (value, base) => {
  const text = compareText(value, base);
  return { 高め: ' <span class="pa-up">高め</span>', 低め: ' <span class="pa-down">低め</span>' }[text] ?? '';
};

const NIGHT_HEAD = '夜18時<wbr>〜翌8時';
const table = (head, rows, cls = '') =>
  `<div class="tf-table-scroll"><table class="tf-table${cls ? ` ${cls}` : ''}"><thead><tr>${head.map((h, i) => `<th scope="col"${i ? ' class="pa-num"' : ''}>${h}</th>`).join('')}</tr></thead><tbody>${rows
    .map((r) => `<tr>${r.map((c, i) => (i ? `<td class="pa-num">${c}</td>` : `<th scope="row">${c}</th>`)).join('')}</tr>`)
    .join('')}</tbody></table></div>`;

const comparisonTable = (rows) =>
  `${table(['範囲', '1時間', '24時間', NIGHT_HEAD, '最大料金あり'], rows.map(([label, s]) => [esc(label), yen(s.hour.median), yen(s.day.median), yen(s.night.median), pctText(s.maxShare)]), 'pa-places')}<p class="tf-note">いずれも中央値。平日（水曜）を想定した参考値です。</p>`;

function histogram(stats) {
  const total = stats.hourHistogram.reduce((a, b) => a + b, 0) || 1;
  const peak = Math.max(...stats.hourHistogram, 1);
  const rows = stats.hourHistogram
    .map((count, i) => {
      const share = Math.round((count / total) * 100);
      return `<div class="pa-hist-row${i === 0 ? ' cheap' : ''}"><span>${HOUR_LABELS[i]}</span><span class="pa-hist-track" aria-hidden="true"><span class="pa-hist-fill" style="width:${((count / peak) * 100).toFixed(1)}%"></span></span><b>${share}%</b></div>`;
    })
    .join('');
  return `<div class="pa-hist" role="img" aria-label="平日昼1時間の料金帯ごとの割合">${rows}</div>`;
}

function appBlock(placeName) {
  return `<div class="pa-app"><div><span class="tf-kicker">CAR CONCIERGE APP</span><h2>${esc(placeName)}で、いま停める駐車場を料金順に。</h2><p class="tf-intro" style="margin-top:14px">このページは相場、つまり全体の傾向です。どこに停めるかを決めるときは、車旅コンシェルジュに入庫と出庫の時刻を入れると、その時間の料金を計算して地図の上で比べられます。</p><div class="tf-actions"><a class="tf-button" data-placement="parking-area" href="${APP_STORE_URL}" rel="noopener">App Storeで見る<span aria-hidden="true">↗</span></a><a class="tf-button secondary" href="/car-concierge.html">車旅コンシェルジュの紹介</a></div><p class="tf-note" style="margin-top:12px">iPhone・iPad向け。ダウンロード無料（アプリ内課金あり）。</p></div>
<ul>
<li><b>駐車時間を入れると料金順</b> — 入庫時刻と停める時間から、その時間帯にかかる料金を計算して安い順に並べます。</li>
<li><b>今夜の寝床探し</b> — 道の駅・RVパーク・夜間の駐車場など、休憩・仮眠の候補を地図で探せます。</li>
<li><b>EV充電</b> — 充電スポットを同じ地図で。車種を選ぶと充電時間と料金の目安も確認できます。</li>
<li><b>オービス接近通知</b> — 走行中、オービスの設置地点に近づくとお知らせします。</li>
<li><b>旅ログ</b> — 走った道が地図に残り、これまでの車旅をふり返れます。</li>
</ul></div>`;
}

const KSJ = 'https://nlftp.mlit.go.jp/ksj/gml/datalist/';
const sourceNote = `<div class="pa-source"><h2>数字の出どころと計算方法</h2><p>車旅コンシェルジュに収録しているコインパーキングの料金表から、「1時間」は平日（水曜）12:00〜13:00、「24時間」は平日10:00〜翌10:00、「夜18時〜翌8時」は平日18:00〜翌8:00に停めた場合の料金を、アプリの料金順と同じ方法で計算しました。最大料金の時間帯や期間の条件も計算に入れています。最大料金のない駐車場は時間料金がそのまま積み上がるため、24時間の金額は看板の「最大○円」より高くなることがあります。</p><p>金額は10円単位の中央値と下位25%値です。平均ではないので、極端に高い・安い駐車場に引っぱられません。収録した駐車場は2026年5月までに登録したもので、その後の料金改定・閉鎖や、土日祝・イベント時の料金は反映されていない場合があります。実際の料金と利用条件は、必ず現地の看板でご確認ください。</p><p>料金の集計日：${dateJa(data.generatedAt)}。駐車場以外の施設の件数は${dateJa(data.countsAt)}時点です。</p><p>出典：「<a href="${KSJ}KsjTmplt-N02-2024.html" rel="noopener">国土数値情報（鉄道データ）</a>」「<a href="${KSJ}KsjTmplt-P05-2022.html" rel="noopener">国土数値情報（市町村役場等及び公的集会施設データ）</a>」（国土交通省）を加工して作成。エリアの区分は「国土数値情報（行政区域データ）」（国土交通省）を加工したデータ（smartnews-smri/japan-topography）を使用しています。</p></div>`;

// ---- Stations and offices -----------------------------------------------------------------------

const placeLabel = (p) => `${p.name}${p.line ? `（${p.line}）` : ''}`;
const placesOf = (a) => landmarks.areas[a.code];
const cheapFirst = (x, y) => x.hour - y.hour || x.day - y.day || y.n - x.n;

function placesSection(a) {
  const { offices, stations } = placesOf(a);
  if (!offices.length && !stations.length) return '';
  const name = displayName(a);
  const base = a.stats.hour.median;
  const row = (p) => [esc(placeLabel(p)), `${yen(p.hour)}${compare(p.hour, base)}`, yen(p.day), yen(p.night), `${num(p.n)}件`];
  const head = ['場所', '1時間', '24時間', NIGHT_HEAD, '件数'];
  const open = [...offices, ...stations.slice(0, PLACES_OPEN)];
  const rest = stations.slice(PLACES_OPEN);
  const more = rest.length ? `<details class="pa-more"><summary>ほかの駅・電停${rest.length}か所の相場を見る</summary>${table(head, rest.map(row), 'pa-places')}</details>` : '';
  const what = [stations.length && '駅', offices.length && (/区役所/.test(offices[0].name) && !/市役所/.test(offices[0].name) ? '区役所' : '市役所')].filter(Boolean).join('・');
  return section('NEAR STATIONS', `${esc(name)}の${what}の近くは、いくらで停められる？`,
    `<div class="tf-answer pa-lead-answer">${esc(placeSummary(a))}</div>${table(head, open.map(row), 'pa-places')}${more}<p class="tf-note">駅・役所から直線500m以内（徒歩7分前後）のコインパーキングの中央値。隣の市区町村にある駐車場も含みます。10件以上ある場所だけを、乗り入れる路線の多い駅から順に載せています。「高め・低め」は${esc(name)}全体の1時間${yen(base)}と12%以上の差がある場所につけています。</p>`, 'white');
}

function placeSummary(a) {
  const { offices, stations } = placesOf(a);
  const parts = [];
  if (stations.length >= 2) {
    const sorted = [...stations].sort(cheapFirst);
    const low = sorted[0];
    const high = sorted[sorted.length - 1];
    if (low.hour !== high.hour) {
      const ties = sorted.filter((s) => s.hour === low.hour);
      parts.push(ties.length > 1
        ? `駅の近くで1時間の中央値がいちばん安いのは${yen(low.hour)}で、${ties.slice(0, 3).map(placeLabel).join('、')}${ties.length > 3 ? `など${ties.length}か所` : ''}が並びます。`
        : `駅の近くで1時間の中央値がいちばん安いのは${placeLabel(low)}の${yen(low.hour)}です。`);
      parts.push(`反対に高いのは${extreme(stations, (x) => x.hour, placeLabel, Math.max)}でした。`);
    } else {
      const byDay = [...stations].sort((x, y) => x.day - y.day || y.n - x.n);
      const [d0, d1] = [byDay[0], byDay[byDay.length - 1]];
      parts.push(`1時間の中央値は、載せている${stations.length}か所の駅周辺のどこでも${yen(low.hour)}です。`);
      if (d0.day !== d1.day) parts.push(`差が出るのは24時間で、${placeLabel(d0)}の${yen(d0.day)}から${placeLabel(d1)}の${yen(d1.day)}まで開きがあります。`);
    }
  } else if (stations.length === 1) {
    const s = stations[0];
    parts.push(`${placeLabel(s)}の近くは、1時間${yen(s.hour)}、24時間${yen(s.day)}が中央値です（${num(s.n)}件）。`);
  }
  if (offices.length) {
    const o = offices[0];
    parts.push(`${o.name}の近くは1時間${yen(o.hour)}、夜18時〜翌8時で${yen(o.night)}が中央値です。`);
  }
  return parts.join('');
}

function walkSection(a) {
  const { walk } = placesOf(a);
  if (walk.length < 2) return '';
  const near = walk[0];
  const far = walk[walk.length - 1];
  const where = (w) => (w.label === '300m以内' ? '駅から300m以内' : w.label === '600m超' ? '600mより離れた場所' : '300〜600m離れた場所');
  const diff = (k, label) => {
    const d = near[k] - far[k];
    return d > 0 ? `${label}は${yen(near[k])}から${yen(far[k])}に下がります` : d < 0 ? `${label}は${yen(near[k])}から${yen(far[k])}に上がります` : `${label}は${yen(near[k])}で変わりません`;
  };
  const cheaper = [near.hour > far.hour, near.day > far.day].filter(Boolean).length;
  const verdict = cheaper === 2 ? '少し歩けるなら、駅から離れるほうが安く停めやすいエリアです。'
    : near.hour <= far.hour && near.day <= far.day ? '駅から離れても、安くなるとは限らないエリアです。'
      : near.day > far.day ? '短い時間なら駅の近く、長く停めるなら離れた場所も比べる価値があります。' : '停める時間によって、駅からの距離の効き方が変わります。';
  return section('WALK A LITTLE', '駅から離れると、安くなる？',
    `<div class="tf-answer pa-lead-answer">${esc(`${where(near)}と${where(far)}を比べると、${diff('hour', '1時間の中央値')}。${diff('day', '24時間')}。${verdict}`)}</div>${table(['最寄り駅から', '1時間', '24時間', NIGHT_HEAD, '件数'], walk.map((w) => [w.label, yen(w.hour), yen(w.day), yen(w.night), `${num(w.n)}件`]), 'pa-places')}`);
}

// ---- Area narrative (all statements come from the aggregated data) -------------------------------

function rankText(a) {
  const own = a.stats.hour.median;
  const cheaper = areas.filter((x) => x.stats.hour.median < own).length;
  const same = areas.filter((x) => x.stats.hour.median === own).length - 1;
  return `掲載している全国${areas.length}エリアのうち、1時間の中央値がここより安いのは${cheaper}エリア、${same ? `同じ金額が${same}エリア、` : ''}高いのは${areas.length - cheaper - same - 1}エリアです。`;
}

function tips(a, pref) {
  const s = a.stats;
  const name = displayName(a);
  const list = [];
  const ratio = Math.round((s.day.median / s.hour.median) * 10) / 10;
  if (ratio <= 12)
    list.push([`${Math.ceil(ratio)}時間以上停めるなら、最大料金から選ぶ`, `24時間の中央値${yen(s.day.median)}は、1時間の中央値${yen(s.hour.median)}の約${ratio}倍です。これより長く停めるなら、1時間の安さより「最大○円」の安さで選ぶほうが得になりやすい計算です。`]);
  else
    list.push(['長く停めるなら、最大料金の有無で大きく変わる', `24時間の中央値は${yen(s.day.median)}で、1時間の中央値の約${ratio}倍です。安い方の4分の1は${yen(s.day.p25)}以下なので、最大料金のある駐車場を先に探すと差が出ます。`]);

  if (s.hour.median > s.hour.p25)
    list.push(['1時間なら、すぐ隣も見てから決める', `1時間の中央値${yen(s.hour.median)}に対し、4分の1の駐車場は${yen(s.hour.p25)}以下です。差額は${yen(s.hour.median - s.hour.p25)}以上。目的地の真横に決める前に、まわりも比べてみてください。`]);
  else
    list.push([`1時間${yen(s.hour.median)}を基準に見る`, `安い方から25%の水準も中央値も${yen(s.hour.median)}で、このエリアでよくある料金です。これより安ければ割安、高ければ少し歩いて比べる価値があります。`]);

  if (s.nightMaxCount >= 10)
    list.push(['夜から朝までは「夜間最大」を探す', `夕方から夜に始まる上限料金のある駐車場を${num(s.nightMaxCount)}件収録しています。夜18時〜翌8時の中央値は${yen(s.night.median)}、安い方の4分の1は${yen(s.night.p25)}以下です。`]);
  else
    list.push(['夜から朝までの目安', `夜18時〜翌8時の中央値は${yen(s.night.median)}、安い方の4分の1は${yen(s.night.p25)}以下です。夜間だけの上限料金がある駐車場は${num(s.nightMaxCount)}件と多くありません。`]);

  list.push(['最大料金は「条件」まで読む', `最大料金の設定があるのは約${Math.round(s.maxShare ?? 0)}%。「入庫後24時間」「当日24時まで」「1回限り」など効き方が違うので、停める時間がその条件に収まるかを看板で確かめてください。`]);

  const tall = s.structure.multiStorey + s.structure.mechanical;
  if (tall >= 5)
    list.push(['背の高い車は、立体と機械式に注意', `自走式立体が${num(s.structure.multiStorey)}件、タワー式・機械式が${num(s.structure.mechanical)}件あります。ミニバンやルーフキャリア付きの車は、入る前に高さ制限を確認してください。`]);
  if (a.code === '22131')
    list.push(['いまの中央区全体ではありません', '浜松市は2024年1月に区を再編し、中区は中央区の一部になりました。このページの集計範囲は、再編前の中区です。']);
  return `<ol class="pa-tips">${list.map(([t, d]) => `<li><strong>${esc(t)}</strong>${esc(d)}</li>`).join('')}</ol>`;
}

function faq(a) {
  const s = a.stats;
  const name = displayName(a);
  const { offices, stations } = placesOf(a);
  const spot = offices[0] ?? stations[0];
  const items = [
    [`${name}の駐車場は1時間いくらですか？`, `平日昼の1時間は${yen(s.hour.median)}が目安です。車旅コンシェルジュに収録した${num(s.hour.n)}件の中央値で、安い方の4分の1は${yen(s.hour.p25)}以下でした。`],
    [`${name}で24時間停めるといくらですか？`, `平日10時から24時間停めた場合の中央値は${yen(s.day.median)}、安い方の4分の1は${yen(s.day.p25)}以下でした。夜18時〜翌8時だけなら、中央値は${yen(s.night.median)}です。`],
  ];
  if (spot)
    items.push([`${placeLabel(spot)}の近くの駐車場はいくらですか？`, `半径500m以内の${num(spot.n)}件では、1時間${yen(spot.hour)}、24時間${yen(spot.day)}、夜18時〜翌8時${yen(spot.night)}が中央値です。${name}全体の1時間${yen(s.hour.median)}と比べると${compareText(spot.hour, s.hour.median)}です。`]);
  items.push([`${name}でいちばん安い駐車場はどこですか？`, `停める時間で変わるため、このページでは個別の駐車場を順位づけしていません。車旅コンシェルジュ（iPhone・iPad）では、入庫と出庫の時刻を入れると周辺の駐車場を料金の安い順に並べられます。`]);
  return items;
}

const faqHtml = (items) =>
  `<div class="tf-faq">${items.map(([q, ans]) => `<details><summary>${esc(q)}</summary><p>${esc(ans)}</p></details>`).join('')}</div>`;
const faqSchema = (items) => ({
  '@type': 'FAQPage',
  mainEntity: items.map(([q, ans]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: ans } })),
});

const areaLink = (a, note) => `<a href="${areaPath(a)}">${esc(displayName(a))}<small>${note}</small></a>`;

function nearbySection(a) {
  const all = placesOf(a).nearest.map(([code, km]) => [areaByCode.get(code), km]);
  const close = all.filter(([, km]) => km <= NEARBY_KM).slice(0, NEARBY_LIMIT);
  const list = close.length >= 3 ? close : all.slice(0, 3);
  const pref = prefByCode.get(a.prefCode);
  const cheaper = close.filter(([x]) => x.stats.hour.median < a.stats.hour.median);
  const lead = close.length < 3 ? `${NEARBY_KM}km以内に、ほかの掲載エリアはほとんどありません。直線距離で近い順に載せています。`
    : cheaper.length ? `近い順に並べています。1時間の中央値がここより安いのは、${cheaper.slice(0, 3).map(([x]) => `${displayName(x)}（${yen(x.stats.hour.median)}）`).join('、')}${cheaper.length > 3 ? 'など' : ''}です。`
      : '近い順に並べています。この中に、1時間の中央値がここより安いエリアはありません。';
  return section('NEARBY AREAS', `${esc(displayName(a))}に近いエリアの相場`, `<p class="pa-intro">${esc(lead)}</p><div class="pa-links">${list.map(([x, km]) => areaLink(x, `1時間 ${yen(x.stats.hour.median)}・約${km < 10 ? km : Math.round(km)}km`)).join('')}</div><p class="tf-note" style="margin-top:16px"><a class="tf-text-link" href="${prefPath(pref)}">${esc(a.pref)}の市区町村別 料金相場</a>　<a class="tf-text-link" href="${BASE_PATH}">全国のコインパーキング相場</a></p><p class="tf-note">距離は、それぞれのエリアで駐車場が集まる中心どうしの直線距離です。</p>`);
}

// ---- Pages -----------------------------------------------------------------------------------

const baseCrumbs = [['ホーム', '/'], ['車旅', '/travel/'], ['駐車場の料金相場', BASE_PATH]];

function areaPage(a) {
  const pref = prefByCode.get(a.prefCode);
  const name = displayName(a);
  const path = areaPath(a);
  const s = a.stats;
  const { offices, stations } = placesOf(a);
  const title = `${name}の駐車場 料金相場｜1時間${yen(s.hour.median)}・24時間${yen(s.day.median)}が目安`;
  const spots = [stations[0], offices[0]].filter(Boolean).map((p) => `${placeLabel(p)}の近くは1時間${yen(p.hour)}`).join('、');
  const description = `${name}のコインパーキングは1時間${yen(s.hour.median)}、24時間${yen(s.day.median)}、夜18時〜翌8時は${yen(s.night.median)}が中央値（${num(s.hour.n)}件）。${spots ? `${spots}。` : ''}安く停める選び方も紹介。`;
  const crumbs = [...baseCrumbs, [a.pref, prefPath(pref)], [name, path]];
  const faqItems = faq(a);
  const total = s.hourHistogram.reduce((x, y) => x + y, 0);
  const under300 = Math.round(((s.hourHistogram[0] + s.hourHistogram[1]) / total) * 100);

  const body = `<div class="tf-container">${breadcrumbHtml(crumbs)}
<div class="tf-page-heading"><span class="tf-kicker">PARKING FEES · ${esc(a.pref)}</span><h1>${esc(name)}の駐車場 料金相場<br/><span class="tf-accent pa-h1-sub"><span>1時間${yen(s.hour.median)}・</span><span>24時間${yen(s.day.median)}が目安</span></span></h1><p class="tf-lead">${esc(name)}のコインパーキングは、平日の昼に1時間停めて${yen(s.hour.median)}、24時間停めて${yen(s.day.median)}、夜18時から翌朝8時までなら${yen(s.night.median)}が真ん中の水準です。${s.day.median >= s.day.p25 * 2.5 ? `24時間は最大料金の有無で差が大きく、安い方の4分の1は${yen(s.day.p25)}以下に収まります。` : ''}${esc(rankText(a))}</p>${datesLine}</div>
${statTiles(s)}
</div>
${placesSection(a)}
${walkSection(a)}
${section('PRICE RANGE', '1時間の料金は、どの価格帯が多い？', `<div class="pa-two">${histogram(s)}<div class="tf-answer"><strong>${under300}%が1時間300円以下</strong>平日の12時台に1時間停めた場合の料金を、5つの価格帯に分けた割合です（${num(total)}件）。</div></div>`, 'white')}
${section('HOW TO SAVE', `${esc(name)}で安く停めるには`, tips(a, pref))}
${section('COMPARE', `${esc(a.pref)}・全国と比べると`, `<p class="pa-intro">1時間の中央値は、${esc(a.pref)}全体（${yen(pref.stats.hour.median)}）と比べて${compareText(s.hour.median, pref.stats.hour.median)}、全国（${yen(national.hour.median)}）と比べて${compareText(s.hour.median, national.hour.median)}です。</p>${comparisonTable([[name, s], [`${a.pref}全体`, pref.stats], ['全国', national]])}`, 'white')}
${nearbySection(a)}
<section class="tf-section white"><div class="tf-container">${appBlock(name)}</div></section>
${section('WHAT YOU WILL FIND', `${esc(name)}で収録している駐車場・施設`, `${mixList(s)}<p class="tf-note" style="margin-top:14px">車旅コンシェルジュの収録件数です。すべての駐車場・施設を網羅しているわけではありません。</p>`)}
${section('QUESTIONS', 'よくあるご質問', faqHtml(faqItems), 'white')}
<section class="tf-section"><div class="tf-container">${sourceNote}</div></section>`;

  return page({ path, title, description, body, crumbs, extra: [faqSchema(faqItems)] });
}

const uniquePlaces = (list) => {
  const seen = new Set();
  return list.flatMap((a) => placesOf(a).stations.map((s) => ({ ...s, area: a }))).filter((s) => {
    const key = `${s.name}:${s.n}:${s.hour}:${s.day}:${s.night}`; // a border station listed for two areas
    return seen.has(key) ? false : seen.add(key);
  });
};
const placeRows = (list) => list.map((s) => [`${esc(placeLabel(s))}<small class="pa-sub"><a href="${areaPath(s.area)}">${esc(displayName(s.area))}</a></small>`, yen(s.hour), yen(s.day), yen(s.night)]);
const PLACE_HEAD = ['駅', '1時間', '24時間', NIGHT_HEAD];

function prefPage(p) {
  const path = prefPath(p);
  const list = areas.filter((a) => a.prefCode === p.prefCode).sort(byHour);
  const s = p.stats;
  const low = list[0];
  const high = list[list.length - 1];
  const many = list.length > 1;
  const title = `${p.name}の駐車場 料金相場｜1時間${yen(s.hour.median)}・24時間${yen(s.day.median)}${many ? `、${list.length}市区を比較` : 'が目安'}`;
  const hourOf = (a) => a.stats.hour.median;
  const range = low.stats.hour.median !== high.stats.hour.median ? `いちばん安いのは${extreme(list, hourOf, displayName, Math.min)}、高いのは${extreme(list, hourOf, displayName, Math.max)}。` : many ? `掲載している${list.length}エリアは、どこも1時間${yen(hourOf(low))}です。` : `市区町村別では${displayName(low)}（1時間${yen(low.stats.hour.median)}）を掲載。`;
  const description = `${p.name}のコインパーキングは1時間${yen(s.hour.median)}、24時間${yen(s.day.median)}、夜18時〜翌8時は${yen(s.night.median)}が中央値（${num(s.hour.n)}件）。${range}${many ? '市区別・駅別に比べられます。' : '駅の近くの相場もわかります。'}`;
  const crumbs = [...baseCrumbs, [p.name, path]];
  const areaTable = table(['エリア', `1時間（${esc(p.name)}比）`, '24時間', NIGHT_HEAD, '件数'],
    list.map((a) => [`<a href="${areaPath(a)}">${esc(displayName(a))}</a>`, `${yen(a.stats.hour.median)}${compare(a.stats.hour.median, s.hour.median)}`, yen(a.stats.day.median), yen(a.stats.night.median), `${num(a.stats.hour.n)}件`]), 'pa-places');
  const places = uniquePlaces(list).sort(cheapFirst);
  const top = Math.min(10, Math.floor(places.length / 2));
  const placeBlock = places.length < 4 ? '' : section('BY STATION', `${esc(p.name)}で安い駅・高い駅はどこ？`,
    `<p class="pa-intro">${esc(`駅から直線500m以内のコインパーキングの中央値です。${places.length}か所のうち、1時間が安いのは${extreme(places, (x) => x.hour, placeLabel, Math.min)}、高いのは${extreme(places, (x) => x.hour, placeLabel, Math.max)}でした。`)}</p><div class="pa-two even"><div><h3>1時間が安い駅</h3>${table(PLACE_HEAD, placeRows(places.slice(0, top)), 'pa-places')}</div><div><h3>1時間が高い駅</h3>${table(PLACE_HEAD, placeRows(places.slice(-top).reverse()), 'pa-places')}</div></div><p class="tf-note">このページに載せた市区町村の駅・電停のうち、10件以上の駐車場がある場所が対象です。1時間が同じ金額のときは、24時間の金額で並べています。</p>`);
  const prefRank = [...prefectures].sort((x, y) => x.stats.hour.median - y.stats.hour.median);
  const cheaper = prefRank.filter((x) => x.stats.hour.median < s.hour.median).length;
  const same = prefRank.filter((x) => x.stats.hour.median === s.hour.median).length - 1;
  const faqItems = [
    [`${p.name}の駐車場は1時間いくらですか？`, `平日昼の1時間は${yen(s.hour.median)}が目安です。収録した${num(s.hour.n)}件の中央値で、安い方の4分の1は${yen(s.hour.p25)}以下でした。`],
    [`${p.name}で24時間停めるといくらですか？`, `平日10時から24時間停めた場合の中央値は${yen(s.day.median)}、夜18時〜翌8時だけなら${yen(s.night.median)}です。最大料金の設定がある駐車場は約${Math.round(s.maxShare)}%でした。`],
    ...(many ? [[`${p.name}で駐車場が安いのはどこですか？`, `掲載している${list.length}エリアでは、1時間の中央値がいちばん安いのは${extreme(list, hourOf, displayName, Math.min)}でした。24時間でいちばん安いのは${extreme(list, (a) => a.stats.day.median, displayName, Math.min)}です。`]] : []),
  ];
  const body = `<div class="tf-container">${breadcrumbHtml(crumbs)}
<div class="tf-page-heading"><span class="tf-kicker">PARKING FEES · ${esc(p.name)}</span><h1>${esc(p.name)}の駐車場 料金相場<br/><span class="tf-accent pa-h1-sub"><span>1時間${yen(s.hour.median)}・</span><span>24時間${yen(s.day.median)}が目安</span></span></h1><p class="tf-lead">${esc(p.name)}のコインパーキング${num(s.hour.n)}件では、平日の昼に1時間停めて${yen(s.hour.median)}、24時間停めて${yen(s.day.median)}が真ん中の水準です。${esc(range)}</p>${datesLine}</div>
${statTiles(s)}
</div>
${section('BY AREA', many ? `${esc(p.name)}の市区町村別 料金相場` : `${esc(p.name)}で掲載しているエリア`, `${many ? '<p class="pa-intro">1時間の中央値が安い順です。エリア名を選ぶと、駅や役所の近くの相場も見られます。</p>' : ''}${areaTable}<p class="tf-note">収録件数が${data.definitions.thresholds.minCoinParking}件以上のエリアを掲載しています。金額は中央値（平日の参考値）。</p>`, 'white')}
${placeBlock}
${section('COMPARE', '全国と比べると', `<p class="pa-intro">${esc(`掲載している${prefectures.length}都道府県のうち、1時間の中央値が${p.name}より安いのは${cheaper}、${same ? `同じ金額が${same}、` : ''}高いのは${prefectures.length - cheaper - same - 1}都道府県です。`)}</p>${comparisonTable([[p.name, s], ['全国', national]])}<p class="tf-note"><a class="tf-text-link" href="${BASE_PATH}">47都道府県のうち${prefectures.length}都道府県の相場を比べる</a></p>`, 'white')}
<section class="tf-section"><div class="tf-container">${appBlock(p.name)}</div></section>
${section('WHAT YOU WILL FIND', `${esc(p.name)}で収録している駐車場・施設`, mixList(s), 'white')}
${section('QUESTIONS', 'よくあるご質問', faqHtml(faqItems))}
<section class="tf-section white"><div class="tf-container">${sourceNote}</div></section>`;
  return page({ path, title, description, body, crumbs, extra: [faqSchema(faqItems)] });
}

function indexPage() {
  const path = BASE_PATH;
  const title = `コインパーキングの料金相場【全国】1時間${yen(national.hour.median)}・24時間${yen(national.day.median)}`;
  const description = `コインパーキングの駐車料金は、全国の中央値で1時間${yen(national.hour.median)}、24時間${yen(national.day.median)}、夜18時〜翌8時${yen(national.night.median)}。約${Math.floor(national.day.n / 10000)}万件を集計し、${prefectures.length}都道府県・${areas.length}市区町村の相場と、高い・安いエリアを比べられます。`;
  const crumbs = baseCrumbs;
  const n = national;
  const sorted = [...areas].sort(byHour);
  const TOP = 15;
  const areaRows = (list) => list.map((a, i) => [`<span class="pa-rank">${i + 1}</span><a href="${areaPath(a)}">${esc(displayName(a))}</a><small class="pa-sub">${esc(a.pref)}</small>`, yen(a.stats.hour.median), yen(a.stats.day.median)]);
  const cheap = sorted.slice(0, TOP);
  const dear = sorted.slice(-TOP).reverse();
  const stations = uniquePlaces(areas).sort((x, y) => cheapFirst(y, x)).slice(0, TOP);
  const directory = prefectures.map((p) => {
    const list = areas.filter((a) => a.prefCode === p.prefCode);
    return `<div><h3><a href="${prefPath(p)}">${esc(p.name)}</a></h3><p>${list.map((a) => `<a href="${areaPath(a)}">${esc(displayName(a))}</a>`).join('')}</p></div>`;
  }).join('');
  const faqItems = [
    ['コインパーキングの相場は1時間いくらですか？', `全国の中央値は、平日の昼で1時間${yen(n.hour.median)}です。${num(n.hour.n)}件のうち、安い方の4分の1は${yen(n.hour.p25)}以下、高い方の4分の1は${yen(n.hour.p75)}以上でした。`],
    ['コインパーキングに24時間停めるといくらですか？', `平日10時から24時間停めた場合の中央値は${yen(n.day.median)}です。安い方の4分の1は${yen(n.day.p25)}以下、高い方の4分の1は${yen(n.day.p75)}以上と、1時間より差が大きくなります。`],
    ['一晩停めるといくらですか？', `平日の18時から翌朝8時までの中央値は${yen(n.night.median)}、安い方の4分の1は${yen(n.night.p25)}以下です。`],
    ['最大料金のある駐車場はどのくらいありますか？', `収録しているコインパーキングの約${Math.round(n.maxShare)}%に、最大料金（上限）の設定があります。「入庫後24時間」「当日24時まで」「1回限り」など条件が違うので、看板で確かめてください。`],
    ['駐車料金が高いのはどこですか？', `掲載している${areas.length}エリアで1時間の中央値がいちばん高いのは${extreme(areas, (a) => a.stats.hour.median, displayName, Math.max)}、次が${extreme(areas.filter((a) => a.stats.hour.median < dear[0].stats.hour.median), (a) => a.stats.hour.median, displayName, Math.max)}でした。`],
  ];
  const dataset = {
    '@type': 'Dataset', '@id': `${DOMAIN}${path}#dataset`, name: '市区町村別コインパーキング料金相場',
    description: `全国のコインパーキング約${Math.floor(n.day.n / 10000)}万件の料金表から計算した、${prefectures.length}都道府県・${areas.length}市区町村の駐車料金の中央値。平日の1時間、24時間、夜18時〜翌8時の3つの条件を収録し、各エリアのページに表で掲載しています。`,
    url: `${DOMAIN}${path}`, inLanguage: 'ja', isAccessibleForFree: true, dateModified: PAGE_UPDATED,
    // The app's terms, not an open licence: the fee data is partly third-party sourced.
    license: `${DOMAIN}/car-concierge-terms.html`,
    creator: { '@id': `${DOMAIN}/#organization` }, spatialCoverage: { '@type': 'Place', name: '日本' },
    measurementTechnique: '収録した料金表をもとに、同じ入庫・出庫時刻の料金を計算し、エリアごとに中央値を算出',
    variableMeasured: ['1時間の駐車料金の中央値（円）', '24時間の駐車料金の中央値（円）', '夜18時〜翌8時の駐車料金の中央値（円）'],
  };
  const body = `<div class="tf-container">${breadcrumbHtml(crumbs)}
<div class="tf-page-heading"><span class="tf-kicker">PARKING FEES IN JAPAN</span><h1>コインパーキングの料金相場<br/><span class="tf-accent pa-h1-sub">全国の中央値は1時間${yen(n.hour.median)}</span></h1><p class="tf-lead">コインパーキングの駐車料金は、全国の中央値で1時間${yen(n.hour.median)}、24時間${yen(n.day.median)}、夜18時から翌朝8時までで${yen(n.night.median)}です。車旅コンシェルジュに収録した約${Math.floor(n.day.n / 10000)}万件の料金表から、平日に停めた場合の金額を計算しました。</p>${datesLine}</div>
${statTiles({ ...n, nightMaxCount: null })}
</div>
${section('AT A GLANCE', '1時間・24時間・一晩で、いくらかかる？', `${table(['平日に停めると', '安い方<wbr>25%', '中央値', '高い方<wbr>25%', '件数'], [['1時間', n.hour], ['24時間', n.day], ['夜18時〜翌8時', n.night]].map(([l, v]) => [l, `${yen(v.p25)}以下`, `<b>${yen(v.median)}</b>`, `${yen(v.p75)}以上`, `${num(v.n)}件`]), 'pa-places')}<p class="tf-note">1時間では高い方と安い方の差が${yen(n.hour.p75 - n.hour.p25)}ですが、24時間では${yen(n.day.p75 - n.day.p25)}に広がります。長く停めるほど、最大料金のある駐車場を選ぶ効果が大きくなります。</p>`, 'white')}
${section('BY PREFECTURE', '都道府県別の駐車料金を比べる', `<p class="pa-intro">1時間の中央値がいちばん高いのは${esc(extreme(prefectures, (p) => p.stats.hour.median, (p) => p.name, Math.max))}、いちばん安いのは${esc(extreme(prefectures, (p) => p.stats.hour.median, (p) => p.name, Math.min).replace('か所の', '県の'))}です。</p>${table(['都道府県', '1時間', '24時間', NIGHT_HEAD, '最大料金あり', '件数'], prefectures.map((p) => [`<a href="${prefPath(p)}">${esc(p.name)}</a>`, `${yen(p.stats.hour.median)}${compare(p.stats.hour.median, n.hour.median)}`, yen(p.stats.day.median), yen(p.stats.night.median), pctText(p.stats.maxShare), `${num(p.stats.hour.n)}件`]), 'pa-places pa-prefs')}<p class="tf-note">中央値。収録${data.definitions.thresholds.minCoinParking}件以上の市区町村がある${prefectures.length}都道府県を掲載。「高め・低め」は全国の1時間${yen(n.hour.median)}と12%以上の差がある都道府県につけています。</p>`)}
${section('RANKING', '駐車料金が高い街・安い街', `<div class="pa-two even"><div><h3>1時間が高いエリア</h3>${table(['エリア', '1時間', '24時間'], areaRows(dear), 'pa-places')}</div><div><h3>1時間が安いエリア</h3>${table(['エリア', '1時間', '24時間'], areaRows(cheap), 'pa-places')}</div></div><p class="tf-note">掲載${areas.length}エリアの中央値。1時間が同じ金額のときは、24時間の金額で順番をつけています。</p>`, 'white')}
${section('BY STATION', '1時間の料金が高い駅は？', `<p class="pa-intro">${esc(`駅から直線500m以内にあるコインパーキングの中央値では、${placeLabel(stations[0])}の1時間${yen(stations[0].hour)}がいちばん高い結果でした。近くの駅どうしは、同じ駐車場を重ねて数えています。`)}</p>${table(PLACE_HEAD, placeRows(stations), 'pa-places')}`)}
${section('FIND YOUR AREA', '市区町村から探す', `<div class="pa-directory">${directory}</div>`, 'white')}
<section class="tf-section"><div class="tf-container">${appBlock('目的地の近く')}</div></section>
${section('QUESTIONS', 'よくあるご質問', faqHtml(faqItems), 'white')}
<section class="tf-section"><div class="tf-container">${sourceNote}</div></section>`;
  return page({ path, title, description, body, crumbs, extra: [faqSchema(faqItems), dataset] });
}

// A page whose figures were withdrawn: the URL stays, the wrong numbers go.
function withdrawnPage(path, name, crumbs) {
  const title = `${name}の駐車場 料金相場は、データを確認しています`;
  const description = `${name}の駐車場の料金相場は、元にした位置情報に誤りが見つかったため掲載を止めています。全国と、ほかの市区町村の料金相場はご覧いただけます。`;
  const near = ['37201', '28110', '27102', '38201', '39201', '30201'].map((c) => areaByCode.get(c)).filter(Boolean);
  const body = `<div class="tf-container">${breadcrumbHtml(crumbs)}
<div class="tf-page-heading"><span class="tf-kicker">CORRECTION</span><h1>${esc(name)}の料金相場は、<br/><span class="tf-accent">掲載を止めています</span></h1><p class="tf-lead">このページに載せていた金額は、駐車場の位置情報に誤りがあり、ほかの市や県の駐車場が混ざっていました。${dateJa(PAGE_UPDATED)}に取り下げ、位置を確かめられるまで掲載しません。ご覧になった方にはご迷惑をおかけしました。</p><p class="pa-dates">ページの更新日 <time datetime="${PAGE_UPDATED}">${dateJa(PAGE_UPDATED)}</time></p></div></div>
${section('OTHER AREAS', '四国・関西で掲載しているエリア', `<div class="pa-links">${near.map((a) => areaLink(a, `1時間 ${yen(a.stats.hour.median)}`)).join('')}</div><p class="tf-note" style="margin-top:16px"><a class="tf-text-link" href="${BASE_PATH}">全国のコインパーキング相場</a></p>`, 'white')}`;
  return page({ path, title, description, robots: 'noindex, follow', body, crumbs });
}

function main() {
  const check = process.argv.includes('--check');
  const pages = [[BASE_PATH, indexPage()]];
  for (const p of prefectures) pages.push([prefPath(p), prefPage(p)]);
  for (const a of areas) pages.push([areaPath(a), areaPage(a)]);
  for (const p of data.prefectures.filter((x) => WITHDRAWN_PREFS.has(x.prefCode)))
    pages.push([prefPath(p), withdrawnPage(prefPath(p), p.name, [...baseCrumbs, [p.name, prefPath(p)]])]);
  for (const a of data.areas.filter((x) => WITHDRAWN_AREAS.has(x.code)))
    pages.push([areaPath(a), withdrawnPage(areaPath(a), a.name, [...baseCrumbs, [a.pref, `${BASE_PATH}${a.prefSlug}/`], [a.name, areaPath(a)]])]);

  let changed = 0;
  for (const [path, html] of pages) {
    const file = join(ROOT, relOf(path));
    if (existsSync(file) && readFileSync(file, 'utf8') === html) continue;
    changed++;
    if (check) continue;
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, html);
  }
  console.log(`${pages.length} pages (${areas.length} areas, ${prefectures.length} prefectures, 1 index, ${pages.length - areas.length - prefectures.length - 1} withdrawn), ${changed} ${check ? 'would change' : 'written'}`);
  if (check && changed) process.exit(1);
}

main();
