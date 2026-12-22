# 整備のページ（2026-12-22 刷新）

`/maintenance.html` は1枚の青焼きの図面。線で描いた車が実物に変わり、車体を持ち上げ、6つの系統が1つずつ目を覚まし、最後は部品表の横に残る。
3Dは three.js r170（`assets/vendor/`、変更なし）。ほかの依存はなし。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/maintenance/main.tmpl` |
| 部品・点検手順・分類・6系統・出典 | `assets/js/maintenance-data.js`・`maintenance-knowledge.js`（HTMLにも書き出すので、変えたら build を流す） |
| 系統ごとの「試すところ」 | `scripts/maintenance/build.mjs` の `PLAY` と `assets/js/maintenance-motion.js` |
| 場面ごとのカメラ・見せ方・名札 | `assets/js/maintenance-motion.js` の `ACTS` |
| 3Dの描き方、油・水・吸排気・電気の道すじ | `assets/js/maintenance-scene.js`（`flow(...)`）、エンジンの動きは `maintenance-mechanics.js` |
| 部品選択・仕様・検索・記録 | `assets/js/maintenance.js` |
| 見た目 | `assets/css/maintenance-motion.css` |

```
node scripts/maintenance/build.mjs                     # HTMLを作る（何度流しても同じ）
python3.13 scripts/maintenance/capture.py --og         # 3Dから部品の絵・最初の絵・3Dなし用の絵・共有画像
python3.13 scripts/maintenance/validate.py             # 7サイズ、全操作、保存データ、3Dなし・JSなし
```

CSS・JSを変えたら `build.mjs` の `V` を上げる。`maintenance.js` と `maintenance-scene.js` の中の `?v=` も同じ値にする。
部品を足したり並べ替えたりしたら `capture.py` を流し直す（部品の絵は並び順で切り出している）。

## 決まり

- 線画＝眠っている部品、実物の色＝いま見ている部品。系統の色は、燃焼 橙・駆動 黄・制動 赤・油 琥珀・水 空色・吸気 水色・排気 朱・電気 黄緑
- 3Dは3つの状態を持つ。`tour`（スクロールが動かす）、`dock`（一覧の横・スマホは上）、`free`（全画面で全部の操作）。手で回したら手が勝ち、ページを動かすと案内に戻る。ホイールで拡大するのは `free` だけ（Ctrl / ⌘＋ホイールとピンチはどこでも）
- `html.mo`＝動かしてよい（`localStorage: tf-motion`、トップと共通）。動きがないときは描画も止まる
- 整備記録の鍵 `trailfusion-hiace-maintenance-v1` と形式は変えない。読めない形式のときは保存を止めて上書きしない
- 締付トルク・油量・交換周期などの数値は書かない。流れの道すじ・点火の順番・減速比は模式で、実車の値ではない
- 英語版 `/en/maintenance/` は別ページ（3Dはこのページへリンク）
