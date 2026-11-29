"""
Tầng 1: Bộ nạp & làm sạch dữ liệu tổng quát (Generic Loader & Cleaner).

Dùng chung cho MỌI bộ dữ liệu dạng bảng (.csv, .xlsx, .json, .parquet) — 100% Python/Pandas thuần.
Không chứa luật nghiệp vụ riêng của Olist để có thể tái sử dụng cho nhiều loại dữ liệu khác nhau.
"""

from pathlib import Path
import re
import sqlite3
import pandas as pd


def load_file(file_path: Path) -> pd.DataFrame:
    """Đọc dữ liệu từ file dựa theo phần mở rộng (.csv, .xlsx, .json, .parquet)."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path)
    if suffix == ".json":
        return pd.read_json(path)
    if suffix == ".parquet":
        return pd.read_parquet(path)

    raise ValueError(f"Định dạng file chưa được hỗ trợ: '{suffix}' ({path.name})")


def normalize_column_name(col: str) -> str:
    """Chuẩn hóa tên cột về dạng chuẩn SQL (snake_case, chữ thường, không dấu cách thừa)."""
    cleaned = str(col).strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_")


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Làm sạch cơ bản cho mọi DataFrame:
    1. Chuẩn hóa tên cột về snake_case.
    2. Xóa các dòng rỗng hoàn toàn.
    3. Cắt khoảng trắng thừa 2 đầu ở các cột chữ (chuỗi rỗng -> None).
    4. Xóa các dòng trùng lặp 100%.

    Trả về: (DataFrame đã làm sạch, báo cáo thống kê làm sạch).
    """
    raw_rows = len(df)
    cleaned = df.copy()

    # 1. Chuẩn hóa tên cột
    cleaned.columns = [normalize_column_name(c) for c in cleaned.columns]

    # 2. Xóa dòng trống hoàn toàn
    cleaned = cleaned.dropna(how="all")

    # 3. Cắt khoảng trắng thừa ở các cột dạng chữ
    text_cols = cleaned.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        cleaned[col] = cleaned[col].str.strip()
        cleaned.loc[cleaned[col] == "", col] = None

    # 4. Xóa các dòng trùng lặp hoàn toàn
    before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    duplicates_removed = before_dedup - len(cleaned)

    # Thống kê cột còn giá trị NULL
    null_counts = cleaned.isna().sum()
    null_summary = {
        col: int(cnt) for col, cnt in null_counts.items() if cnt > 0
    }

    report = {
        "raw_rows": raw_rows,
        "clean_rows": len(cleaned),
        "cols": len(cleaned.columns),
        "duplicates_removed": duplicates_removed,
        "null_columns": null_summary,
    }
    return cleaned, report


def save_table_to_sqlite(
    df: pd.DataFrame,
    table_name: str,
    conn: sqlite3.Connection,
    if_exists: str = "replace",
) -> None:
    """Nạp DataFrame vào 1 bảng trong SQLite Database."""
    df.to_sql(table_name, conn, if_exists=if_exists, index=False)
