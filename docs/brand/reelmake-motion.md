# Reel Make のページ（2026-12-22 刷新、2026-12-29 全35言語）

`/reelmake.html` と `/<言語>/reelmake.html` は、同じひな形と生成器から作る1本の編集タイムライン。スクロールが再生ヘッドで、下の帯（`.rm-dock`）がページの目次と進み具合を兼ねる。外部ライブラリなし（素のCSSとJS）。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/reelmake/main.tmpl` |
| 言葉（見出し・質問・見本の台本・料金の表記） | `scripts/reelmake/i18n/<言語>.json` |
| 事実（評価・版・プランの秒数）、言語と国の対応 | `scripts/reelmake/build.py` の `FACTS` `PLANS`、`locales.py` |
| 見た目・動き | `assets/css/reelmake-motion.css`・`assets/js/reelmake-motion.js`（変えたら build.py の `V` も上げる） |
| 画像・字体 | `scripts/reelmake/prepare-assets.py` → `assets/reelmake-motion/` |

```
python3 scripts/reelmake/build.py [言語…]              # HTML・sitemap・llms の Reel Make の行を作る（何度流しても同じ）
python3.13 scripts/reelmake/validate.py --perf         # 35言語の文面と表示、日本語版の全操作、重さ。--og で共有画像も作り直す
```

見出しの文字を変えたら `prepare-assets.py --fonts <reel-app>/worker/engine/assets/fonts` も流す（見出しの字体は使う文字だけに切り詰めてある）。
`scripts/brand/build.py`・`global_i18n.py`・`scripts/seo/pages.py` は、このページを作らない（上書きしない）。
文章を直したら `UPDATED`（sitemap の日付）も上げる。

## 決まり

- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、全部が見える静止ページ。設定はトップと共通（`localStorage: tf-motion`）
- 字幕8種・色8色・動き・切り替え・目的10種の名前は、アプリの選択肢そのまま（`packages/shared` の `CAPTION_STYLES` `MOTION_PRESETS` `TRANSITIONS` と `creative.ts`、2026-12-16の版）。アプリに無い選択肢を足さない
- 見出しと見本の字体は、アプリの字幕に入っている字体（すべて SIL OFL）
- 見本の動画（パン屋の朝）の写真6枚と、奥行きの説明に使う3層の絵は、このページ用に Codex で制作し目視で確認（人の顔・文字・ロゴなし）。台本と字幕も見本
- 画面3枚（素材・台本・仕上げ）は、アプリ本体（e467677）の15言語の撮影を `screens.py` で web 用に書き出したもの。アプリに無い言語は英語の画面。`capture-screens.py` は使っていない
- 目的カードの書体は `card_fonts.py`（アプリの `showLook.ts`・`scriptFonts.ts` に合わせる。見本の言葉を変えたら流し直す）
- 声の数は言語で違うので書かない。素材が拍で動くという説明はしない（本番で廃止）
- 共有画像は `og.jpg`（日本語）と `og-en.jpg`（ほかの言語）。`validate.py --og` で作り直す
- 音は出さない。入力や送信はない
- アプリが対応しない言語のページは、見本の字幕と画面を英語にして、そのことを本文（`langNote` と質問）に書く
- 無料の声は「感情表現なしの1人」（アプリの実装と料金画面）。商用利用は料金表の表記に合わせて Pro・MAX と書く
- 日本以外は価格を書かない。中国・ロシアの App Store へはリンクしない。Android 版は未公開なので Google Play を載せない
- 見出しの `*印*` は1行の中で閉じる
- 見出しの字体 `dela` は日本語と英数字だけ。ほかの言語は端末の太字を使う

元の画像は `output/reelmake-motion/`（git には入れない）。
