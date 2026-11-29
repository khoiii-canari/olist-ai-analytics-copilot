"""
Tầng 2: Pipeline làm sạch theo luật nghiệp vụ Olist & nạp vào SQLite (`data/processed/olist.db`).

Cách chạy từ thư mục gốc project:
    .\.venv\Scripts\python.exe -m src.build_db
"""

import sqlite3
import time
import pandas as pd

from src.config import DB_PATH, PROCESSED_DATA_DIR, RAW_DATA_DIR
from src.ingestion import clean_dataframe, load_file, save_table_to_sqlite


def build_products_table() -> tuple[pd.DataFrame, dict]:
    """
    Áp dụng luật riêng cho bảng `products`:
    - Ghép tên ngành hàng sang tiếng Anh từ bảng dịch (quan hệ 1-1).
    - Nếu thiếu bản dịch tiếng Anh: giữ tên gốc tiếng Bồ; nếu vẫn thiếu -> 'unknown'.
    - Bỏ các cột kích thước/độ dài viết sai chính tả (`product_name_lenght`...).
    """
    products_raw = load_file(RAW_DATA_DIR / "olist_products_dataset.csv")
    products, report = clean_dataframe(products_raw)

    translation_raw = load_file(RAW_DATA_DIR / "product_category_name_translation.csv")
    translation, _ = clean_dataframe(translation_raw)

    # Ghép 1-1 sang tên tiếng Anh
    merged = products.merge(translation, on="product_category_name", how="left")
    merged["product_category_name_english"] = (
        merged["product_category_name_english"]
        .fillna(merged["product_category_name"])
        .fillna("unknown")
    )
    merged["product_category_name"] = merged["product_category_name"].fillna("unknown")

    # Chỉ giữ các cột phục vụ phân tích kinh doanh (loại cột sai chính tả)
    selected = merged[
        ["product_id", "product_category_name", "product_category_name_english"]
    ].copy()

    report["clean_rows"] = len(selected)
    report["cols"] = len(selected.columns)
    report["null_columns"] = {
        c: int(n) for c, n in selected.isna().sum().items() if n > 0
    }
    return selected, report


def create_indexes(conn: sqlite3.Connection) -> None:
    """Tạo chỉ mục (Index) trên các khóa nối JOIN và cột lọc phổ biến để truy vấn nhanh."""
    index_statements = [
        "CREATE INDEX IF NOT EXISTS idx_orders_order_id ON orders(order_id);",
        "CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);",
        "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);",
        "CREATE INDEX IF NOT EXISTS idx_items_order_id ON order_items(order_id);",
        "CREATE INDEX IF NOT EXISTS idx_items_product_id ON order_items(product_id);",
        "CREATE INDEX IF NOT EXISTS idx_products_product_id ON products(product_id);",
        "CREATE INDEX IF NOT EXISTS idx_customers_customer_id ON customers(customer_id);",
        "CREATE INDEX IF NOT EXISTS idx_customers_unique_id ON customers(customer_unique_id);",
        "CREATE INDEX IF NOT EXISTS idx_payments_order_id ON payments(order_id);",
        "CREATE INDEX IF NOT EXISTS idx_reviews_order_id ON reviews(order_id);",
        "CREATE INDEX IF NOT EXISTS idx_reviews_score ON reviews(review_score);",
    ]
    cursor = conn.cursor()
    for stmt in index_statements:
        cursor.execute(stmt)
    conn.commit()


def build_olist_database() -> None:
    """Chạy trọn gói luồng nạp 6 bảng Olist vào `data/processed/olist.db`."""
    start_time = time.perf_counter()
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Nếu file DB cũ tồn tại, xóa đi tạo mới sạch sẽ (idempotent pipeline)
    if DB_PATH.exists():
        DB_PATH.unlink()

    # Danh sách các bảng cần nạp và cột giữ lại
    table_specs = {
        "customers": (
            "olist_customers_dataset.csv",
            ["customer_id", "customer_unique_id", "customer_city", "customer_state"],
        ),
        "orders": (
            "olist_orders_dataset.csv",
            [
                "order_id",
                "customer_id",
                "order_status",
                "order_purchase_timestamp",
                "order_approved_at",
                "order_delivered_carrier_date",
                "order_delivered_customer_date",
                "order_estimated_delivery_date",
            ],
        ),
        "order_items": (
            "olist_order_items_dataset.csv",
            [
                "order_id",
                "order_item_id",
                "product_id",
                "seller_id",
                "shipping_limit_date",
                "price",
                "freight_value",
            ],
        ),
        "payments": (
            "olist_order_payments_dataset.csv",
            [
                "order_id",
                "payment_sequential",
                "payment_type",
                "payment_installments",
                "payment_value",
            ],
        ),
        "reviews": (
            "olist_order_reviews_dataset.csv",
            [
                "review_id",
                "order_id",
                "review_score",
                "review_comment_title",
                "review_comment_message",
                "review_creation_date",
            ],
        ),
    }

    print(f"Bắt đầu xây Database SQLite tại: {DB_PATH}\n")
    print(f"{'Bảng':<14} | {'Dòng gốc':>10} | {'Dòng sạch':>10} | {'Trùng xóa':>9} | {'Cột còn NULL'}")
    print("-" * 85)

    with sqlite3.connect(DB_PATH) as conn:
        # 1. Nạp 5 bảng tiêu chuẩn
        for table_name, (filename, keep_cols) in table_specs.items():
            raw_df = load_file(RAW_DATA_DIR / filename)
            clean_df, report = clean_dataframe(raw_df)
            clean_df = clean_df[keep_cols]

            # Cập nhật lại null_columns chỉ tính trên các cột giữ lại
            nulls = {c: int(n) for c, n in clean_df.isna().sum().items() if n > 0}
            save_table_to_sqlite(clean_df, table_name, conn)

            null_str = ", ".join(f"{k}:{v}" for k, v in nulls.items()) if nulls else "Không có"
            print(
                f"{table_name:<14} | {report['raw_rows']:>10,} | "
                f"{len(clean_df):>10,} | {report['duplicates_removed']:>9,} | {null_str}"
            )

        # 2. Nạp bảng products (có ghép bảng dịch tiếng Anh)
        products_df, p_report = build_products_table()
        save_table_to_sqlite(products_df, "products", conn)
        p_null_str = (
            ", ".join(f"{k}:{v}" for k, v in p_report["null_columns"].items())
            if p_report["null_columns"]
            else "Không có"
        )
        print(
            f"{'products':<14} | {p_report['raw_rows']:>10,} | "
            f"{len(products_df):>10,} | {p_report['duplicates_removed']:>9,} | {p_null_str}"
        )

        # 3. Tạo Index tăng tốc JOIN
        create_indexes(conn)

    elapsed = time.perf_counter() - start_time
    db_size_mb = DB_PATH.stat().st_size / (1024 * 1024)
    print("-" * 85)
    print(f"Hoàn tất! Đã tạo {DB_PATH.name} ({db_size_mb:.1f} MB) trong {elapsed:.2f} giây.")


if __name__ == "__main__":
    build_olist_database()
