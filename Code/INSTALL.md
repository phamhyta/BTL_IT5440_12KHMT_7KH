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
uv run pytest
```

Dòng cuối ghi số test đạt và số bỏ qua. Cấu hình của dự án đã đặt sẵn `-q`; nếu gõ thêm `-q`, pytest không in dòng tổng kết này.

Kết quả đúng là không có test nào hỏng; test cần nhóm gói chưa cài thì được bỏ qua. Với lệnh cài ở mục 1, có đúng một mục bị bỏ qua: `tests/test_pbt_expert.py` (8 test), vì nó cần thư viện `hypothesis` của nhóm `harden`.

Kết quả đã ghi nhận, chạy từ bản clone mới (không có `data/runs/` và `data/labels/`), cài đúng lệnh ở mục 1:

| Hệ điều hành | Ngày | Commit | Python, uv | Đạt | Bỏ qua | Hỏng |
|---|---|---|---|---|---|---|
| Linux: Debian 13 (trixie), nhân 6.12, aarch64, container `python:3.12-slim` | 23/12/2026 | `6b9a91a` | 3.12.16, 0.14.0 | 317 | 1 | 0 |
| Linux: như trên | 23/12/2026 | `8062931`, clone mới từ GitHub | 3.12.16, 0.14.0 | 328 | 1 | 0 |
| macOS 15 (Apple Silicon) | 23/12/2026 | `8062931`, trên máy có log | 3.12, 0.11.21 | 328 | 1 | 0 |
| Linux: như trên | 23/12/2026 | `15a6c91`, clone mới từ GitHub | 3.12.16, 0.14.0 | 349 | 1 | 0 |
| macOS 15 (Apple Silicon) | 23/12/2026 | `15a6c91`, trên máy có log | 3.12, 0.11.21 | 349 | 1 | 0 |
| Linux: như trên | 24/12/2026 | `1ef6f63`, clone mới từ GitHub | 3.12.16, 0.14.0 | 349 | 1 | 0 |
| macOS 15 (Apple Silicon) | 24/12/2026 | `1ef6f63`, trên máy có log | 3.12, 0.11.21 | 349 | 1 | 0 |
| Windows | | | | chưa chạy | | |

Ở mọi dòng đã chạy, mục bị bỏ qua là `tests/test_pbt_expert.py`. Lần ghi đầu của dòng `6b9a91a` để số bỏ qua là 0 vì đọc từ lệnh có `-q`, không có dòng tổng kết; chạy lại commit đó ra 317 đạt và 1 bỏ qua. Ba dòng Linux tại `8062931`, `15a6c91` và `1ef6f63` chạy trên bản clone mới lấy từ GitHub sau khi push. Hai dòng tại `1ef6f63` là lần kiểm cuối trước khi đặt tag bản cuối. Số test tăng từ 317 lên 328 vì đợt sửa ngày 23/12 thêm test, rồi lên 349 vì thêm 21 test của script chạy lại nhân chứng (`verify_witnesses`).

Trên Linux, mã được chép vào hệ thống file của container trước khi chạy, vì thư mục gắn từ macOS không phân biệt chữ hoa và chữ thường. Lần chạy này lộ một lỗi: `tests/test_store_guards.py` ghi thư mục `paper` thay cho `Paper`, đã sửa. Nhóm chưa có máy Windows để thử; mã không dùng đường dẫn riêng của hệ điều hành nào, nhưng điều đó chưa được kiểm chứng.

Cũng trên bản clone đó, `uv run python -m specmirror.harness.emit_all --check` báo 1 script chạy (`emit_gate_truth`) và 23 script bị bỏ qua vì thiếu log; không script nào thiếu log được ghi là "ok". Tại `8062931` con số là 1 script chạy và 24 bị bỏ qua, vì có thêm script sinh bảng báo nhầm ở hai cách trình bày mã; `verify_claims` tính lại được 1 nhóm số và ghi 20 nhóm là bỏ qua vì thiếu log. Tại `15a6c91` vẫn là 1 script chạy và 24 bị bỏ qua; `verify_claims` tính lại được 1 nhóm số và ghi 21 nhóm là bỏ qua, vì có thêm nhóm số C23 của `verify_witnesses`. Chạy riêng `verify_witnesses` trên bản clone đó chỉ in các dòng `SKIP` báo thiếu nhãn và không kiểm gì. Tại `1ef6f63` các con số trong đoạn này không đổi.

## 3. Khóa API (chỉ cho chế độ Live)

```bash
cp .env.example .env
```

Điền `OPENROUTER_API_KEY` vào `.env`. File này nằm trong `.gitignore`; không commit khóa.

Bước tiếp theo: [REPRODUCE.md](REPRODUCE.md).
