# token-rag-brief

トークンを無駄にしない RAG を扱った NAVER D2 の講演を、1 ページにまとめた韓国語の解説です。数値をチャートに描き直し、用語ごとにツールチップを付けました。独立した解説です。

[English](README.md) | [한국어](README.ko.md) | **日本語** | [简体中文](README.zh.md)

![token-rag-brief: 実際のページ画面です（ページは韓国語）](assets/ja/hero.png)

0.1.0 · All rights reserved

## 使う理由

| | |
| --- | --- |
| 文章より先に図が出ます | 15 の節はすべて、要約 1 文と図から始まります。ビルドスクリプトが 1 つのデータ表から 41 個のチャートを描き、図のない節があればビルドが止まります。 |
| 用語ごとに説明が付いています | ページは 35 個の用語を説明します。用語が出るたびに、マウスを重ねる、キーボードでフォーカスする、またはタップするとツールチップが開き、同じ説明が用語集の節にもあります。ツールチップのない箇所が 1 つでもあれば、ゲートが失敗します。 |
| 数値ごとに出どころを示します | 主張には 4 種類のラベルのいずれかが付きます。スライドで確認、講演の音声に基づく、公式ドキュメントで確認、解説者の解釈です。ページに evidence/facts.md にない測定値が書かれると、ゲートが失敗します。 |

## クイックスタート

Web ブラウザが必要です。ページを作り直す、または検査するには git、Python 3、bash も必要です。以下の行をターミナルに入力します。2 行目は macOS 用で、他の環境では index.html をブラウザで開きます。3 行目と 4 行目は必要なときだけ実行します。

```text
git clone https://github.com/grow1023/token-rag-brief.git
open token-rag-brief/index.html
python3 token-rag-brief/tools/build.py
TRB_SKIP_CANON=1 bash token-rag-brief/gates/verify_token_rag_brief.sh
```

ページはネットワーク接続なしで開きます。3 行目は「wrote index.html」で始まる 1 行を出力し、用語、図、チャートの数を示します。4 行目は検査ごとに PASS を 1 行、スキップした 2 つの検査にはそれぞれ SKIP を 1 行出力し、最後に GATE PASS を出力します。スキップした 2 つの検査には、このリポジトリにないスクリプトが必要です。

## 仕組み

ページは 2 つのソースファイルから作り、1 つのゲートで検査します。ビルドは Python 標準ライブラリだけを使い、ネットワークを呼び出しません。

![仕組み: 説明用の図であり、実際のアプリ画面ではありません](assets/ja/architecture.png)

### 1. ソースを書く

文章と図のレイアウトは src/index.template.html にあり、チャートと根拠ラベルが入る位置はプレースホルダーで示します。用語の説明は src/glossary.json にあります。

### 2. 1 ファイルにビルドする

tools/build.py がチャートをインライン SVG で描き、用語集の用語が出るすべての箇所にツールチップを付けます。スタイルとスクリプトを含む index.html を書き出すため、ページは外部リソースを読み込みません。

### 3. 結果を検査する

ゲートはページを作り直して SHA-256 ハッシュを比較し、ツールチップ、数値、HTML 構造を検査します。検査のうち 2 つにはローカルのスクリプトが必要で、TRB_SKIP_CANON=1 でスキップできます。

## 活用例

### 動画なしで講演内容を読む

index.html を開き、15 の節を順に読みます。問題提起、コストの式、3 つの方針、構造、測定結果、解説者による検討の順です。太陽と月のボタンでライトテーマとダークテーマを切り替えられます。

### 文や用語を直して再ビルドする

テンプレートまたは用語集ファイルを編集し、tools/build.py を実行してからゲートを実行します。本文で使われていない用語が用語集にある場合や、プレースホルダーが残っている場合は、ビルドが止まります。

### 1 ファイルで共有する

index.html は外部リソースを使わないので、このファイル 1 つを渡せば足ります。独立した解説であるという注記はそのまま残してください。

![文章より先に図が出ます: 実際のページ画面です（ページは韓国語）](assets/ja/gallery-1.png)

![用語ごとに説明が付いています: 実際のページ画面です（ページは韓国語）](assets/ja/gallery-2.png)

![数値ごとに出どころを示します: 実際のページ画面です（ページは韓国語）](assets/ja/gallery-3.png)

## 制約とプライバシー

- 公開された 1 本の講演（NAVER D2、https://d2.naver.com/helloworld/5087915）を独立して解説した文書です。NAVER が作成または監修したものではありません。講演の内容と結果に関する権利は、講演者と NAVER にあります。

- ページ本文は韓国語のみです。README は翻訳していますが、ページは翻訳していません。

- 一部の値は講演の音声でのみ確認し、機械による書き起こしから写したため、誤りを含む可能性があります。ページではそうした値にラベルを付けています。このリポジトリにはスライドのキャプチャも書き起こしもありません。

- 数値は 1 本の講演に基づきます。サンプルの多くは小さく、1 人の環境から得た値であり、長いタスクの結果はパイロット段階です。ページでは図ごとに測定範囲を併記しています。

- 画面は macOS のヘッドレス Chrome でのみ確認しました。他のブラウザ、他の OS、印刷表示、キーボードのタブ順序全体は確認していません。

- ゲートの 11 個の検査のうち 2 個は、このリポジトリにないローカルスクリプトを呼び出します。スクリプトがない場合、TRB_SKIP_CANON=1 を設定しない限りゲートは失敗し、スキップした検査は合格ではありません。ゲートは macOS で実行し、Linux と Windows では試していません。

- 再利用の許諾は付与していません。LICENSE ファイルはすべての権利を留保し、講演内容の権利者を明記しています。

## 検証状況

- **実行確認済み**: マスターゲートは終了コード 0 で終わり、11 個の検査がすべて合格しました。macOS で実行した結果です。
- **実行確認済み**: ゲートが index.html を作り直し、SHA-256 ハッシュは変わりませんでした。コミットされたページはソースと一致しています。
- **実行確認済み**: ヘッドレス Chrome でページを開きました。キーボードフォーカスでツールチップが開きました。月のボタンでダークテーマに切り替わり、再読み込み後も選択が保持されました。この README の画面はその実行で撮影したものです。320、375、768、1280 ピクセルの幅でもレイアウトを確認しました。
- **実行確認済み**: 新しくクローンしたリポジトリでページをビルドし、TRB_SKIP_CANON=1 でゲートに合格しました。9 個の検査が合格し、2 個はスキップしました。
- **文書に記載**: 数値は解説者が講演から写しました。スライドで読んだ値と音声で聞いた値は区別して表示しています。NAVER が確認した値ではありません。

## 次のステップ

ページは https://grow1023.github.io/token-rag-brief/ で直接読めます。index.html を開いても読めます。元の講演は https://d2.naver.com/helloworld/5087915 にあります。写し間違えた値を見つけた場合は、issue でお知らせください。

<details>
<summary>根拠一覧</summary>

[JSON](docs/showcase/sources.json)

- `ev-build-doc`: `tools/build.py`, L2–L16 (実行確認済み)
- `ev-build-charts`: `tools/build.py`, L33–L82 (実行確認済み)
- `ev-build-grades`: `tools/build.py`, L86–L91 (コード確認済み)
- `ev-build-structure`: `tools/build.py`, L296–L309 (実行確認済み)
- `ev-build-main`: `tools/build.py`, L334–L364 (実行確認済み)
- `ev-glossary-tool`: `tools/glossary.py`, L1–L8 (実行確認済み)
- `ev-glossary-data`: `src/glossary.json`, L1–L142 (文書に記載)
- `ev-numbers-tool`: `tools/check_numbers.py`, L2–L10 (実行確認済み)
- `ev-gate`: `gates/verify_token_rag_brief.sh`, L1–L271 (実行確認済み)
- `ev-gate-skip`: `gates/verify_token_rag_brief.sh`, L7–L9 (実行確認済み)
- `ev-gate-offline`: `gates/verify_token_rag_brief.sh`, L120–L142 (実行確認済み)
- `ev-gate-private`: `gates/verify_token_rag_brief.sh`, L188–L204 (実行確認済み)
- `ev-facts-note`: `evidence/facts.md`, L5–L5 (文書に記載)
- `ev-facts-grades`: `evidence/facts.md`, L7–L12 (文書に記載)
- `ev-facts-source`: `evidence/facts.md`, L14–L21 (文書に記載)
- `ev-facts-review`: `evidence/facts.md`, L136–L143 (文書に記載)
- `ev-tpl-toggle`: `src/index.template.html`, L10–L21 (実行確認済み)
- `ev-tpl-sections`: `src/index.template.html`, L409–L934 (文書に記載)
- `ev-tpl-tooltip`: `src/index.template.html`, L968–L1050 (実行確認済み)
- `ev-license`: `LICENSE`, L1–L3 (文書に記載)

- `figures-first` → `ev-build-charts`, `ev-build-structure`, `ev-tpl-sections`
- `terms-explained` → `ev-glossary-tool`, `ev-glossary-data`, `ev-tpl-tooltip`, `ev-gate`
- `numbers-traceable` → `ev-build-grades`, `ev-numbers-tool`, `ev-facts-grades`, `ev-gate`
- `write-sources` → `ev-build-doc`, `ev-tpl-sections`, `ev-glossary-data`
- `build-page` → `ev-build-main`, `ev-build-charts`, `ev-glossary-tool`, `ev-gate-offline`
- `check-page` → `ev-gate`, `ev-gate-skip`, `ev-gate-private`
- `read-offline` → `ev-tpl-sections`, `ev-tpl-toggle`
- `edit-rebuild` → `ev-build-main`, `ev-glossary-data`
- `share-one-file` → `ev-gate-offline`, `ev-facts-note`
- `not-affiliated` → `ev-facts-note`, `ev-facts-source`
- `korean-only` → `ev-tpl-sections`
- `speech-values` → `ev-facts-grades`, `ev-facts-note`
- `talk-scope` → `ev-facts-review`
- `browser-scope` → `ev-tpl-tooltip`
- `gate-local-scripts` → `ev-gate-skip`, `ev-gate`
- `licence-status` → `ev-license`
- `v-gate` → `ev-gate`
- `v-build` → `ev-build-main`, `ev-gate`
- `v-browser` → `ev-tpl-tooltip`, `ev-tpl-toggle`
- `v-clone` → `ev-gate-skip`, `ev-build-main`
- `v-talk-numbers` → `ev-facts-grades`, `ev-facts-source`
- `quickstart` → `ev-build-main`, `ev-gate`, `ev-gate-skip`

</details>
