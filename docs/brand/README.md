# TrailFusion ブランドサイト（2026-10-25 全面改修）

> **2026-11-15 最新の海外・言語方針:** Reel Make／VoiceLinkを主役に、既に統合済みのGokaku Quest内のJapanese Quest・English QuestとBuddyTalkを紹介する。主力4アプリ・5用途。公開対応UI言語のunion 35言語を静的ローカライズし、国内受験の教科・画像・合計教材数を海外主導線から外す。[実装と検証](global-20261115.md)。以下は2026-10-25時点の記録であり、「日本語＋英語だけ」「他言語を退役」「海外もQuest国内教材を主役」はこの最新指示に置き換わる。日本語本文・DIY/整備の方針は継続。

ユーザー指示「トップのコンセプトがわかりづらい。ハイエース整備やキャンピングカーの作り方は個人の趣味なので最適な配置に。
合格クエストのような美しく明るいデザインに全部作り変える。アプリが基本で、ど真ん中は合格クエスト。もちのへや・車旅コンシェルジュ・
Reel Make などを紹介し、TrailFusion というブランドとそのアプリに信頼感を持てるように」。言語は「日本語＋英語だけ」（ユーザー選択）。

## 構成

| URL | 役割 |
|---|---|
| `/` `/en/` | ブランドのトップ。ヒーロー（合格！クエストを「いちばんの自信作」として大きく）→ 数字（App Store の実データ）→ 合格！クエスト → もちのへや・車旅コンシェルジュ・Reel Make・VoiceLink → ほかのアプリ → 信頼のための約束 → つくり手とガレージ → FAQ → ダウンロード |
| `/apps.html` `/en/apps.html` | 全アプリのカタログ（分類で絞り込み・状態・ストア・規約/プライバシー/サポート）。以前の単科アプリ（理科・国語）は別枠 |
| `/about/` | つくり手（創業者の話・原則・数字）。旧ページの本文を新デザインで整理 |
| `/garage/` | **趣味の置き場**。車旅の記録・絶景ロード図鑑・キャンピングカーDIY・ハイエース整備。アプリとは分け、トップ下部とフッターから入る |
| `/camping.html` | キャンピングカーDIYの正規ページ。トップ・ガレージ・共通フッターから、3Dの間取りへ直接リンク |
| `/maintenance.html` | 整備の正規ページ。トップ・ガレージ・共通フッターから、3Dで愛車の仕組みを知る画面へ直接リンク |
| `/diy/` `/maintenance/` | 2026-11-15の指示で中継ページを廃止。それぞれ `/camping.html` `/maintenance.html` へ即時転送（noindex、サイトマップから除外）。英語ハブと制作ガイドは継続 |
| `/quest/` | 合格！クエストの専用サイト（`docs/quest/README.md`）。今回は変更なし |
| その他の330ページ | 本文はそのまま、ヘッダー・フッター・配色だけ新ブランドに差し替え。各ページの言語切り替え（`div.tf-extra`）は新ヘッダーへ移して残す |
| `/zh-hans/` ほか13言語 | 廃止。英語版への転送（noindex）。サイトマップからも外した |

## 作り方

```sh
python3 scripts/brand/prepare-assets.py --jyuken /Users/user/jyuken_sience --mochi ~/swift/MochiPet --garage <codex session/file>
python3 scripts/brand/build.py        # 新ページ生成＋既存ページのヘッダー差し替え＋転送＋sitemap/llms.txt（何度実行しても同じ結果）
python3 scripts/brand/make-og.py      # OG画像（Webフォントを読み込んだヒーロー）
python3 scripts/brand/check-static.py # 公開処理と同じ静的チェック
python3 scripts/brand/validate.py     # Chrome/WebKit・320/390/768/1440px・操作・JS無効
```

- 部品: `scripts/brand/brandsite.py`（アプリのデータ・ヘッダー・フッター・ページの雛形）、`home.py`（トップ）、`pages.py`（一覧・つくり手・ガレージ）。
  モジュール名を `site` にすると Python 標準の `site` と衝突する。
- スタイル: `assets/css/brand.css`（新ページ用＋既存ページの再配色）、`assets/js/brand.js`（メニュー・絞り込み・ストアのクリック計測）。
- 公開処理（`.github/workflows/deploy.yml`）はコミット済みのHTMLを検査するだけで書き換えない。旧来のデプロイ時CSS注入と15言語の再生成は削除した。

## 各ページの累計PVカウンター

- 通常の公開HTMLページには `/assets/js/visitor-counter.js` を読み込み、小さな `👁 PV` バッジをフッター直前（ドライブルート地図だけ上部）に表示する。クリックするとそのページの公開統計を表示する。
- `hits.sh` のページ別キーはURLのパスで決め、クエリ・ハッシュは区別しない。`/foo/` と `/foo/index.html` は同じキー。既存の `home` / `apps` / `maintenance` / `drive-routes` / `camping` カウンターは値を維持。既設のキャンピングDIYバッジは重複表示しない。
- 新しいページは導入後のアクセスから計測する。表示値はページ表示回数（PV）の参考値で、ユニーク訪問者数やGoogle Analytics 4の過去データではない。ブラウザによるブロックやボットにより誤差がある。バッジ画像は外部の `hits.sh` から読み込まれる。
- 再生成後は `node scripts/add-visitor-counters.mjs --write` で新規HTMLも含めて補完し、`node scripts/add-visitor-counters.mjs --check` で全ページを検査する。GitHub Pagesのデプロイもカウンター未設置のコンテンツページがあれば失敗させる。404と即時リダイレクトページは対象外。

## 数字と表現の根拠

- アプリの名前・版・更新日・評価: `docs/brand/store-snapshot.json`（iTunes lookup、App Store 日本、2026-10-25 取得）。公開中は同じ開発者アカウントの12本。
- 合格！クエストの問題数・図鑑ページ: `docs/quest/course-stats.json`。
- もちのへやは審査中のためストアリンクを出さず「審査中・まもなく公開」と表示。数にも含めない。
- 47都道府県・約5万km・家族の中学受験・親子の北海道旅は、旧「つくり手」ページの本人の文章から。
- 利用者の声・合格率・順位などは載せていない。アプリはすべて無料ダウンロード（一部アプリ内課金）。

## 画像

- 背景: Codex の画像生成（文字・人物なし）。`docs/brand/assets.json` に出典とSHA。ガレージの絵は実在の車種に似ない箱型バンで描き直した。
- アプリのアイコン・画面: App Store の公式素材、合格！クエストはアプリのアイコンと実画面、もちのへやはアプリのプロジェクトの素材。

## アプリの詳細ページ（2026-10-25 第2弾）

ユーザー指示「全てのセクションの裏側に、そのアプリやセクションを示す背景画像を」「各アプリの詳細ページも同じ高品質に」。

- 13アプリの詳細ページを新デザインで作り直した（`scripts/brand/detail.py`＋本文 `apps_content.py`）。構成は
  ヒーロー（アイコン・評価・実画面3枚）→ できること → 画面ギャラリー（App Store の画面を最大6枚、英語ページは米国ストアの英語画面）
  → 使い方・こんな方に → 料金・注意・規約リンク → ほかのアプリ → ダウンロード。英語版は11本（車旅コンシェルジュは日本のみ配信、理科・国語の単科は日本語のみ）。
- もちのへやは `/mochi.html` を新設（審査中・ストアリンクなし）。FPクエストは `/fp-quest.html` を新設。
- 本文は各アプリの App Store の説明文（日本・米国、2026-10-25取得）から。料金はストアに書かれている範囲だけ。
- **すべてのセクションに背景画像**: トップ・一覧・つくり手・ガレージ・詳細ページの各 `<section>` は `picture.bg` を持つ（`validate.py` が確認）。
  文字の読みやすさは `.veil`（白い半透明の層）で確保。背景はアプリごとに選ぶ（Reel Make＝写真とフィルムの机、VoiceLink＝世界地図、
  BuddyTalk＝カフェ、English Quest＝図書室、FP＝貯金箱、Word Blaster＝宇宙、ウッドゴーレム＝森、タイマー＝砂時計、理科＝顕微鏡、国語＝筆と和紙、
  もちのへや＝桃色のおへや、車旅＝海沿いの道と車中泊の車内、一覧＝模型の棚、FAQ＝丘のポスト、信頼＝紙飛行機）。合格！クエストの節は /quest/ の王国の絵を使う。
- 背景の生成は Codex。追加16＋1枚の出典とSHAは `docs/brand/assets.json`。

## SNS公式リンク（2026-12-20 改訂）

右下に固定していた「SNS」メニューは廃止。Instagram・TikTok・X・Threads・YouTube のロゴを、全コンテンツページのフッターに横一列で置く（日本語ページは日本語、他言語ページは英語の文言）。トップはさらにヒーローのボタン下と「公式SNS」節に大きく出す。ロゴは `assets/icons/social.svg`（Simple Icons, CC0。商標は各社のもの）。404と即時転送ページは除外。外部リンクは `noopener noreferrer`。

正本は `scripts/add-social-links.mjs`、デザインは `assets/css/social-nav.css`。ページ生成の後に `node scripts/add-social-links.mjs --write`、確認は `--check`。トップの節は `scripts/home/build.py` の `FOLLOW`。

## 未対応

- 英語版の無いページ: つくり手・ガレージ・車旅コンシェルジュ・理科／国語の単科。
- 合格！クエスト専用サイト（/quest/）は別の仕組み（`docs/quest/README.md`）で、今回は変更していない。

## 事業者情報・問い合わせ先（2026-12-02）

- 正本: `scripts/brand/business_info.py`。日本語 `/business/` と英語 `/en/business/` に、屋号・個人事業主/代表者・所在地・メール・電話・公式サイト・App Storeの販売元表示を掲載。
- 所在地は事業用の連絡先。来訪対応は行わない旨を明記し、法人・常駐事務所・対面サポートとは表現しない。
- 共通ブランドフッター、トップ・つくり手・サポートに問い合わせ導線を配置。対応するOrganization構造化データにも同じ公開連絡先を反映する。
- `build.py` の末尾で反映。問い合わせ情報だけを更新するときは `python scripts/brand/business_info.py` の後に `node scripts/add-social-links.mjs --write`。他の本文やストアリンクを再生成しない。
- 非日本語ページの事業者欄は `lang="en" dir="ltr" translate="no"` として英語で表示し、固有名詞・正式住所・番号を機械翻訳しない。通常の各言語の本文は維持する。

## 動くトップページ（2026-12-20）

日本語のトップ、`/quest/highschool/`、単元ギャラリーの作り方は [home-motion.md](home-motion.md)。ほかの生成スクリプトを流したあとは、最後に `unit_gallery.py` と `scripts/home/build.py` を実行する。

## 動くページ（2026-12-22〜23 刷新）の作り直し

`scripts/brand/build.py` を流すと、下のページは昔の雛形に戻る。流したあとは必ず最後に、それぞれの生成を実行する。

| ページ | 生成 | 説明 |
|---|---|---|
| `/car-concierge.html` | `python3 scripts/car/build.py` | `car-motion.md` |
| `/reelmake.html` | `python3 scripts/reelmake/build.py` | `reelmake-motion.md` |
| `/real-mochi/` | `python3 scripts/real-mochi/build.py` | `real-mochi.md` |
| `/voicelink.html` | `python3 scripts/voicelink/build.py` | `voicelink-motion.md` |
| `/buddytalk.html` | `python3 scripts/buddytalk/build.py` | `buddytalk-motion.md` |
| `/word-blaster.html` | `python3 scripts/word-blaster/build.py` | `word-blaster-motion.md` |
| `/about/` | `python3 scripts/about/build-story.py` | `about-motion.md` |
| `/camping.html` | `python3 scripts/camping/build.py` | `camping-motion.md` |
| `/maintenance.html` | `node scripts/maintenance/build.mjs` | `maintenance-motion.md` |
| `/drive-routes/list/` と地図の一覧 | `python3.13 scripts/seo/drive_routes.py` | スクリプトの冒頭 |
| **最後に必ず** | `python3.13 scripts/seo/pages.py` | 検索向けの title・説明・FAQ・リンク節・運営者の構造化データ。文言は `scripts/seo/pages_content.py`。`scripts/brand/build.py` や上の各コマンドの後に流す |

配信が「artifact が見つからない／複数ある」で失敗したら、失敗分の再実行はせず、1〜2分おいて `gh workflow run deploy.yml --ref master` で新しく流す。
