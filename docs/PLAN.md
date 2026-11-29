# MASTER PLAN — Project 01: Olist Text-to-SQL Business Analytics Copilot

> **Nguyên tắc thực hiện:** Hiểu rõ *Tại sao làm → Input là gì → Output ra sao → Rủi ro ở đâu* trước khi viết bất kỳ dòng code nào. Hoàn thành đủ **Tiêu chí nghiệm thu (Definition of Done)** của giai đoạn trước mới chuyển sang giai đoạn sau — **không đốt cháy giai đoạn**.

---

## 0. Vị trí của Project 1 trong hành trình AI Engineer (Bức tranh lớn)

| Project | Tên hệ thống | Kỹ năng cốt lõi rèn luyện | Vai trò trong Portfolio |
| :--- | :--- | :--- | :--- |
| **Project 1 *(Hiện tại)*** | **Olist Text-to-SQL Analytics Copilot** | Python, Pandas, SQL/SQLite, Git/GitHub, LLM API, Structured Output, Guardrails, Evaluation, FastAPI, Docker, GPU Self-host (`vLLM`) | Chứng minh nền tảng vững cả **Data** lẫn **AI Engineering** |
| **Project 2 *(Tiếp theo)*** | **Advanced RAG Copilot (Tài liệu tiếng Việt)** | Chunking, Vector DB, Hybrid Search, Reranking, Citations, Chống bịa đặt | Kỹ năng được tuyển nhiều nhất trên JD AI Engineer |
| **Project 3 *(Chốt Portfolio)*** | **Stateful AI Agent / Document Intelligence** | LangGraph, Multi-step Tool Calling, Human-in-the-Loop, OCR/Pydantic Validation | Phân biệt ứng viên Junior với Middle/Senior |

---

## 1. Kế hoạch chi tiết Project 1 (5 Giai đoạn chính + 1 Giai đoạn Bonus GPU)

> Nhịp độ gợi ý: **1.5 – 2 giờ/ngày** (tổng khoảng **14 – 18 ngày** cho bản v1 hoàn chỉnh, chưa tính giai đoạn Bonus GPU).

---

### Giai đoạn 0 — Thiết kế & Khảo sát bài toán *(Ngày 1 — HÔM NAY)*
* **Mục tiêu:** Hiểu thấu đáo bài toán, dữ liệu thật, kiến trúc và rủi ro trước khi chạm vào code.
* **Kiến thức cần nắm:**
  * Cách tổ chức thư mục chuẩn GitHub (`data/raw`, `data/processed`, `src/`, `docs/`, `tests/`, `.gitignore`, `.env.example`).
  * Luồng hoạt động 2 nhánh tách biệt của hệ thống AI: **Data Pipeline** vs **AI Query Pipeline**.
  * 5 bẫy thực tế của bộ Olist (xem mục Rủi ro trong `docs/DESIGN.md`).
* **Đầu ra (Definition of Done):**
  * [x] Chốt bộ dữ liệu thật **Olist (Kaggle)** trong `data/raw/`.
  * [x] Hoàn thiện tài liệu thiết kế `docs/DESIGN.md` và kế hoạch `docs/PLAN.md`.
  * [ ] Đọc hiểu toàn bộ `docs/DESIGN.md` và `docs/PLAN.md`, không còn điểm nào mơ hồ.

---

### Giai đoạn 1 — Data Pipeline & Quy trình Git/GitHub *(Ngày 2 – 4)*
* **Mục tiêu:** Biến 5 file CSV thô thành 1 Database SQLite sạch chuẩn doanh nghiệp, và đưa project lên GitHub đúng quy trình kỹ sư.
* **Kiến thức cần hiểu trước khi làm:**
  * Khái niệm **Khóa chính (Primary Key)**, **Khóa ngoại (Foreign Key)** và **Chỉ mục (Index)** trong Database.
  * Quy tắc sạch hóa dữ liệu Olist: lọc cột thừa (`product_name_lenght`), ghép tên ngành hàng tiếng Anh, điền `'unknown'` cho 610 sản phẩm thiếu ngành hàng, giữ nguyên `order_status` để truy vấn được cả đơn hủy lẫn đơn thành công.
  * 5 lệnh Git cốt lõi: `git init`, `git status`, `git add`, `git commit`, `git push` (và hiểu cách `.gitignore` bảo vệ file bí mật & file nặng).
* **Công việc cụ thể:**
  1. Xây `src/build_db.py`: đọc 5 file CSV → làm sạch → nạp thành 4 bảng (`orders`, `order_items`, `products`, `customers`) vào `data/processed/olist.db` → in báo cáo kiểm chứng số dòng.
  2. Chạy thử **3–5 câu SQL cơ bản** bằng Python để đối chiếu trực tiếp với mắt thường (vừa kiểm tra DB, vừa học 6 từ khóa SQL).
  3. Khởi tạo Git, kiểm tra `git status` chắc chắn `.venv/` và `data/raw/*.csv` không bị đưa lên, tạo commit đầu tiên và đẩy lên GitHub.
* **Tiêu chí nghiệm thu (Done khi nào?):**
  * [ ] File `data/processed/olist.db` được tạo tự động chỉ bằng 1 lệnh chạy.
  * [ ] Bảng `orders` đủ 99.441 dòng, `order_items` đủ 112.650 dòng, `products` không còn `NULL` ở cột ngành hàng tiếng Anh.
  * [ ] Repo đã lên GitHub sạch đẹp (không có `.venv`, không có file CSV nặng).

---

### Giai đoạn 2 — Xây lõi AI Text-to-SQL & Guardrails *(Ngày 5 – 9)*
* **Mục tiêu:** Xây "bộ não" nhận câu hỏi tiếng Việt → sinh SQL an toàn → tự sửa lỗi → trả lời đúng số liệu thật.
* **Kiến thức cần hiểu trước khi làm:**
  * Cách quản lý API Key an toàn bằng file `.env` (`python-dotenv`).
  * **Structured Output (`Pydantic`)**: tại sao bắt buộc ép LLM trả JSON thay vì văn bản tự do.
  * **Defense-in-Depth (Bảo vệ 2 lớp)**: tại sao không tin hoàn toàn vào Prompt mà phải chặn SQL nguy hiểm bằng cả code Python lẫn chế độ Read-Only (`mode=ro`) của Database.
  * **Self-Correction Loop**: cơ chế retry có giới hạn (`MAX_RETRIES = 2`) để xử lý lỗi cú pháp SQLite.
* **Công việc cụ thể:**
  1. Tạo `.env` (từ `.env.example`) với Gemini API Key miễn phí.
  2. Xây `src/database.py`: kết nối `olist.db` ở chế độ chỉ đọc (`mode=ro`), viết hàm tự trích xuất Schema (`CREATE TABLE` + 3 dòng mẫu) và hàm thực thi SQL có timeout.
  3. Xây `src/guardrails.py`: kiểm tra cứng câu SQL (chỉ cho 1 câu lệnh `SELECT`/`WITH`, chặn mọi từ khóa ghi/xóa).
  4. Xây `src/ai_engine.py`: lắp ghép đủ 5 bước (Context → Sinh SQL JSON → Guardrail → Chạy DB + Retry → Tổng hợp câu trả lời tiếng Việt + ghi log latency/tokens).
  5. Chạy hỏi đáp thử trên Terminal với các câu dễ, khó và câu bẫy.
* **Tiêu chí nghiệm thu (Done khi nào?):**
  * [ ] Hỏi tiếng Việt các câu cần `JOIN` 2–3 bảng (vd: *"Top 5 ngành hàng doanh thu cao nhất 2018?"*) trả ra đúng số liệu khớp với SQL chạy tay.
  * [ ] Nhập câu phá hoại (*"Xóa bảng orders"*) bị chặn 100%.
  * [ ] Nhập câu ngoài dữ liệu (*"Lợi nhuận ròng công ty?"*) hệ thống biết trả lời *không có dữ liệu giá vốn*, không bịa số.
  * [ ] Code chia nhánh Git gọn gàng (`feat/ai-core`) và merge vào `main`.

---

### Giai đoạn 3 — Evaluation & Tối ưu chất lượng *(Ngày 10 – 12)*
* **Mục tiêu:** Chuyển từ "thấy chạy có vẻ ổn" sang **đo lường chính xác bằng số liệu** — kỹ năng phân biệt AI Engineer chuyên nghiệp với người mới.
* **Kiến thức cần hiểu trước khi làm:**
  * Tại sao không thể test AI bằng cảm tính (sửa Prompt cho đúng câu này có thể làm hỏng câu khác — Regression).
  * Cách thiết kế **Golden Dataset** (bộ câu hỏi chuẩn + câu SQL đáp án chuẩn) và cách chấm điểm tự động (**Execution Accuracy**).
* **Công việc cụ thể:**
  1. Tạo `tests/eval_questions.json` gồm **20 câu hỏi** (5 dễ, 6 trung bình `JOIN`, 4 khó về nghiệp vụ giao trễ/AOV/khách hàng duy nhất, 5 câu bẫy bảo mật & ngoài phạm vi).
  2. Viết `tests/run_eval.py`: chạy tự động 20 câu, so sánh kết quả số liệu AI trả về với kết quả của câu SQL chuẩn, xuất bảng điểm (Accuracy %, Safety %, Retry rate, Latency trung bình).
  3. Phân tích từng câu AI làm sai → cải tiến Prompt / Business Rules → chạy lại Eval và ghi lại kết quả **Trước vs Sau khi tối ưu**.
* **Tiêu chí nghiệm thu (Done khi nào?):**
  * [ ] Execution Accuracy đạt **>= 85–90%**.
  * [ ] Safety & Out-of-Scope Pass Rate đạt **100%**.
  * [ ] Có bảng so sánh điểm Eval trước và sau khi tối ưu Prompt.

---

### Giai đoạn 4 — Đóng gói Sản phẩm: FastAPI + UI + Docker *(Ngày 13 – 16)*
* **Mục tiêu:** Đưa lõi AI từ Terminal lên thành một sản phẩm Web App hoàn chỉnh chạy được trên mọi máy.
* **Kiến thức cần hiểu trước khi làm:**
  * Kiến trúc **Client – Server (REST API)**: Request/Response JSON, HTTP Status Code (`200`, `400`, `500`), tài liệu tự động Swagger (`/docs`) của `FastAPI`.
  * Khái niệm **Container (`Docker`)**: đóng gói code + môi trường để máy nào cũng chạy y hệt máy mình.
* **Công việc cụ thể:**
  1. Xây `src/api.py` bằng `FastAPI`: tạo endpoint `GET /health` và `POST /api/ask`.
  2. Xây giao diện Web `app.py` bằng `Streamlit`: khung chat hỏi đáp, hiện bảng số liệu, tự vẽ biểu đồ cột/đường đơn giản khi phù hợp, hiện khung xổ xuống xem câu SQL & thời gian xử lý.
  3. Viết `Dockerfile` & `docker-compose.yml` để chạy toàn bộ app bằng 1 lệnh.
* **Tiêu chí nghiệm thu (Done khi nào?):**
  * [ ] Test thành công API qua trang `/docs` của FastAPI.
  * [ ] Giao diện Web hỏi đáp mượt, hiện rõ bảng dữ liệu + câu SQL + thông báo thân thiện khi gặp câu bẫy.
  * [ ] Chạy được bằng Docker (và tùy chọn deploy lên Cloud để lấy Live URL).

---

### Giai đoạn 5 — Hoàn thiện Portfolio chuẩn tuyển dụng *(Ngày 17 – 18)*
* **Mục tiêu:** Biến repo kỹ thuật thành một **Case Study** khiến HR và Tech Lead muốn gọi phỏng vấn ngay.
* **Công việc cụ thể:**
  1. Hoàn thiện `README.md` gồm: Mô tả bài toán doanh nghiệp, Sơ đồ kiến trúc, Bảng kết quả Evaluation, Các bài học & Trade-offs (5 cái bẫy dữ liệu Olist đã xử lý), Hướng dẫn cài & chạy.
  2. Quay 1 đoạn GIF/video ngắn 30 giây demo hỏi đáp thật + demo chặn SQL Injection gắn lên đầu `README.md`.
  3. Luyện tập tự giải thích toàn bộ hệ thống trong 3 phút (chuẩn bị sẵn cho câu hỏi phỏng vấn *"Hãy kể về một project AI bạn từng làm"*).

---

### Giai đoạn 6 *(Nâng cấp v2.0 — Production Heavyweight)* — Hybrid Agent (SQL + RAG 100k Reviews) + LLMOps *(+2 tuần)*
* **Mục tiêu:** Nâng cấp Project 1 từ mức Fresher/Junior lên tầm **Production AI Engineer (Junior → Middle)** — kết hợp cả dữ liệu có cấu trúc (SQL) lẫn văn bản phi cấu trúc (100.000 bình luận khách hàng).
* **Công việc cụ thể:**
  1. **RAG trên 100k Reviews (`src/build_rag.py` + `src/rag_tool.py`):** Đưa `olist_order_reviews_dataset.csv` vào Vector DB **`Qdrant`** (Hybrid Search: Dense Vector + BM25 + lọc metadata theo ngành hàng/số sao) + **Reranker** kèm trích dẫn `review_id`.
  2. **Hybrid Agent (`LangGraph`):** Thêm **Router/Planner** tự chọn gọi `SQL Tool`, `RAG Tool`, hoặc **cả 2 kết hợp** (*"Ngành nào bị 1 sao nhiều nhất và khách chê gì?"*) + **Multi-turn Memory** (hỏi nối tiếp nhiều lượt).
  3. **Production LLMOps:** Thêm **Semantic Cache (`Redis`)** (trả nhanh 50ms với câu hỏi trùng), **Observability (`Langfuse`)** theo dõi 100% trace/token/latency/feedback 👍👎, mở rộng Eval lên **40 câu** (SQL + RAG + Hybrid + Security) và đóng gói full stack bằng `docker-compose.yml`.

---

### Giai đoạn 7 *(Bonus — Tận dụng GPU khoa trên trường)* — Self-Host Open-Weight Model & Fine-tune LoRA *(+4 – 5 ngày)*
* **Mục tiêu:** Chứng minh khả năng triển khai **AI On-Premise bảo mật dữ liệu** & tự tinh chỉnh model nhỏ (kỹ năng các ngân hàng & tập đoàn VN cực kỳ săn đón).
* **Công việc cụ thể:**
  1. Chạy model mở chuyên SQL/Code (`Qwen2.5-Coder-7B-Instruct` hoặc `14B`) trên GPU trường qua **`vLLM`** (expose chuẩn OpenAI-compatible API).
  2. Không cần sửa code logic — chỉ đổi `LLM_BASE_URL` và `LLM_MODEL` trong `.env`.
  3. Chạy lại đúng bộ **Eval** → lập **bảng Benchmark so sánh trực tiếp**: *Gemini API (Cloud) vs Qwen-Coder trên GPU (Self-host)* về Độ chính xác, Latency, Chi phí và Bảo mật.
  4. **Fine-tune LoRA (`Unsloth`)** cho model nhỏ chuyên biệt cho Text-to-SQL trên Olist và đo lại điểm Eval chứng minh độ chính xác tăng rõ rệt.

---

## 2. Nguyên tắc làm việc hằng ngày để không bị ngợp
1. **Mỗi ngày chỉ mở đúng 1 mục tiêu nhỏ** trong giai đoạn hiện tại — không đọc nhảy cóc sang giai đoạn sau.
2. **Đọc hiểu 100% code trong repo của mình:** Dù có dùng AI viết nháp, không commit dòng code nào mà bản thân chưa giải thích được nó làm gì.
3. **Gặp lỗi là chuyện tốt:** Mỗi lần gặp lỗi thật và tự hiểu nguyên nhân là 1 lần kiến thức ngấm sâu gấp 5 lần đọc lý thuyết.
