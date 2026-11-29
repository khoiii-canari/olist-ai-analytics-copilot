# Olist Text-to-SQL Business Analytics Copilot

Trợ lý AI phân tích dữ liệu kinh doanh bằng ngôn ngữ tự nhiên (Tiếng Việt / Tiếng Anh) trên bộ dữ liệu thương mại điện tử thật **Olist (~100.000 đơn hàng)**.

> Chi tiết thiết kế hệ thống xem tại [docs/DESIGN.md](docs/DESIGN.md), kế hoạch thực hiện từng giai đoạn xem tại [docs/PLAN.md](docs/PLAN.md).

## Cấu trúc thư mục

```text
01-sales-ai-assistant/
├── .env.example            # Mẫu biến môi trường (copy thành .env để điền API key)
├── .gitignore              # Loại trừ .venv, .env, file data nặng khi đẩy lên GitHub
├── README.md               # Giới thiệu project & hướng dẫn chạy
├── requirements.txt        # Danh sách thư viện Python
├── docs/
│   ├── DESIGN.md           # Tài liệu thiết kế kiến trúc, schema, thuật toán & rủi ro
│   ├── PLAN.md             # Kế hoạch thực hiện chi tiết từng giai đoạn (Master Plan)
│   └── CHEATSHEET.md       # Bảng tra cứu nhanh Python/Pandas/SQL
├── data/
│   ├── README.md           # Hướng dẫn nguồn tải bộ dữ liệu Olist từ Kaggle
│   ├── raw/                # Dữ liệu CSV gốc tải từ Kaggle (bỏ qua trong Git)
│   └── processed/          # Database SQLite sạch `olist.db` sau khi build (bỏ qua trong Git)
├── src/                    # Mã nguồn chính của ứng dụng
│   ├── __init__.py
│   └── config.py           # Quản lý tập trung đường dẫn & cấu hình
└── tests/                  # Kiểm thử tự động & bộ Evaluation đánh giá AI
```

## Cài đặt & Chạy nhanh

### 1. Cài môi trường
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Cấu hình dữ liệu & môi trường
1. Tải dữ liệu Olist theo hướng dẫn trong [data/README.md](data/README.md) và đặt vào `data/raw/`.
2. Sao chép `.env.example` thành `.env` và điền `LLM_API_KEY`.

## Tiến độ phát triển (Milestones)
- [ ] **Milestone 1:** Build Database SQLite từ 4 bảng Olist (`src/build_db.py`) + khởi tạo Git/GitHub
- [ ] **Milestone 2:** Xây lõi AI Text-to-SQL (`guardrails.py`, `database.py`, `ai_engine.py`)
- [ ] **Milestone 3:** Bộ Evaluation tự động 20 câu hỏi & tinh chỉnh Prompt
- [ ] **Milestone 4:** Backend `FastAPI` + giao diện `Streamlit` + `Docker`
- [ ] **Milestone 5:** Hoàn thiện báo cáo Benchmark (Cloud API vs Self-host trên GPU)
