#!/usr/bin/env python3
"""Check the generated /car-concierge/parking/ pages against data/parking-areas/*.json.

Read-only, standard library only. Written separately from build-pages.mjs on purpose, so that it
reads the figures back from the HTML instead of trusting the generator.
Usage: python3 scripts/parking-areas/validate.py
"""
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "/car-concierge/parking/"
WITHDRAWN = {BASE + "tokushima/", BASE + "tokushima/36341/"}
areas = json.loads((ROOT / "data/parking-areas/areas.json").read_text())
places = json.loads((ROOT / "data/parking-areas/landmarks.json").read_text())["areas"]
errors: list[str] = []


def yen(v):
    return f"{v:,}円"


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def tables(s):
    out = []
    for t in re.findall(r"<table[\s\S]*?</table>", s):
        out.append([[text(c) for c in re.findall(r"<t[hd][^>]*>([\s\S]*?)</t[hd]>", r)] for r in re.findall(r"<tr>([\s\S]*?)</tr>", t)])
    return out


def need(ok, path, what):
    if not ok:
        errors.append(f"{path}: {what}")


pages = {"/" + str(f.parent.relative_to(ROOT)) + "/": f.read_text() for f in (ROOT / "car-concierge/parking").rglob("index.html")}
titles, descs, links = Counter(), Counter(), {}
checked = 0
for path, s in sorted(pages.items()):
    title = html.unescape(re.search(r"<title>(.*?)</title>", s)[1])
    desc = html.unescape(re.search(r'<meta content="([^"]*)" name="description"', s)[1])
    titles[title] += 1
    descs[desc] += 1
    need(len(re.findall(r"<h1[ >]", s)) == 1, path, "h1 count")
    need(len(title) <= 46, path, f"title {len(title)} chars")
    need(60 <= len(desc) <= 125, path, f"description {len(desc)} chars")
    need(f'<link href="https://trailfusionai.com{path}" rel="canonical"/>' in s, path, "canonical")
    need(not re.search(r"undefined|NaN|null円|Infinity|\[object", s), path, "broken value")
    graph = json.loads(re.search(r'ld\+json">([\s\S]*?)</script>', s)[1])["@graph"]
    page = next(n for n in graph if n["@type"] == "WebPage")
    need(f'ページの更新日 <time datetime="{page["dateModified"]}">' in s, path, "dateModified differs from the page")
    main = s[s.index("<main"): s.index("</main>")]
    faq = next((n for n in graph if n["@type"] == "FAQPage"), None)
    shown = [(text(q), text(a)) for q, a in re.findall(r"<details><summary>([\s\S]*?)</summary><p>([\s\S]*?)</p></details>", main)]
    if faq:
        need(shown == [(q["name"], q["acceptedAnswer"]["text"]) for q in faq["mainEntity"]], path, "FAQ differs from the page")
    links[path] = set(re.findall(r'href="(/[^"#?]*)', main))
    for h in links[path]:
        target = ROOT / h.lstrip("/")
        need((target / "index.html").exists() if h.endswith("/") else target.exists(), path, f"broken link {h}")
    need(("noindex" in re.search(r'content="([^"]*)" name="robots"', s)[1]) == (path in WITHDRAWN), path, "robots")

for a in areas["areas"]:
    path = f"{BASE}{a['prefSlug']}/{a['code']}/"
    s = pages.get(path)
    if s is None:
        errors.append(f"{path}: missing")
        continue
    if path in WITHDRAWN:
        need(not re.search(r"\d円", s[s.index("<h1"): s.index("OTHER AREAS")]), path, "withdrawn page shows fees")
        continue
    st = a["stats"]
    h, d, n = st["hour"], st["day"], st["night"]
    body = s[s.index("<main"): s.index("</main>")]
    plain = text(body)
    title = re.search(r"<title>(.*?)</title>", s)[1]
    need(f"1時間{yen(h['median'])}・24時間{yen(d['median'])}" in title, path, "title figures")
    tiles = [re.sub(r"\s", "", text(x)) for x in re.findall(r'<div class="pa-stat[^"]*"><small>[\s\S]*?<b>([\s\S]*?)</b>', body)]
    want = [yen(h["median"]), yen(h["p25"]), yen(d["median"]), yen(n["median"]), f"{int(st['maxShare'] + .5)}%", f"{st['nightMaxCount']:,}件"]
    need(tiles == want, path, f"tiles {tiles} != {want}")
    need(f"{h['n']:,}件" in plain, path, "count")
    hist = [int(x) for x in re.findall(r"</span></span><b>(\d+)%</b>", body)]
    need(hist == [int(c / sum(st["hourHistogram"]) * 100 + .5) for c in st["hourHistogram"]], path, "histogram")
    p = places[a["code"]]
    rows = {}
    for t in tables(body):
        if t[0][0] == "場所":
            for r in t[1:]:
                rows[r[0]] = (r[1].split(" ")[0], *r[2:])
    data_rows = {x["name"] + (f"（{x['line']}）" if "line" in x else ""): (yen(x["hour"]), yen(x["day"]), yen(x["night"]), f"{x['n']:,}件") for x in p["offices"] + p["stations"]}
    need(rows == data_rows, path, "station table")
    need(all(x["n"] >= 10 for x in p["offices"] + p["stations"] + p["walk"]), path, "fewer than 10 lots")
    walk = next((t[1:] for t in tables(body) if t[0][0].startswith("最寄り")), [])
    if len(p["walk"]) > 1:
        need(walk == [[w["label"], yen(w["hour"]), yen(w["day"]), yen(w["night"]), f"{w['n']:,}件"] for w in p["walk"]], path, "distance table")
    checked += 6 + len(rows) * 4 + len(walk) * 4 + 5

for p in areas["prefectures"]:
    path = f"{BASE}{p['prefSlug']}/"
    if path in WITHDRAWN:
        continue
    s = pages[path]
    own = {f"{BASE}{a['prefSlug']}/{a['code']}/": a["stats"] for a in areas["areas"] if a["prefCode"] == p["prefCode"]}
    seen = {}
    for href, cells in re.findall(r'<tr><th scope="row"><a href="([^"]+)">[^<]*</a></th>([\s\S]*?)</tr>', s):
        seen[href] = [text(c).split(" ")[0] for c in re.findall(r"<td[^>]*>([\s\S]*?)</td>", cells)]
    need(seen == {k: [yen(v["hour"]["median"]), yen(v["day"]["median"]), yen(v["night"]["median"]), f"{v['hour']['n']:,}件"] for k, v in own.items()}, path, "area table")
    need(f"1時間{yen(p['stats']['hour']['median'])}・24時間{yen(p['stats']['day']['median'])}" in s, path, "title figures")
    checked += len(seen) * 4 + 2

index = pages[BASE]
seen = {}
for href, cells in re.findall(r'<tr><th scope="row"><a href="([^"]+)">[^<]*</a></th>([\s\S]*?)</tr>', index):
    seen[href] = [text(c).split(" ")[0] for c in re.findall(r"<td[^>]*>([\s\S]*?)</td>", cells)][:3]
need(seen == {f"{BASE}{p['prefSlug']}/": [yen(p["stats"][k]["median"]) for k in ("hour", "day", "night")] for p in areas["prefectures"] if f"{BASE}{p['prefSlug']}/" not in WITHDRAWN}, BASE, "prefecture table")
by_path = {f"{BASE}{a['prefSlug']}/{a['code']}/": a["stats"] for a in areas["areas"]}
ranks = re.findall(r'pa-rank">\d+</span><a href="([^"]+)">[\s\S]*?</th><td class="pa-num">([^<]*)</td><td class="pa-num">([^<]*)</td>', index)
need(len(ranks) == 30 and all((yen(by_path[h]["hour"]["median"]), yen(by_path[h]["day"]["median"])) == (x, y) for h, x, y in ranks), BASE, "ranking")
for k in ("hour", "day", "night"):
    v = areas["national"][k]
    need(all(x in text(index) for x in (yen(v["median"]), yen(v["p25"]), yen(v["p75"]), f"{v['n']:,}件")), BASE, f"national {k}")

live = set(pages) - WITHDRAWN
need(live - {BASE} <= links[BASE], BASE, "index does not link every page")
inbound = Counter(h for src, hs in links.items() for h in hs if h != src)
for path in live - {BASE}:
    need(inbound[path] >= 2, path, "fewer than two inbound links")
for path in live:
    need(not links[path] & WITHDRAWN, path, "links to a withdrawn page")
errors += [f"duplicate title: {t}" for t, c in titles.items() if c > 1] + [f"duplicate description: {t}" for t, c in descs.items() if c > 1]

lengths = [len(t) for t in titles], [len(t) for t in descs]
print(f"pages {len(pages)}, figures compared {checked}, title {min(lengths[0])}-{max(lengths[0])} chars, description {min(lengths[1])}-{max(lengths[1])} chars, min inbound {min(inbound[p] for p in live - {BASE})}")
print("\n".join(errors[:40]) if errors else "OK")
sys.exit(bool(errors))
