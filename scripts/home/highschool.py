"""/quest/highschool/ — built from the university page's shell (header, SNS menu, footer, analytics)."""
import json, re
from pathlib import Path

import unit_gallery as ug
from data import DATE, DATE_JA, HS

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://trailfusionai.com/quest/highschool/'
TITLE = '高校受験・高校入試の勉強アプリ｜5教科を絵と問題で復習｜合格！クエスト'
U, Q = sum(s['units'] for s in HS), sum(s['questions'] for s in HS)
DESC = f'高校受験向けの数学・英語・国語・理科・社会を、{U}単元の短い問題と絵の解説で復習。中1の基礎から難関校の発展まで、単元一覧と実際の問題を紹介します。'
FAQ = [('高校受験向けには、どの教科がありますか？', f'数学・英語・国語・理科・社会の5教科、合計{U}単元です。中学受験の4教科とは別の教材なので、教材の一覧で「高校入試」と付いたものを選んでください。'),
       ('中学1・2年生でも使えますか？', '使えます。英語は中1〜中3の文法を学年ごとに分け、ほかの教科も単元ごとに問題を選べます。学校で習った単元から始めてください。'),
       ('高校入試の過去問を収録していますか？', '過去問集ではありません。問題文は自作で、知識や考え方を単元ごとに復習する教材です。志望校の過去問演習と合わせてお使いください。合格を保証するものではありません。'),
       ('英語の音声やリスニングはありますか？', 'リスニングの単元は、台本を読んで答える形の問題です。現在、高校受験の英語に読み上げ音声はありません。'),
       ('無料で使えますか？', 'ダウンロードは無料です。各単元のいちばんやさしい段（難易度40）を無料で始められ、50・60・70の段はProの対象です。利用範囲と価格はアプリ内でご確認ください。')]
store = {'apple': 'https://apps.apple.com/jp/app/id6775411516?ct=web_highschool&amp;mt=8',
         'google': 'https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app&amp;referrer=utm_source%3Dtrailfusionai%26utm_medium%3Dwebsite%26utm_campaign%3Dquest_growth_highschool%26utm_content%3Dhighschool'}


def buttons(place):
    return ''.join(f'<a class="growth-button{" secondary" if k == "google" else ""}" href="{v}" data-audience="highschool" data-placement="{place}" data-store="{k}">{"iPhone・iPad" if k == "apple" else "Android"}で始める</a>' for k, v in store.items())


def body():
    rows = ''.join(f'<tr><th scope="row"><a href="/quest/highschool/{s["id"]}/">{s["name"]}</a></th><td>{s["units"]}単元</td><td>{s["questions"]:,}問</td><td><span class="growth-mobile-label">主な内容</span>{s["blurb"]}</td></tr>' for s in HS)
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    return f'''<main id="main" class="growth-page"><nav class="growth-breadcrumb" aria-label="パンくず"><div class="growth-wrap"><a href="/quest/">合格！クエスト</a><span aria-hidden="true"> / </span><span>高校受験</span></div></nav>
<section class="growth-hero hs-hero"><img class="hs-hero-art" src="/assets/home/scene-hs-1536.webp" srcset="/assets/home/scene-hs-768.webp 768w, /assets/home/scene-hs-1536.webp 1536w" sizes="100vw" width="1536" height="1024" alt="" fetchpriority="high"><div class="growth-wrap"><div class="hs-hero-card"><span class="growth-kicker">高校受験｜合格！クエスト</span><h1>高校受験の5教科、<br>絵を見て、わかる。</h1><p class="growth-lead">数学・英語・国語・理科・社会。中1の復習から難関校の発展まで、1問ずつ、絵と解説で。</p><div class="growth-actions"><a class="growth-button" href="#gallery" data-audience="highschool" data-placement="hero">問題と単元を見る</a><a class="growth-button secondary" href="#download" data-audience="highschool" data-placement="hero">アプリで始める</a></div></div></div></section>
{ug.mark(ug.hub('high'))}
<section class="growth-section soft"><div class="growth-wrap"><h2>5教科の収録内容</h2><div class="growth-table-wrap"><table class="growth-table"><caption>高校受験の5教科（{DATE_JA}確認、無料・Pro対象を含む）</caption><thead><tr><th scope="col">教科</th><th scope="col">単元</th><th scope="col">問題</th><th scope="col">主な内容</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>
<section class="growth-section"><div class="growth-wrap"><h2>部活のあとでも、1問から。</h2><div class="growth-flow"><article><h3>習った単元を選ぶ</h3><p>学校や塾で習ったところ、テストで間違えたところ。単元を1つ選んで始めます。</p></article><article><h3>絵を見て、答える</h3><p>タップするとすぐ答え合わせ。絵が「なぜそうなるか」の絵に変わります。</p></article><article><h3>まちがいだけ解き直す</h3><p>まちがえた問題は自動で集まります。入試までに、苦手をひとつずつ減らせます。</p></article></div></div></section>
<section class="growth-section soft"><div class="growth-wrap"><h2>始める前に知りたいこと</h2><div class="growth-faq faq">{faq}</div></div></section>
<section class="growth-section" id="download"><div class="growth-wrap"><h2>きょう習った単元から、始めよう。</h2><p class="growth-section-lead">ダウンロード無料。教材の一覧で「高校入試」の教科を選べます。</p><div class="growth-actions">{buttons("growth-download")}</div><p class="growth-note">アプリ内課金あり。無料範囲、図鑑・画像の対応、利用できる問題・プランは教材や配信版で異なります。現在の利用範囲と価格はアプリ内でご確認ください。</p></div></section></main>'''


def page():
    text = (ROOT / 'quest/university/index.html').read_text()
    text = re.sub(r'<main id="main".*?</main>', lambda m: body(), text, flags=re.S)
    text = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', text)
    text = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + DESC, text)
    text = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + TITLE, text)
    text = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + DESC, text)
    text = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + URL, text)
    text = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + URL, text)
    text = text.replace('data-course="university"', 'data-course="highschool"')
    graph = [{'@type': 'WebPage', '@id': URL + '#page', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'ja', 'dateModified': DATE, 'isPartOf': {'@id': 'https://trailfusionai.com/#site'}},
             {'@type': 'SoftwareApplication', '@id': 'https://trailfusionai.com/quest/#app', 'name': '合格！クエスト', 'applicationCategory': 'EducationalApplication', 'operatingSystem': 'iOS, iPadOS, Android', 'url': 'https://trailfusionai.com/quest/',
              'downloadUrl': ['https://apps.apple.com/jp/app/id6775411516', 'https://play.google.com/store/apps/details?id=com.gokakushakaiquest.app'], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}},
             {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '合格！クエスト', 'item': 'https://trailfusionai.com/quest/'}, {'@type': 'ListItem', 'position': 2, 'name': '高校受験', 'item': URL}]},
             {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]
    text = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>', text, count=1, flags=re.S)
    text = re.sub(r'<!-- quest-material:assets:start -->.*?<!-- quest-material:assets:end -->', '', text, flags=re.S)
    text = re.sub(r'<!-- quest-gallery:assets:start -->.*?<!-- quest-gallery:assets:end -->', '', text, flags=re.S)
    return text.replace('</head>', ug.head_assets() + '</head>', 1)
