#!/usr/bin/env python3
"""Generate llms.txt and llms-full.txt from the published pages and the course counts.

Titles and descriptions come from the committed HTML, so these files cannot drift
from the site. llms.txt is a short index; llms-full.txt lists every Japanese and
English page. They are supplementary: the visible HTML stays the primary source, and
Google does not require them.

Run last, after every other generator: python3 scripts/seo/llms.py [--check]
"""
from __future__ import annotations

import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = 'https://trailfusionai.com'
COUNTS = json.loads((ROOT / 'docs/quest/released-gallery-counts.json').read_text())
AS_OF = COUNTS['countsAsOf']
SKIP = re.compile(r'privacy|terms|legal|account-deletion|/buddy-health/')
LANG = re.compile(r'^/([a-z]{2,3}(?:-[a-z]+)?)/')
JA_SECTIONS = {'about', 'apps', 'real-mochi', 'mochi-stand', 'quest', 'study', 'choose', 'parents', 'garage', 'travel', 'partners', 'business', 'support', 'maintenance', 'car-concierge', 'drive-routes'}
JUNIOR = [('junior-science', '理科', 'science'), ('junior-social', '社会', 'social'),
          ('junior-kokugo', '国語', 'kokugo'), ('junior-math', '算数', 'math')]


def meta(path: str) -> tuple[str, str]:
    file = ROOT / (path.lstrip('/') + ('index.html' if path.endswith('/') else ''))
    head = file.read_text(encoding='utf-8').split('</head>', 1)[0]
    title = re.search(r'<title>(.*?)</title>', head, re.S)[1]
    desc = re.search(r'<meta\b(?=[^>]*name="description")[^>]*content="([^"]*)"', head)
    clean = lambda s: re.sub(r'\s+', ' ', html.unescape(s)).strip()
    name = re.sub(r'\s*[|｜]\s*TrailFusion AI$', '', clean(title))
    return name, clean(desc[1]) if desc else ''


def row(path: str) -> str:
    name, desc = meta(path)
    return f'- [{name.replace("[", "(").replace("]", ")")}]({ORIGIN}{path}): {desc}'


def paths() -> list[str]:
    tree = ET.parse(ROOT / 'sitemap.xml')
    return [urlsplit(el.text.strip()).path for el in tree.iter() if el.tag.endswith('}loc')]


def split_pages() -> tuple[list[str], list[str]]:
    ja, en = [], []
    for path in paths():
        if SKIP.search(path):
            continue
        m = LANG.match(path)
        if path.startswith('/en/'):
            en.append(path)
        elif not m or m[1] in JA_SECTIONS:
            ja.append(path)
    return ja, en


def facts() -> str:
    c = COUNTS['courses']
    junior = '\n'.join(f'- 中学受験 {ja}: {c[k]["unitCount"]}単元・{c[k]["uniqueQuestionCount"]:,}問 {ORIGIN}/quest/juken/{slug}/' for k, ja, slug in JUNIOR)
    return f'''# TrailFusion AI

> TrailFusion AI is the indie app studio of Hiroaki Yuasa (湯浅浩章) in Nagoya, Japan. Its main app is Gokaku! Quest (合格！クエスト), one study app with 27 courses for Japanese junior-high, high-school and university entrance exams, certifications, languages and driving theory. It also makes Car Concierge (車旅コンシェルジュ), a road-trip and parking map for Japan, and apps for translation, video and conversation.

- Website: {ORIGIN}/ (Japanese), {ORIGIN}/en/ (English)
- Contact: trailfusionai@gmail.com / {ORIGIN}/business/
- App Store publisher name: hiroaki yuasa
- The visible HTML pages are the primary source. This file is an index generated from them.

## 合格！クエストの要点（教材数は{AS_OF}確認）
- 何のアプリか: 問題文を自作した4択の一問一答、図鑑、まちがい直しで復習する学習アプリ。iPhone・iPad（App Store）と Android（Google Play）で配信。
- 教材: 27教材。中学受験4科、高校受験の5教科、大学受験10教材、資格・就職5教材（宅建士・FP・簿記・ITパスポート・SPI3）、語学2教材、運転免許。
{junior}
- 料金: ダウンロード無料・アプリ内課金あり。無料の範囲と購入方法は {ORIGIN}/quest/plans/ 、現在の価格はアプリの購入画面。
- 難易度40・50・60・70はアプリ独自の4段階で、模試の偏差値とは別。
- 塾や過去問演習の代わりではなく復習の補助教材。過去問集ではなく、合格を保証しない。
- 以前の単体アプリ（合格理科クエスト・合格！国語クエスト）の購入と記録は、アプリ内の案内に沿って統合版へ引き継げる。

## Japanese Quest and English Quest
Two language courses inside the Gokaku! Quest app. English explanations are supported, but content, audio and purchase options vary by course, OS and version. The entrance-exam and certification courses are in Japanese. Details: {ORIGIN}/en/quest/

## 全日本絵巻の要点（2026-12-31確認）
- 何のアプリか: 縄文から現代までの日本史を、歴史地図と年表でたどる iPhone・iPad 向けアプリ（Zen Nihon Emaki, a history map and timeline of Japan）。App Store で配信中: https://apps.apple.com/jp/app/id6845878430 （Android版は Google Play の先行テスト中。Googleグループに参加してテスターになると無料でダウンロードできる。手順: {ORIGIN}/zennihon-emaki.html#android）。
- できること: 年を動かすと勢力図が変わる（225の年）、213の合戦を3Dで再現、人物・系図・文化財、近くの史跡、受験508項目の復習。
- 料金: ダウンロード無料・アプリ内課金あり。地図・全項目・3Dの合戦・語り・クイズは課金なしで使える。課金で増えるのは、端末に保存できる旅の地図のコース数。
- 根拠: 自治体や博物館などの公開資料。伝承・推定・異説は事実と分けて表示する。
- 詳細: {ORIGIN}/zennihon-emaki.html

## 駐車場の料金相場データ
車旅コンシェルジュが収録するコインパーキングの料金表から、市区町村ごとの中央値を集計して公開している。集計日と計算方法は各ページに記載。個別の駐車場の最新料金ではなく、エリアの目安。 {ORIGIN}/car-concierge/parking/
'''


APPS = ['/quest/', '/car-concierge.html', '/zennihon-emaki.html', '/mochi.html', '/real-mochi/', '/mochi-stand/', '/reelmake.html', '/voicelink.html', '/buddytalk.html',
        '/word-blaster.html', '/hacking-timer.html', '/wood-golem.html', '/eigo-quest.html', '/fp-quest.html',
        '/rika-quest.html', '/kokugo-quest.html']
OTHER = ['/apps.html', '/about/', '/android.html', '/partners/', '/support/', '/garage/', '/camping.html',
         '/maintenance.html', '/travel/', '/travel/story.html', '/drive-routes/', '/drive-routes/list/', '/car-concierge/parking/']


def build() -> dict[str, str]:
    ja, en = split_pages()
    listed = set(APPS + OTHER)
    study = [p for p in ja if p not in listed and p.startswith(('/quest/', '/study/', '/choose/', '/parents/'))]
    parking = [p for p in ja if re.fullmatch(r'/car-concierge/parking/[a-z]+/', p)]
    cities = [p for p in ja if re.fullmatch(r'/car-concierge/parking/[a-z]+/\d+/', p)]
    rest = [p for p in ja if p not in listed and p not in study and p not in parking and p not in cities and p != '/']
    section = lambda title, rows: f'\n## {title}\n' + '\n'.join(map(row, rows)) + '\n' if rows else ''
    known = set(ja)
    short = facts() + section('アプリ', [p for p in APPS if p in known]) + section('学習ガイド・教材', study) \
        + section('車旅・DIY・運営者', [p for p in OTHER if p in known]) \
        + section('English', [p for p in en if p in ('/en/', '/en/apps.html', '/en/quest/', '/en/reelmake.html', '/en/voicelink.html', '/en/buddytalk.html', '/en/word-blaster.html', '/en/mochi.html')]) \
        + f'\n## Optional\n- [All pages with descriptions]({ORIGIN}/llms-full.txt)\n- [Sitemap]({ORIGIN}/sitemap.xml)\n'
    full = facts() + section('アプリ', [p for p in APPS if p in known]) + section('学習ガイド・教材', study) \
        + section('車旅・DIY・運営者', [p for p in OTHER if p in known]) + section('そのほかの日本語ページ', rest) \
        + section('駐車場の料金相場（都道府県）', parking) + section('駐車場の料金相場（市区町村）', cities) \
        + section('English pages', en)
    return {'llms.txt': short, 'llms-full.txt': full}


def main() -> int:
    stale = 0
    for name, text in build().items():
        path = ROOT / name
        if path.read_text(encoding='utf-8') != text:
            stale += 1
            if '--check' not in sys.argv:
                path.write_text(text, encoding='utf-8')
        print(name, len(text.encode()), 'bytes', text.count('\n- ['), 'links')
    if '--check' in sys.argv and stale:
        print('llms files are out of date: run python3 scripts/seo/llms.py')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
