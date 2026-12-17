# Cài đặt SpecMirror

**Công cụ:** SpecMirror 0.1.0. **Yêu cầu:** Python ≥ 3.11 (nhóm dùng 3.12) và [uv](https://docs.astral.sh/uv/) ≥ 0.11. Không cần GPU. Đã chạy trên macOS 15 (Apple Silicon).

Mọi lệnh chạy từ thư mục `Code/`.

## 1. Cài

```bash
uv sync --extra dev --extra cpg --extra corpus
```

Phiên bản của mọi thư viện được khóa trong `uv.lock`. Nhóm gói tùy chọn:

| Nhóm | Dùng để |
|---|---|
| `dev` | pytest; chuyên gia thực thi cũng cần nhóm này |
| `cpg` | đồ thị mã (networkx) |
| `corpus` | HumanEval+, MBPP+ (evalplus tự tải từ mạng ở lần đầu) |
| `llm` | gọi mô hình qua litellm, chỉ cần ở chế độ Live |
| `harden` | kiểm thử dựa trên tính chất |

## 2. Kiểm tra

```bash
uv run pytest -q
```

Kết quả đúng là không có test nào hỏng; test cần nhóm gói chưa cài thì được bỏ qua.

## 3. Khóa API (chỉ cho chế độ Live)

```bash
cp .env.example .env
```

Điền `OPENROUTER_API_KEY` vào `.env`. File này nằm trong `.gitignore`; không commit khóa.

Bước tiếp theo: [REPRODUCE.md](REPRODUCE.md).
