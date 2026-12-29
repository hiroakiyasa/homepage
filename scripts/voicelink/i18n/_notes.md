# VoiceLink のページを訳す人へ

## 手順

1. `en.json` を `<言語コード>.json` にコピーして、値だけを訳す（キーは変えない）。コードは `scripts/voicelink/locales.py` の35個（`pt`・`zh-Hans`・`zh-Hant`・`fil` など）。意味に迷ったら `ja.json` も見る。
2. `python3 scripts/voicelink/check.py <コード>` が `translations OK` になるまで直す。
3. 生成と画面の確認はページ担当が行う（`build.py` → `validate.py --og <コード>` → `build.py`）。

## 変えてはいけない物

- 製品名・固有名詞: VoiceLink、VoiceLink AI Translator（`hero.title` は訳す言語の自然な言い方でよいが VoiceLink は残す）、App Store、iPhone、iPad、iOS、Apple Watch、Apple Intelligence、Siri、Pro、Dynamic Island、Markdown、Word、PDF、Zoom、YouTube
- 変数は `{ }` の中身ごとそのまま: `{languages}`（20言語の名前の一覧が入る）、`{n}`（残りの数）、`{version}`
- タグや `&amp;` などは書かない。素の文章だけ
- `\n` は見出しの改行。位置は自然な所へ動かしてよい。増やすのは1つまで
- 価格の金額、「世界一」「100%」のような表現は足さない
- 事実を足したり弱めたりしない。特に「最初のダウンロードには通信が必要」「iPhone 18 Pro Max で確認」「取り込めない音がある」「利用回数は『協力する』を選んだ場合だけ」
- 「何も送らない」「データ収集なし」と訳さない

## 次の版（2.1.0）だけの文

次のキーは 2.1.0 が公開されるまでページに出ない（`build.py` の `RELEASED_210`）。全部訳す。どれも前の文が無くても、付いても自然に読める独立した文にする。

`subs.trial`・`memo.trial`・`plan.trial`・`notes.speechTold`・`faq.device.told`・`faq.trial.q`・`faq.trial.a`・`faq.data.q`・`faq.data.a`

`subs.trial` は `subs.lead` の後ろ、`memo.trial` は `memo.note` の後ろ、`notes.speechTold` は `notes.speech` の後ろ、`faq.device.told` は `faq.device.a` の後ろに続けて表示される（日本語・中国語は詰めて、ほかは半角の空白を挟む）。版の番号は訳文に書かない。

## アプリの画面の言葉に合わせる物

ページの横には、その言語の実画面が出る（無い言語 ne・fil は英語）。次はアプリの表示と同じ言葉にする（`Shared/Localizable.xcstrings`・`AppShortcuts.xcstrings`）。

- `ready.check1.text` の言語データ画面の名前、`air.switch`（iOSの機内モード）、`face.*` の対面モード
- `hand.heading`・`ways.*`: Siri の呼びかけ。下の表をそのまま使う

| コード | 呼びかけ | コード | 呼びかけ |
|---|---|---|---|
| ar | ترجم باستخدام VoiceLink | ms | Terjemah dengan VoiceLink |
| ca | Interpreta amb VoiceLink | nb | Tolk med VoiceLink |
| cs | Tlumočit ve VoiceLink | nl | VoiceLink tolken |
| da | Tolk med VoiceLink | pl | Tłumacz w VoiceLink |
| de | Mit VoiceLink dolmetschen | pt | Interpretar com VoiceLink |
| el | Διερμήνευσε με το VoiceLink | ro | Interpretează cu VoiceLink |
| es | Interpretar con VoiceLink | ru | Перевод в VoiceLink |
| fi | Tulkkaa VoiceLinkilla | sk | Tlmočiť vo VoiceLink |
| fr | Interpréter avec VoiceLink | sv | Tolka med VoiceLink |
| he | תרגם עם VoiceLink | th | แปลด้วย VoiceLink |
| hi | VoiceLink से अनुवाद करो | tr | VoiceLink ile çevir |
| hr | Prevedi uz VoiceLink | uk | Переклад у VoiceLink |
| hu | Tolmácsolj a VoiceLink alkalmazással | vi | Phiên dịch bằng VoiceLink |
| id | Terjemahkan dengan VoiceLink | zh-Hans | 用VoiceLink口译 |
| it | Interpreta con VoiceLink | zh-Hant | 用VoiceLink口譯 |
| ko | VoiceLink로 통역 | ne・fil | Interpret with VoiceLink（英語のまま） |

## キーの場所と長さの目安

長さは en を基準にする。「短く」の物は en の1.3倍まで、ほかは1.6倍くらいまで（はみ出しは `validate.py` が見つける）。

| キー | 場所 | 長さ |
|---|---|---|
| `meta.*` | 検索結果の題と説明、パンくず | 題は60字前後、説明は160字前後 |
| `hero.title` `hero.ratingNote` | 最初の画面の左上（アプリ名と対応機種） | 短く |
| `hero.catch1` `hero.catch2` | 最初の画面の大きな2行。1行目は話し声、2行目は「外に出ない」 | 短く。各1〜3語。長いと文字が小さくなる |
| `hero.tip` `hero.lead` `hero.small` `hero.flat` | 大きな2行の下と、声の線の説明。`flat` は「端末の外」の札 | `tip` `flat` は短く |
| `store.device` | App Store ボタンの上の小さな字 | 短く |
| `dials.*` | 2つのダイヤル（左＝話す言語、右＝訳す言語）。`from*` `to*` `swap` は読み上げ用の名前とボタン。`auto` `manual` は自動判別の印 | 見出し・ボタンは短く |
| `air.*` | 機内モードの場面。`day` は昼、`heading` は夜の大見出し。`switch` はスイッチの名前、`off` `on` はその状態 | `switch` `off` `on` は短く |
| `live.alt` | 実画面の説明（画像の代わりの文） | |
| `face.*` | 向かい合って話す場面。`seat` `back` は切り替えボタン | ボタンは短く |
| `subs.*` | 字幕の小窓。`line1`〜`line4` は小窓に出る訳文（聞こえる側は別の言語で固定）。`shape*` は小窓の形のボタン | `line*` は1文を短く、`shape*` は短く（`trial` は上の節） |
| `memo.*` | 会議の要約の場面。`clock*` は時計の横の文、`points` `decisions` `todo` はアプリの要約の見出し | 短く |
| `keep.*` | 記録の扱い4項目（`title` と `text`）と画像の説明 | `title` は短く |
| `hand.*` `ways.*` | Apple Watch と Siri の場面 | `ways.*` は短く |
| `plan.*` `pro.*` | 無料と Pro の表。`trial` は買う前の無料のお試し | `pro.*.title` は短く |
| `ready.*` | 出発前の3つのチェック。`left` は残りの数 | `title` `left` は短く |
| `notes.*` | 先に知っておいてほしいこと5項目 | |
| `faq.*` | よくある質問。答えは最初の1文で分かるように | |
| `links.*` | ページ下のリンク4つ | 短く |
| `end.*` | 最後の呼びかけ、QRコード、版 | `heading` は短く |
| `bar.*` `motion.*` | 画面下に固定の帯と「動きを止める」ボタン | とても短く |
