"""Facts and copy used by the animated Japanese home page and /quest/highschool/."""
DATE = '2026-12-20'
DATE_JA = '2026年12月20日'
# App Store Japan, iTunes lookup on DATE: rating (one decimal), number of ratings, last update.
STORE = {'quest': ('4.4', 164, '2026-12-13'), 'car-concierge': ('4.9', 8, '2026-12-15'), 'reelmake': ('4.6', 8, '2026-12-16'),
         'voicelink': ('5.0', 3, '2026-10-21'), 'buddytalk': ('5.0', 6, '2026-11-07'), 'wood-golem': ('5.0', 7, '2025-02-10'),
         'hacking-timer': ('5.0', 1, '2026-11-11')}
APP_COUNT = 13
# Released courses (config: quest_platform release-policy.json, 27 ids). Order is used by the logo belt.
COURSES = [
    ('j-science', '中学受験 理科'), ('j-social', '中学受験 社会'), ('j-kokugo', '中学受験 国語'), ('j-math', '中学受験 算数'),
    ('h-math', '高校入試 数学'), ('h-english', '高校入試 英語'), ('h-kokugo', '高校入試 国語'), ('h-science', '高校入試 理科'), ('h-social', '高校入試 社会'),
    ('u-eng', '共通テスト 英語'), ('u-math', '数学ⅠA'), ('u-info', '情報Ⅰ'), ('u-phys', '物理'), ('u-chem', '化学'), ('u-bio', '生物'),
    ('u-jhist', '日本史'), ('u-whist', '世界史'), ('u-geo', '地理'), ('u-civics', '公共・政経'),
    ('takken', '宅建士'), ('fp', 'FP'), ('boki', '簿記'), ('itpass', 'ITパスポート'), ('spi3', 'SPI3'), ('driver', '運転免許'),
    ('japanese', '日本語'), ('english', '英語')]
# Counts: content/generated/release-manifest.json (uniqueQuestionCount / units) of the released app.
HS = [
    dict(id='math', name='数学', units=48, questions=7400, color='#2f7fd6', kind='hsm-linear-function-l40-q07', unit='一次関数',
         q='一次関数のグラフはy軸と点(0,−3)で交わり、点(2,1)を通る。この一次関数の式はどれか。', options=['y=−2x−3', 'y=2x+3', 'y=2x−3', 'y=−2x+3'], a=2,
         why='切片は−3。xが2増えるとyは4増えるので、傾きは2。', blurb='数と式・関数・図形・データの活用から、融合問題まで。'),
    dict(id='english', name='英語', units=58, questions=8520, color='#1f9463', kind='hse-first-progressive-l40-q01', unit='現在進行形',
         q='Look at me! I ___ a picture of the garden now.', options=['am drawing', 'is drawing', 'are drawing', 'am draw'], a=0,
         why='主語が I で「今まさに」描いているので、am ＋ drawing。', blurb='単語・中1〜中3の文法・会話・長文・リスニング・英作文。'),
    dict(id='kokugo', name='国語', units=50, questions=7320, color='#c0562a', kind='hsj-goi-kanyo-l40-q21', unit='慣用句・ことわざ',
         q='「類は友を呼ぶ」とは対照的に、兄弟は「犬猿の仲」だと言われる。後の慣用句の意味はどれか。',
         options=['仲が非常に悪いこと', '好みが非常に似ること', '仲が非常に良いこと', '互いに無関心なこと'], a=0,
         why='犬猿の仲は、互いに反りが合わず、仲がとても悪いこと。', blurb='漢字・語句・文法・説明文・小説・古文・漢文・作文。'),
    dict(id='science', name='理科', units=55, questions=8960, color='#6d5bd0', kind='hsc-earth-diurnal-l40-q09', unit='天体の一日の動き',
         q='日本で東の空から昇り、西の空に沈む星を観察した。このような一日の見かけの動きを何というか。', options=['日周運動', '年周運動', '地球公転', '歳差運動'], a=0,
         why='地球が自転するので、星は一日のうちに東から西へ動いて見える。', blurb='物理・化学・生物・地学に、計算問題と科学技術。'),
    dict(id='social', name='社会', units=65, questions=9480, color='#b3702a', kind='hss-his-europe-unification-l40-q18', unit='ヨーロッパ人の来航',
         q='ヨーロッパで宗教改革が進んだ時代、日本がポルトガルやスペインの商人と行った貿易はどれか。', options=['勘合貿易', '朱印船貿易', '日宋貿易', '南蛮貿易'], a=3,
         why='戦国時代以降に、ポルトガルやスペインの商人と行ったのが南蛮貿易。', blurb='地理30・歴史19・公民15単元と、分野をまたぐ融合。'),
]
QUIZ = [
    dict(tag='中学受験・理科', q='顕微鏡でプレパラートをのせる場所はどれ？', options=['鏡筒', 'ステージ', '接眼レンズ', '反射鏡'], a=1,
         why='ステージは、プレパラートを平らに置いて固定する台です。', before='/assets/quest/learning-microscope-before.webp', after='/assets/quest/learning-microscope-after.webp'),
    dict(tag='高校受験・社会', q='刃がいくつかに分かれた備中ぐわは、何をする農具？', options=['土を耕す', '穂を脱穀する', '米を精白する', '苗を運搬する'], a=0,
         why='先が分かれたくわで、田畑を耕すのに使われました。', before='/assets/home/q/hss-his-edo-industry-culture-l40-q29-before.webp', after='/assets/home/q/hss-his-edo-industry-culture-l40-q29-after.webp'),
    dict(tag='高校受験・理科', q='ヨウ素液で青紫色になった葉。デンプンのもとになる気体は？', options=['二酸化炭素', '酸素ガス', '窒素ガス', '水素ガス'], a=0,
         why='光合成では、光を使って水と二酸化炭素から養分をつくります。', before='/assets/home/q/hsc-bio-photosynthesis-l40-q01-before.webp', after='/assets/home/q/hsc-bio-photosynthesis-l40-q01-after.webp'),
]
GOALS = [
    dict(id='junior', name='中学受験', sub='小学生', color='#246ac0', img='/assets/quest/materials/01-junior-learning', href='/quest/juken/', route='school',
         text='理科・社会・国語・算数の4教科。図鑑で理解して、問題で確かめる。', extra=[('/quest/study/science-observation/', '理科の例題を3問')]),
    dict(id='high', name='高校受験', sub='中学生', color='#c23a6b', img='/assets/home/scene-hs', href='/quest/highschool/', route='highschool', new=True,
         text='数学・英語・国語・理科・社会の5教科。中1の復習から難関校の発展まで。', extra=[('#highschool', '5教科の問題を見る')]),
    dict(id='univ', name='大学受験', sub='高校生', color='#11796d', img='/assets/quest/materials/02-university-learning', href='/quest/university/', route='university',
         text='共通テストに向けた10教材。英語・数学ⅠA・情報Ⅰ・理科3科目・地歴公民。', extra=[('/quest/study/information-binary/', '情報Ⅰの例題を3問')]),
    dict(id='work', name='資格・就職', sub='大人', color='#7950a8', img='/assets/quest/materials/03-qualification-learning', href='/quest/qualifications/', route='qualification',
         text='宅建士・FP・簿記・ITパスポート・SPI3。すきま時間に一問ずつ。', extra=[('/quest/study/bookkeeping-journal/', '簿記の例題を3問')]),
    dict(id='lang', name='語学', sub='みんな', color='#956117', img='/assets/home/scene-lang', href='/quest/languages/', route='language',
         text='英語と、日本語を学ぶ人のための日本語。ことばが増えるほど、世界が広がる。', extra=[]),
]
# Kingdom stage: (sprite, column, row, size in tiles). 14x14 tiles, palace in the middle 6x6.
CITY = [('c_castle', 0, 0, 3), ('c_st_science_2', 4, .5, 2), ('c_ferris_wheel', 7.5, .5, 2), ('c_rocket', 11, 0, 3),
        ('c_st_math_2', .5, 4, 2), ('c_library', .5, 7.5, 2), ('c_w_himeji', 0, 11, 3), ('c_observatory', 11.5, 4, 2), ('c_st_social_2', 11.5, 7.5, 2),
        ('c_st_kokugo_2', 4, 11.5, 2), ('c_st_english_2', 7.5, 11.5, 2), ('c_hr_cosmic_library', 11, 11, 3)]
CITY_SMALL = [('c_sakura', 2.8, .2), ('c_tree', 6.4, .2), ('c_tree', 10, .4), ('c_sakura', .2, 6.4), ('c_tree', .4, 10), ('c_tree', 13, 6.4), ('c_sakura', 13, 10),
              ('c_sakura', 6.4, 13), ('c_tree', 10, 13), ('c_sakura', 3, 13.1), ('c_tree', 13.1, 3)]
# native sprite size and base-centre anchor (apps/mobile/assets/city/kit/manifest.json)
SPRITE = {'c_castle': (543, 408, 271, 270), 'c_st_science_2': (365, 281, 182, 188), 'c_ferris_wheel': (370, 356, 182, 263), 'c_rocket': (543, 562, 271, 424), 'c_st_math_2': (365, 293, 182, 200), 'c_library': (365, 263, 182, 170), 'c_w_himeji': (543, 349, 271, 211), 'c_observatory': (410, 347, 182, 254), 'c_st_social_2': (365, 269, 182, 176), 'c_st_kokugo_2': (365, 268, 182, 175), 'c_st_english_2': (365, 199, 182, 106), 'c_hr_cosmic_library': (543, 456, 271, 318), 'c_sakura': (231, 210, 82, 178), 'c_tree': (258, 235, 90, 196), 'sym_1': (724, 376, 361, 193), 'sym_5': (724, 455, 361, 272), 'sym_18': (1702, 1108, 814, 699), 'sym_30': (1663, 1660, 814, 1159)}
