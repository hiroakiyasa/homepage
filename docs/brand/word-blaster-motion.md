# ワードブラスターのページ（2026-12-22 刷新）

`/word-blaster.html` は「最初の画面でそのまま遊べる、手描きのゲームポスター」。外部ライブラリなし（素のCSSとJS）。音は鳴らさない。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/word-blaster/main.tmpl` |
| 事実（版・質問・画面の説明） | `scripts/word-blaster/build.py` の `VERSION` `SPOTS` `MIX` `FAQ` |
| ゲームの単語、10言語の「星」とレベル | `scripts/word-blaster/words.json`（1言語12語。意味は同じ言語の中で重ねない） |
| 見た目・動き | `assets/css/word-blaster-motion.css`・`assets/js/word-blaster-motion.js`（変えたら build.py の `V` も上げる） |
| 画像 | `scripts/word-blaster/prepare-assets.py` → `assets/word-blaster-motion/`、表示板の位置は `plates.json` |

```
python3 scripts/word-blaster/build.py          # HTMLを作る（何度流しても同じ）
python3.13 scripts/word-blaster/validate.py    # 7サイズと全操作。--og で共有画像も作り直す
```

`scripts/brand/build.py` はこのページを昔の雛形で上書きする。流したあとは最後に `scripts/word-blaster/build.py` を実行する。

## 見せ場

1. ポスターの敵がそのままゲームになる（11語・最後の3語はボス・最長60秒）。1〜4キー、クリック、タップ。Escでやめる。画面外と別タブでは自動で一時停止
2. 1発をスクロールで分解する。「harvest」が粒にくだけて「収穫」に組み直る
3. 「星」が10言語の文字へ組み変わり、その言語のレベルが階段になる
4. 実際のプレイ画面に照準を合わせると、その部分が拡大される
5. ボスをスクロールで倒すと、本物のボス戦の画面が出る
6. ゲームで間違えた単語がノートに残り、その単語だけで遊べる。各章の「はぐれ単語」も撃てる

## 決まり

- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。設定はトップと共通（`localStorage: tf-motion`）
- 動きを止めた人・動き低減の人には、同じ単語を時間制限なしの4択で出す
- 爆発は1回の命中に1つ。画面全体を光らせる演出や、1秒に3回を超える明滅は入れない
- ページのゲームは「サイト用の体験」と書く。アプリの単語数・点数のしくみとして説明しない
- 評価は0件なので表示しない（2026-12-22 時点）。Game Center 対応は、ストアの説明文と API の値が食い違うため書いていない
- 画面は App Store 掲載のもの。自機・敵・ボス・宇宙の絵は、このページ用に Codex で制作し目視で確認（文字・ロゴなし）
- 見出しと大きな単語だけ Dela Gothic One。使う文字だけを `text=` で読み込むので、見出しを変えたら必ず build する
- 日本語以外の `/xx/word-blaster.html` は以前のデザインのまま
