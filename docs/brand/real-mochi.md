# リアルもちのページ（2026-12-23）

`/real-mochi/`（紹介と先行予約）、`/real-mochi/privacy.html`、`/real-mochi/cancel.html`（noindex）。外部ライブラリなし。

| 直すもの | 場所 |
|---|---|
| 文章・構成 | `scripts/real-mochi/main.tmpl`、表・質問・個人情報の文は `build.py` |
| 19の表情（SVG） | `scripts/real-mochi/faces.py`。名前と順番はアプリの `MochiFace` と同じ |
| 見た目・動き・フォーム | `assets/css/real-mochi.css`・`assets/js/real-mochi.js`（変えたら build.py の `V` も上げる） |
| 画像 | `scripts/real-mochi/prepare-assets.py <描画フォルダ>` → `assets/real-mochi/`、画面の四隅は `corners.json` |

```
python3 scripts/real-mochi/build.py                 # 3ページを作る（何度流しても同じ）
python3.13 scripts/real-mochi/validate.py           # 5つの幅・体験・フォーム（模擬応答）。--og で共有画像も作り直す
```

ヘッダーとフッターは `mochi.html` から写す。`scripts/brand/build.py` などで共通部分を変えたら、最後にこの build.py を流す。

## 決まり

- まだ実機は無い。「開発中・イメージ・変わることがある」の注記を、最初の画面・仕様表・フォームの近くから外さない。実物の写真や利用者の声のように見せない。測っていない数字は書かない。価格が決まるまで Product の構造化データは使わない
- 合格！クエストとの連携は「構想・開発予定」と書く
- 本体の絵は、正式な外観の設計データを Blender で描いたもの。形を画像生成AIに描かせない。外から見える所だけを描き、中の部品は出さない。部屋の小物と背景も Blender の単純な形
- 手・体の動きは設計の動く範囲の中だけ。表情は無地の画面の絵に SVG を重ねて切り替える（四隅に合わせて変形）
- 描画の元データと手順は公開しない（このリポジトリには入れない）

## 先行予約

- 送信先 `https://reserve.trailfusionai.com/v1/`（`reservations`・`cancel`）。項目を増やすときは、個人情報の文と `consentVersion` も変える
- メールアドレス・受付番号・取り消し用の文字列は、URLの検索部分・端末の保存・計測に入れない。計測は `real_mochi_reserve_complete`（中身なし）だけ。取り消しページは計測タグなし
