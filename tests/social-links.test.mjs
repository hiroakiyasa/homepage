import test from 'node:test';
import assert from 'node:assert/strict';
import { installSocialLinks, shouldSkip, SOCIALS } from '../scripts/add-social-links.mjs';

const sample = (header = '<header class="br-header">Menu</header>',
                footer = '<footer class="br-footer">Contact</footer>') =>
  '<!doctype html><html lang="ja"><head><title>Sample</title></head>' +
  '<body>' + header + '<main>Content</main>' + footer + '</body></html>';

test('all five official logos are in the footer, once, and the old floating menu is gone', () => {
  const old = sample().replace('<main>', '<!-- tf-social-quick:start --><details data-tf-social-quick></details><!-- tf-social-quick:end --><main>');
  const actual = installSocialLinks(old);
  assert.doesNotMatch(actual, /tf-social-quick/);
  for (const [label, id, url] of SOCIALS) {
    assert.equal(actual.split(`href="${url}"`).length - 1, 1, label);
    assert.ok(actual.includes(`social.svg#${id}`), label);
  }
  assert.match(actual, /target="_blank" rel="noopener noreferrer"/);
  assert.ok(actual.indexOf('tf-social-footer:start') < actual.indexOf('</footer>'));
  assert.equal(installSocialLinks(actual), actual, 'injection must be idempotent');
});

test('pages without a footer still get the links, and wording follows the page language', () => {
  const actual = installSocialLinks(sample('', '').replace('lang="ja"', 'lang="fr"'));
  assert.match(actual, /<footer class="tf-social-standalone-footer"/);
  assert.match(actual, /Follow the adventure/);
  assert.equal(installSocialLinks(actual), actual);
  assert.match(installSocialLinks(sample()), /フォローして/);
});

test('a tampered or partial installation never survives', () => {
  const valid = installSocialLinks(sample());
  const tampered = valid.replace('https://www.tiktok.com/@trailfusionai', 'https://www.tiktok.com/@somebody-else');
  assert.equal(installSocialLinks(tampered), valid);
  assert.throws(() => installSocialLinks(sample() + '<span data-tf-social-quick>'), /Partial/);
});

test('redirects and error pages are excluded from the public content-page contract', () => {
  assert.equal(shouldSkip('404.html', sample()), true);
  assert.equal(shouldSkip('diy/index.html', '<meta http-equiv="refresh" content="0;url=/camping.html">'), true);
  assert.equal(shouldSkip('about/index.html', sample()), false);
});
