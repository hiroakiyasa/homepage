#!/usr/bin/env node
/**
 * One row of real logo links to TrailFusion AI's five official profiles, in the
 * footer of every browsable HTML page (Japanese wording on Japanese pages, English
 * elsewhere). The Japanese home page adds its own larger "follow" section.
 *
 *   node scripts/add-social-links.mjs --write | --check
 *
 * Like add-visitor-counters.mjs, immediate redirects and 404 aren't content pages.
 */
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SKIP_DIRS = new Set(['.git', 'node_modules', 'archive', 'output', 'dist', 'build', '.cache', '.venv', 'reports']);
export const SOCIALS = Object.freeze([
  ['Instagram', 'instagram', 'https://www.instagram.com/trailfusionai/'],
  ['TikTok', 'tiktok', 'https://www.tiktok.com/@trailfusionai'],
  ['X', 'x', 'https://x.com/trailfusionai'],
  ['Threads', 'threads', 'https://www.threads.com/@shevchenkofun'],
  ['YouTube', 'youtube', 'https://www.youtube.com/@VAN_OASIS'],
]);
const CSS = '<link rel="stylesheet" href="/assets/css/social-nav.css?v=20261220" data-tf-social-styles>';
const logo = id => `<svg aria-hidden="true" viewBox="0 0 24 24"><use href="/assets/icons/social.svg#${id}"/></svg>`;
const footer = ja => '<!-- tf-social-footer:start -->' +
  `<nav class="tf-social-footer" aria-label="${ja ? 'TrailFusion AIの公式SNS' : 'TrailFusion AI on social media'}">` +
  `<p class="tf-social-heading">${ja ? '<strong>フォローして、いっしょに冒険しよう。</strong>新しいアプリと、つくる毎日を届けます。' : '<strong>Follow the adventure.</strong> New apps and the story behind them.'}</p><span class="tf-social-row">` +
  SOCIALS.map(([label, id, href]) =>
    `<a class="tf-social-link" data-platform="${id}" href="${href}" target="_blank" rel="noopener noreferrer" aria-label="${ja ? `${label}の公式プロフィールを新しいタブで開く` : `Open our ${label} profile in a new tab`}">${logo(id)}<span>${label}</span></a>`).join('') +
  '</span></nav><!-- tf-social-footer:end -->';

export function shouldSkip(rel, source) {
  return rel === '404.html' || /<meta\b[^>]*http-equiv=["']?refresh\b/i.test(source);
}

export function installSocialLinks(source) {
  // Replace whatever an earlier version installed, then add the current row once.
  let out = source
    .replace(/<link\b[^>]*data-tf-social-styles[^>]*>/, CSS) // stay where a page generator expects it
    .replace(/<!-- tf-social-quick:start -->[\s\S]*?<!-- tf-social-quick:end -->/g, '')
    .replace(/<footer class="tf-social-standalone-footer"><!-- tf-social-footer:start -->[\s\S]*?<!-- tf-social-footer:end --><\/footer>/g, '')
    .replace(/<!-- tf-social-footer:start -->[\s\S]*?<!-- tf-social-footer:end -->/g, '');
  if (/data-tf-social-quick|class="tf-social-footer"/.test(out)) throw new Error('Partial or inconsistent social-link installation');
  if (!/<\/head\s*>/i.test(out) || !/<body\b/i.test(out) || !/<\/body\s*>/i.test(out)) {
    throw new Error('HTML must have head, body and closing body');
  }
  const row = footer(/<html\b[^>]*\blang=["']?ja/i.test(out));
  if (!out.includes(CSS)) out = out.replace(/<\/head\s*>/i, CSS + '</head>');
  const last = [...out.matchAll(/<\/footer\s*>/gi)].at(-1);
  return last ? out.slice(0, last.index) + row + out.slice(last.index)
    : out.replace(/<\/body\s*>/i, '<footer class="tf-social-standalone-footer">' + row + '</footer></body>');
}

function* htmlFiles(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (!SKIP_DIRS.has(entry.name)) yield* htmlFiles(join(dir, entry.name));
    } else if (entry.isFile() && entry.name.endsWith('.html')) {
      yield join(dir, entry.name);
    }
  }
}

function main() {
  const mode = process.argv[2];
  if (process.argv.length !== 3 || !['--check', '--write'].includes(mode)) {
    console.error('Usage: node scripts/add-social-links.mjs --check|--write');
    process.exit(2);
  }
  const write = mode === '--write';
  let covered = 0, skipped = 0, changed = 0;
  const missing = [];
  for (const path of htmlFiles(ROOT)) {
    const rel = relative(ROOT, path).replaceAll('\\', '/');
    const source = readFileSync(path, 'utf8');
    if (shouldSkip(rel, source)) { skipped++; continue; }
    covered++;
    let expected;
    try { expected = installSocialLinks(source); }
    catch (error) { throw new Error(`${rel}: ${error.message}`); }
    if (expected === source) continue;
    if (write) { writeFileSync(path, expected); changed++; }
    else missing.push(rel);
  }
  console.log(`Official social navigation: ${covered} content pages, ${skipped} skipped redirects/errors, ${write ? changed + ' updated' : missing.length + ' missing'}.`);
  if (!write && missing.length) {
    console.error(missing.slice(0, 25).join('\n'));
    process.exitCode = 1;
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
