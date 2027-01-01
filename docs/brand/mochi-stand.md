# もちスタンドのページ（2027-01-01）

`/mochi-stand/`（紹介と先行予約）・`privacy.html`・`cancel.html`（noindex）。作るのは `python3 scripts/mochi-stand/build.py`、検査は `python3.13 scripts/mochi-stand/validate.py`。

- 枠・フォーム・個人情報の文は `scripts/real-mochi/` から読み込む。そちらを変えたら、この build.py も流す
- 予約はリアルもちと同じ受付へ、`product: "mochi-stand"`・`consentVersion: "2027-01-01"` を付けて送る。受付番号は MS- で始まる
- 実物は無い。「設計中・イメージ・開発予定」の注記を、最初の画面・使い方・フォームの近くから外さない。学習の助言機能は開発予定と書く。価格・発売日・対応機種は決まるまで書かない
- 映像は Claude 3D Builds の録画を切り出した無音の動画。画面の外では止まり、動きを減らす設定では自動で動かない
