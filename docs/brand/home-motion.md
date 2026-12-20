# 動くトップページと、絵で見せる単元一覧（2026-12-20）

「スクロールすると、学びの王国が育つページ」。外部ライブラリは使わず、素のCSSとJSだけで動かしています。

## つくり直す順番

ほかの生成スクリプト（`scripts/brand/build.py`、`scripts/quest/growth.py`、`scripts/quest/material_gallery.py` など）はトップと Quest ページを上書きします。流したあとは必ず最後に次の順で実行します。

```
python3 scripts/quest/courses27.py                  # 27教材に合わせた文言・表・sitemap・llms.txt
python3 scripts/quest/content_consistency.py --write
python3 scripts/quest/unit_gallery.py               # 目的別5ページと教材別ページのギャラリー、/quest/
python3 scripts/home/build.py                       # / と /quest/highschool/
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
- コイン：アプリの絵が上半分で切れているため `prepare-assets.py` で描画

## 動きの決まり

- 動かすのは `transform` と `opacity`、`clip-path` だけ。画面の外では止める
- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、最初から全部見える
- OSの「視差効果を減らす」と、左下の「動きを止める」（`localStorage: tf-motion`）の両方に従う
- 問題カードの答えは `<details>`。JSなしでも開く
