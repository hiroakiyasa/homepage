#!/usr/bin/env python3
"""Sitewide search fixes applied to committed HTML. Idempotent; standard library only.

1. Every Japanese brand footer links to /real-mochi/ and to the nationwide parking-fee pages, so that
   section is never an island again (scripts/brand/brandsite.py has the same row).
2. Internal tools, a retired page copy and an API demo stay reachable but noindex.
3. Indexable pages without Open Graph data get it from their own title/description.

Usage: python3 scripts/seo/sitewide.py [--check]
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = 'https://trailfusionai.com'
ROADS = '<li><a href="/drive-routes/">絶景ロード図鑑</a></li>'
MOCHI = '<li><a href="/mochi.html">もちのへや</a></li>'
REAL_MOCHI = '<li><a href="/real-mochi/">リアルもち（開発中）</a></li>'
QUEST_HEAD = '<div class="wrap header-inner">'
QUEST_TOP = '<a class="tf-top" href="/" aria-label="TrailFusion AI のトップページへ戻る"><span aria-hidden="true">←</span><b>トップ</b></a>'
QUEST_MENU = '<nav aria-label="モバイルメニュー">'
QUEST_MENU_TOP = '<a href="/">← TrailFusion AI のトップへ</a>'
PARKING = '<li><a href="/car-concierge/parking/">全国の駐車場 料金相場</a></li>'
NOINDEX = {'archive/apps-pre-restructure.html', 'demo-tiktok-integration.html',
           'document/index.html', 'document/viewer.html'}


def url_of(rel: str) -> str:
    return f'{ORIGIN}/{rel.removesuffix("index.html") if rel.endswith("index.html") else rel}'


def fix(rel: str, text: str) -> str:
    if PARKING not in text:
        text = text.replace(ROADS, ROADS + PARKING, 1)
    if REAL_MOCHI not in text:
        text = text.replace(MOCHI, MOCHI + REAL_MOCHI, 1)
    if QUEST_HEAD in text and QUEST_TOP not in text:
        text = text.replace(QUEST_HEAD, QUEST_HEAD + QUEST_TOP, 1).replace(QUEST_MENU, QUEST_MENU + QUEST_MENU_TOP, 1)
    text = text.replace('/assets/quest/quest-v3.css?v=5"', '/assets/quest/quest-v3.css?v=6"')
    if rel in NOINDEX:
        text = re.sub(r'\s*<meta name="robots"[^>]*>', '', text)
        return text.replace('</title>', '</title>\n<meta name="robots" content="noindex,follow">', 1)
    head = text[:text.find('</head>')]
    if 'http-equiv="refresh"' in head or 'noindex' in head or 'property="og:title"' in head:
        return text
    title = re.search(r'<title>(.*?)</title>', head, re.S)
    if not title:
        return text
    desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', head)
    esc = lambda s: html.escape(html.unescape(s.strip()), quote=True)
    tags = [('og:type', 'website'), ('og:site_name', 'TrailFusion AI'), ('og:title', esc(title[1])),
            ('og:url', url_of(rel)), ('og:image', ORIGIN + '/assets/brand/og.jpg')]
    if desc:
        tags.insert(3, ('og:description', esc(desc[1])))
    block = ''.join(f'<meta property="{k}" content="{v}">' for k, v in tags)
    return text.replace('</title>', '</title>\n' + block + '<meta name="twitter:card" content="summary_large_image">', 1)


def main() -> int:
    check = '--check' in sys.argv
    files = subprocess.check_output(['git', 'ls-files', '-z', '*.html'], cwd=ROOT, text=True).split('\0')
    changed = []
    for rel in filter(None, files):
        path = ROOT / rel
        before = path.read_text(encoding='utf-8')
        after = fix(rel, before)
        if after != before:
            changed.append(rel)
            if not check:
                path.write_text(after, encoding='utf-8')
    print(f'sitewide: {len(changed)} pages {"need changes" if check else "updated"}')
    if check and changed:
        print('\n'.join(changed[:20]))
    return int(check and bool(changed))


if __name__ == '__main__':
    raise SystemExit(main())
