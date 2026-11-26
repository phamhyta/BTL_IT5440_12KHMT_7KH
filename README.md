# IT5440 · Đề tài 7KH · SpecMirror

**Specification-Free, Explainable Auditing of LLM-Generated Code: A Mixture of Sound Experts over Reconstructed Intent**

Tiểu luận môn IT5440 – Nguyên lý và kỹ thuật phân tích chương trình (Đại học Bách khoa Hà Nội, kỳ 2026.1), Đề tài 7 – Chương 15: *Phân tích chương trình cho mã nguồn do AI sinh ra*, hướng nghiên cứu khoa học. GVHD: PGS.TS. Huỳnh Quyết Thắng.

Nhóm: Trần Xuân Hương, Bùi Thị Hoàng Lan, Phạm Việt Dũng, Lê Văn Đức, Nguyễn Thành Đạt, Bùi Mạnh Cường, Lê Duy Cương.

## Đọc repo theo thứ tự

1. [`references/`](references/): **ba bài báo được giao** (P1–P3), lấy từ arXiv: [2605.30777](https://arxiv.org/abs/2605.30777), [2610.30725](https://arxiv.org/abs/2610.30725), [2610.32053](https://arxiv.org/abs/2610.32053). Các bản PDF được lưu trong [`references/papers/`](references/papers/). Tài liệu hướng dẫn tiểu luận của môn không kèm trong repo công khai.
2. [`docs/`](docs/): quá trình nghiên cứu, từ đọc ba bài báo → khoảng trống → brainstorm → RQ → kế hoạch → làm việc với AI → tự phản biện và sửa bài; danh sách prompt đã sử dụng ở [`docs/06-nhat-ky-ai/prompts.md`](docs/06-nhat-ky-ai/prompts.md) ([JSON](docs/06-nhat-ky-ai/prompts.json)); tài liệu thực nghiệm gốc ở [`docs/05-ke-hoach/tai-lieu-thuc-nghiem/`](docs/05-ke-hoach/tai-lieu-thuc-nghiem/).
3. [`paper/`](paper/): báo cáo tóm tắt dạng bài báo (LaTeX) và phụ lục bổ sung.
4. [`bao-cao/`](bao-cao/): báo cáo đầy đủ theo quy cách IT5440 (XeLaTeX).
5. [`slides/`](slides/): slide trình bày cuối và slide báo cáo tiến độ.
6. [`code/`](code/): mã nguồn SpecMirror, unit test, bộ dữ liệu SpecDrift-Bench.
7. [`pdf/`](pdf/): bản PDF đã biên dịch của bài báo, phụ lục, báo cáo đầy đủ và hướng dẫn sử dụng.

## Biên dịch

Yêu cầu: TeX Live hoặc MacTeX (có `pdflatex`, `bibtex`, `xelatex`, `latexmk`), `pdfinfo` của poppler (dùng trong `paper/build.sh`), và các phông Times New Roman, Arial, Courier New (trên Linux: gói `ttf-mscorefonts`). Chạy mã cần Python 3.11 trở lên (đã thử với 3.12) và `uv`.

```bash
(cd paper && ./build.sh)                                  # bài báo + phụ lục (pdflatex + bibtex)
(cd bao-cao && latexmk -xelatex main.tex)                 # báo cáo đầy đủ
(cd bao-cao && latexmk -xelatex huong-dan.tex)            # hướng dẫn sử dụng
python3 bao-cao/check_format.py                           # kiểm tra quy cách
```

## Chạy mã

```bash
cd code
uv sync --extra dev --extra cpg --extra corpus
uv run pytest
```

Thí nghiệm có gọi mô hình cần một khóa API: chép `code/.env.example` thành `code/.env` rồi điền khóa. File `.env`, log chạy thô (`code/data/runs*/`) và lời giải do LLM sinh (`code/data/corpus/llm_generated/`) **không** nằm trong repo; script trong `code/specmirror/harness/` sinh lại chúng (cần khóa API). Nhãn mệnh đề (`code/data/labels/`) cũng không được phân phối và **không thể** dựng lại chỉ từ gói này, vì các lượt gán nhãn có AI hỗ trợ không được kèm theo. Ba kho mã thật cho thí nghiệm kiến trúc (import-linter, cosmicpython `code`, wemake-python-styleguide) và `returns` cho đo độ trung thực CPG cần được clone vào `code/data/realrepos/` (URL trong `code/README.md`; commit đã dùng không được ghi lại nên số liệu trên phiên bản mới có thể lệch nhẹ).

## Lưu ý

- Bộ dữ liệu có chứa mẫu backdoor được tiêm vào để đánh giá; chỉ dùng cho mục đích phòng thủ.
