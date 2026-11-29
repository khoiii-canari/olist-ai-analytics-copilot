# Bảng Tra Cứu Cú Pháp Python & Pandas (Cheatsheet)

> **Cách dùng:** Đừng học thuộc lòng! Mở file này chia đôi màn hình bên cạnh file code, cần thao tác gì thì tra đúng mục đó rồi tự gõ lại theo tên cột/biến của bài mình.

---

## 1. Python Cốt Lõi (Dùng 80% thời gian)

| Mục đích | Cú pháp | Ví dụ |
| :--- | :--- | :--- |
| In ra màn hình có chèn biến (`f-string`) | `print(f"Chữ {bien}")` | `print(f"Tổng tiền: {total:,} đ")` |
| Danh sách (`list`) | `ds = [a, b, c]` | `cities = ["Hà Nội", "TP.HCM"]` |
| Từ điển (`dict` — giống JSON) | `d = {"key": value}` | `item = {"name": "Chuột", "price": 350000}` |
| Lấy giá trị từ `dict` an toàn | `d.get("key", mac_dinh)` | `item.get("price", 0)` |
| Điều kiện `if / elif / else` | `if dk: ... else: ...` | `if qty > 0: print("Hợp lệ")` |
| Vòng lặp `for` | `for x in ds:` | `for c in cities: print(c)` |
| Viết hàm (`function`) | `def ten_ham(tham_so): return kq` | `def tinh_tien(sl, gia): return sl * gia` |
| Bắt lỗi tránh crash chương trình | `try: ... except Exception as e:` | `try: x = int("abc") except ValueError: x = 0` |

### Ví dụ nhanh Python (hàm + dict + f-string)
```python
def format_vnd(amount):
    return f"{amount:,.0f} VNĐ"

summary = {
    "total_orders": 16,
    "total_revenue": 15200000,
}
print(f"Tổng đơn: {summary['total_orders']} | Doanh thu: {format_vnd(summary['total_revenue'])}")
```

---

## 2. Pandas: Đọc & Khám Phá Dữ Liệu

> Luôn mở đầu file bằng: `import pandas as pd`

| Mục đích | Cú pháp | Ví dụ |
| :--- | :--- | :--- |
| Đọc file CSV | `df = pd.read_csv("duong_dan")` | `df = pd.read_csv("data/sales.csv")` |
| Xem `n` dòng đầu (mặc định 5) | `df.head(n)` | `print(df.head())` |
| Xem `n` dòng cuối | `df.tail(n)` | `print(df.tail(3))` |
| Xem số dòng, số cột | `df.shape` | `print(df.shape)` → `(20, 7)` |
| Xem kiểu dữ liệu & số dòng không rỗng | `df.info()` | `df.info()` |
| Đếm số ô bị thiếu (`NaN`) mỗi cột | `df.isna().sum()` | `print(df.isna().sum())` |
| Đếm số dòng bị trùng lặp | `df.duplicated().sum()` | `print(df.duplicated().sum())` |
| Xem các giá trị duy nhất của 1 cột | `df["cot"].unique()` | `print(df["city"].unique())` |
| Đếm tần suất xuất hiện của từng giá trị | `df["cot"].value_counts()` | `print(df["city"].value_counts())` |

---

## 3. Pandas: Làm Sạch Dữ Liệu (Data Cleaning)

> **Lưu ý quan trọng:** Đa số hàm làm sạch trong Pandas trả về **bảng mới** chứ không tự sửa bảng cũ, nên phải gán lại `df = df....`!

| Mục đích | Cú pháp | Ví dụ |
| :--- | :--- | :--- |
| Xóa dòng trùng lặp hoàn toàn | `df = df.drop_duplicates()` | `df = df.drop_duplicates()` |
| Xóa dòng bị thiếu ở bất kỳ cột nào | `df = df.dropna()` | `df = df.dropna()` |
| Xóa dòng bị thiếu ở **các cột chỉ định** | `df = df.dropna(subset=["c1", "c2"])` | `df = df.dropna(subset=["sl", "gia"])` |
| Điền giá trị thay cho ô bị thiếu | `df["cot"] = df["cot"].fillna(gia_tri)` | `df["gia"] = df["gia"].fillna(0)` |
| Lọc dòng theo 1 điều kiện | `df = df[df["cot"] > 0]` | `df = df[df["sl"] > 0]` |
| Lọc dòng theo nhiều điều kiện (`&` là VÀ, `\|` là HOẶC) | `df[(dk1) & (dk2)]` | `df[(df["sl"] > 0) & (df["city"] == "Hà Nội")]` |
| Xóa khoảng trắng thừa 2 đầu chuỗi | `df["cot"].str.strip()` | `df["ten"] = df["ten"].str.strip()` |
| Đổi toàn bộ chữ thành chữ thường | `df["cot"].str.lower()` | `df["ten"] = df["ten"].str.lower()` |
| Viết hoa chữ cái đầu mỗi từ | `df["cot"].str.title()` | `df["ten"] = df["ten"].str.title()` |
| Viết hoa chữ cái đầu câu | `df["cot"].str.capitalize()` | `df["ten"] = df["ten"].str.capitalize()` |
| Nối nhiều thao tác chuỗi liên tiếp | `df["cot"].str.strip().str.lower()` | `df["ten"] = df["ten"].str.strip().str.lower()` |
| Ép kiểu dữ liệu cột (số nguyên / số thực) | `df["cot"].astype(int)` | `df["sl"] = df["sl"].astype(int)` |

### Ví dụ nhanh: Chuẩn hóa cột chữ bị viết lộn xộn
```python
# Ví dụ dữ liệu bẩn: "  áo thun ", "Áo Thun", "áo thun"
df["ten_sp"] = df["ten_sp"].str.strip().str.lower()
# Kết quả đồng bộ hết thành: "áo thun"

# Mẹo: Nếu muốn giữ cách viết đẹp như "Cáp sạc Type-C" thay vì "cáp sạc type-c",
# có thể dùng .replace({"cáp sạc type-c": "Cáp sạc Type-C"}) sau khi .strip()
```

---

## 4. Pandas: Tính Toán, Gom Nhóm & Sắp Xếp

| Mục đích | Cú pháp | Ví dụ |
| :--- | :--- | :--- |
| Tạo cột mới từ các cột khác | `df["cot_moi"] = df["a"] * df["b"]` | `df["thanh_tien"] = df["sl"] * df["gia"]` |
| Tính tổng / trung bình / lớn nhất 1 cột | `df["cot"].sum()` / `.mean()` / `.max()` | `tong = df["thanh_tien"].sum()` |
| Gom nhóm và tính tổng theo từng nhóm | `df.groupby("nhom")["so"].sum()` | `by_sp = df.groupby("ten_sp")["thanh_tien"].sum()` |
| Gom nhóm và tính nhiều chỉ số cùng lúc | `df.groupby("nhom").agg(...)` | `df.groupby("ten_sp").agg(tong_sl=("sl", "sum"), tong_tien=("thanh_tien", "sum"))` |
| Sắp xếp giảm dần (lớn → nhỏ) | `.sort_values(ascending=False)` | `by_sp.sort_values(ascending=False)` |
| Sắp xếp DataFrame theo 1 cột cụ thể | `df.sort_values("cot", ascending=False)` | `df.sort_values("thanh_tien", ascending=False)` |
| Lấy Top `k` dòng đầu sau khi sắp xếp | `.head(k)` | `by_sp.sort_values(ascending=False).head(3)` |
| Lưu bảng đã sạch ra file CSV mới | `df.to_csv("ten_file.csv", index=False)` | `df.to_csv("data/sales_clean.csv", index=False)` |

### Ví dụ nhanh: Gom nhóm & in Top 3 đẹp mắt
```python
top_items = (
    df.groupby("ten_sp")["thanh_tien"]
    .sum()
    .sort_values(ascending=False)
)
print(top_items.head(3))
```

---

## 5. Từ Điển 5 Lỗi Python/Pandas Hay Gặp Nhất (Đọc Là Biết Sửa)

| Thông báo lỗi | Nghĩa là gì? | Cách kiểm tra nhanh |
| :--- | :--- | :--- |
| `FileNotFoundError` | Không tìm thấy file | Kiểm tra bạn đang đứng đúng thư mục `01-sales-ai-assistant` chưa, đường dẫn `"data/sales.csv"` đúng chữ chưa. |
| `KeyError: 'xyz'` | Không có cột (hoặc key) tên `'xyz'` | Chạy `print(df.columns)` để xem tên cột thật sự (hay bị sai chữ hoa/thường hoặc dư dấu cách). |
| `NameError: name 'x' is not defined` | Dùng biến `x` trước khi khai báo (hoặc gõ sai chính tả tên biến) | Kiểm tra lại chính tả biến ở các dòng trên. |
| `TypeError` | Làm phép toán sai kiểu (vd: cộng chữ với số) | Kiểm tra kiểu dữ liệu bằng `df.info()` hoặc `print(type(bien))`. |
| `SyntaxError` | Thiếu dấu ngoặc `)`, dấu nháy `"`, dấu hai chấm `:`, hoặc thụt lề sai | Nhìn ngay dòng bị chỉ mũi tên `^` và **dòng ngay phía trên nó**. |

---

## 6. SQL Cốt Lõi Cho AI/Data (Chỉ 6 Từ Khóa Dùng 90% Thời Gian)

> Nếu bạn đã biết Pandas thì SQL cực dễ — gần như 1-đổi-1 với Pandas!

| Từ khóa SQL | Ý nghĩa | Tương đương bên Pandas |
| :--- | :--- | :--- |
| `SELECT cot1, SUM(cot2)` | Chọn cột cần lấy / tính tổng (`SUM`, `COUNT`, `AVG`) | `df[["cot1", "cot2"]]`, `.sum()` |
| `FROM bang` | Lấy dữ liệu từ bảng nào | `df` |
| `JOIN bang2 ON a.id = b.id` | Ghép 2 bảng lại theo khóa chung (`order_id`, `product_id`) | `pd.merge(df1, df2, on="id")` |
| `WHERE dieu_kien` | Lọc dòng theo điều kiện | `df[df["col"] == "x"]` |
| `GROUP BY cot` | Gom nhóm theo từng danh mục / thành phố | `df.groupby("cot")` |
| `ORDER BY cot DESC LIMIT 5` | Sắp xếp giảm dần (`DESC`) và lấy 5 dòng đầu | `.sort_values(ascending=False).head(5)` |

### Ví dụ 1 câu SQL thực tế trên bộ Olist (đọc từ trên xuống dưới cực dễ hiểu)
```sql
-- Tìm Top 5 ngành hàng có doanh thu cao nhất (chỉ tính đơn đã giao)
SELECT
    p.product_category_name_english AS category,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 5;
```
