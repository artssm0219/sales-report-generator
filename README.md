# 売上集計レポート生成ツール

売上データCSVを読み込み、商品別・日付別に集計して、CSVとExcelレポートを出力するCLIツールです。

Python 3.10以上を想定しています。

## 概要

このツールは、日々の売上明細CSVから以下のレポートを生成します。

- 商品別の合計数量・合計売上
- 日付別の合計数量・合計売上
- CSV形式の集計ファイル
- Excel形式の集計レポート

売上金額は、各行ごとに以下の式で計算します。

```text
amount = quantity * unit_price
```

## 特徴

- `--input` で入力CSVを指定できます
- `--output-dir` で出力フォルダを指定できます
- 出力フォルダが存在しない場合は自動作成します
- 入力CSVの必須列と値の形式を検証します
- 入力エラーは日本語で表示します
- CSVとExcelの両方でレポートを出力します
- `pytest` によるテストを用意しています

## Quick Start

以下の手順で、サンプルCSVからレポートを生成できます。

```bash
git clone <repository-url>
cd sales-report-generator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 src/generate_report.py --input examples/input/sales.csv --output-dir output
ls output
```

実行後、`output/` に以下のファイルが作成されます。

```text
summary_by_product.csv
summary_by_date.csv
sales_report.xlsx
```

## 入力CSVの前提

入力CSVにはヘッダー行が必要です。カンマ区切りCSVを想定しており、文字コードはUTF-8を推奨します。

必須列は以下の4つです。

| 列名 | 説明 | 例 |
| --- | --- | --- |
| `date` | 売上日 | `2026-04-01` |
| `product` | 商品名 | `Apple` |
| `quantity` | 数量 | `3` |
| `unit_price` | 単価 | `120` |

入力値のルールは以下です。

- `date` は `YYYY-MM-DD` 形式の有効な日付である必要があります
- `date` は空欄にできません
- `product` は空欄にできません
- `quantity` は0以上の整数である必要があります
- `unit_price` は0以上の数値である必要があります
- `unit_price` は小数を指定できます
- 返品、割引、負の数量、負の単価は扱いません
- 余分な列がある場合、エラーにはせず集計では使用しません

入力CSVの例:

```csv
date,product,quantity,unit_price
2026-04-01,Apple,3,120
2026-04-01,Banana,5,80
2026-04-02,Apple,2,120
2026-04-02,Orange,4,150
```

## 出力内容

指定した出力フォルダに、以下の3ファイルを出力します。

```text
output/
├── summary_by_product.csv
├── summary_by_date.csv
└── sales_report.xlsx
```

`output/` は生成物用のフォルダで、Git管理対象から除外しています。

### summary_by_product.csv

商品別に、合計数量と合計売上を集計したCSVです。

| 列名 | 説明 |
| --- | --- |
| `product` | 商品名 |
| `total_quantity` | 商品別の合計数量 |
| `total_sales` | 商品別の合計売上 |

出力例:

```csv
product,total_quantity,total_sales
Apple,5,600
Banana,5,400
Orange,4,600
```

### summary_by_date.csv

日付別に、合計数量と合計売上を集計したCSVです。

| 列名 | 説明 |
| --- | --- |
| `date` | 売上日 |
| `total_quantity` | 日付別の合計数量 |
| `total_sales` | 日付別の合計売上 |

出力例:

```csv
date,total_quantity,total_sales
2026-04-01,8,760
2026-04-02,6,840
```

### sales_report.xlsx

Excel形式の集計レポートです。

| シート名 | 内容 |
| --- | --- |
| `SummaryByProduct` | 商品別集計 |
| `SummaryByDate` | 日付別集計 |

各シートの列構成は、対応するCSVファイルと同じです。

## 使い方

基本コマンド:

```bash
python3 src/generate_report.py --input <入力CSV> --output-dir <出力フォルダ>
```

引数:

| 引数 | 必須 | 説明 |
| --- | --- | --- |
| `--input` | 必須 | 読み込む売上データCSVのパス |
| `--output-dir` | 必須 | 集計結果を出力するフォルダのパス |

実行例:

```bash
python3 src/generate_report.py --input examples/input/sales.csv --output-dir output
```

成功すると、出力したファイルのパスが表示されます。

```text
レポートを出力しました。
- output/summary_by_product.csv
- output/summary_by_date.csv
- output/sales_report.xlsx
```

## エラーになるケース

### 入力CSVに必要な列がない

例: `unit_price` 列がないCSV

```csv
date,product,quantity
2026-04-01,Apple,3
```

想定エラー:

```text
エラー: 入力CSVに必要な列がありません: unit_price
```

### `date` が空欄

```csv
date,product,quantity,unit_price
,Apple,3,120
```

想定エラー:

```text
エラー: date は空欄にできません。
```

### `date` が `YYYY-MM-DD` 形式ではない

```csv
date,product,quantity,unit_price
2026/04/01,Apple,3,120
```

想定エラー:

```text
エラー: date は YYYY-MM-DD 形式の有効な日付を指定してください。
```

### `product` が空欄

```csv
date,product,quantity,unit_price
2026-04-01,,3,120
```

想定エラー:

```text
エラー: product は空欄にできません。
```

### `quantity` が数値でない

```csv
date,product,quantity,unit_price
2026-04-01,Apple,three,120
```

想定エラー:

```text
エラー: quantity には数値を指定してください。
```

### `quantity` が負数または小数

```csv
date,product,quantity,unit_price
2026-04-01,Apple,-1,120
```

想定エラー:

```text
エラー: quantity には0以上の整数を指定してください。
```

### `unit_price` が数値でない

```csv
date,product,quantity,unit_price
2026-04-01,Apple,3,one hundred
```

想定エラー:

```text
エラー: unit_price には数値を指定してください。
```

### `unit_price` が負数

```csv
date,product,quantity,unit_price
2026-04-01,Apple,3,-120
```

想定エラー:

```text
エラー: unit_price には0以上の数値を指定してください。
```

### 入力CSVファイルが存在しない

```bash
python3 src/generate_report.py --input missing.csv --output-dir output
```

想定エラー:

```text
エラー: 入力CSVファイルが見つかりません: missing.csv
```

## 制限事項

- 返品、割引、負の数量、負の単価は扱いません
- 通貨換算や税計算は行いません
- グラフやピボットテーブルは生成しません
- 入力CSVの列名は `date`, `product`, `quantity`, `unit_price` に一致している必要があります
- Excel出力は集計表のみで、装飾やセル幅調整は行いません

## 開発者向け

現在のファイル構成:

```text
sales-report-generator/
├── README.md
├── AGENTS.md
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── src/
│   └── generate_report.py
├── tests/
│   └── test_generate_report.py
└── examples/
    └── input/
        └── sales.csv
```

各ファイルの役割:

- `requirements.txt`: 実行に必要なPythonパッケージ
- `requirements-dev.txt`: 開発・テストに必要なPythonパッケージ
- `src/generate_report.py`: CLI引数の解析、CSV読み込み、検証、集計、ファイル出力
- `tests/test_generate_report.py`: 集計処理とエラー処理のテスト
- `examples/input/sales.csv`: 動作確認用の入力CSV

開発用依存パッケージのインストール:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## テスト方法

以下のコマンドでテストを実行します。

```bash
python3 -m pytest
```

テスト成功例:

```text
collected 13 items

tests/test_generate_report.py .............                              [100%]

13 passed
```
