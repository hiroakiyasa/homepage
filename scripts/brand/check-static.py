"""Static checks for the TrailFusion brand site (stdlib only; runs in the deploy workflow).

- every new page exists, has one h1, the brand header/footer and valid JSON-LD
- every internal link and asset on the new pages and in the shared chrome resolves to a file
- active language pages are complete; old hobby locale redirects remain valid
- every sitemap URL resolves to a file with title, description, canonical and index permission
Exit code 1 with a list of problems if anything fails.
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[2]
BASE = 'https://trailfusionai.com'
NEW = ['index.html', 'en/index.html', 'apps.html', 'en/apps.html', 'about/index.html', 'garage/index.html'] + sorted(p.relative_to(ROOT).as_posix() for p in [*ROOT.glob('*.html'), *(ROOT / 'en').glob('*.html')] if 'class="d-hero"' in p.read_text(errors='ignore'))
RETIRED = ['zh-hans', 'ko', 'es', 'pt-br', 'fr', 'de', 'it', 'ru', 'tr', 'vi', 'th', 'hi', 'ar']
GLOBAL = json.loads((ROOT / 'docs/brand/global-locales.json').read_text())
ACTIVE = set(GLOBAL['generated'])
NEW = list(dict.fromkeys(NEW + [p.lstrip('/') + ('index.html' if p.endswith('/') else '') for p in ACTIVE]))
problems = []


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.h1, self.ld, self._ld = [], 0, [], None
        self.titles, self.metas, self.canonicals = 0, {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.titles += 1
        if tag == 'meta' and a.get('name'):
            self.metas[a['name'].lower()] = a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href', ''))
        for key in ('href', 'src', 'srcset'):
            value = a.get(key)
            if value and not (tag == 'link' and a.get('rel') in ('preconnect', 'canonical', 'alternate')):
                self.refs.append(value.split(' ')[0])
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._ld = ''

    def handle_data(self, data):
        if self._ld is not None:
            self._ld += data

    def handle_endtag(self, tag):
        if tag == 'script' and self._ld is not None:
            self.ld.append(self._ld)
            self._ld = None


def target(path):
    p = ROOT / unquote(path).lstrip('/')
    return p / 'index.html' if path.endswith('/') or p.is_dir() else p


def check_page(rel):
    text = (ROOT / rel).read_text(encoding='utf-8')
    parser = Links()
    parser.feed(text)
    if parser.h1 != 1:
        problems.append(f'{rel}: {parser.h1} h1 elements')
    if text.count('class="br-header"') != 1 or text.count('class="br-footer"') != 1:
        problems.append(f'{rel}: brand header/footer missing or duplicated')
    for block in parser.ld:
        try:
            json.loads(block)
        except ValueError as e:
            problems.append(f'{rel}: invalid JSON-LD {e}')
    for ref in parser.refs:
        u = urlsplit(ref)
        if u.scheme in ('mailto', 'tel', 'data') or ref.startswith('#'):
            continue
        if u.netloc and u.netloc != 'trailfusionai.com':
            continue
        if any(u.path.startswith(f'/{r}/') for r in RETIRED) and u.path not in ACTIVE:
            problems.append(f'{rel}: links to retired locale {ref}')
        if not target(u.path or '/').is_file():
            problems.append(f'{rel}: missing target {ref}')


for rel in NEW:
    check_page(rel)
for rel in ['support/index.html', '404.html', 'en/diy/index.html', 'car-concierge.html']:
    text = (ROOT / rel).read_text(encoding='utf-8')
    if 'class="br-header"' not in text or 'tf-header' in text:
        problems.append(f'{rel}: older page still has the old header')
for rel, dest in {'diy/index.html': '/camping.html', 'maintenance/index.html': '/maintenance.html'}.items():
    text = (ROOT / rel).read_text(encoding='utf-8')
    parser = Links()
    parser.feed(text)
    if parser.canonicals != [BASE + dest] or 'noindex' not in parser.metas.get('robots', ''):
        problems.append(f'{rel}: retired hub needs a noindex redirect and destination canonical')
    if f'http-equiv="refresh" content="0; url={dest}"' not in text or not target(dest).is_file():
        problems.append(f'{rel}: direct 3D redirect target is missing or invalid')


# The old camping build guide was permanently consolidated into camping.html.
# Preserve its search signals and existing reader anchors, not a temporary redirect.
guide = (ROOT / 'camping-guide.html').read_text(encoding='utf-8')
guide_parser = Links()
guide_parser.feed(guide)
guide_dest = '/camping.html'
if (guide_parser.canonicals != [BASE + guide_dest]
        or 'noindex' in guide_parser.metas.get('robots', '').lower()
        or 'http-equiv="refresh" content="0; url=/camping.html#install"' not in guide
        or not target(guide_dest).is_file()):
    problems.append('camping-guide.html: permanent redirect and destination canonical required')
if (BASE + '/camping-guide.html') in (ROOT / 'sitemap.xml').read_text(encoding='utf-8'):
    problems.append('camping-guide.html: redirect must not be in the sitemap')

for d in RETIRED:
    for f in (ROOT / d).rglob('*.html'):
        if ('/' + f.relative_to(ROOT).as_posix().removesuffix('index.html')) not in ACTIVE and 'http-equiv="refresh"' not in f.read_text():
            problems.append(f'{f.relative_to(ROOT)}: retired locale is not a redirect')
sitemap_urls = re.findall(r'<loc>(.*?)</loc>', (ROOT / 'sitemap.xml').read_text())
if len(sitemap_urls) != len(set(sitemap_urls)):
    problems.append('sitemap: duplicate URLs')
for url in sitemap_urls:
    if not url.startswith(BASE + '/'):
        problems.append(f'sitemap: unexpected domain or scheme {url}')
        continue
    file = target(urlsplit(url).path or '/')
    if not file.is_file():
        problems.append(f'sitemap: missing {url}')
        continue
    parser = Links()
    parser.feed(file.read_text(encoding='utf-8', errors='replace'))
    if parser.titles != 1:
        problems.append(f'sitemap: {url} has {parser.titles} title elements')
    if not parser.metas.get('description'):
        problems.append(f'sitemap: {url} has no meta description')
    if parser.canonicals != [url]:
        problems.append(f'sitemap: {url} canonical is {parser.canonicals}')
    if 'noindex' in parser.metas.get('robots', '').lower():
        problems.append(f'sitemap: {url} is marked noindex')
home = (ROOT / 'index.html').read_text()
for marker in ('毎日に、', 'href="/quest/"', 'href="/garage/"', 'もちのへや', '車旅コンシェルジュ', 'Reel Make', 'VoiceLink'):
    if marker not in home:
        problems.append(f'index.html: missing {marker}')
hero = home[home.find('<section class="hero"'):home.find('</section>', home.find('<section class="hero"'))]
if 'ハイエース' in hero or 'DIY' in hero:
    problems.append('index.html: hobby content is back in the hero')

if problems:
    print('\n'.join(problems))
    sys.exit(1)
import subprocess
subprocess.run([sys.executable, str(ROOT / 'scripts/brand/check-global.py')], check=True)
print(f'brand static checks passed ({len(NEW)} brand pages, {len(sitemap_urls)} indexable sitemap pages, language pages and hobby redirects)')
