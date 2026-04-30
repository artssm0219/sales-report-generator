import argparse
import sys
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"date", "product", "quantity", "unit_price"}


class ReportError(Exception):
    """入力データやレポート生成条件が不正な場合のエラー。"""


def is_blank(series):
    text_values = series.astype("string").str.strip()
    return series.isna() | text_values.eq("").fillna(False)


def load_sales_csv(input_path):
    input_path = Path(input_path)
    if not input_path.exists():
        raise ReportError(f"入力CSVファイルが見つかりません: {input_path}")

    try:
        return pd.read_csv(input_path)
    except pd.errors.EmptyDataError as exc:
        raise ReportError("入力CSVが空です。") from exc
    except pd.errors.ParserError as exc:
        raise ReportError("入力CSVを読み込めませんでした。形式を確認してください。") from exc


def validate_sales_data(df):
    missing_columns = sorted(REQUIRED_COLUMNS - set(df.columns))
    if missing_columns:
        raise ReportError(
            "入力CSVに必要な列がありません: " + ", ".join(missing_columns)
        )

    validated_df = df.copy()

    if is_blank(validated_df["date"]).any():
        raise ReportError("date は空欄にできません。")

    date_values = validated_df["date"].astype("string").str.strip()
    valid_date_format = date_values.str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    parsed_dates = pd.to_datetime(date_values, format="%Y-%m-%d", errors="coerce")
    if (~valid_date_format.fillna(False) | parsed_dates.isna()).any():
        raise ReportError("date は YYYY-MM-DD 形式の有効な日付を指定してください。")
    validated_df["date"] = parsed_dates.dt.strftime("%Y-%m-%d")

    if is_blank(validated_df["product"]).any():
        raise ReportError("product は空欄にできません。")
    validated_df["product"] = validated_df["product"].astype("string").str.strip()

    for column in ["quantity", "unit_price"]:
        numeric_values = pd.to_numeric(validated_df[column], errors="coerce")
        invalid_rows = numeric_values.isna()
        if invalid_rows.any():
            raise ReportError(f"{column} には数値を指定してください。")
        validated_df[column] = numeric_values

    quantity_values = validated_df["quantity"].astype("string").str.strip()
    if (
        ~quantity_values.str.fullmatch(r"\d+").fillna(False)
        | (validated_df["quantity"] < 0)
    ).any():
        raise ReportError("quantity には0以上の整数を指定してください。")
    validated_df["quantity"] = validated_df["quantity"].astype("int64")

    if (validated_df["unit_price"] < 0).any():
        raise ReportError("unit_price には0以上の数値を指定してください。")

    return validated_df


def add_amount_column(df):
    result_df = df.copy()
    result_df["amount"] = result_df["quantity"] * result_df["unit_price"]
    return result_df


def summarize_by_product(df):
    return (
        df.groupby("product", as_index=False)
        .agg(total_quantity=("quantity", "sum"), total_sales=("amount", "sum"))
        .sort_values("product")
        .reset_index(drop=True)
    )


def summarize_by_date(df):
    return (
        df.groupby("date", as_index=False)
        .agg(total_quantity=("quantity", "sum"), total_sales=("amount", "sum"))
        .sort_values("date")
        .reset_index(drop=True)
    )


def write_reports(summary_by_product, summary_by_date, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    product_csv_path = output_dir / "summary_by_product.csv"
    date_csv_path = output_dir / "summary_by_date.csv"
    excel_path = output_dir / "sales_report.xlsx"

    summary_by_product.to_csv(product_csv_path, index=False)
    summary_by_date.to_csv(date_csv_path, index=False)

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        summary_by_product.to_excel(
            writer, sheet_name="SummaryByProduct", index=False
        )
        summary_by_date.to_excel(writer, sheet_name="SummaryByDate", index=False)

    return {
        "summary_by_product": product_csv_path,
        "summary_by_date": date_csv_path,
        "sales_report": excel_path,
    }


def generate_report(input_path, output_dir):
    sales_df = load_sales_csv(input_path)
    validated_df = validate_sales_data(sales_df)
    sales_with_amount_df = add_amount_column(validated_df)
    product_summary_df = summarize_by_product(sales_with_amount_df)
    date_summary_df = summarize_by_date(sales_with_amount_df)

    return write_reports(product_summary_df, date_summary_df, output_dir)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="売上データCSVから商品別・日付別の集計レポートを生成します。"
    )
    parser.add_argument("--input", required=True, help="入力CSVファイルのパス")
    parser.add_argument("--output-dir", required=True, help="出力フォルダのパス")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        output_paths = generate_report(args.input, args.output_dir)
    except ReportError as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1

    print("レポートを出力しました。")
    print(f"- {output_paths['summary_by_product']}")
    print(f"- {output_paths['summary_by_date']}")
    print(f"- {output_paths['sales_report']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
