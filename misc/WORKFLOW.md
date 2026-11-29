# APP WORKFLOW BLUEPRINT — Olist Text-to-SQL Analytics Copilot

> File này mô tả luồng chạy chi tiết và **kiến trúc module hóa** để bạn dễ đọc, dễ sửa từng phần, và thêm tính năng mới mà không làm hỏng phần cũ.

---

## 1. Luồng tổng thể của ứng dụng (2 Luồng tách biệt)

```mermaid
flowchart LR
    subgraph A["LUỒNG A: DATA PIPELINE (100% Python/Pandas thuần)"]
        A1["File đầu vào<br/>.csv / .xlsx / .json"] --> A2["Tầng 1: Generic Cleaner<br/>(src/ingestion.py)<br/>Chuẩn hóa cột, bỏ trùng, báo cáo NULL"]
        A2 --> A3["Tầng 2: Domain Rules<br/>(src/build_db.py)<br/>Ghép ngành hàng EN, lọc cột thừa"]
        A3 --> A4[("SQLite DB<br/>data/processed/olist.db")]
    end

    subgraph B["LUỒNG B: AI QUERY PIPELINE (Python điều khiển LLM)"]
        B1["User hỏi qua Web / API<br/>(app.py / src/api.py)"] --> B2["Context Builder<br/>(src/database.py)<br/>Đọc Schema + 3 dòng mẫu + Rules"]
        B2 --> B3["LLM Generator<br/>(src/ai_engine.py)<br/>Trả JSON: status, sql, reasoning"]
        B3 --> B4{"Guardrail 2 lớp<br/>(src/guardrails.py)"}
        B4 -->|Unsafe / Out of scope| B7["Trả lời từ chối an toàn"]
        B4 -->|Hợp lệ| B5["Chạy SQL trên DB<br/>(mode=ro, timeout 5s)"]
        B5 -->|Lỗi cú pháp & retry < 2| B3
        B5 -->|Có kết quả| B6["LLM Tổng hợp + Bảng + Biểu đồ<br/>+ Hiện câu SQL & Latency"]
    end

    A4 -.-> B2
    A4 -.-> B5
```

---

## 2. Bản đồ chỉnh sửa nhanh ("Muốn sửa X → Mở đúng file Y")

| Bạn muốn chỉnh / nâng cấp gì? | Mở đúng file này | Không cần đụng vào |
| :--- | :--- | :--- |
| Đổi đường dẫn file hoặc tên DB | `src/config.py` | Toàn bộ logic còn lại |
| Đổi model (Gemini ↔ OpenAI ↔ GPU `vLLM`) | `.env` (`LLM_BASE_URL`, `LLM_MODEL`) | Không cần sửa dòng code nào! |
| Đổi luật làm sạch dữ liệu / thêm định dạng Excel | `src/ingestion.py` & `src/build_db.py` | `ai_engine.py`, `api.py`, `app.py` |
| Sửa Prompt hoặc thêm quy tắc nghiệp vụ (Business Rules) | `src/prompts.py` | `database.py`, `guardrails.py` |
| Thêm luật chặn bảo mật / chặn từ khóa nguy hiểm | `src/guardrails.py` | `ai_engine.py`, `app.py` |
| Thay đổi giao diện, thêm biểu đồ, thêm nút gợi ý | `app.py` | Toàn bộ thư mục `src/` |
| Thêm câu hỏi chấm điểm tự động (Eval) | `tests/eval_questions.json` | Code ứng dụng |

---

## 3. Danh sách Tính năng (Dễ bật/tắt & thêm dần theo phiên bản)

### Bản v1 (Cốt lõi — Làm trước)
- [x] **Bộ nạp 2 tầng** (Generic CSV/Excel/JSON + Olist Domain Rules) → SQLite
- [x] **Tự động đọc Schema** (3 câu SQL X-quang) + Business Rules tách riêng trong `src/prompts.py`
- [x] **Structured Output (`Pydantic`)** + **Guardrail 2 lớp** (Code check + SQLite `mode=ro`)
- [x] **Self-Correction Retry Loop** (tối đa 2 lần)
- [x] **Bộ Eval 20 câu tự động** (`tests/run_eval.py`)
- [x] **FastAPI (`src/api.py`) + Streamlit (`app.py`) + Docker**

### Bản v2 (Cắm thêm sau khi v1 chạy mượt — Plug-and-Play)
- [ ] **Vẽ biểu đồ tự động** trong `app.py` (khi kết quả có 1 cột chữ + 1 cột số)
- [ ] **Upload file CSV/Excel bất kỳ từ giao diện** → đi qua Tầng 1 `ingestion.py` tạo DB mới
- [ ] **Tự mô tả cột bảng lạ bằng AI** (gọi LLM 1 lần duy nhất trên 5 dòng mẫu)
- [ ] **Lưu lịch sử hội thoại (Follow-up questions)** (*"Lọc riêng bang SP thôi"*)
- [ ] **Self-host `Qwen-Coder` trên GPU trường (`vLLM`)** & lập bảng Benchmark so sánh với Cloud API
- [ ] **Fine-tune LoRA (`Unsloth`)** cho model nhỏ trên GPU trường
