"""Words used by pages.py. Plain facts only: every number here is printed on the page itself, in the app's listing, or in the linked source."""

B = '｜TrailFusion AI'
C = ' | TrailFusion AI'
MORE = '<section class="sec more veil">'

PAGES = {
    'camping.html': dict(
        title='ハイエースの自作キャンピングカー｜3Dの間取りとDIY全23工程' + C,
        desc='200系ハイエースの荷室を、自分でキャンピングカーに仕上げた全23工程。7つの間取りを3Dで見比べ、寸法、内装、電装、8ナンバーまで実車の写真と動画で確かめられます。',
        blocks=[('<!-- /camping-motion:after -->', [
            ('h2', 'ハイエースの間取りは、どう選ぶ？'),
            ('p', '先に決めるのは、寝る人数と、車内で何をするかです。3Dスタジオに入っている7つの間取りを、寝床を基準に比べました。'),
            ('table', ['間取り', '寝る人数', '特徴'], [
                ['オーナー仕様', '大人2人＋子ども2人', '右側にスライドベッド、左後ろにシンク。仕事用の席と、組み立て式の上段ベッド'],
                ['ソロ・趣味', '1人', '格納できるシングルベッドと道具棚。中央は長い荷物のために空ける'],
                ['ノマドワーク', '1人', '寝床を片づけずに使える独立したデスクと、小さなキッチン'],
                ['ふたり旅', '2人', '昼はソファとテーブル、夜は通路側へ広げるダブルベッド'],
                ['ファミリー', '大人2人＋子ども2人', 'スライド式の大人ベッドと、昼は外せる子ども用の上段'],
                ['大家族・ロング', '車内4人', 'コの字ベンチと昇降テーブルで、停車中の団らんを優先'],
                ['スポーツ・キャンプ', '2人', '高床ベッドの下に、自転車や道具を積む']]),
            ('h3', '図面の寸法'),
            ('p', '3Dと平面図は、荷室の長さ3,540mm × 幅1,730mmで描いています。オーナー仕様は、調理台が2,000 × 500mm、ベッドが1,912 × 676mmで、寝るときに幅を1,200mmまで引き出します。車の年式や仕様で寸法は変わるので、作る前に自分の車を採寸してください。'),
            ('h2', 'ハイエースの自作について、よくある質問'),
            ('faq', [
                ('ハイエースのキャンピングカーは、自分で作れますか。', '作れます。このページの車は、荷室の採寸から床、断熱、木張り、家具、電装、最後の確認まで、23の工程に分けて自作しました。電気、燃焼器具、車体への穴あけ、登録の変更は、専門店や管轄の窓口に確かめながら進めてください。'),
                ('内装は、どの順番で進めますか。', '床の型取りと下地、床材、天井と側面の制振、断熱、配線、木張り、家具の順です。壁を張ると後から触れなくなるので、断熱と配線を先に済ませます。'),
                ('サブバッテリーと充電は、どんな構成ですか。', 'オーナー仕様は、12V・200Ahのサブバッテリーを、175Wのソーラー、走行充電、外部100Vの3系統で充電します。必要な容量は、使う家電の消費電力と時間を足して決めます。'),
                ('8ナンバーにするには、何が必要ですか。', '寝床、給排水、炊事の設備を国の基準に合わせ、構造等変更検査を受けます。寸法の一覧と出典は、制作ガイドの8ナンバーの章にまとめています。'),
                ('費用はどれくらいかかりますか。', '制作ガイドの費用の章に、段階別の目安を載せています。材料や機器の価格は変わるので、作る前に見積もり直してください。')]),
            ('links', [('/camping-guide.html', 'ハイエースDIYキャンピングカーの作り方（11章）'), ('/camping-guide.html#interior', '内装の仕上げ方'), ('/camping-guide.html#electrical', 'サブバッテリーと電装'),
                       ('/camping-guide.html#registration', '8ナンバーの設備と構造変更'), ('/camping-guide.html#costs', 'DIYの費用と失敗例'), ('/maintenance.html', 'ハイエースの整備ガイド')]),
            ('date',)])]),
    'camping-guide.html': dict(
        title='ハイエースDIYキャンピングカーの作り方｜内装・電装・費用・8ナンバー' + C,
        desc='ハイエース200系を自作キャンピングカーにする手順を、ベース車選びから内装、サブバッテリー、8ナンバーの構造変更まで順番に解説。DIY費用の目安は床とベッドだけで5〜10万円、標準で15〜25万円です。',
        blocks=[('<!-- CLOSING / CTA -->', [
            ('h2', 'ハイエースのDIYについて、よくある質問'),
            ('faq', [
                ('ハイエースをDIYでキャンピングカーにする費用は？', '床とベッドキットだけなら5〜10万円、断熱・床・ベッド・電源までの標準的な仕様で15〜25万円、キッチンと収納を加えて30〜50万円、全面の断熱と家具、電装をそろえると50〜100万円以上が目安です。車両の価格は含みません。このガイドを書いた当時の目安なので、作る前に見積もり直してください。'),
                ('作るのに、どれくらい時間がかかりますか。', '制振、断熱、床下地、先行配線までの基礎工事で40〜60時間、週末の作業なら3〜5週が目安です。内装の仕上げは7〜10日ほど見ておきます。'),
                ('どの作業から始めますか。', '断熱、床、電源、家具の順です。壁や家具を付けた後で断熱をやり直すと、全部外すことになります。'),
                ('初めて作るなら、どのボディが向いていますか。', '標準ボディのハイルーフです。室内高が1,825mmあり、立って動けます。全高は2,285mmなので、高さ2.1m制限の立体駐車場には入れません。'),
                ('8ナンバー（キャンピング車）の条件は？', '乗車定員の3分の1以上の大人用の寝床、10L以上の給水タンクと排水タンク、調理台とコンロなどの炊事設備が必要です。寸法と出典は、このページの8ナンバーの章の表で確かめられます。'),
                ('3Dで間取りを見られますか。', '見られます。「ハイエースの自作キャンピングカー」のページで、7つの間取りと23の製作工程を3Dで動かせます。')]),
            ('links', [('/camping.html', '3Dで7つの間取りと23工程を見る'), ('/maintenance.html', 'ハイエース200系の整備ガイド'), ('/car-concierge.html', '車中泊の場所を探すアプリ'), ('/drive-routes/list/', '絶景ロード273本の一覧'), ('/about/', 'このガイドを書いた人')]),
            ('date',)])]),
    'maintenance.html': dict(
        title='ハイエース整備ガイド｜200系ディーゼルの部品と点検・整備記録' + C,
        desc='ハイエース200系の整備を、動く3Dで学べるガイド。1KD・1GDディーゼルと1TR・2TRガソリンの部品54点の役割、点検の流れ、不調の目安を確かめ、整備記録をブラウザに残せます。',
        blocks=[('<section class="mt-sources"', [
            ('h2', 'ハイエースの整備で、よくある質問'),
            ('faq', [
                ('200系ハイエースのエンジンは、どこにありますか。', '前席の下です。オイルや冷却水の点検も、座席まわりを開けて行います。点検口の開け方は年式とシートの仕様で違うので、取扱説明書で確かめてください。'),
                ('ディーゼルでは、どの部品を見られますか。', 'コモンレール、インジェクター、サプライポンプ（SCV）、燃料フィルター、ターボ、EGR、グロープラグ、DPR・DPFなどです。部品を選ぶと、役割、よくある変化、点検の流れが出ます。1KDと1GDは切り替えて見られます。'),
                ('このページは、法定の点検整備記録簿の代わりになりますか。', 'なりません。ここに残せるのは、日付、走行距離、作業内容などの自分用の記録です。法定点検の記録簿は、整備工場などで別に作って保管してください。'),
                ('整備の記録は、どこに保存されますか。', '使っているブラウザの中だけに保存します。サーバーには送りません。機種を変える前に、「記録を書き出す」でファイルに残してください。'),
                ('自分で整備してもよいですか。', 'オイル量や冷却水、タイヤの空気圧などの日常点検から始めてください。ブレーキ、燃料、足まわりなど安全に関わる分解は、整備工場に頼んでください。締付トルクや油量は、年式に合う整備書で確かめます。')]),
            ('h3', '作業ごとの資料'),
            ('p', 'ラジエーター、オルタネーター、タイミングベルトなど、作業別にまとめたPDFもあります。個人の記録なので、実車の作業では整備書を優先してください。'),
            ('links', [('/document/', '整備の資料（PDF）を選ぶ'), ('/camping.html', 'ハイエースの自作キャンピングカーを3Dで見る'), ('/camping-guide.html#base-car', 'ベース車とエンジンの選び方'), ('/camping-guide.html#electrical', 'サブバッテリーと電装の作り方')]),
            ('date',)])]),
    'garage/index.html': dict(blocks=[('</main>', [
        ('h2', 'つくり方と、走る前の下調べ'),
        ('h3', 'ハイエースをDIYする'),
        ('p', '自作の手順は<a href="/camping-guide.html">ハイエースDIYキャンピングカーの作り方</a>に、完成した車の間取りは<a href="/camping.html">3Dのページ</a>にあります。'),
        ('links', [('/camping-guide.html#foundation', '基礎工事（制振・断熱・床下地）'), ('/camping-guide.html#interior', '内装の仕上げ'), ('/camping-guide.html#electrical', 'サブバッテリー'), ('/camping-guide.html#registration', '8ナンバー'), ('/camping-guide.html#costs', '費用の目安')]),
        ('h3', '車を停める場所の料金を調べる'),
        ('p', '駐車場の料金相場を、都道府県と市区ごとに見られます。'), ('parking',),
        ('h3', '走る道を選ぶ'), ('links', [('/drive-routes/list/', '絶景ロード・峠道273本の一覧'), ('/drive-routes/', '地図で道を探す')])])]),
    'travel/index.html': dict(
        title='車旅・車中泊の計画に使うアプリと地図｜絶景ロード273本' + C,
        desc='車中泊の場所探しに使える無料アプリ、全国273本の絶景ロードと峠道、都道府県別の駐車場料金相場をまとめた、車旅の入口です。ハイエースで47都道府県を走った経験から作りました。',
        text=[('<h1>次の週末を、少し遠くへ。</h1>', '<h1><small style="display:block;font-size:max(15px,.42em);line-height:1.7;margin-bottom:.3em">車旅と車中泊の入口</small>次の週末を、少し遠くへ。</h1>')],
        blocks=[('<section class="tf-section white">', [
            ('h2', '車旅の計画で、よくある質問'),
            ('faq', [
                ('車旅や車中泊に使えるアプリはありますか。', '「車旅コンシェルジュ」があります。RVパーク、道の駅、温泉、公共トイレ、駐車場、EV充電をひとつの地図で探せる、無料で広告のないiPhone・iPadアプリです。'),
                ('車中泊できる場所は、どう探しますか。', 'RVパークやキャンプ場など、宿泊を認めている施設から選びます。道の駅やSA・PAは休憩施設なので、仮眠と休憩の範囲で使い、各施設の案内に従ってください。'),
                ('旅先の駐車場料金は、事前にわかりますか。', '全国の駐車場料金相場のページで、都道府県と市区ごとの目安を見られます。停める時間に合わせて個々の駐車場を比べるときは、アプリを使ってください。'),
                ('景色のよい道は、どこで探せますか。', '絶景ロード図鑑に、絶景ロードと峠道を合わせて273本収録しています。地図でも、都道府県別の一覧でも探せます。')]),
            ('h3', '駐車場の料金相場を見る'), ('parking',),
            ('h3', '道と車のことを調べる'),
            ('links', [('/drive-routes/list/', '絶景ロード・峠道の一覧'), ('/camping-guide.html', 'ハイエースDIYキャンピングカーの作り方'), ('/maintenance.html', 'ハイエースの整備ガイド')]),
            ('date',)])]),
    'travel/story.html': dict(
        title='車旅から始まった物語｜ハイエースで47都道府県・約5万km' + C,
        desc='親子でハイエースに乗り、47都道府県、約5万kmを走った車旅の記録。北海道への車中泊の旅から、車旅コンシェルジュとTrailFusion AIが生まれるまでの話です。',
        blocks=[('<footer class="br-footer">', [
            ('h2', 'この旅の車と、走った道'),
            ('p', '旅に使ったハイエースは、内装から電装まで自分で作りました。作り方と、走りたくなる道の一覧を公開しています。'),
            ('links', [('/camping.html', '自作したハイエースを3Dで見る'), ('/camping-guide.html', 'ハイエースDIYキャンピングカーの作り方'), ('/drive-routes/list/', '絶景ロード273本の一覧'), ('/car-concierge.html', '車旅コンシェルジュ'), ('/about/', 'つくり手・湯浅浩章について')])])]),
    'drive-routes/index.html': dict(
        title='絶景ロード図鑑｜日本全国273本のドライブコースを地図で探す' + C,
        desc='日本全国の絶景ロード176本と峠道97本を、地図で探せる無料の図鑑です。距離、高低差、写真を見て、気になった道をそのままGoogleマップで開けます。現在地に近い順でも並べられます。',
        text=[('<a href="/travel/story.html">車旅の入口</a>', '<a href="/travel/">車旅の入口</a>')],
        raw=[('<ul aria-label="検索結果" class="results-list" id="resultsList">', '<nav aria-label="一覧と駐車場" style="display:flex;flex-wrap:wrap;gap:4px 16px;margin:8px 0;font-size:13px;font-weight:700"><a href="/drive-routes/list/" style="padding:6px 0;text-decoration:underline">県別の一覧表</a><a href="/car-concierge/parking/" style="padding:6px 0;text-decoration:underline">駐車場の料金相場</a></nav>')]),
    'partners/index.html': dict(blocks=[('</main>', [
        ('h2', '開発している人と、これまでの記録'),
        ('p', 'TrailFusion AIは、湯浅浩章（Hiro）が名古屋で開発している個人事業です。作っているものと、作るきっかけになった経験は、次のページで読めます。'),
        ('links', [('/about/', '開発者・湯浅浩章について'), ('/apps.html', '公開中のアプリ一覧'), ('/business/', '事業者情報'), ('/travel/story.html', '車旅から始まった物語')])])]),
    'hacking-timer.html': dict(
        title='Apple Watchで30分ごと・1時間ごとに知らせる時報アプリ ハッキングタイマー' + B,
        desc='Apple Watchに30分ごと、1時間ごとのお知らせ。平日だけ、朝から夜までなど曜日と時間帯を指定でき、ポモドーロのような区切りや休憩の合図にも使えます。ダウンロード無料、アカウント登録は不要です。',
        blocks=[(MORE, [('h2', '30分ごとのアラームについて、よくある質問'), ('faq', [
            ('Apple Watchで30分ごとにアラームを鳴らせますか。', '鳴らせます。Apple Watchでハッキングタイマーを開始すると、30分おき、または1時間おきに、止めるまで毎日くり返します。'),
            ('平日の朝8時30分から夜9時まで、30分おきに鳴らせますか。', '設定できます。「曜日と時間帯を指定」で平日、開始8:30、終了21:00、間隔30分を選びます。予約の数が多い設定は、アプリが先の分を順に補充します。補充の時期はwatchOSが決めるため、ときどきアプリを開いてください。'),
            ('iPhoneがなくても使えますか。', 'お知らせはApple Watchだけで行います。iPhoneにはアラームを登録しません。watchOS 11.4以降が必要です。'),
            ('アプリを消したのに、iPhoneで毎日アラームが鳴ります。', '以前の版がiPhoneに登録したアラームが残っている可能性があります。ハッキングタイマーをもう一度入れて、iPhoneで一度開くと解除します。'),
            ('音を出さずに使えますか。', '消音モードにすると、手首の振動だけで知らせます。集中モードの設定によっては、お知らせが届かないことがあります。'),
            ('料金はかかりますか。', 'ダウンロードは無料です。アカウント登録もサブスクリプションもいりません。')])])]),
    'mochi.html': dict(
        title='もちのへや｜声で話せるAIペットアプリ・会話は1日10回まで無料' + B,
        desc='もちもちの相棒「もち」に、今日のことを声で話せるiPhone・iPadのAIペットアプリ。クラウドAIとの会話は1日10回まで無料、お世話と日記も無料です。広告もアカウント登録もありません。',
        blocks=[(MORE, [('h2', 'AIペット「もち」について、よくある質問'), ('faq', [
            ('無料で話せますか。', 'クラウドAIとの会話は、1日10回まで無料です。対応する端末でオフラインモードを使うと、回数の制限なく無料で話せます。もっと話したいときは、月額・年額のProがあります。'),
            ('話した声は、どこかへ送られますか。', '声の録音は送りません。端末の中で文字にして、返事を作るのに必要な文字だけを送ります。サーバーは会話の内容を保存しません。'),
            ('子どもも使えますか。', 'こどもモードがあります。ことばがやさしくなり、課金の売り場は表示されません。'),
            ('会話のほかに、何ができますか。', '日記と気分の記録、着せかえ、3Dの部屋の模様がえができます。悩みに合わせて、1,000枚の「ことばのカード」から言葉を紹介します。'),
            ('どの端末で使えますか。', 'iOS 18以降のiPhoneと、iPadOS 18以降のiPadで使えます。')])])]),
    'wood-golem.html': dict(
        title='森のウッドゴーレム｜棒取りゲームの戦略パズル・無料アプリ' + B,
        desc='棒を抜く順番を読み合う、棒取りゲームの戦略パズルです。ステージを進むと、小さなウッドゴーレムが新しい力を得て成長します。迷ったらヒントを使えます。iPhone・iPad対応、ダウンロード無料。',
        blocks=[(MORE, [('h2', '棒取りパズルについて、よくある質問'), ('faq', [
            ('どんなゲームですか。', '並んだ棒を、どれから抜くか考えるパズルです。昔ながらの棒取りゲームの読み合いに、ウッドゴーレムの成長物語を重ねています。'),
            ('難しいときは、どうすればよいですか。', 'ヒントのボタンを押すと、次の一手の候補になる棒が点滅します。'),
            ('無料で遊べますか。', 'ダウンロードは無料です。アプリ内の購入で、広告を取り除けます。')])])]),
    'apps.html': dict(
        title='アプリ一覧｜学習・車旅・動画作成・通訳・AI英会話のiPhoneアプリ' + B,
        desc='受験と資格の学習、車旅の場所探し、ナレーション付き動画の作成、オフライン通訳、AI英会話など、TrailFusion AIが開発したアプリの一覧です。どれも無料でダウンロードできます。',
        raw=[('<div class="legacy">', '<p class="center" style="margin:36px 0 48px"><a class="btn btn-sub" href="/real-mochi/">体を持つ「リアルもち」を見る（開発中・2027年発売予定）</a></p>')]),
    'en/reelmake.html': dict(
        title='Reel Make | AI Photo to Video Maker with Narration and Captions' + C,
        desc='Reel Make turns photos and short clips into a vertical video with an AI script, narration, captions and music. Free exports run up to 30 seconds, on iPhone and iPad.',
        blocks=[(MORE, [('h2', 'Questions about making videos from photos'), ('faq', [
            ('Can I make a video from photos only?', 'Yes. Pick a few photos and the app orders them, writes a script, adds narration and captions, and exports a vertical 9:16 video.'),
            ('Do I need to record my own voice?', 'No. Choose one of up to 60 multilingual voices and set the tone and speed. You can preview the voice before export.'),
            ('Is Reel Make free?', 'It is free to download, and free exports run up to 30 seconds. Pro exports up to 45 seconds in 1080p without a watermark, and MAX up to 90 seconds. Both are auto-renewing subscriptions.'),
            ('Will it post to my accounts by itself?', 'No. Direct posting and scheduling work only if you choose to connect a social account.')])])]),
    'en/voicelink.html': dict(
        title='VoiceLink AI Translator | Offline Live Interpreter, 20 Languages' + C,
        desc='VoiceLink translates conversations in 20 languages entirely on your iPhone or iPad. After a one-time download it works offline, and microphone interpreting is free. No account and no ads.',
        blocks=[(MORE, [('h2', 'Questions about offline translation'), ('faq', [
            ('Does VoiceLink work without the internet?', 'Yes. Download the language model once, and speech recognition and translation then run on the device, even in airplane mode.'),
            ('Is my voice uploaded?', 'No. Speech recognition, translation and summaries all happen on your iPhone or iPad.'),
            ('Is it a subscription?', 'No. Microphone interpreting is free. VoiceLink Pro is a one-time purchase that supports Family Sharing.'),
            ('Which devices does it need?', 'An iPhone or iPad with iOS 26 or later. Interpreting audio from other apps needs iOS 27, and summaries need Apple Intelligence.')])])]),
    'en/buddytalk.html': dict(
        title='BuddyTalk | AI English Conversation Practice, 500 Free Scenes' + C,
        desc='Practise speaking English with AI partners by voice or text. 500 beginner scenes are free, with suggested replies and word meanings to help you start. For iPhone and iPad.',
        blocks=[(MORE, [('h2', 'Questions about practising English with AI'), ('faq', [
            ('Is BuddyTalk free?', '500 beginner scenes are free, with learning support on the first three replies of each conversation. BuddyTalk Pro is a monthly or yearly subscription that opens all 1,500 scenes, lessons and stories.'),
            ('Can beginners use it?', 'Yes. The first scenes are greetings, introductions and small talk, and suggested replies help when you are stuck.'),
            ('Do I talk to real people?', 'No. Your partners are AI characters. You can practise with one partner or two.'),
            ('Can I practise without speaking aloud?', 'Yes. You can type every reply instead.')])])]),
    'en/word-blaster.html': dict(
        title='Word Blaster | Free Vocabulary Shooting Game in 10 Languages' + C,
        desc='Learn vocabulary by shooting words out of the sky. Pick the right translation to fire, clear stages and bosses, and review missed words. Free with ads on iPhone and iPad.',
        blocks=[(MORE, [('h2', 'Questions about the game'), ('faq', [
            ('Is Word Blaster a typing game?', 'No. There is nothing to type. You see a word flying at you and tap the correct translation to shoot it down.'),
            ('Which languages can I learn?', 'English, Japanese, Chinese, Hindi, Spanish, Portuguese, Korean, French, German and Russian.'),
            ('Is it free?', 'Yes, with ads. A one-time purchase removes the ads.'),
            ('What happens to words I miss?', 'They are kept for review mode, so you can go over them again.')])])]),
    'en/hacking-timer.html': dict(
        title='Hacking Timer: Apple Watch Alerts Every 30 Minutes or Hourly' + C,
        desc='Get a tap on your wrist every 30 minutes or every hour on Apple Watch. Choose weekdays and hours for study, work blocks and breaks. Free to download, no account needed.',
        blocks=[(MORE, [('h2', 'Questions about repeating Apple Watch alarms'), ('faq', [
            ('Can my Apple Watch alert me every 30 minutes?', 'Yes. Start Hacking Timer on the watch and it repeats every 30 minutes, or every hour, until you stop it.'),
            ('Can it run on weekdays from 8:30 to 21:00 every 30 minutes?', 'Yes. Choose days and hours, weekdays, start 8:30, end 21:00 and a 30-minute interval. Large schedules are refilled by the app over time; watchOS decides when, so open the app now and then.'),
            ('Do I need my iPhone?', 'No. Alerts come from Apple Watch only, and the iPhone schedules nothing. watchOS 11.4 or later is required.'),
            ('I deleted the app but my iPhone still rings every day.', 'An alarm registered by an earlier version may remain. Install Hacking Timer again and open it once on the iPhone to remove it.'),
            ('Can I use it silently?', 'In Silent Mode you feel only the tap. A Focus may hold alerts back.'),
            ('Does it cost anything?', 'It is free to download, with no account and no subscription.')])])]),
    'en/mochi.html': dict(
        title='Mochi | An AI Pet You Can Talk To, with a Diary and Mood Calendar' + C,
        desc='Mochi is a soft little AI pet for iPhone and iPad. Talk about your day by voice and it listens and reacts. Ten cloud replies a day are free, with no ads and no account.',
        blocks=[(MORE, [('h2', 'Questions about talking with Mochi'), ('faq', [
            ('Is Mochi free?', 'Care, the diary and 10 cloud replies per day are free. Offline conversation on supported devices is free and unlimited. A Pro subscription raises the cloud limit.'),
            ('Is my voice recorded?', 'No audio is sent. Your voice becomes text on the device, and only the text needed for a reply goes through the server, which does not store conversations.'),
            ('Is it suitable for children?', 'Child mode uses simpler words and hides the shop.'),
            ('Which devices does it support?', 'iPhone with iOS 18 or later and iPad with iPadOS 18 or later.')])])]),
    'en/apps.html': dict(
        title='iPhone Apps for Learning, Video and Translation' + C,
        desc='All TrailFusion AI apps in English: Reel Make for narrated videos, VoiceLink for offline translation, BuddyTalk for speaking practice, plus Japanese Quest and English Quest.'),
    'en/diy/index.html': dict(
        title='HiAce Camper Van DIY | 3D Layouts and Build Guide' + C,
        desc='See how a Toyota HiAce becomes a self-built camper van: seven interior layouts in 3D, 23 build steps, and a guide to insulation, furniture, electrics and costs.',
        blocks=[('</main>', [('h2', 'Questions about building a HiAce camper'), ('faq', [
            ('Can I convert a Toyota HiAce into a camper myself?', 'Yes. The van shown here was built by its owner in 23 steps, from an empty cargo area to furniture and electrics. Leave gas, high-current wiring, body cutting and registration changes to qualified people, or check with them first.'),
            ('How big is the cargo area in the 3D model?', 'The model is drawn at 3,540 mm long and 1,730 mm wide. Measure your own van before cutting anything.'),
            ('How is the electrical system set up?', 'The owner’s van uses a 12 V 200 Ah battery charged by a 175 W solar panel, the alternator and shore power.'),
            ('Are the rules the same outside Japan?', 'No. The registration chapter covers Japanese rules only. Check the rules where the van is registered.')])])]),
}

# Pages whose "other apps" cards show the same App Store ratings as the home page (scripts/home/data.py).
HOME_RATINGS = ['fp-quest.html', 'wood-golem.html', 'hacking-timer.html']

# Pages whose first screen waited for the font list (about 200 KB). The text shows in the system font first, as display=swap already allowed.
LATE_FONTS = ['camping.html', 'camping-guide.html', 'travel/index.html', 'car-concierge.html', 'reelmake.html']
# Pages whose words live in their own build scripts.
IDS_ONLY = ['car-concierge.html', 'word-blaster.html', 'reelmake.html', 'voicelink.html', 'buddytalk.html', 'about/index.html', 'en/quest/index.html', 'drive-routes/list/index.html']
