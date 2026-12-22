# BuddyTalk のページ（2026-12-22 刷新）

`/buddytalk.html` は「ページ全体が、ひとつの会話」。アプリの相手（エミリー、マイケル）が表情と口の形と手ぶりつきで話し、見る人が返事をする。外部ライブラリなし（素のCSSとJS、WebGL 1）。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/buddytalk/main.tmpl` |
| 事実（評価・版・本数・質問）、場面のせりふ、物語 | `scripts/buddytalk/build.py` |
| 返事を選ぶ会話の台本 | `assets/js/buddytalk-motion.js` の `TURNS` `HINTS` |
| 見た目・動き | `assets/css/buddytalk-motion.css`・`assets/js/buddytalk-motion.js`（変えたら build.py の `V` も上げる） |
| 画像・1,500場面のデータ | `scripts/buddytalk/prepare-assets.py` → `assets/buddytalk-motion/` |

```
python3 scripts/buddytalk/build.py            # HTMLを作る（何度流しても同じ）
python3.13 scripts/buddytalk/validate.py      # 7サイズ・全操作・速さ。--og で共有画像も作り直す
```

`scripts/brand/build.py` はこのページを昔の雛形で上書きする。流したあとは最後に `scripts/buddytalk/build.py` を実行する。

## 決まり

- 色の意味はアプリと同じ。青緑＝相手、コーラル＝あなた、黄＝ヒント
- 相手の絵・口の形・手の形・背景は、すべてアプリ（`GP_Teachers-repo/rn` 2.0.1）の素材。動かし方もアプリの `src/partner/warp.ts` と `visemes.ts` を移した。AIで新しく描いた絵はない
- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、全部が見える静止ページ。設定はトップと共通（`localStorage: tf-motion`）
- 音は出さない。マイクは使わない。会話は用意した台本で、「サイト用の体験」と書いてある
- 1,500場面の名前は全部、せりふは無料のレベル1〜5だけを `scenes.json` に入れている。レベル6〜10（Pro）のせりふは載せない
- 会話のレッスン1,090・文法683・ストーリー267は、アプリ内のカタログの本数
- 料金の金額は書かない（ストアの説明文に金額が無いため）。AIの処理先・保存の説明は `buddytalk-privacy.html` に合わせる
- 画面は `assets/brand/buddytalk/shot-1〜6`（2.0の実画面）。App Store（日本）の掲載画像は旧版の画面と広告が写っているので使わない
- `cloud-still.webp` は、JSが動かないときに出す1,500粒の吹き出し（ページの描画を保存したもの）
- `brand.css` に `.hero` `.phone` `.bg` などの汎用クラスがある。このページの部品には使わない
- 英語版などは以前のデザインのまま
