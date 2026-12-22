# トップページ（全アプリの案内）と /quest/（合格！クエストの紹介）

2026-12-23 に役割を分けました。トップは TrailFusion AI の全アプリを1場面ずつ紹介し、合格！クエストの成長ムービー・目的選び・単元ずかん・ミニクイズ・王国は `/quest/` にあります。外部ライブラリは使わず、素のCSSとJSだけで動かしています。

## トップの構成（`scripts/home/build.py`）

1. はじめの画面：アプリの主役7つが丘に並び、押すとその場面へ
2. 目次：全アプリの一覧と、目的（学ぶ・話す・旅する・つくる・遊ぶ）でしぼるボタン
3. 場面：合格！クエスト → 車旅コンシェルジュ → Reel Make → VoiceLink → もちのへや → リアルもち → BuddyTalk → ワードブラスター
4. ちいさなアプリ3本 → つくり手・DIY・整備 → 約束とよくある質問 → SNS

- 文面と事実は `scripts/home/data.py` の `APPS`・`SMALL`・`FAQ`。**アプリの詳細ページの値段・対応OS・機能を変えたら、ここも合わせる**
- title・説明・OG・構造化データ（WebSite・Organization・ItemList・FAQPage）も `build.py` が書く。FAQ は表示と同じデータから作る
- 場面は `position: sticky` で重なる。画面より高い場面は、JSが `--top` を負にして最後まで読めるようにする。目次のリンク先は、重ならない `<span class="at">` に置く
- リアルもちの画像は `/assets/real-mochi/hero.webp` の1枚だけ。開発中の但し書きは消さない
- 小さな切り抜き画像 `assets/home/cast/` は `python3.13 scripts/home/prepare-cast.py --mochi ~/swift/MochiPet/ArtSource`

## /quest/ の構成（`scripts/home/quest_page.py`）

- 動く場面はこのファイルが作る。以前からある節（収録数・4科・大学受験・料金・FAQ など）は `quest/index.html` の `<!-- quest-keep:名前:start/end -->` の中が正本で、そこを直接直す（`courses27.py`・`content_consistency.py` もここを書き換える）
- 印の外側の `<main>` は毎回作り直されるので、手で書いても消える
- 見た目は `assets/css/quest-landing.css`、動きは `assets/js/quest-landing.js`。`.ql` の中だけに効く

## つくり直す順番

ほかの生成スクリプト（`scripts/brand/build.py`、`scripts/quest/growth.py`、`scripts/quest/material_gallery.py` など）はトップと Quest ページを上書きします。流したあとは必ず最後に次の順で実行します。

```
python3 scripts/quest/courses27.py                  # 27教材に合わせた文言・表・sitemap・llms.txt
python3 scripts/quest/content_consistency.py --write
python3 scripts/quest/unit_gallery.py               # 目的別5ページと教材別ページのギャラリー
python3 scripts/home/build.py                       # /・/quest/・/quest/highschool/
python3 scripts/quest/seo_pages.py                  # 最後に流す
python3.13 scripts/home/validate.py                 # 1分以内。表示5サイズ×12ページと操作
```

素材を作り直すときだけ `scripts/home/prepare-assets.py` と `scripts/quest/prepare-unit-gallery.py` を使います（アプリのチェックアウトと、教材CDNから取得したパック・問題画像のフォルダが必要）。

## データ

- `scripts/home/data.py`：教材一覧、App Storeの評価・更新日（確認日つき）、ミニクイズ、王国の建物の配置
- `docs/quest/unit-gallery.json`：公開済み教材の単元・問題数（`prepare-unit-gallery.py` が公開マニフェストから生成）
- `docs/quest/unit-gallery-picks.json`：目視で選んだ実際の問題。画像と問題文・答えが合っているものだけ
- 英語の試験別テスト1,571本は「単元」に数えません（全1,954単元）

## 素材の出どころ

- 教材ロゴ、リカちゃんの動き、王国の建物、単元アイコン、問題画像：すべてアプリの素材
- 英語の単元アイコン113点、`scene-hs-*`・`scene-lang-*`：アプリに絵が無いため、このサイト用に Codex で制作し目視で確認
- リカちゃん（/quest/ とトップ）：2026-12-20に作り直した3D。10段階を1体ずつ描いた設計画（Codex）→ TRELLIS.2（MIT）で3D化 → 骨格・表情をつけて Blender で描画。元データと手順は `/Users/user/rika3d-lab/README.md`
  - 成長ムービー `assets/home/rika/growth.mp4`：上半分が色、下半分が透明度。`quest-landing.js` が WebGL で合成する（SafariとChromeで同じ1ファイル）。作り直しは工房の `finish.sh`
  - 動きのコマ：`python3.13 scripts/home/prepare-assets.py --jyuken … --app … --rika /Users/user/rika3d-lab/sh`（リカだけ作り直す）
- コイン：アプリの絵が上半分で切れているため `prepare-assets.py` で描画

## 動きの決まり

- 動かすのは `transform` と `opacity`、`clip-path` だけ。画面の外では止める
- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、最初から全部見える
- OSの「視差効果を減らす」と、左下の「動きを止める」（`localStorage: tf-motion`）の両方に従う
- 問題カードの答えは `<details>`。JSなしでも開く
- 成長ムービーは画面内・タブ表示中・動きONのときだけ再生。WebGLや自動再生が使えない環境では静止画のまま
