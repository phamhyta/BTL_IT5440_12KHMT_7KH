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

Kết quả đã ghi nhận, chạy từ bản clone mới (không có `data/runs/` và `data/labels/`), cài đúng lệnh ở mục 1:

| Hệ điều hành | Ngày | Commit | Python, uv | Đạt | Bỏ qua | Hỏng |
|---|---|---|---|---|---|---|
| Linux: Debian 13 (trixie), nhân 6.12, aarch64, container `python:3.12-slim` | 23/12/2026 | `6b9a91a` | 3.12.16, 0.14.0 | 317 | 0 | 0 |
| macOS 15 (Apple Silicon) | 23/12/2026 | `6b9a91a` | 3.12, 0.11.21 | chạy trên bản làm việc có log, không hỏng | | |
| Windows | | | | chưa chạy | | |

Trên Linux, mã được chép vào hệ thống file của container trước khi chạy, vì thư mục gắn từ macOS không phân biệt chữ hoa và chữ thường. Lần chạy này lộ một lỗi: `tests/test_store_guards.py` ghi thư mục `paper` thay cho `Paper`, đã sửa. Nhóm chưa có máy Windows để thử; mã không dùng đường dẫn riêng của hệ điều hành nào, nhưng điều đó chưa được kiểm chứng.

Cũng trên bản clone đó, `uv run python -m specmirror.harness.emit_all --check` báo 1 script chạy (`emit_gate_truth`) và 23 script bị bỏ qua vì thiếu log; không script nào thiếu log được ghi là "ok".

## 3. Khóa API (chỉ cho chế độ Live)

```bash
cp .env.example .env
```

Điền `OPENROUTER_API_KEY` vào `.env`. File này nằm trong `.gitignore`; không commit khóa.

Bước tiếp theo: [REPRODUCE.md](REPRODUCE.md).
