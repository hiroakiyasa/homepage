# キャンピングカーDIYのページ（2026-12-22 刷新）

`/camping.html` は「巻き尺を引くと、空っぽの荷室がわが家になる」。スクロール＝巻き尺で、23工程が1つずつ組み上がる。最後に3Dスタジオの扉が開く。外部ライブラリなし（素のCSSとJS）。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成（スタジオの前／後ろ） | `scripts/camping/story.tmpl` / `after.tmpl` |
| 電気の例・設備・8ナンバーの流れ・写真の割り当て・章の一覧 | `scripts/camping/build.py` の上のほう |
| 見た目・動き | `assets/css/camping-motion.css`・`assets/js/camping-motion.js`（変えたら build.py の `V` も上げる） |
| 工程の名前と説明、7つの間取り | スタジオのスクリプト内の `BUILD_STEPS`・`LAYOUTS` から自動で読む |
| 組み立て・図面からの降下・間取り・断面の絵 | `render-3d.py`（スタジオの3D本体を撮影）→ `prepare-assets.py` → `assets/camping-motion/` |

```
python3 scripts/camping/build.py            # HTMLを作る（何度流しても同じ）
python3.13 scripts/camping/validate.py      # 7サイズ・全操作・変更前のページとの照合。--og で共有画像も作り直す
```

## 決まり

- **スタジオの4つのスクリプト（`hiace-*`）は1文字も変えない。** `build.py` が `studio.sha256.json` と照合し、違えば止まる。スタジオを意図して更新したときだけ、この値を更新し、`validate.py` の `BASE` も新しい版にする
- 物語からスタジオへは公開API `window.hiaceAtelier`（`setStep` `chooseLayout` `go` `mechanism`）だけを呼ぶ
- スタジオに初めて着いたとき、だれも触っていなければスライドドアが1回開く。動きを止めている人には開かない
- `html.mo`＝動かしてよい（`localStorage: tf-motion`、他ページと共通）、`html.ca-on`＝JSも動いている。どちらも無ければ全工程・全写真が見える静止ページ
- `.film` は WebP のコマをまとめた独自の入れ物（形は `prepare-assets.py` の冒頭）。`-1` は各工程の最後のコマだけ、`-2` は間のコマ。スマホは `-s`
- 子どもの写っている写真と動画の表紙は、物語の部分では使わない（スタジオの下の解説は以前のまま）
- 古いリンク `camping.html#electrical` `#registration` `#foundation` `#furniture` `#ff-heater` `#roof-ac` `#costs` は、対応する節に着く
- 費用の金額は載せない。制作ガイドの金額は書いた当時の目安で、スタジオの解説も「現在の相場として表示しない」としているため
