# 車旅コンシェルジュのページ（2026-12-22 刷新）

`/car-concierge.html` は「朝8時に出発し、夜に休み、次の朝また走り出す1日の車旅」。外部ライブラリなし（素のCSSとJS）。

## 直すところ

| 何 | どこ |
|---|---|
| 文章・構成 | `scripts/car/main.tmpl` |
| 事実（評価・版・場所の数・質問・PRO） | `scripts/car/build.py` の `FACTS` `STOPS` `SCREENS` `FAQ` |
| 見た目・動き | `assets/css/car.css`・`assets/js/car.js`（変えたら build.py の `V` も上げる） |
| 画像・地図データ | `scripts/car/prepare-assets.py` → `assets/car/` |

```
python3 scripts/car/build.py            # HTMLを作る（何度流しても同じ）
python3.13 scripts/car/validate.py      # 7サイズと全操作。--og で共有画像も作り直す
```

`scripts/brand/build.py` はこのページを昔の雛形で上書きする。流したあとは最後に `scripts/car/build.py` を実行する。

## 決まり

- `html.mo`＝動かしてよい、`html.ready`＝JSが動いている。どちらも無ければ、全部が見える静止ページ。設定はトップと共通（`localStorage: tf-motion`）
- 地図の点は実データ（アプリの `michinoeki_all.json` 1,036件、絶景ロード176本＋峠道97本）。沖縄・奄美は左上に寄せている
- 料金の3か所と充電の計算は、しくみを見せるための例。実在の駐車場・車種として書かない
- 快適度のグラフは、アプリの実画面（八木崎公園駐車場82点）の値
- 画面は `output/store-1.0.12/shots`（2026-11-26撮影）。ランキングの名前は見本
- キャンピングカーの真横、道ばたの8か所、山並みは、このページ用に Codex で制作し目視で確認（文字・ロゴなし）
- 英語版 `/en/car-concierge.html` は以前のデザインのまま（アプリは日本のみ配信）
