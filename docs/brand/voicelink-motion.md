# VoiceLink AI通訳のページ（2026-12-22 刷新・2026-12-29 多言語化）

「声の線」が主役。にぎやかな昼の空気から始まり、機内モードで夜になっても通訳だけが続く。外部ライブラリなし（素のCSSとJS）。
日本語は `/voicelink.html`、ほかの34言語は `/<言語フォルダ>/voicelink.html`。どれも同じ雛形から作る。

| 何 | どこ |
|---|---|
| 構成（全言語共通の雛形） | `scripts/voicelink/main.tmpl` |
| 文章 | `scripts/voicelink/i18n/<言語>.json`（訳す人向けの説明は `i18n/_notes.md`） |
| 事実（版・20言語と例文・Pro・質問の並び・聞こえる側の文） | `scripts/voicelink/build.py` |
| 言語ごとのフォルダ・ストア・画面の言語 | `scripts/voicelink/locales.py` |
| 翻訳先の言語名 | `scripts/voicelink/langnames.mjs` → `langnames.json` |
| 見た目・動き | `assets/css/voicelink-motion.css`・`assets/js/voicelink-motion.js`（変えたら build.py の `V` も上げる） |
| 画像（日本語） | `scripts/voicelink/prepare-assets.py` → `assets/voicelink-motion/` |
| 画像（ほかの言語） | `scripts/voicelink/prepare-l10n.py` → `assets/voicelink-motion/l/` と `shots.json`・QR |
| プライバシー・サポート | `voicelink-privacy.html`・`voicelink-support.html`（日本語と英語の全文。手で直す） |

```
python3 scripts/voicelink/check.py                  # 訳の抜け・変数・製品名の検査
python3 scripts/voicelink/build.py                  # 訳のある全言語のHTMLを作る（何度流しても同じ）
python3.13 scripts/voicelink/validate.py --og       # 7サイズ・全操作。速度は ja と en。--og は共有画像。--shots DIR で全体の写真
```

訳を足す手順: `i18n/<言語>.json` を置く → check → build → `validate.py --og <言語>` → もう一度 build（共有画像の指し先が変わる）。
訳の無い言語は、古いページがそのまま残る。

`scripts/brand/global_i18n.py` は VoiceLink のページを作らない（文言も読まない）。`scripts/brand/build.py` は日本語のページを昔の雛形で上書きする。流したあとは最後に `scripts/voicelink/build.py` を実行する。

## 2.1.0 の公開の切り替え

`build.py` の `RELEASED_210` が 1か所のスイッチ。False の間は `ONLY_210` の文（無料のお試し・購入前の知らせ・利用回数の質問）が画面・構造化データ・llms のどこにも出ず、版は 2.0.1。
2.1.0 が審査に通ったら True にして `build.py` → `validate.py`。全言語に同時に効く。`voicelink-privacy.html` と `voicelink-support.html` は「2.1.0以降」と書いてあるので、そのままでよい。

## 決まり

- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、全部が見える静止ページ。設定はトップと共通（`localStorage: tf-motion`）
- 見出しの書体は、ラテン文字・キリル文字・日本語では、見出しに使う文字だけを Google Fonts から1ファイルで取る（build.py の `letters` が集める）。ほかの文字は端末の書体
- JSに言葉を書かない。ページの `data-page` から受け取る
- 画面はアプリの「使い方」にある実画面と App Store の画像。その言語の画面が無ければ英語。`s-live-empty.webp` は同じ画面から文の行を消したもの（1行ずつ戻すため）。画面をAIで描かない・文字を描き換えない
- 20言語の例文と訳、動画の文はこのページで用意した例。アプリの翻訳結果として書かない
- 「最初にダウンロードが必要」「iPhone 18 Pro Maxで確認、古い機種・ほかのアプリの音声では期待どおりにならない場合がある」は必ず残す
- Proの価格は国で違うので書かない。買い切りとだけ書く
- 「何も送らない」「データ収集なし」と書かない。「協力する」を選んだ人の匿名の利用回数は送る
- 評価は日本語のページだけに出す（日本の App Store の数字）。構造化データに評価を入れない
- 港・雲・テーブルの3枚は、このページ用に Codex で制作し目視で確認（文字・ロゴなし）
