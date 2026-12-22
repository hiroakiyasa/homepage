#!/usr/bin/env node
// Aggregate parking fees around stations and city/ward offices → data/parking-areas/landmarks.json
//
// Only medians over 10+ parking lots are written. Individual names, rates and positions stay in
// the git-ignored .cache/ directory.
//
// Inputs (.cache/parking-areas/):
//   spot-fees.json, spot-points.json   from compute-fees.mjs (read-only)
//   municipalities.json                same file export-stats.mjs uses (N03-21, simplified)
//   ksj/N02-24_Station.geojson         国土数値情報 鉄道データ 2024年 (CC BY 4.0)
//     https://nlftp.mlit.go.jp/ksj/gml/data/N02/N02-24/N02-24_GML.zip
//   ksj/P05-22_*.geojson               国土数値情報 市町村役場等及び公的集会施設 2022年 (CC BY 4.0)
//     https://nlftp.mlit.go.jp/ksj/gml/data/P05/P05-22/P05-22_GML.zip
//   Do NOT use P34 (市町村役場等): its terms are non-commercial.
//
// Usage: node scripts/parking-areas/build-landmarks.mjs --date YYYY-MM-DD   (date of compute-fees)

import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const CACHE = join(ROOT, '.cache', 'parking-areas');
const OUT = join(ROOT, 'data', 'parking-areas', 'landmarks.json');
const RADIUS_M = 500;
const MIN_LOTS = 10;
const BORDER_M = 150; // a station this close to the border is listed for both areas
const STACK_LIMIT = 5; // this many lots on one point means a fallback position, not a real one
const NEAREST_LIMIT = 12;
const MAX_HOUR = 5000; // same rule as export-stats.mjs

// Lots filed under these areas have no usable position (see WITHDRAWN in build-pages.mjs).
const UNLOCATED_AREAS = new Set(['36341']);

// Offices whose P05 (April 2022) position did not match the present building within 150 m when
// checked on 2026-12-23 against the address and OpenStreetMap (moved since, or misplaced).
const EXCLUDED_OFFICES = new Set([
  '札幌市白石区役所', 'さいたま市大宮区役所', '中野区役所', '国分寺市役所', '相模原市緑区役所',
  '新潟市中央区役所', '岐阜市役所', '名古屋市西区役所', '名古屋市中村区役所', '大津市役所', '熊本市中央区役所',
]);

const read = (...p) => JSON.parse(readFileSync(join(CACHE, ...p), 'utf8'));
const dateArg = process.argv.indexOf('--date');
const generatedAt = dateArg > -1 ? process.argv[dateArg + 1] : '';
if (!/^\d{4}-\d{2}-\d{2}$/.test(generatedAt)) throw new Error('--date YYYY-MM-DD is required');

const { areas } = JSON.parse(readFileSync(join(ROOT, 'data', 'parking-areas', 'areas.json'), 'utf8'));
const areaByCode = new Map(areas.map((a) => [a.code, a]));

// ---- Geometry ----
const M = 111320;
const dist = (aLat, aLng, bLat, bLng) =>
  Math.hypot((aLat - bLat) * M, (aLng - bLng) * M * Math.cos(((aLat + bLat) / 2) * (Math.PI / 180)));

const inRing = (ring, x, y) => {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
};
const cell = (lat, lng) => `${Math.floor(lat * 100)}:${Math.floor(lng * 100)}`;
const polygonGrid = new Map();
for (const f of read('municipalities.json').features) {
  const code = f.properties.N03_007;
  if (!code || !f.geometry || !areaByCode.has(code)) continue;
  for (const poly of f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates) {
    const xs = poly[0].map((c) => c[0]);
    const ys = poly[0].map((c) => c[1]);
    const entry = { code, poly };
    for (let y = Math.floor(Math.min(...ys) * 100); y <= Math.floor(Math.max(...ys) * 100); y++)
      for (let x = Math.floor(Math.min(...xs) * 100); x <= Math.floor(Math.max(...xs) * 100); x++) {
        const k = `${y}:${x}`;
        if (!polygonGrid.has(k)) polygonGrid.set(k, []);
        polygonGrid.get(k).push(entry);
      }
  }
}
const locate = (lat, lng) =>
  polygonGrid.get(cell(lat, lng))?.find(({ poly }) => inRing(poly[0], lng, lat) && !poly.slice(1).some((h) => inRing(h, lng, lat)))?.code ?? null;

function index(items) {
  const grid = new Map();
  for (const it of items) {
    const k = cell(it.lat, it.lng);
    if (!grid.has(k)) grid.set(k, []);
    grid.get(k).push(it);
  }
  return (lat, lng, reach) => {
    const out = [];
    const cy = Math.floor(lat * 100);
    const cx = Math.floor(lng * 100);
    const r = Math.ceil(reach / 850); // 0.01 degree of longitude is over 850 m south of 40N
    for (let y = cy - r; y <= cy + r; y++)
      for (let x = cx - r; x <= cx + r; x++)
        for (const it of grid.get(`${y}:${x}`) ?? []) {
          const d = dist(lat, lng, it.lat, it.lng);
          if (d <= reach) out.push([it, d]);
        }
    return out;
  };
}

// ---- Statistics (same rounding as export-stats.mjs) ----
const quantile = (v, q) => {
  const pos = (v.length - 1) * q;
  const lo = Math.floor(pos);
  return v[lo] + (v[Math.ceil(pos)] - v[lo]) * (pos - lo);
};
const round10 = (v) => Math.round(v / 10) * 10;
function summarize(lots) {
  const pick = (i) => lots.map((l) => l.fee[i]).filter((v) => Number.isFinite(v) && v > 0).sort((a, b) => a - b);
  const [hour, day, night] = [0, 1, 2].map(pick);
  if (Math.min(hour.length, day.length, night.length) < MIN_LOTS) return null;
  return { n: hour.length, hour: round10(quantile(hour, 0.5)), hourP25: round10(quantile(hour, 0.25)), day: round10(quantile(day, 0.5)), night: round10(quantile(night, 0.5)) };
}

// ---- Lots ----
const fees = read('spot-fees.json');
const allLots = Object.entries(read('spot-points.json'))
  .filter(([id, p]) => !id.startsWith('range:') && Number.isFinite(p[0]) && Number.isFinite(p[1]))
  .filter(([id]) => !(fees[id][0] > MAX_HOUR))
  .map(([id, [lat, lng]]) => ({ lat, lng, fee: fees[id], code: locate(lat, lng) }));
const stackKey = (l) => `${l.lat.toFixed(4)}:${l.lng.toFixed(4)}`;
const stacks = new Map();
for (const l of allLots) stacks.set(stackKey(l), (stacks.get(stackKey(l)) ?? 0) + 1);
const lots = allLots.filter((l) => stacks.get(stackKey(l)) < STACK_LIMIT);
const lotsNear = index(lots);

// areas.json must describe the same data, otherwise the two sets of figures would disagree.
for (const a of areas) {
  const own = allLots.filter((l) => l.code === a.code);
  [['hour', 0], ['day', 1], ['night', 2]].forEach(([key, i]) => {
    const v = own.map((l) => l.fee[i]).filter((x) => Number.isFinite(x) && x > 0).sort((x, y) => x - y);
    const s = a.stats[key];
    if (v.length !== s.n || round10(quantile(v, 0.5)) !== s.median || round10(quantile(v, 0.25)) !== s.p25)
      throw new Error(`${a.name} ${key}: areas.json is out of date; run export-stats.mjs first`);
  });
}

// ---- Stations: one entry per interchange group and name, platforms averaged ----
const TRAM_OPERATORS = new Set([
  '札幌市', '函館市', '東京都', '豊橋鉄道', '富山地方鉄道', '万葉線', '福井鉄道', '阪堺電気軌道', '岡山電気軌道', '広島電鉄',
  'とさでん交通', '伊予鉄道', '長崎電気軌道', '熊本市', '鹿児島市', '宇都宮ライトレール', '一般財団法人札幌市交通事業振興公社',
]);
const OPERATOR_LABELS = {
  首都圏新都市鉄道: 'つくばエクスプレス', 大阪市高速電気軌道: 'Osaka Metro', 横浜市: '市営地下鉄', 名古屋市: '市営地下鉄', 京都市: '市営地下鉄',
  東京都: '都営地下鉄', 東京地下鉄: '東京メトロ', 阪急電鉄: '阪急', 阪神電気鉄道: '阪神', 南海電気鉄道: '南海', 京阪電気鉄道: '京阪',
  近畿日本鉄道: '近鉄', 名古屋鉄道: '名鉄', 京浜急行電鉄: '京急', JR東海交通事業: '城北線',
};
// "5号線(千日前線)" → "千日前線", "4号線丸ノ内線" → "丸ノ内線"
const lineName = (v) => v.match(/^\d+号線[((](.+)[))]$/)?.[1] ?? v.replace(/^\d+号線(?=.)/, '');
const groups = new Map();
for (const { properties: p, geometry: g } of read('ksj', 'N02-24_Station.geojson').features) {
  if (p.N02_001 === '13') continue; // funicular railways
  const mid = g.coordinates[Math.floor(g.coordinates.length / 2)];
  const first = g.coordinates[0];
  const last = g.coordinates[g.coordinates.length - 1];
  const point = g.coordinates.length === 2 ? [(first[0] + last[0]) / 2, (first[1] + last[1]) / 2] : mid;
  const key = `${p.N02_005g}:${p.N02_005}`;
  if (!groups.has(key)) groups.set(key, { name: p.N02_005, lines: new Set(), operators: new Set(), tram: true, pts: [] });
  const group = groups.get(key);
  group.lines.add(lineName(p.N02_003));
  group.operators.add(/旅客鉄道$/.test(p.N02_004) ? 'JR' : OPERATOR_LABELS[p.N02_004] ?? p.N02_004);
  group.tram &&= p.N02_001 === '21' && TRAM_OPERATORS.has(p.N02_004);
  group.pts.push(point);
}
const mean = (v) => v.reduce((a, b) => a + b, 0) / v.length;
const linesAt = new Map(); // interchange group → lines, to list the main stations first
for (const [key, s] of groups) {
  const g = key.split(':')[0];
  if (!linesAt.has(g)) linesAt.set(g, new Set());
  for (const l of s.lines) linesAt.get(g).add(l);
}
const stations = [...groups.entries()].map(([key, s]) => ({ hub: linesAt.get(key.split(':')[0]).size, name: s.name + (s.tram ? '電停' : '駅'), lines: [...s.lines].sort(), operators: [...s.operators].sort(), lng: mean(s.pts.map((p) => p[0])), lat: mean(s.pts.map((p) => p[1])) }));
const stationsNear = index(stations);

// ---- Offices ----
const offices = [];
for (const file of readdirSync(join(CACHE, 'ksj')).filter((f) => /^P05-22_\d+\.geojson$/.test(f)).sort())
  for (const { properties: p, geometry: g } of read('ksj', file).features) {
    const area = areaByCode.get(p.P05_001);
    if (String(p.P05_002) !== '1' || !area || UNLOCATED_AREAS.has(area.code) || EXCLUDED_OFFICES.has(p.P05_003)) continue;
    if (!/[市区]役所$/.test(p.P05_003)) continue; // village offices that sit inside Kagoshima city
    offices.push({ code: area.code, name: p.P05_003.replace(/^.+市(?=.+区役所$)/, ''), lng: g.coordinates[0], lat: g.coordinates[1] });
  }

// ---- Per area ----
const around = (p) => summarize(lotsNear(p.lat, p.lng, RADIUS_M).map(([l]) => l));
const ring = [[0, 0], ...Array.from({ length: 8 }, (_, i) => [Math.sin((i * Math.PI) / 4), Math.cos((i * Math.PI) / 4)])];
const out = Object.fromEntries(areas.filter((a) => !UNLOCATED_AREAS.has(a.code)).map((a) => [a.code, { offices: [], stations: [], walk: [], nearest: [] }]));

for (const o of offices) {
  const list = out[o.code].offices;
  const same = list.find((x) => dist(x.lat, x.lng, o.lat, o.lng) < 100);
  if (same) { same.name = [same.name, o.name].sort((a, b) => /市役所$/.test(b) - /市役所$/.test(a)).join('・'); continue; }
  const s = around(o);
  if (s) list.push({ name: o.name, lat: o.lat, lng: o.lng, ...s });
}
for (const st of stations) {
  const codes = new Set(ring.map(([y, x]) => locate(st.lat + (y * BORDER_M) / M, st.lng + (x * BORDER_M) / (M * Math.cos((st.lat * Math.PI) / 180)))).filter((c) => out[c]));
  if (!codes.size) continue;
  const s = around(st);
  if (s) for (const c of codes) out[c].stations.push({ name: st.name, hub: st.hub, lines: st.lines, operators: st.operators, ...s });
}

// How fees change with the straight-line distance from the nearest station.
const BANDS = [['300m以内', 0, 300], ['300〜600m', 300, 600], ['600m超', 600, Infinity]];
const byArea = new Map();
for (const l of lots) if (out[l.code]) (byArea.get(l.code) ?? byArea.set(l.code, []).get(l.code)).push(l);
const centers = [];
for (const [code, own] of byArea) {
  for (const l of own) l.toStation = Math.min(Infinity, ...stationsNear(l.lat, l.lng, 2000).map(([, d]) => d));
  out[code].walk = BANDS.map(([label, lo, hi]) => [label, summarize(own.filter((l) => l.toStation > lo && l.toStation <= hi || (lo === 0 && l.toStation === 0)))])
    .filter(([, s]) => s).map(([label, s]) => ({ label, ...s }));
  const mid = (k) => quantile(own.map((l) => l[k]).sort((a, b) => a - b), 0.5);
  centers.push({ code, lat: mid('lat'), lng: mid('lng') });
}
for (const c of centers)
  out[c.code].nearest = centers.filter((x) => x.code !== c.code).map((x) => [x.code, Math.round(dist(c.lat, c.lng, x.lat, x.lng) / 100) / 10])
    .sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0])).slice(0, NEAREST_LIMIT);

for (const v of Object.values(out)) {
  v.offices = v.offices.map(({ lat, lng, ...o }) => o);
  // Two separate stations with one name (e.g. 芦屋) are told apart by operator, or by line when
  // the operators overlap (e.g. 東京).
  v.stations = v.stations.map(({ lines, operators, ...s }, _, all) => {
    const twins = all.filter((x) => x.name === s.name && x.lines !== lines);
    if (!twins.length) return s;
    const shared = twins.some((t) => t.operators.some((o) => operators.includes(o)));
    const names = shared ? lines : operators;
    return { ...s, line: names.slice(0, 2).join('・') + (names.length > 2 ? 'ほか' : '') };
  })
    .sort((a, b) => b.hub - a.hub || b.n - a.n || a.name.localeCompare(b.name, 'ja'));
}

writeFileSync(OUT, `${JSON.stringify({ generatedAt, radiusM: RADIUS_M, minLots: MIN_LOTS, areas: out })}\n`);
const vals = Object.values(out);
console.log(`areas ${vals.length}, offices ${vals.reduce((n, v) => n + v.offices.length, 0)}, stations ${vals.reduce((n, v) => n + v.stations.length, 0)}, areas without any place ${vals.filter((v) => !v.offices.length && !v.stations.length).length}`);
console.log(`lots ${allLots.length}, dropped as stacked ${allLots.length - lots.length}`);
