# 売上集計レポート生成ツール

売上データCSVを読み込み、商品別・日付別に集計して、CSVとExcelレポートを出力するCLIツールです。

このREADMEでは、ツールの仕様、インストール手順、実行方法、テスト方法を整理します。

## 実装方針

- PythonでCLIツールとして実装する
- CLI引数の解析には `argparse` を使う
- CSVの読み込み、集計、CSV出力には `pandas` を使う
- Excelレポートの出力には `openpyxl` を使う
- 入力CSVの必須列を検証し、不足がある場合は日本語で分かりやすくエラー表示する
- `quantity` と `unit_price` は数値として扱い、数値に変換できない値がある場合はエラーにする
- `amount = quantity * unit_price` を計算し、商品別・日付別の集計に使用する
- 生成物は指定された出力フォルダにまとめて出力する
- 実装後は `pytest` で主要な正常系・異常系を確認する

## 作成するファイル構成案

```text
sales-report-generator/
├── README.md
├── AGENTS.md
├── .gitignore
├── requirements.txt
├── src/
│   └── generate_report.py
├── tests/
│   └── test_generate_report.py
└── examples/
    └── input/
        └── sales.csv
```

各ファイルの役割:

- `requirements.txt`: 利用するPythonパッケージを定義する
- `src/generate_report.py`: CLI引数の解析、CSV読み込み、検証、集計、ファイル出力を担当する
- `tests/test_generate_report.py`: 集計処理とエラー処理のテストを置く
- `examples/input/sales.csv`: 動作確認用の入力CSV例を置く

## インストール手順

仮想環境を作成して、必要なパッケージをインストールします。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## CLI仕様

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

## 入力CSV仕様

入力CSVには、以下の列が必要です。

| 列名 | 説明 | 例 |
| --- | --- | --- |
| `date` | 売上日 | `2026-04-01` |
| `product` | 商品名 | `Apple` |
| `quantity` | 数量 | `3` |
| `unit_price` | 単価 | `120` |

`quantity` と `unit_price` は数値である必要があります。

## 入力CSVの例

```csv
date,product,quantity,unit_price
2026-04-01,Apple,3,120
2026-04-01,Banana,5,80
2026-04-02,Apple,2,120
2026-04-02,Orange,4,150
```

各行について、以下のように売上金額を計算します。

```text
amount = quantity * unit_price
```

例:

```text
Apple の 2026-04-01 の売上 = 3 * 120 = 360
```

## 出力仕様

指定された出力フォルダに、以下の3ファイルを出力します。
出力フォルダが存在しない場合は、自動で作成します。

```text
output/
├── summary_by_product.csv
├── summary_by_date.csv
└── sales_report.xlsx
```

### summary_by_product.csv

商品別に、合計数量と合計売上を集計します。

出力列:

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

日付別に、合計数量と合計売上を集計します。

出力列:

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

Excelファイルには、以下のシートを作成します。

| シート名 | 内容 |
| --- | --- |
| `SummaryByProduct` | 商品別集計 |
| `SummaryByDate` | 日付別集計 |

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

### `quantity` が数値でない

例:

```csv
date,product,quantity,unit_price
2026-04-01,Apple,three,120
```

想定エラー:

```text
エラー: quantity には数値を指定してください。
```

### `unit_price` が数値でない

例:

```csv
date,product,quantity,unit_price
2026-04-01,Apple,3,one hundred
```

想定エラー:

```text
エラー: unit_price には数値を指定してください。
```

### 入力CSVファイルが存在しない

例:

```bash
python3 src/generate_report.py --input missing.csv --output-dir output
```

想定エラー:

```text
エラー: 入力CSVファイルが見つかりません: missing.csv
```

## テスト方針

以下のコマンドでテストを実行します。

```bash
python3 -m pytest
```

少なくとも以下を `pytest` で確認します。

- 正しいCSVを入力した場合に、商品別集計が期待どおりになる
- 正しいCSVを入力した場合に、日付別集計が期待どおりになる
- `summary_by_product.csv` が出力される
- `summary_by_date.csv` が出力される
- `sales_report.xlsx` が出力される
- 必須列が不足している場合にエラーになる
- `quantity` が数値でない場合にエラーになる
- `unit_price` が数値でない場合にエラーになる
