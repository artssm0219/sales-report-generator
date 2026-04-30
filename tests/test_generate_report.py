import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from generate_report import ReportError, generate_report  # noqa: E402


def write_csv(path, content):
    path.write_text(content, encoding="utf-8")


def test_generate_report_outputs_expected_files_and_summaries(tmp_path):
    input_path = tmp_path / "sales.csv"
    output_dir = tmp_path / "output"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,3,120",
                "2026-04-01,Banana,5,80",
                "2026-04-02,Apple,2,120",
                "2026-04-02,Orange,4,150",
            ]
        ),
    )

    output_paths = generate_report(input_path, output_dir)

    assert output_paths["summary_by_product"].exists()
    assert output_paths["summary_by_date"].exists()
    assert output_paths["sales_report"].exists()

    product_summary = pd.read_csv(output_paths["summary_by_product"])
    expected_product_summary = pd.DataFrame(
        {
            "product": ["Apple", "Banana", "Orange"],
            "total_quantity": [5, 5, 4],
            "total_sales": [600, 400, 600],
        }
    )
    pd.testing.assert_frame_equal(product_summary, expected_product_summary)

    date_summary = pd.read_csv(output_paths["summary_by_date"])
    expected_date_summary = pd.DataFrame(
        {
            "date": ["2026-04-01", "2026-04-02"],
            "total_quantity": [8, 6],
            "total_sales": [760, 840],
        }
    )
    pd.testing.assert_frame_equal(date_summary, expected_date_summary)

    excel_file = pd.ExcelFile(output_paths["sales_report"])
    assert excel_file.sheet_names == ["SummaryByProduct", "SummaryByDate"]
    pd.testing.assert_frame_equal(
        pd.read_excel(output_paths["sales_report"], sheet_name="SummaryByProduct"),
        expected_product_summary,
    )
    pd.testing.assert_frame_equal(
        pd.read_excel(output_paths["sales_report"], sheet_name="SummaryByDate"),
        expected_date_summary,
    )


def test_generate_report_allows_decimal_unit_price(tmp_path):
    input_path = tmp_path / "sales.csv"
    output_dir = tmp_path / "output"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,2,120.5",
                "2026-04-01,Apple,1,100",
            ]
        ),
    )

    output_paths = generate_report(input_path, output_dir)

    product_summary = pd.read_csv(output_paths["summary_by_product"])
    expected_product_summary = pd.DataFrame(
        {
            "product": ["Apple"],
            "total_quantity": [3],
            "total_sales": [341.0],
        }
    )
    pd.testing.assert_frame_equal(product_summary, expected_product_summary)


def test_generate_report_raises_error_when_required_column_is_missing(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity",
                "2026-04-01,Apple,3",
            ]
        ),
    )

    with pytest.raises(ReportError, match="入力CSVに必要な列がありません: unit_price"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_quantity_is_not_numeric(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,three,120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="quantity には数値を指定してください。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_unit_price_is_not_numeric(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,3,one hundred",
            ]
        ),
    )

    with pytest.raises(ReportError, match="unit_price には数値を指定してください。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_date_is_blank(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                ",Apple,3,120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="date は空欄にできません。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_product_is_blank(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,,3,120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="product は空欄にできません。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_date_format_uses_slashes(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026/04/01,Apple,3,120",
            ]
        ),
    )

    with pytest.raises(
        ReportError, match="date は YYYY-MM-DD 形式の有効な日付を指定してください。"
    ):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_date_is_invalid(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-02-30,Apple,3,120",
            ]
        ),
    )

    with pytest.raises(
        ReportError, match="date は YYYY-MM-DD 形式の有効な日付を指定してください。"
    ):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_quantity_is_negative(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,-1,120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="quantity には0以上の整数を指定してください。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_quantity_is_decimal(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,1.5,120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="quantity には0以上の整数を指定してください。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_unit_price_is_negative(tmp_path):
    input_path = tmp_path / "sales.csv"
    write_csv(
        input_path,
        "\n".join(
            [
                "date,product,quantity,unit_price",
                "2026-04-01,Apple,3,-120",
            ]
        ),
    )

    with pytest.raises(ReportError, match="unit_price には0以上の数値を指定してください。"):
        generate_report(input_path, tmp_path / "output")


def test_generate_report_raises_error_when_input_file_does_not_exist(tmp_path):
    with pytest.raises(ReportError, match="入力CSVファイルが見つかりません"):
        generate_report(tmp_path / "missing.csv", tmp_path / "output")
