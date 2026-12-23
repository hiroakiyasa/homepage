"""Bring the hand-kept Quest copy up to the 27 released courses (2026-12-20): adds the high-school entrance
courses and the four newer university courses. Idempotent; every replacement is an exact, reviewed string.

  python3 scripts/quest/courses27.py          write
  python3 scripts/quest/courses27.py --check  list pages that still need it
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
U10 = '英語・数学ⅠA・情報Ⅰ・物理・化学・生物・日本史・世界史・地理・公共／政治・経済'
DAY, OLD_DAY = '2026年12月20日', '2026年11月21日'

EVERYWHERE = [
    ('<a href="/quest/university/">大学受験の6科目</a>', '<a href="/quest/highschool/">高校受験の5教科</a><a href="/quest/university/">大学受験の10教材</a>'),
    ('<a href="/quest/university/">大学受験の6科目に戻る →</a>', '<a href="/quest/university/">大学受験の教材に戻る →</a>'),
    ('38単元7,964問', '59単元8,615問'), ('38単元・7,964問', '59単元・8,615問'), ('理科7,964問', '理科8,615問'), ('4分野。7,964問', '4分野。8,615問'),
    ('<dt>問題</dt><dd>7,964', '<dt>問題</dt><dd>8,615'), ('<b>7,964</b>問', '<b>8,615</b>問'),
    ('38単元</td><td>7,964問', '59単元</td><td>8,615問'),
]
ROUTE = ('<a class="growth-route" style="--route-accent:#c23a6b" href="/quest/highschool/" data-growth-route="highschool"><strong>高校受験<span aria-hidden="true"> →</span></strong>'
         '<small>数学・英語・国語・理科・社会</small></a>')
UNI_ROUTE = '<a class="growth-route" style="--route-accent:#11796d" href="/quest/university/"'
NEW_LINKS = ''.join(f'<a href="/quest/university/{k}/" data-growth-route="university">{n}</a>' for k, n in (('english', '英語'), ('biology', '生物'), ('world-history', '世界史'), ('civics', '公共・政経')))
PAGES = {
    'quest/index.html': [
        ('中学受験4科、大学受験6科目、資格・就職、語学の18教材をひとつのアプリで。', '中学受験4科、高校受験5教科、大学受験10教材、資格・就職、語学の27教材をひとつのアプリで。'),
        ('合格！クエスト｜中学受験4科・大学受験・資格・語学を学ぶアプリ', '合格！クエスト｜中学受験・高校受験・大学受験・資格・語学を学ぶアプリ'),
        ('data-n="18">18</span><span class="mega-unit">', 'data-n="27">27</span><span class="mega-unit">'),
        (f'中学受験4科＋大学受験6科目＋資格・就職5教材＋語学2教材＋運転免許（{OLD_DAY}確認）', f'中学受験4科＋高校受験5教科＋大学受験10教材＋資格・就職5教材＋語学2教材＋運転免許（{DAY}確認）'),
        ('<span>18教材が、ひとつのアプリに！</span>', '<span>27教材が、ひとつのアプリに！</span>'),
        ('<p>18教材から選べます。', '<p>27教材から選べます。'),
        ('<div class="growth-route-grid growth-four-routes">', '<div class="growth-route-grid growth-four-routes growth-five-routes">'),
        (UNI_ROUTE, ROUTE + UNI_ROUTE),
        ('data-course="physics-kyotsu-japan">物理</a></nav>', 'data-course="physics-kyotsu-japan">物理</a>' + NEW_LINKS + '</nav>'),
        ('<div><dt>大学受験</dt><dd><span class="num" data-n="6">6</span><small>情報Ⅰ・数学ⅠA・地理ほか</small></dd></div>',
         '<div><dt>高校受験</dt><dd><span class="num" data-n="5">5</span><small>数学・英語・国語・理科・社会</small></dd></div><div><dt>大学受験</dt><dd><span class="num" data-n="10">10</span><small>英語・数学ⅠA・情報Ⅰほか</small></dd></div>'),
        (f'教材の分類は{OLD_DAY}確認。', f'教材の分類は{DAY}確認。'),
        ('<h2>大学受験の6科目も、<br>同じアプリから。</h2>', '<h2>大学受験の教材も、<br>同じアプリから。</h2>'),
        ('"name": "大学受験の6科目"', '"name": "大学受験の教材（6科目のガイド）"'),
    ],
    'quest/university/index.html': [
        ('大学受験・共通テストの勉強アプリ｜6科目を単元別に復習｜合格！クエスト', '大学受験・共通テストの勉強アプリ｜10教材を単元別に復習｜合格！クエスト'),
        ('大学受験向けの情報Ⅰ・数学ⅠA・地理・日本史・化学・物理を、短い問題と解説、まちがい直しで復習。', f'大学受験向けの{U10}を、短い問題と絵の解説、まちがい直しで復習。'),
        ('<p class="growth-lead">情報Ⅰ・数学ⅠA・地理・日本史・化学・物理。<br>', f'<p class="growth-lead">{U10}。<br>'),
        ('情報Ⅰ・数学ⅠA・地理・日本史・化学・物理の6科目があります。中学受験の4科とは別の教材です。各科目のページで収録単元を確認できます。',
         f'{U10}の10教材があります。中学受験・高校受験の教材とは別です。このページで、すべての収録単元を確認できます。'),
        ('現在学べる大学受験の6科目をご紹介しています。気になる科目から、収録単元を確認できます。', '現在学べる大学受験の10教材をご紹介しています。気になる科目から、収録単元を確認できます。'),
        ('<h2>6科目の収録範囲を比べる</h2><p class="growth-section-lead">6科目で学べるのは、315の学習単元と4回の数学ⅠAオリジナル模試。合計319項目の内容を、各科目のページで確認できます。</p>',
         '<h2>10教材の収録範囲を比べる</h2><p class="growth-section-lead">538の学習単元と、4回の数学ⅠAオリジナル模試があります。</p>'),
        (f'<caption>学べる科目と収録内容（{OLD_DAY}確認）</caption>', f'<caption>学べる科目と収録内容（{DAY}確認）</caption>'),
        ('物理と社会</td></tr></tbody>', '物理と社会</td></tr>' + ''.join(
            f'<tr><th scope="row"><a href="/quest/university/{k}/">{n}</a></th><td>{u}単元</td><td><span class="growth-mobile-label">主な分野</span>{d}</td></tr>' for k, n, u, d in (
                ('english', '英語', 54, 'リーディング第1〜8問・リスニング第1〜6問に対応した読解と聞き取り、発音・語彙・文法の基礎'),
                ('biology', '生物', 50, '生命現象と物質・遺伝情報の発現と発生・環境応答・生態と環境・生物の進化'),
                ('world-history', '世界史', 60, '古代文明と帝国・諸地域世界の形成・近世・近代世界と大戦・現代世界の課題・歴史総合'),
                ('civics', '公共・政経', 59, '公共の扉・憲法と政治・法と司法・日本の経済・国際政治・国際経済'))) + '</tbody>'),
        ('この6科目は日本語で学ぶ教材です。', 'この10教材は、日本語の解説で学ぶ教材です。'),
        ('physics-kyotsu-japan">物理の収録単元を見る →</a></article></div>', 'physics-kyotsu-japan">物理の収録単元を見る →</a></article>' + ''.join(
            f'<article class="growth-course"><span class="growth-topic">大学受験・高校の復習</span><h3>{n}</h3><p>{d}</p><a class="growth-text-link" href="/quest/university/{k}/" data-growth-route="university">{n}の収録単元を見る →</a></article>' for k, n, d in (
                ('english', '英語', '発音・語彙・文法の基礎から、長文読解とリスニングまで。共通テストの大問ごとに単元を分けています。'),
                ('biology', '生物', '細胞・代謝・遺伝・環境応答・生態・進化。実験や図の読み取りを、絵で確かめながら復習します。'),
                ('world-history', '世界史', '古代文明から現代まで、歴史総合も。地域と時代のつながりを、場面の絵と問題で整理します。'),
                ('civics', '公共・政経', '公共の扉、憲法と政治、日本の経済、国際社会。制度の関係を図で見て、問題で確かめます。'))) + '</div>'),
    ],
    'quest/materials/index.html': [
        ('情報Ⅰ・数学ⅠA・地理・日本史・化学・物理の6科目です。高校の授業', f'{U10}の10教材です。このページでは、そのうち6科目の画像を紹介しています。高校の授業'),
        ('<a href="/quest/university/">大学受験の6科目の教材ガイドを見る →</a>', '<a href="/quest/university/">大学受験の10教材のガイドを見る →</a>'),
    ],
    'quest/juken/index.html': [(f'合格！クエストの中学受験4科（{OLD_DAY}確認', f'合格！クエストの中学受験4科（{DAY}確認')],
    'llms.txt': [
        ('## 合格！クエストの学習目的別ガイド（2026-11-21確認）', '## 合格！クエストの学習目的別ガイド（2026-12-20確認）'),
        ('中学受験4科、大学受験6科目、資格・就職5教材、語学2教材、運転免許の18教材を選べる', '中学受験4科、高校受験5教科、大学受験10教材、資格・就職5教材、語学2教材、運転免許の27教材を選べる'),
        ('- [大学受験の6科目](https://trailfusionai.com/quest/university/)：情報Ⅰ・数学ⅠA・地理・日本史・化学・物理。',
         '- [高校受験の5教科](https://trailfusionai.com/quest/highschool/)：数学・英語・国語・理科・社会、276単元・41,680問。中1の復習から難関校の発展まで。問題は自作で、過去問集ではありません。\n'
         f'- [大学受験の10教材](https://trailfusionai.com/quest/university/)：{U10}。'),
        ('旧スナップショットであり、18教材の現在の合計ではありません', '旧スナップショットであり、27教材の現在の合計ではありません'),
    ],
    'sitemap.xml': [('  <url><loc>https://trailfusionai.com/quest/university/</loc>', '  <url><loc>https://trailfusionai.com/quest/highschool/</loc><lastmod>2026-12-20</lastmod></url>\n  <url><loc>https://trailfusionai.com/quest/university/</loc>')],
}
DONE = {'sitemap.xml': 'quest/highschool/</loc>', 'quest/index.html': 'quest-keep:hero-copy:start', 'quest/university/index.html': '10教材を単元別に復習', 'llms.txt': '高校受験の5教科'}


def transform(rel, text):
    missing = []
    if not (rel in DONE and DONE[rel] in text):
        for old, new in PAGES.get(rel, []):
            if old not in text and new not in text:
                missing.append(old[:60])
            text = text.replace(old, new)
    if rel.endswith('.html'):
        for old, new in EVERYWHERE:
            text = text.replace(old, new)
    return text, missing


def main():
    check, changed = '--check' in sys.argv, []
    files = [*(ROOT / 'quest').rglob('*.html'), ROOT / 'llms.txt', ROOT / 'sitemap.xml']
    for path in sorted(files):
        rel = path.relative_to(ROOT).as_posix()
        if rel == 'quest/highschool/index.html':
            continue
        old = path.read_text()
        new, missing = transform(rel, old)
        if missing:
            print('not found in', rel, missing)
        if rel == 'sitemap.xml':
            new = re.sub(r'(<loc>https://trailfusionai\.com/(?:quest/(?:|juken/|university/|qualifications/|languages/))?</loc><lastmod>)2026-1[01]-\d\d', r'\g<1>2026-12-20', new)
        if new != old:
            changed.append(rel)
            if not check:
                path.write_text(new)
    print('need update' if check else 'updated', len(changed), changed)
    raise SystemExit(bool(check and changed))


if __name__ == '__main__':
    main()
