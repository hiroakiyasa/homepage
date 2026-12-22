"""Write the 273 drive routes as plain HTML, from drive-routes/data/*.json. Running it twice gives the same files.

  python3.13 scripts/seo/drive_routes.py

- /drive-routes/list/   every route by region: name, prefecture, length, height difference, and a short note for well-known roads
- /drive-routes/        the same names inside the map's own result list, so the page has content before the map script runs (app.js redraws it)
The descriptions in the JSON quote other publications, so they are never copied here. The notes below were written for this page.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://trailfusionai.com/drive-routes/list/'
UPDATED = '2026-12-23'
TITLE = '絶景ロード一覧｜日本全国273本のドライブコースを都道府県別に | TrailFusion AI'
e = html.escape
# The data lists a wrong second prefecture for these roads.
PREF = {'5': '福井県', '11': '長崎県', '37': '大阪府', '40': '青森県', '42': '栃木県', '46': '愛媛県', '50': '静岡県', '74': '群馬県', '76': '兵庫県', '78': '栃木県', '85': '島根県',
        '86': '群馬県', '95': '長野県', '98': '秋田県', '104': '鹿児島県', '134': '青森県', '143': '鹿児島県', 'pass-6cfcbcc782ba': '新潟県'}
REGIONS = [('hokkaido', '北海道', '北海道'), ('tohoku', '東北', '青森県 岩手県 宮城県 秋田県 山形県 福島県'), ('kanto', '関東', '茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県'),
           ('chubu', '中部', '新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県'), ('kinki', '近畿', '三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県'),
           ('chugoku', '中国', '鳥取県 島根県 岡山県 広島県 山口県'), ('shikoku', '四国', '徳島県 香川県 愛媛県 高知県'), ('kyushu', '九州・沖縄', '福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県')]
ORDER = {p: (r, i) for r, (_, _, names) in enumerate(REGIONS) for i, p in enumerate(names.split())}
NOTES = {
    '125': '羊蹄山と日本海の両方を見られる山越えの道', '133': '羅臼と宇登呂を結ぶ、知床半島の山越え', '135': 'サロベツ原野の海沿い。海の向こうに利尻島', '162': '斜里の丘から、まっすぐ空へ伸びて見える直線',
    '84': 'ホタテの貝殻を敷いた、宗谷丘陵の白い道', '33': '襟裳岬へ向かう、風の強い海沿いの道', '153': '積丹半島の海岸をなぞる国道', '80': '奥入瀬渓流に沿って走る、新緑と紅葉の道',
    '132': '岩手山を眺めながら八幡平の県境へ上る', '31': '2015年に開通した、栗駒山と奥州湖をつなぐ道', '73': '牡鹿半島の尾根から太平洋を見下ろす', '128': '鳥海山の5合目へ上り、日本海を見渡す',
    '156': '月山の西側を越える国道の山岳区間', '124': '標高1,600m台まで上がり、浄土平の火山の景色へ', '157': '磐梯山の西側から猪苗代湖を望む', '38': '富士山の5合目へ上る道。夏はマイカー規制あり',
    '82': '美ヶ原の高原台地へ、武石峠側から上る', '137': '蓼科・霧ヶ峰・美ヶ原をつなぐ長い高原道路', '161': '浅間山の溶岩が広がる景色を間近に見る有料道路', '42': '霧降高原のツツジとニッコウキスゲの季節に',
    '78': '鬼怒川温泉と塩原温泉を結ぶ、紅葉の山道', '62': '館山から南房総へ続く、花の多い海沿いの道', '110': '東京港の上を渡る、見通しのよい橋', '166': '奥多摩湖から檜原村へ抜ける山道',
    '105': '箱根外輪山の尾根から芦ノ湖と富士山を見る有料道路', '112': '伊豆半島の尾根を縦に走る有料道路', '15': '戸田峠から船原峠へ、達磨山の尾根を行く', '18': '浜名湖と猪鼻湖の静かな水辺',
    '130': '弥彦山の尾根から越後平野と日本海を見る', '77': '奇岩の続く、村上市の日本海沿い', '88': '白川郷と石川県側を結ぶ山岳有料道路', '71': '砂浜の波打ちぎわを車で走れる道',
    '140': '三方五湖を梅丈岳から見下ろす', '41': '伊吹山の山頂近くまで上る自動車専用道路', '123': '保津峡と京都の紅葉を展望台から', '109': '鳥羽と志摩を結び、リアス海岸を見下ろす',
    '48': '高野山と龍神温泉を結ぶ尾根の道', '118': '本州最南端の串本と紀伊大島を結ぶ橋へ', '19': '冬はスイセンが咲く、淡路島南側の海沿い', '144': '大山の中腹をめぐり、ブナの森を抜ける',
    '113': '尾道と今治の間を、島と橋でつなぐ', '24': '7つの橋で島々を渡る、呉から大崎下島への道', '120': '海の色と白い砂浜で知られる、全長1,780mの橋', '129': '石灰岩が並ぶカルスト台地の中を走る',
    '103': '鳴門の海と島を高い所から見る', '59': '美波町と牟岐町を結ぶ、太平洋沿いの尾根道', '83': '石鎚山の登山口、土小屋へ上る', '150': '標高1,300m級の尾根を行く。冬は閉鎖', '149': '牛のいるカルスト高原を走る',
    '65': '横浪半島の上から土佐湾を見る', '107': '室戸岬の山の上を走る短いスカイライン', '141': '四万十川と沈下橋に沿って走る', '13': '伊予灘に沈む夕日を見られる海沿いの国道', '116': '佐田岬半島の尾根から、瀬戸内海と宇和海を望む',
    '136': '屋島の山頂へ上り、源平合戦の海を見る', '121': '阿蘇の外輪山に広がる草原の道', '97': '阿蘇五岳の中心部を走る', '108': '由布と阿蘇を結ぶ高原の道', '58': '海の中道から渡って一周できる島',
    '115': '堀切峠から日南へ、ヤシの並ぶ海岸線', '104': '九州本土の南端、佐多岬へ向かう', '143': '知覧の茶畑の中を行く、ゆるやかな道', '68': '桜島の中腹から噴煙と錦江湾を見る', '111': 'エメラルドグリーンの海を渡る、長さ1,960mの橋',
    '164': '宮古島と伊良部島を結ぶ、長さ3,540mの橋', '122': '雲仙の仁田峠を回り、島原を見渡す'}

rows = [dict(x, kind=k) for k in ('scenic', 'pass') for x in json.loads((ROOT / f'drive-routes/data/{k}.json').read_text(encoding='utf-8'))]
for x in rows:
    x['pref'] = PREF.get(str(x['id']), x['prefecture']); x['key'] = min(ORDER[p] for p in x['pref'].split('・'))
assert not set(NOTES) - {str(x['id']) for x in rows}
rows.sort(key=lambda x: (x['key'], -(x['length_km'] or 0), x['name']))
num = lambda v: f'{v:,.0f}'
km = lambda x: f'{x["length_km"]:.1f}km' if x['length_km'] else '—'
rise = lambda x: f'{num(x["elevation_range"])}m' if x.get('elevation_range') else '—'
top = lambda x: f'{num(x["elevation_max"])}m' if x.get('elevation_max') else '—'
kinds = {'scenic': '絶景ロード', 'pass': '峠道'}


def list_page():
    page = (ROOT / 'travel/index.html').read_text(encoding='utf-8')
    count = {k: sum(x['kind'] == k for x in rows) for k in kinds}
    desc = f'日本全国の絶景ロード{count["scenic"]}本と峠道{count["pass"]}本、合わせて{len(rows)}本を地方・都道府県別の表に。距離、高低差、最高地点と、代表的な道の見どころを一覧で比べられます。'
    head, rest = page.split('</head>', 1)
    head = re.sub(r'<!-- seo:[\w-]+:start -->.*?<!-- seo:[\w-]+:end -->', '', head, flags=re.S)
    head = re.sub(r'<title>.*?</title>', f'<title>{e(TITLE)}</title>', head)
    head = re.sub(r'(<meta content=")[^"]*(" name="description"/>)', rf'\g<1>{e(desc)}\2', head)
    head = re.sub(r'(<meta content=")[^"]*(" property="og:title"/>)', rf'\g<1>{e(TITLE)}\2', head)
    head = re.sub(r'(<meta content=")[^"]*(" property="og:description"/>)', rf'\g<1>{e(desc)}\2', head)
    head = re.sub(r'<link rel="alternate" hreflang="[^>]*>', '', head)
    head = head.replace('href="https://trailfusionai.com/travel/"', f'href="{URL}"').replace('content="https://trailfusionai.com/travel/"', f'content="{URL}"')
    crumbs = [('ホーム', 'https://trailfusionai.com/'), ('車旅', 'https://trailfusionai.com/travel/'), ('絶景ロード図鑑', 'https://trailfusionai.com/drive-routes/'), ('絶景ロード一覧', URL)]
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)[1])
    graph = [g for g in ld['@graph'] if g['@type'] in ('Organization', 'WebSite')]
    site = next(g['@id'] for g in graph if g['@type'] == 'WebSite')
    graph += [{'@type': 'CollectionPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': desc, 'inLanguage': 'ja', 'isPartOf': {'@id': site}, 'dateModified': UPDATED,
               'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': x['name']} for i, x in enumerate(rows)]}},
              {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]}]
    head = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + m[2], head, count=1, flags=re.S)
    style = ('<style>.dr{overflow-x:auto;background:#fff;border:1px solid #d9e2ee;border-radius:16px}.dr table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.7}.dr th,.dr td{padding:11px 14px;text-align:left;border-top:1px solid #e6ecf4;vertical-align:top}'
             '.dr thead th{border-top:0;background:#edf3fa;font-size:13px;white-space:nowrap}.dr .n{text-align:right;white-space:nowrap}.dr th small{display:block;font-weight:500;color:#51617a;font-size:13.5px}.dr-jump{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}'
             '.dr-jump a{padding:9px 16px;border-radius:99px;background:#fff;border:1px solid #cfdcec;font-weight:700;font-size:14px}.dr-reg{margin-top:52px;scroll-margin-top:90px}.dr-reg h2{font-size:clamp(23px,2.6vw,31px);margin:0 0 14px}'
             '@media(max-width:640px){.dr table{font-size:14px}.dr th,.dr td{padding:10px 9px}.dr .k{display:none}}</style>')
    longest = max(rows, key=lambda x: x['length_km'] or 0); highest = max(rows, key=lambda x: x.get('elevation_max') or 0)
    body = []
    for r, (key, label, _) in enumerate(REGIONS):
        part = [x for x in rows if x['key'][0] == r]
        trs = ''.join(f'<tr><th scope="row">{e(x["name"])}{f"<small>{e(NOTES[str(x["id"])])}</small>" if str(x["id"]) in NOTES else ""}</th><td>{e(x["pref"])}</td><td class="k">{kinds[x["kind"]]}</td><td class="n">{km(x)}</td><td class="n">{rise(x)}</td><td class="n">{top(x)}</td></tr>' for x in part)
        body.append(f'<section class="dr-reg" id="{key}"><h2>{label}の絶景ロードと峠道（{len(part)}本）</h2><div class="dr"><table><thead><tr><th scope="col">道の名前</th><th scope="col">場所</th><th scope="col" class="k">種類</th><th scope="col" class="n">距離</th><th scope="col" class="n">高低差</th><th scope="col" class="n">最高地点</th></tr></thead><tbody>{trs}</tbody></table></div></section>')
    main = ('<main id="tf-main"><div class="tf-container"><nav aria-label="パンくず" class="tf-breadcrumb"><a href="/">ホーム</a><span aria-hidden="true">/</span><a href="/travel/">車旅</a><span aria-hidden="true">/</span><a href="/drive-routes/">絶景ロード図鑑</a><span aria-hidden="true">/</span><span aria-current="page">一覧</span></nav>'
            f'<section class="tf-section" style="padding-top:24px"><h1 style="font-size:clamp(29px,4.4vw,50px);line-height:1.35;margin:0 0 18px">日本の絶景ロード・峠道<br>{len(rows)}本の一覧</h1>'
            f'<p style="max-width:760px;line-height:1.95">絶景ロード{count["scenic"]}本と峠道{count["pass"]}本を、北海道から沖縄まで都道府県の順に並べました。いちばん長いのは{e(longest["name"])}（{e(longest["pref"])}・{km(longest)}）、最高地点がいちばん高いのは{e(highest["name"])}（{e(highest["pref"])}・{top(highest)}）です。</p>'
            '<p style="margin-top:14px"><a class="tf-button" href="/drive-routes/">地図でルートの形と写真を見る<span aria-hidden="true">↗</span></a></p>'
            '<nav class="dr-jump" aria-label="地方から選ぶ">' + ''.join(f'<a href="#{k}">{n}</a>' for k, n, _ in REGIONS) + '</nav>' + ''.join(body) +
            f'<div class="tf-answer" style="margin-top:52px"><strong>数字の見方と、出かける前の確認</strong>距離と高低差は、この図鑑に収録したルートの線から計算した値です。道路全体の長さとは違うことがあります。冬季閉鎖、夜間通行止め、マイカー規制、通行料金は、道路管理者の案内で確かめてください。<time datetime="{UPDATED}">2026年12月23日</time>更新。</div>'
            '<div class="tf-section-head" style="margin-top:52px"><div><h2>走る前に、休む場所と駐車場も。</h2></div></div><div class="tf-directory"><a href="/car-concierge.html"><small>APP</small><h3>車旅コンシェルジュ</h3><p>絶景ロード、道の駅、温泉、駐車場をひとつの地図で探せる無料アプリ。</p></a><a href="/car-concierge/parking/"><small>PARKING</small><h3>全国の駐車場料金相場</h3><p>都道府県と市区ごとに、1時間や24時間の料金の目安を見られます。</p></a></div>'
            '</section></div></main>')
    rest = rest[:rest.index('<main')] + main + rest[rest.index('</main>') + 7:]
    rest = rest.replace('href="/en/travel/"', 'href="/en/"')
    out = ROOT / 'drive-routes/list/index.html'; out.parent.mkdir(exist_ok=True)
    out.write_text(head + style + '</head>' + rest, encoding='utf-8')
    return len(rows)


def map_page():
    path = ROOT / 'drive-routes/index.html'; page = path.read_text(encoding='utf-8')
    items = ''.join(f'<li class="result-card no-image{" cat-pass" if x["kind"] == "pass" else ""}" data-cat="{x["kind"]}"><div class="result-card-top"><span class="result-card-cat">{kinds[x["kind"]]}</span><span class="result-card-pref">{e(x["pref"])}</span></div><div class="result-card-bottom"><div class="result-card-name">{e(x["name"])}</div><div class="result-card-stats"><span class="result-card-stat result-card-stat-len">{km(x)}</span></div></div></li>'
                    for x in sorted(rows, key=lambda x: -(x['length_km'] or 0)))
    page, n = re.subn(r'(<ul aria-label="検索結果" class="results-list" id="resultsList">).*?(</ul>)', lambda m: m[1] + items + m[2], page, count=1, flags=re.S); assert n == 1
    path.write_text(page, encoding='utf-8')


print('drive-routes/list/', list_page(), 'routes'); map_page()
