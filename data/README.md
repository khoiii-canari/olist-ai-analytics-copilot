# Dataset Guide — Olist Brazilian E-Commerce

Các file CSV gốc và file SQLite `.db` có dung lượng lớn (~126 MB) nên không được lưu trực tiếp trong Git (đã khai báo trong `.gitignore`).

## Cách tải dữ liệu
1. Truy cập Kaggle: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
2. Tải về, giải nén và đặt các file CSV vào thư mục `data/raw/`.

## 5 file CSV cốt lõi dùng cho bản v1
- `data/raw/olist_orders_dataset.csv`
- `data/raw/olist_order_items_dataset.csv`
- `data/raw/olist_products_dataset.csv`
- `data/raw/olist_customers_dataset.csv`
- `data/raw/product_category_name_translation.csv`

## Tạo Database sạch
Sau khi có dữ liệu trong `data/raw/`, chạy lệnh sau từ thư mục gốc project để tạo `data/processed/olist.db`:
```powershell
.\.venv\Scripts\python.exe -m src.build_db
```
