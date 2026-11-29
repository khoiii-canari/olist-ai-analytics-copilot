"""Quản lý tập trung đường dẫn và cấu hình cho toàn bộ project."""

from pathlib import Path

# Thư mục gốc của project (01-sales-ai-assistant/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Thư mục dữ liệu
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Đường dẫn Database SQLite sau khi làm sạch & nạp
DB_PATH = PROCESSED_DATA_DIR / "olist.db"
