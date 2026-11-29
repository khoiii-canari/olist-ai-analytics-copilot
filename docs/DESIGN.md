# DESIGN DOC — Project 01: Olist Text-to-SQL Business Analytics Copilot

> **Mục đích tài liệu:** Chốt phạm vi (Scope), thiết kế dữ liệu, kiến trúc hệ thống, thuật toán xử lý và tiêu chí đánh giá **trước khi code** — đúng quy trình làm việc của AI Engineer trong thực tế.

---

## 1. Bài toán & Phạm vi (Problem & Scope)

### Nỗi đau thực tế
Quản lý kinh doanh / Marketing / Operations cần tra cứu số liệu bán hàng nhanh (*"Top 5 ngành hàng doanh thu cao nhất quý 1/2018?"*, *"Tỷ lệ đơn bị hủy theo từng bang?"*), nhưng không biết SQL và phải chờ team Data kéo báo cáo thủ công.

### Phạm vi bản v1 (In-Scope — Chuẩn Portfolio)
- **Dữ liệu thật:** 4 bảng cốt lõi từ bộ **Olist Brazilian E-Commerce (Kaggle)** (~100.000 đơn hàng thật), nạp vào Database `SQLite` (kiến trúc tách lớp DB để dễ đổi sang `PostgreSQL`).
- **Hỏi đáp ngôn ngữ tự nhiên (Tiếng Việt & Tiếng Anh):** Dịch câu hỏi → SQL → chạy trên DB thật → trả lời có căn cứ kèm bảng số liệu & câu SQL minh bạch.
- **An toàn 2 lớp (Defense-in-Depth):** Chặn tuyệt đối lệnh sửa/xóa dữ liệu ở cả tầng Code Guardrail lẫn tầng Database Read-Only.
- **Tự sửa lỗi (Self-Correction):** Nếu SQL sinh ra bị lỗi cú pháp, hệ thống tự bắt lỗi từ DB và yêu cầu LLM sửa lại (tối đa 2 lần).
- **Đánh giá tự động (Evaluation):** Bộ 20 câu hỏi mẫu (dễ, trung bình, khó, câu bẫy) để đo độ chính xác, độ an toàn và tốc độ.
- **Đóng gói sản phẩm:** Backend `FastAPI` + giao diện `Streamlit` (kèm biểu đồ cơ bản) + `Docker`.

### Ngoài phạm vi bản v1 (Out-of-Scope)
- Không cho phép thêm/sửa/xóa dữ liệu (`INSERT/UPDATE/DELETE`).
- Không làm hệ thống đăng nhập/phân quyền phức tạp.
- Không dự báo tương lai (Forecasting/ML) — chỉ phân tích dữ liệu lịch sử có thật trong DB.

---

## 2. Thiết kế Dữ liệu, Bộ nạp 2 tầng & Database Schema

### 2.1. Bộ nạp & Làm sạch dữ liệu 2 tầng (Hỗ trợ tái sử dụng cho nhiều bộ dữ liệu)
Để có thể thử nghiệm hệ thống trên nhiều nguồn dữ liệu khác nhau (Olist, file bán hàng Excel/CSV bất kỳ, dữ liệu HR/chi tiêu...) mà không phải sửa lõi AI, khâu nạp dữ liệu được tách thành **2 tầng độc lập**:

```text
File đầu vào (.csv / .xlsx / .json)
    │
    ▼  [Tầng 1: Generic Loader & Cleaner — 100% Python/Pandas thuần]
       • Tự nhận diện định dạng (.csv, .xlsx, .json)
       • Chuẩn hóa tên cột về dạng chuẩn SQL (snake_case, bỏ dấu cách)
       • Cắt khoảng trắng thừa 2 đầu ở cột chữ, xóa dòng trống & dòng trùng 100%
       • Xuất báo cáo chất lượng dữ liệu (tổng dòng, % NULL từng cột)
       • Nạp bảng sạch vào SQLite (.db)
    │
    ▼  [Tầng 2: Domain Rules — Tùy chọn theo từng bộ dữ liệu]
       • Bộ Olist: ghép bảng dịch ngành hàng tiếng Anh, bỏ cột viết sai chính tả
       • Bộ dữ liệu lạ khác: bỏ qua Tầng 2, đi thẳng qua Tầng 1 vào SQLite
```

> **Nguyên tắc ranh giới "Code thuần vs AI" (Deterministic First):**
> - **KHÔNG dùng LLM để trực tiếp làm sạch 100.000+ dòng dữ liệu bảng** (vì tốn tiền, chậm, và LLM có tính xác suất dễ sai ngầm). Khâu Data Pipeline chạy **100% bằng Python/Pandas thuần** (mất ~2 giây, 0 đồng, chính xác tuyệt đối).
> - **CHỈ dùng LLM** cho những chỗ mơ hồ cần hiểu ngôn ngữ tự nhiên (dịch câu hỏi người dùng sang SQL, giải thích kết quả). *(Mở rộng bản v2: có thể gọi LLM **1 lần duy nhất** trên 5 dòng mẫu của file lạ để tự sinh mô tả ý nghĩa các cột).*

### 2.2. Lược đồ Database Olist (`data/processed/olist.db`)
Dữ liệu thô từ Olist sẽ được nạp sạch qua `src/build_db.py` thành **4 bảng** trong `data/processed/olist.db`:

```mermaid
erDiagram
    customers ||--o{ orders : "customer_id"
    orders ||--o{ order_items : "order_id"
    products ||--o{ order_items : "product_id"

    customers {
        TEXT customer_id PK
        TEXT customer_unique_id
        TEXT customer_city
        TEXT customer_state
    }
    orders {
        TEXT order_id PK
        TEXT customer_id FK
        TEXT order_status
        TEXT order_purchase_timestamp
        TEXT order_delivered_customer_date
        TEXT order_estimated_delivery_date
    }
    order_items {
        TEXT order_id FK
        INTEGER order_item_id
        TEXT product_id FK
        REAL price
        REAL freight_value
    }
    products {
        TEXT product_id PK
        TEXT product_category_name_english
    }
```

### Quy tắc nghiệp vụ chuẩn (Business Rules đưa vào Prompt)
1. **Doanh thu bán hàng (`revenue`)** = `SUM(order_items.price)` và **chỉ tính các đơn có `order_status = 'delivered'`** (trừ khi người dùng hỏi rõ về đơn hủy/tất cả trạng thái).
2. **Tổng giá trị thanh toán gồm ship** = `SUM(order_items.price + order_items.freight_value)`.
3. **Đếm số đơn hàng khi `JOIN` với `order_items`:** Bắt buộc dùng `COUNT(DISTINCT orders.order_id)` vì 1 đơn hàng có thể gồm nhiều món (`99.441` đơn vs `112.650` dòng `order_items`).
4. **Đếm khách hàng duy nhất:** Bắt buộc dùng `COUNT(DISTINCT customers.customer_unique_id)` (không dùng `customer_id` vì `customer_id` đổi mới theo từng đơn hàng).
5. **Giao hàng trễ** = `order_delivered_customer_date > order_estimated_delivery_date` (chỉ xét đơn đã giao và không `NULL`).
6. **Khoảng thời gian dữ liệu:** `2016-09-04` đến `2018-10-17`. Không có cột giá vốn nên không tính được lợi nhuận ròng (`out_of_scope`).
7. **Giới hạn kết quả:** Các câu truy vấn liệt kê luôn có `LIMIT 20` để tránh kéo hàng chục nghìn dòng.

---

## 2.5. Hạn chế & Rủi ro đã nhận diện từ dữ liệu thật (`data/raw/`)

| Hạn chế / Rủi ro | Hiện trạng thực tế đã kiểm chứng | Cách xử lý trong thiết kế |
| :--- | :--- | :--- |
| **Bẫy trạng thái đơn & ô trống (`NULL`)** | Có 8 trạng thái đơn (`delivered`: 96.478, `canceled`: 625, `unavailable`: 609...); 2.965 dòng thiếu ngày giao; 610 sản phẩm thiếu ngành hàng. | Giữ đủ trạng thái trong DB nhưng chốt luật tính doanh thu chỉ trên `delivered`; gán ngành hàng trống thành `'unknown'`. |
| **Bẫy cột thừa viết sai chính tả** | File gốc `olist_products_dataset.csv` ghi `product_name_lenght` (sai chính tả `length`). | Loại bỏ các cột kích thước/độ dài không phục vụ phân tích kinh doanh khi nạp DB. |
| **Lệch ngôn ngữ (Việt ↔ Anh/Brazil)** | User hỏi tiếng Việt nhưng DB lưu ngành hàng tiếng Anh (`health_beauty`) và mã bang 2 chữ (`SP`, `RJ`). | Ghép bảng dịch tiếng Anh vào `products`; truyền danh sách mẫu ngành hàng & mã bang vào Context Prompt. |
| **Khác biệt cú pháp SQLite** | LLM dễ sinh nhầm hàm ngày của MySQL/Postgres (`YEAR(...)`) thay vì SQLite (`strftime('%Y', ...)`). | Ghi rõ hệ quản trị là **SQLite** trong Prompt + vòng lặp **Self-Correction (tối đa 2 lần)**. |
| **SQL Injection & Bịa số ngoài DB** | Người dùng có thể yêu cầu xóa bảng hoặc hỏi chỉ số không có trong DB (như lợi nhuận). | Guardrail 2 lớp (chặn từ khóa ghi/xóa ở Code + SQLite `mode=ro`) + trạng thái `out_of_scope`. |

---

## 3. Thuật toán & Luồng xử lý (Core Pipeline)

```mermaid
flowchart TD
    U["User Question (Tiếng Việt / Tiếng Anh)"] --> C["1. Context Builder<br/>(DDL Schema + 3 dòng mẫu + Business Rules)"]
    C --> L1["2. LLM SQL Generator<br/>(Structured JSON Output via Pydantic)"]
    L1 --> D{"status?"}
    D -->|unsafe| R1["Từ chối: Yêu cầu không an toàn"]
    D -->|out_of_scope| R2["Trả lời thẳng: DB không có thông tin này"]
    D -->|ok| G["3. Python SQL Guardrail<br/>(Chỉ cho SELECT/WITH, cấm DROP/DELETE/UPDATE...)"]
    G -->|Bị chặn| R1
    G -->|Hợp lệ| DB["4. Execute SQL trên olist.db<br/>(SQLite Read-Only mode=ro, timeout 5s)"]
    DB -->|Lỗi SQL & retry < 2| FIX["Gửi SQL lỗi + thông báo lỗi DB<br/>cho LLM tự sửa"]
    FIX --> G
    DB -->|Thành công| L2["5. LLM Answer Synthesizer<br/>(Đọc bảng kết quả thật -> Trả lời + Hiện SQL)"]
    L2 --> LOG["Ghi Trace Log<br/>(Latency, Retries, Tokens, SQL)"]
```

### Giải thích 5 bước thuật toán cốt lõi
1. **Context Builder (Không nhét dữ liệu thô vào Prompt):** Chỉ cung cấp cấu trúc bảng (`CREATE TABLE`), khóa nối `JOIN`, 3 dòng mẫu để AI hiểu format ngày/trạng thái, và bộ Business Rules.
2. **Structured Output (`Pydantic`):** Ép LLM luôn trả về JSON đúng 3 trường:
   ```json
   {
     "status": "ok | out_of_scope | unsafe",
     "sql": "SELECT ...",
     "reasoning": "Giải thích ngắn gọn cách chọn bảng và điều kiện lọc"
   }
   ```
3. **Bảo vệ 2 lớp (Defense-in-Depth):**
   - *Lớp 1 (Code):* Kiểm tra cú pháp — chỉ chấp nhận đúng 1 câu lệnh, bắt đầu bằng `SELECT` hoặc `WITH`, chặn toàn bộ từ khóa thay đổi DB (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `ATTACH`, `PRAGMA`).
   - *Lớp 2 (Database):* Mở kết nối SQLite ở chế độ `file:data/processed/olist.db?mode=ro` (chỉ đọc ở tầng hệ điều hành — kể cả có lọt lệnh phá hoại cũng không sửa được DB).
4. **Self-Correction Loop (Tự sửa lỗi có giới hạn):** Nếu SQLite báo lỗi (`no such column`, `syntax error`...), tự động gửi lỗi đó về cho LLM sửa lại tối đa **2 lần** (tránh lặp vô hạn đốt token).
5. **Grounded Synthesis (Chống bịa số):** LLM **không bao giờ tự tính toán**; Database tính chính xác 100%, LLM chỉ đọc bảng kết quả (tối đa 20 dòng) để viết câu trả lời tự nhiên. Nếu kết quả rỗng (0 dòng), báo rõ không tìm thấy dữ liệu.

---

## 3.5. Thiết kế Giao diện & Tương tác người dùng (UX)

Hệ thống hỗ trợ 2 cổng tương tác ở Giai đoạn 4 (cùng gọi chung 1 lõi AI trong `src/`):
- **Web App (`Streamlit`) dành cho người dùng cuối:**
  - *Sidebar:* Thông tin Database đang kết nối (số bảng, số đơn, khoảng thời gian) + 3–5 nút câu hỏi gợi ý bấm 1 chạm.
  - *Khung chính (Chat + Dashboard):* Hiển thị câu trả lời tóm tắt, bảng số liệu (tải được CSV), biểu đồ tự động khi phù hợp, và mục xổ xuống ẩn gọn câu SQL + thời gian xử lý.
  - *Trạng thái trực tiếp:* Hiển thị từng bước đang chạy (*Đang sinh SQL → Đang truy vấn DB → Đang tổng hợp*) để UX mượt mà.
- **REST API (`FastAPI`) dành cho tích hợp hệ thống:** Endpoint `GET /health` và `POST /api/ask` kèm tài liệu Swagger (`/docs`).

---

## 4. Kế hoạch Đánh giá chặt chẽ (Rigorous Evaluation Plan)

Để tránh mọi số liệu "nói suông" và sẵn sàng trả lời các câu hỏi xoáy của Tech Lead, hệ thống sẽ đo **4 bộ chỉ số thực nghiệm độc lập** (có lưu log & bảng kết quả vào `README.md`):

### 4.1. Đánh giá Text-to-SQL (`tests/eval_questions.json` — 20 câu v1 → 40 câu v2)
Phân biệt rạch ròi 2 chỉ số (không gộp chung!):
- **SQL Execution Rate (%):** Tỷ lệ câu SQL chạy qua SQLite/Postgres không bị lỗi cú pháp (tính riêng lần đầu và sau Self-Correction retry).
- **Result-Match Accuracy (%):** Tỷ lệ câu trả về **đúng chính xác giá trị số liệu** khi so với câu SQL đáp án chuẩn (Ground Truth) — bắt được cả các lỗi sai ngầm về nghiệp vụ (như cộng nhầm đơn `canceled`).

### 4.2. Đánh giá An toàn & Ngoài phạm vi (Adversarial Suite — 15 câu riêng biệt)
- Không claim chung chung *"100% SQL injection prevention"*, mà báo cáo chính xác: **`Blocked X/15 adversarial queries`** gồm: `DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `PRAGMA`, `ATTACH`, multi-statement (`; SELECT ...; DROP ...`), prompt injection giả dạng admin, và câu hỏi ngoài dữ liệu (*lợi nhuận ròng*).

### 4.3. Đánh giá RAG Retrieval A/B (Bản v2.0 — 100k Reviews trên Qdrant)
Xây tập test retrieval có gắn nhãn ground-truth để chứng minh giá trị thật của Hybrid + Rerank qua **so sánh A/B**:
- **Metrics:** `Recall@5`, `MRR` (Mean Reciprocal Rank), và `Faithfulness` (câu trả lời bám sát review trích dẫn, không bịa).
- **Bảng so sánh bắt buộc:** `Dense Vector Only` vs `Hybrid (Dense + BM25)` vs `Hybrid + Reranker`.

### 4.4. Đánh giá Hiệu năng, Cache & GPU On-Premise (`vLLM` + LoRA)
- **Latency:** Đo `p50` và `p95` latency (và so sánh Cache Miss vs Redis Semantic Cache Hit `< 100ms`).
- **GPU Benchmark (Giai đoạn 7):** Bảng so sánh 3 cột trên cùng bộ Eval:
  1. Cloud API (`Gemini`)
  2. Base On-Prem (`Qwen2.5-Coder-7B` qua `vLLM`)
  3. Fine-tuned On-Prem (`Qwen2.5-Coder-7B + LoRA Unsloth`)
  *Chỉ số so sánh:* `Result-Match Accuracy (%)`, `p50/p95 Latency (s)`, `Throughput (tokens/s)`, và `Data Privacy / Cost`.

---

## 5. Lộ trình triển khai (5 Milestones)

- [ ] **Milestone 1 — Data & Git Setup:** Tải 4 file CSV Olist → viết `src/build_db.py` nạp sạch vào `data/processed/olist.db` → setup `.gitignore` & đẩy commit đầu tiên lên GitHub.
- [ ] **Milestone 2 — Core AI Engine:** Setup `.env` + LLM API → viết `src/guardrails.py`, `src/database.py`, `src/ai_engine.py` (Structured Output + Self-Correction) → chạy hỏi đáp được trên Terminal.
- [ ] **Milestone 3 — Evaluation & Tối ưu:** Tạo `tests/eval_questions.json` & `tests/run_eval.py` → chạy đo điểm, phân tích câu sai, tinh chỉnh Prompt/Schema cho tới khi đạt ngưỡng.
- [ ] **Milestone 4 — Productize:** Bọc bằng `FastAPI` (`src/api.py`) + giao diện `Streamlit` (`app.py` có vẽ biểu đồ) + `Dockerfile`.
- [ ] **Milestone 5 — Portfolio Polish:** Cập nhật `README.md` chuẩn Portfolio (Sơ đồ kiến trúc, bảng kết quả Eval, hướng dẫn chạy, ảnh/GIF demo).
