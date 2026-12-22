# VoiceLink AI通訳のページ（2026-12-22 刷新）

`/voicelink.html` は「声の線」が主役。にぎやかな昼の空気から始まり、機内モードで夜になっても通訳だけが続く。外部ライブラリなし（素のCSSとJS）。

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/voicelink/main.tmpl` |
| 事実（評価・版・20言語と例文・Pro・質問） | `scripts/voicelink/build.py` |
| 見た目・動き | `assets/css/voicelink-motion.css`・`assets/js/voicelink-motion.js`（変えたら build.py の `V` も上げる） |
| 画像 | `scripts/voicelink/prepare-assets.py` → `assets/voicelink-motion/` |

```
python3 scripts/voicelink/build.py            # HTMLを作る（何度流しても同じ）
python3.13 scripts/voicelink/validate.py      # 7サイズ・全操作・速度。--og で共有画像も作り直す
```

`scripts/brand/build.py` はこのページを昔の雛形で上書きする。流したあとは最後に `scripts/voicelink/build.py` を実行する。

## 決まり

- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、全部が見える静止ページ。設定はトップと共通（`localStorage: tf-motion`）
- 見出しの書体は、見出しに使う文字だけを Google Fonts から1ファイルで取る（build.py が文字を集める）。見出しをJSで足すときは `heading_letters` にも足す
- 画面はアプリの「使い方」にある実画面と App Store の画像。`s-live-empty.webp` は同じ画面から文の行を消したもの（1行ずつ戻すため）。画面をAIで描かない
- 20言語の例文と訳、動画の文はこのページで用意した例。アプリの翻訳結果として書かない
- 「最初にダウンロードが必要」「iPhone 18 Pro Maxで確認、古い機種・ほかのアプリの音声では期待どおりにならない場合がある」は必ず残す
- Proの価格はストアの説明文に無いので書かない。買い切りとだけ書く
- 港・雲・テーブルの3枚は、このページ用に Codex で制作し目視で確認（文字・ロゴなし）
