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

# ---- the home page: one entry per scene. Facts match each app's own page (href); real もち follows the maker's published notes only.
PURPOSES = [('learn', '学ぶ'), ('talk', '話す'), ('travel', '旅する'), ('make', 'つくる'), ('play', '遊ぶ')]
_B = '/assets/brand/'
APPS = [
    dict(id='quest', slug='quest', name='合格！クエスト', short='合格！クエスト', href='/quest/', icon=_B + 'quest/icon.webp', color='#1b5fd6', does='学ぶ', **{'for': ['learn', 'play']},
         apple=6775411516, google='com.gokakushakaiquest.app', os='iPhone・iPad・Android', system='iOS, Android', category='EducationalApplication',
         line='中学・高校・大学受験から資格、語学まで。絵と解説で学ぶ27教材。',
         title='絵で見て、わかる。<br>解くほど、街が育つ。', who='文字だけの問題集が続かない子にも、働きながら学ぶ大人にも。絵と解説で「なぜ」がわかり、正解がそのまま、自分の王国になります。',
         points=[('27教材を、ひとつに', '中学・高校・大学受験、資格、語学、運転免許。'), ('見て、聞いて、復習', '図鑑と読み上げ（対応する教材）。まちがいは、もう一度。'), ('コインで王国づくり', '城も観覧車も、学んだぶんだけ建ちます。')],
         note='iPhone・iPad・Android／ダウンロード無料・アプリ内課金と広告あり'),
    dict(id='emaki', slug='zennihon-emaki', name='全日本絵巻', short='全日本絵巻', href='/zennihon-emaki.html', icon='/assets/media/jikuu-japan/icon.webp', color='#b3201c', does='学ぶ', **{'for': ['learn', 'travel']},
         apple=6845878430, google_test='/zennihon-emaki.html#android', os='iPhone・iPad（iOS 16.4以降）', system='iOS, iPadOS', category='EducationalApplication', line='年を動かすと、日本の勢力図が変わる。213の合戦は3Dで。日本史の歴史地図。',
         title='日本の歴史が、<br>指先で動きだす。', who='年号の暗記でつまずいた人にも、城と戦国が好きな人にも。時代をえらぶと、その年の日本が地図に現れます。',
         points=[('勢力図が、年で動く', '縄文から明治まで、225の年の移り変わり。'), ('213の合戦を3Dで', '川中島も関ヶ原も、立体の戦場で。'), ('いま行ける史跡へ', '城・寺・古墳を、近い順に。')],
         note='iPhone・iPad（iOS 16.4以降）・Android（先行テスト版）／ダウンロード無料・広告なし・登録不要・アプリ内課金あり。背景はAIで描いた想像図です'),
    dict(id='car', slug='car-concierge', name='車旅コンシェルジュ', short='車旅コンシェルジュ', href='/car-concierge.html', icon=_B + 'car-concierge/icon.webp', color='#0f7f6a', does='旅する', **{'for': ['travel']},
         apple=6751795223, google_test='/android.html#car-concierge', os='iPhone・iPad', system='iOS', category='TravelApplication',
         line='休む場所、駐車料金、EV充電、次の目的地を、ひとつの地図で。',
         title='「どこに停める？」が、<br>一枚の地図で決まる。', who='知らない町で「どこに停めよう」と迷う人へ。いくつものアプリを行き来せず、走る前に次の一か所が決まります。',
         points=[('料金で、くらべる', '全国8万件以上の駐車場を、入庫・出庫の時刻で。'), ('道の駅 1,036か所', '温泉やEV充電もいっしょに探せます。'), ('走りたくなる道 273本', '絶景ロードと峠道、旅ログとスタンプも。')],
         note='iPhone・iPad・Android（先行テスト版）／無料・広告なし。PROは月額300円または年額1,900円'),
    dict(id='reel', slug='reelmake', name='Reel Make', short='Reel Make', href='/reelmake.html', icon=_B + 'reelmake/icon.webp', color='#d43d5e', does='つくる', **{'for': ['make']},
         apple=6779420680, google_test='/android.html#reelmake', os='iPhone・iPad', system='iOS', category='UtilitiesApplication',
         line='写真と動画を選ぶと、AIが台本・字幕・ナレーションつきの縦動画に。',
         title='写真を選ぶ。<br>あとは、動画になる。', who='お店や作品を伝えたいのに、編集の時間がない人へ。撮りためた写真が、声と字幕のついた縦動画に仕上がります。',
         points=[('構成から、おまかせ', '台本・字幕・ナレーション・BGMをAIがまとめます。'), ('声も話し方も選べる', '15言語のナレーションに対応。'), ('10の目的から', 'お店の紹介も、旅の思い出も。')],
         note='iPhone・iPad・Android（先行テスト版）／ダウンロード無料。無料は15秒まで、Proは45秒、MAXは90秒まで'),
    dict(id='voice', slug='voicelink', name='VoiceLink', short='VoiceLink', href='/voicelink.html', icon=_B + 'voicelink/icon.webp', color='#3b6ff0', does='話す', **{'for': ['talk', 'travel']},
         apple=6746684736, os='iPhone・iPad（iOS 26以降）', system='iOS', category='UtilitiesApplication',
         line='聞こえた言葉を、その場で訳す。会話を端末の外へ送らない翻訳。',
         title='電波のない場所でも、<br>言葉は通じる。', who='旅先や会議で、聞き取れずにうなずいてしまう人へ。話した声がすぐ文字になり、訳になって並びます。',
         points=[('端末の中だけで', '音声認識も翻訳も要約も、iPhoneの中で。'), ('20言語・機内モードでも', '言語データを入れておけば、オフラインで。'), ('向かい合って話せる', '画面の半分が相手を向く、対面モード。')],
         note='iPhone・iPad（iOS 26以降）／マイク翻訳は無料・登録不要・広告なし。Proは買い切り'),
    dict(id='mochi', slug='mochi', name='もちのへや', short='もちのへや', href='/mochi.html', icon=_B + 'mochi/icon.webp', color='#b4553f', does='話す', **{'for': ['talk', 'play']},
         apple=6826491845, os='iPhone・iPad（iOS 18以降）', system='iOS', category='UtilitiesApplication',
         line='もちもちの相棒と話して、気持ちをことばにする。',
         title='なんでもない話を、<br>聞いてくれる相棒。', who='だれかに話すほどではないけれど、ひとりでは少し重い日に。もちが、19の表情でうなずきます。',
         points=[('100のしぐさ', 'なでる、話す、いっしょに過ごす。'), ('気持ちが、ことばに', '1,000のことばのカードと、日記、気分カレンダー。'), ('録音は送らない', 'アカウント登録も、広告もありません。')],
         note='iPhone・iPad（iOS 18以降）／無料。クラウドAIとの会話は1日10回まで無料、対応機種のオフライン会話は回数制限なし'),
    dict(id='real', slug='real-mochi', name='リアルもち', short='リアルもち', href='/real-mochi/', icon='/assets/real-mochi/hero-m.webp', color='#7a6a58', does='開発中', **{'for': ['talk']},
         os='開発中・2027年 発売予定', line='「もちのへや」のもちを、机の上へ。手のひらサイズの相棒（画像は設計データから作ったイメージ）。'),
    dict(id='buddy', slug='buddytalk', name='BuddyTalk', short='BuddyTalk', href='/buddytalk.html', icon=_B + 'buddytalk/icon.webp', color='#d9552f', does='話す', **{'for': ['talk', 'learn']},
         apple=6744263274, google_test='/android.html#buddytalk', os='iPhone・iPad（iOS 17.6以降）', system='iOS, iPadOS', category='EducationalApplication',
         line='「Hi!」のひとことから始まる、AIとの英会話練習。',
         title='「Hi!」だけ言えたら、<br>もう会話ははじまる。', who='英語は習ったのに、いざとなると口が動かない人へ。まちがえても待ってくれる相手と、何度でも練習できます。',
         points=[('500の場面が無料', 'カフェ、駅、仕事。Proなら1,500場面。'), ('4つの助け舟', '修正・翻訳・単語・返事の提案。'), ('声でも、文字でも', '話せない場所では、文字で練習。')],
         note='iPhone・iPad（iOS 17.6以降）・Android（先行テスト版）／ダウンロード無料・広告なし・アプリ内課金あり'),
    dict(id='word', slug='word-blaster', name='ワードブラスター', short='ワードブラスター', href='/word-blaster.html', icon=_B + 'word-blaster/icon.webp', color='#6a4bd8', does='遊ぶ', **{'for': ['play', 'learn']},
         apple=6745741796, os='iPhone・iPad（iOS 18.4以降）', system='iOS', category='EducationalApplication',
         line='正しい訳で敵を撃つ、10言語の単語シューティング。',
         title='単語が、敵になって<br>飛んでくる。', who='単語帳は三日でやめてしまう人へ。訳を選んで撃つうちに、意味が残っていきます。',
         points=[('10言語の単語', '英語も韓国語もスペイン語も。'), ('レベルにそって', 'CEFR・JLPT・HSK・TOPIKのレベル別。'), ('ボス戦と復習モード', 'まちがえた単語は、もう一度出てきます。')],
         note='iPhone・iPad（iOS 18.4以降）／無料・広告あり（買い切りで広告なし）'),
]
SMALL = [
    dict(id='golem', slug='wood-golem', name='森のウッドゴーレム', short='ウッドゴーレム', href='/wood-golem.html', icon=_B + 'wood-golem/icon.webp', color='#5d7a2b', does='遊ぶ', **{'for': ['play']},
         apple=6739466549, os='iPhone・iPad', system='iOS', category='GameApplication', line='棒を1本抜くたびに局面が変わる、読み合いのパズル。',
         title='1本抜くと、<br>森が動く。', who='昔ながらの棒取りゲームに、小さなゴーレムの成長物語を重ねた戦略パズル。迷ったらヒントもあります。', note='iPhone・iPad／無料・広告あり（アプリ内購入で広告なし）'),
    dict(id='timer', slug='hacking-timer', name='ハッキングタイマー', short='ハッキングタイマー', href='/hacking-timer.html', icon=_B + 'hacking-timer/icon.webp', color='#2c7a86', does='整える', **{'for': ['learn', 'make']},
         apple=6746063846, os='Apple Watch（watchOS 11.4以降）', system='watchOS, iOS', category='UtilitiesApplication', line='30分か1時間ごとに、手首で時刻を知らせる時報。',
         title='時間の区切りを、<br>手首に。', who='集中すると時間を忘れる人へ。曜日と時間帯を選べば、仕事や勉強のあいだだけ、振動でそっと知らせます。', note='watchOS 11.4以降（iPhoneアプリはiOS 17以降）／登録・サブスクリプション不要'),
    dict(id='fp', slug='fp-quest', name='合格！FPクエスト', short='FPクエスト', href='/fp-quest.html', icon=_B + 'fp-quest/icon.webp', color='#b26a00', does='学ぶ', **{'for': ['learn']},
         apple=6812542387, os='iPhone・iPad', system='iOS', category='EducationalApplication', line='FPの6分野を、図解と読み上げで反復する資格学習。',
         title='お金のしくみを、<br>絵でほどく。', who='FP試験の6分野・3,840問。問題の場面と答えの理由を、図解と読み上げで確かめられます。', note='iPhone・iPad／ダウンロード無料・アプリ内課金あり'),
]
FAQ = [('TrailFusion AI はだれが運営していますか？', '湯浅 浩章による個人開発スタジオです。App Store に表示されるアプリの提供者名は「hiroaki yuasa」です。'),
       ('アプリは無料ですか？', 'すべて無料でダウンロードできます。一部の機能や教材はアプリ内課金です。内容と価格は各アプリの購入画面でご確認ください。'),
       ('Androidで使えるアプリはありますか？', '合格！クエストは Google Play からも使えます。そのほかのアプリは iPhone・iPad・Apple Watch 向けです。'),
       ('リアルもちは、もう買えますか？', 'まだ買えません。2027年の発売をめざして開発中です。価格・発売日・数量・販売地域は決まっていません。'),
       ('全日本絵巻は、もう使えますか？', 'はい。iPhone・iPad 版を <a href="https://apps.apple.com/jp/app/id6845878430">App Store</a> から無料でダウンロードできます。Android 版は先行テスト中で、<a href="/zennihon-emaki.html#android">3つの手順</a>で参加すると、Google Play から無料でダウンロードできます。'),
       ('問い合わせはどこからできますか？', 'サポートページ、またはメール（trailfusionai@gmail.com）からお問い合わせください。アプリ別の利用規約とプライバシーポリシーもサポートページにまとめています。'),
       ('キャンピングカーDIYや整備のページはどこにありますか？', 'このページの「つくっているのは、ひとりの親です。」から、キャンピングカーDIYの3Dの間取りと、3Dの整備ページを開けます。')]
