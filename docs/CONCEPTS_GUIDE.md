# SỔ TAY GIẢI THÍCH KHÁI NIỆM, CÔNG CỤ & FULL QUY TRÌNH — Project 01

> Tài liệu giải thích bằng tiếng Việt dễ hiểu toàn bộ khái niệm **RAG**, các công cụ xuất hiện trong Project 1 (`Olist Hybrid AI Analytics Platform`), công dụng thật của từng thứ, và mô tả **full quy trình từ lúc chuẩn bị dữ liệu đến khi trả lời người dùng**.

---

## 1. RAG là gì? Tại sao Project này cần cả SQL lẫn RAG?

### Ví dụ đời thường
* **LLM không có RAG** giống như học sinh đi thi **đóng sách**: chỉ biết kiến thức cũ lúc được huấn luyện, hỏi về dữ liệu riêng của công ty bạn thì sẽ đoán mò hoặc bịa chuyện (*hallucination*).
* **RAG (Retrieval-Augmented Generation — Sinh câu trả lời tăng cường bằng truy xuất)** giống như đi thi **mở sách**:
  1. **Retrieval (Truy xuất):** Hệ thống tự tìm đúng các đoạn tài liệu/bình luận liên quan nhất trong kho dữ liệu của bạn.
  2. **Augmented (Bổ sung ngữ cảnh):** Nhét các đoạn vừa tìm được vào Prompt kèm câu hỏi.
  3. **Generation (Sinh câu trả lời):** LLM đọc đúng các đoạn đó rồi tổng hợp câu trả lời kèm **trích dẫn nguồn**.

### Tại sao cần CẢ SQL lẫn RAG trong Olist?
| Loại dữ liệu | Ví dụ câu hỏi | Công cụ phù hợp | Lý do |
| :--- | :--- | :--- | :--- |
| **Có cấu trúc (Bảng số)** | *"Ngành nào bị đánh giá 1 sao nhiều nhất năm 2018? Bao nhiêu đơn?"* | **SQL** | Đếm, cộng, lọc, tính phần trăm chính xác tuyệt đối 100%. |
| **Phi cấu trúc (Văn bản tự do)** | *"Khách hàng chê lỗi gì nhiều nhất ở ngành đó?"* | **RAG** | Bình luận viết đủ kiểu (*"giao vỡ nát"*, *"đóng gói ẩu"*, *"chậm 2 tuần"*), SQL không thể đọc hiểu ngữ nghĩa. |

---

## 2. 5 Khái niệm cốt lõi bên trong RAG (từ cơ bản đến chuẩn Production)

1. **Chunking & Metadata (Chia đoạn & Gắn nhãn):**
   * Tài liệu dài (PDF 100 trang) phải cắt nhỏ thành từng đoạn ~300–500 từ.
   * Với bộ **Olist (100.000 reviews)**, mỗi bình luận vốn đã ngắn nên giữ nguyên 1 bình luận = 1 chunk, và **gắn kèm Metadata** (`review_id`, `review_score`, `category`, `order_date`) để sau này lọc chính xác (*chỉ tìm trong ngành X và chỉ lấy 1 sao*).
2. **Embedding (Biến chữ thành tọa độ số / Vector):**
   * Một model nhỏ (Embedding Model) biến câu chữ thành 1 dãy số (ví dụ 768 con số).
   * Điều kỳ diệu: 2 câu **cùng ý nghĩa dù dùng từ khác nhau** (vd: *"ship quá chậm"* và *"giao hàng trễ hẹn"*) sẽ có tọa độ **nằm sát nhau** trong không gian toán học.
3. **Vector Database (`Qdrant`):**
   * Cơ sở dữ liệu chuyên lưu các dãy số Vector + Metadata. Giúp tìm ra Top 20 bình luận gần nghĩa nhất trong 100.000 bình luận chỉ mất **vài mili-giây**.
4. **Hybrid Search (Tìm kiếm lai = Vector + Từ khóa BM25):**
   * *Chỉ dùng Vector:* hiểu ý nghĩa tốt nhưng đôi khi sót từ khóa chính xác (mã lỗi, tên sản phẩm cụ thể).
   * *Chỉ dùng từ khóa (BM25):* khớp đúng từ nhưng không hiểu từ đồng nghĩa.
   * **Hybrid Search** kết hợp cả 2 → vừa hiểu ngữ nghĩa, vừa bắt trúng từ khóa!
5. **Reranker (`BGE-Reranker` / `Cohere Rerank`):**
   * Giống vòng chấm thi chung kết: Hybrid Search lọc nhanh 100.000 dòng → lấy 20 ứng viên; **Reranker** đọc kỹ câu hỏi + từng đoạn trong 20 đoạn để xếp lại đúng **Top 5–8 bình luận sát nhất** đưa cho LLM → giảm tối đa ảo giác và tiết kiệm token.

---

## 3. Bảng giải thích TOÀN BỘ Công cụ & Khái niệm trong Project 1

### A. Tầng Dữ liệu & Lưu trữ
| Công cụ / Khái niệm | Nó là gì? | Công dụng trong Project này | Dùng ở bản nào? |
| :--- | :--- | :--- | :--- |
| **Pandas** | Thư viện xử lý bảng dữ liệu của Python | Đọc CSV/Excel/JSON, làm sạch dữ liệu bẩn, kiểm tra `NULL` trước khi nạp DB. | v1.0 |
| **SQLite** | Database quan hệ tích hợp sẵn trong Python (1 file `.db`) | Lưu 4–6 bảng Olist có cấu trúc để chạy SQL tính toán chính xác, không cần cài server lúc dev. | v1.0 |
| **PostgreSQL** | Database quan hệ chuẩn doanh nghiệp | Thay thế SQLite khi lên Production nhiều người dùng truy cập cùng lúc. | v2.0 |
| **Qdrant** | Vector Database mã nguồn mở | Lưu vector của ~100.000 bình luận khách hàng + metadata để chạy Hybrid Search cho RAG. | v2.0 |
| **Redis** | Bộ nhớ đệm siêu tốc trên RAM | Làm **Semantic Cache** (câu hỏi giống nhau trả lời trong 50ms không tốn tiền gọi LLM) và lưu lịch sử hội thoại. | v2.0 |

### B. Tầng AI, Điều phối & An toàn
| Công cụ / Khái niệm | Nó là gì? | Công dụng trong Project này | Dùng ở bản nào? |
| :--- | :--- | :--- | :--- |
| **LLM (Gemini / Qwen)** | Mô hình ngôn ngữ lớn (chỉ nhận chữ → trả chữ) | Dịch câu hỏi tiếng Việt sang SQL (Nhịp 1) và tổng hợp bảng số liệu/review thành câu trả lời dễ hiểu (Nhịp 2). | v1.0 |
| **Pydantic (Structured Output)** | Thư viện kiểm tra khuôn mẫu dữ liệu Python | Ép LLM **bắt buộc trả về JSON đúng cấu trúc** (`status`, `sql`, `reasoning`), không cho nói lan man gây lỗi code. | v1.0 |
| **Guardrails (2 lớp)** | Cơ chế kiểm duyệt an toàn bằng code thuần | *Lớp 1:* Chặn cứng `DROP/DELETE/UPDATE/INSERT` trong câu SQL. *Lớp 2:* Mở DB ở chế độ chỉ đọc (`mode=ro`). | v1.0 |
| **Self-Correction Loop** | Vòng lặp tự sửa lỗi có giới hạn (`max = 2`) | Nếu SQLite báo lỗi cú pháp SQL, code Python tự gửi lỗi ngược lại cho LLM sửa rồi chạy lại. | v1.0 |
| **LangGraph** | Framework xây AI Agent theo đồ thị trạng thái (State Graph) | Đóng vai **Agent Router & Nhạc trưởng**: tự quyết định câu hỏi này cần gọi `SQL Tool`, `RAG Tool`, hay **cả hai**; quản lý bộ nhớ hỏi đáp nhiều lượt (**Multi-turn Memory**). | v2.0 |

### C. Tầng Kiểm thử, LLMOps & Hạ tầng
| Công cụ / Khái niệm | Nó là gì? | Công dụng trong Project này | Dùng ở bản nào? |
| :--- | :--- | :--- | :--- |
| **Evaluation (Eval)** | Hệ thống chấm điểm AI tự động bằng bộ câu hỏi chuẩn | Đo 3 chỉ số thật: **SQL Execution Accuracy** (% ra đúng số), **RAG Faithfulness** (% bám sát review, không bịa), và **Safety** (100% chặn câu bẫy). | v1.0 → v2.0 |
| **Langfuse** | Nền tảng Observability (Giám sát LLM) mã nguồn mở | Ghi lại toàn bộ dấu vết (trace) mỗi lần Agent chạy: gọi tool nào, tốn bao nhiêu token/USD, bước nào chậm, user bấm 👍 hay 👎. | v2.0 |
| **FastAPI** | Framework viết Backend REST API siêu nhanh của Python | Bọc lõi AI thành đường dẫn chuẩn (`POST /api/ask`) để Web, Mobile, Zalo hay Slack đều gọi vào được. | v1.0 |
| **Streamlit** | Công cụ dựng giao diện Web Data/AI bằng Python | Tạo trang web chat + bảng tải CSV + biểu đồ + mục xem SQL cho người dùng cuối & làm demo Portfolio. | v1.0 |
| **Docker & Docker Compose** | Công cụ đóng gói môi trường thành Container | Chạy toàn bộ hệ thống (FastAPI + Streamlit + Postgres + Qdrant + Redis + Langfuse) trên bất kỳ máy nào chỉ bằng 1 lệnh `docker compose up`. | v1.0 → v2.0 |
| **Git & GitHub** | Hệ thống quản lý lịch sử code & lưu trữ mã nguồn | Lưu từng mốc tiến độ (`commit`), phát triển tính năng theo nhánh (`branch`), và trình bày Portfolio cho nhà tuyển dụng. | v1.0 |

### D. Tầng GPU Trường (On-Premise & Fine-tuning)
| Công cụ / Khái niệm | Nó là gì? | Công dụng trong Project này | Dùng ở bản nào? |
| :--- | :--- | :--- | :--- |
| **vLLM** | Công cụ chạy (serve) LLM mã nguồn mở tốc độ cao trên GPU | Chạy model `Qwen2.5-Coder-7B/14B` trên GPU khoa và mở ra 1 địa chỉ API giống hệt OpenAI (`LLM_BASE_URL`) để thay Cloud API bảo mật dữ liệu nội bộ. | Giai đoạn 7 |
| **Fine-tune LoRA (`Unsloth`)** | Kỹ thuật huấn luyện tinh chỉnh nhẹ (chỉ cập nhật ~1–2% trọng số) | Dạy riêng cho model nhỏ 7B giỏi viết SQL trên bộ Olist bằng GPU khoa (nhanh, ít tốn VRAM) để đạt độ chính xác ngang model thương mại lớn. | Giai đoạn 7 |

---

## 4. Mô tả FULL QUY TRÌNH từ A đến Z (Bằng 1 ví dụ thật xuyên suốt)

### PHA 1 — OFFLINE (Chuẩn bị dữ liệu — Chỉ chạy 1 lần khi có dữ liệu mới)
1. **Đọc & Làm sạch chung (`src/ingestion.py` — Pandas):** Đọc các file CSV Olist trong `data/raw/`, chuẩn hóa tên cột (`snake_case`), cắt khoảng trắng, bỏ dòng trùng, in báo cáo `NULL`.
2. **Nạp dữ liệu có cấu trúc (`src/build_db.py` → SQLite/Postgres):** Ghép ngành hàng sang tiếng Anh, bỏ cột viết sai chính tả (`product_name_lenght`), nạp thành các bảng sạch (`orders`, `order_items`, `products`, `customers`, `reviews`) kèm Index.
3. **Nạp dữ liệu văn bản cho RAG (`src/build_rag.py` → Qdrant, ở v2.0):** Lọc các dòng review có chữ (bỏ review rỗng), tạo Embedding Vector + BM25 cho từng bình luận, gắn kèm metadata (`review_id`, `score`, `category`, `year`) và lưu vào **Qdrant**.

---

### PHA 2 — ONLINE (Chạy mỗi khi người dùng đặt câu hỏi trên Web)

Giả sử quản lý gõ câu hỏi:
> **"Top 3 ngành hàng bị đánh giá 1 sao nhiều nhất năm 2018 là gì, và khách hàng phàn nàn lỗi gì nhiều nhất ở ngành đứng đầu?"**

1. **Tiếp nhận (`app.py` → `src/api.py`):** Giao diện Streamlit gửi câu hỏi tới Backend FastAPI (`POST /api/ask`) kèm `session_id` (để nhớ ngữ cảnh hội thoại).
2. **Kiểm tra Cache (`Redis`, v2.0):** Hệ thống kiểm tra xem câu hỏi tương tự đã được trả lời gần đây chưa. Nếu **HIT** → trả kết quả ngay trong `50ms`. Nếu **MISS** → đi tiếp Bước 3.
3. **Điều phối thông minh (`LangGraph Agent Router`, v2.0):** Router đọc câu hỏi + lịch sử chat và nhận ra câu này có 2 vế:
   * Vế 1 (*"Top 3 ngành 1 sao nhiều nhất 2018"*) → cần **SQL Tool**.
   * Vế 2 (*"Khách phàn nàn lỗi gì ở ngành đứng đầu"*) → cần **RAG Tool** (chạy sau khi có tên ngành đứng đầu từ vế 1!).
4. **Thực thi SQL Tool (`src/ai_engine.py` + `guardrails.py` + `database.py`):**
   * Code Python lấy "bản vẽ X-quang" Schema DB + 7 Business Rules đưa cho **LLM (Nhịp 1)**.
   * LLM trả về JSON chuẩn **Pydantic**: `status = "ok"`, `sql = "SELECT p.product_category_name_english, COUNT(...) FROM reviews r JOIN orders o ... WHERE r.review_score = 1 AND strftime('%Y', o.order_purchase_timestamp) = '2018' ... LIMIT 3"`.
   * **Guardrail 2 lớp** kiểm tra: chỉ có 1 lệnh `SELECT` sạch → cho qua.
   * **SQLite (`mode=ro`)** chạy câu SQL trong `0.04 giây` (nếu có lỗi cú pháp → tự động gửi lỗi cho LLM sửa tối đa 2 lần).
   * Kết quả thật trả về: `#1 bed_bath_table (485 đơn 1 sao)`, `#2 health_beauty (...)`, `#3 watches_gifts (...)`.
5. **Thực thi RAG Tool (`src/rag_tool.py` → `Qdrant` + `Reranker`, v2.0):**
   * Agent lấy tên ngành đứng đầu (`bed_bath_table`) làm bộ lọc metadata (`category == 'bed_bath_table' AND score == 1 AND year == 2018`).
   * **Qdrant Hybrid Search** tìm nhanh Top 20 bình luận phàn nàn tiêu biểu nhất.
   * **Reranker** lọc lại đúng **Top 6 bình luận** rõ nguyên nhân nhất kèm `review_id`.
6. **Tổng hợp câu trả lời bám sát dữ liệu (`LLM Nhịp 2`):**
   * Code Python đưa `Bảng Top 3 từ SQL` + `6 bình luận thật từ RAG` cho LLM tổng hợp thành báo cáo tiếng Việt ngắn gọn: nêu chính xác con số từng ngành, tóm tắt 3 lỗi khách chê nhiều nhất (giao sai mẫu, thiếu món, giao trễ) kèm trích dẫn `review_id`.
7. **Hiển thị UX, Lưu Cache & Ghi Log (`Streamlit` + `Redis` + `Langfuse`):**
   * Giao diện hiện câu trả lời + bảng số liệu tải được CSV + biểu đồ cột Top 3 + mục xổ xuống xem câu SQL & các review trích dẫn + nút 👍👎.
   * Lưu kết quả vào **Redis Cache** & cập nhật **Memory** (để câu sau user hỏi tiếp *"Riêng bang SP thì sao?"* hệ thống hiểu ngay!).
   * Đẩy toàn bộ dấu vết (latency, số token, chi phí, câu SQL) lên **Langfuse** để giám sát.

---

### PHA 3 — KIỂM THỬ & TỐI ƯU LIÊN TỤC (Evaluation & GPU)
* Trước mỗi lần cập nhật Prompt, đổi model (từ Gemini sang **`Qwen-Coder` chạy trên GPU trường bằng `vLLM`**), hoặc sau khi **Fine-tune LoRA**, chạy `tests/run_eval.py` trên bộ **40 câu hỏi chuẩn** để chứng minh chất lượng tăng thực sự bằng con số, không đoán mò!
