# IT5440 · Nhóm 12KHMT · Đề tài 7KH

**Specification-Free, Explainable Auditing of LLM-Generated Code: A Mixture of Sound Experts over Reconstructed Intent**

Tiểu luận môn IT5440 – Nguyên lý và kỹ thuật phân tích chương trình (Đại học Bách khoa Hà Nội, kỳ 2026.1), Đề tài 7 – Chương 15: *Phân tích chương trình cho mã nguồn do AI sinh ra*, hướng nghiên cứu khoa học. GVHD: PGS.TS. Huỳnh Quyết Thắng.

Nhóm: Trần Xuân Hương, Bùi Thị Hoàng Lan, Phạm Việt Dũng, Lê Văn Đức, Nguyễn Thành Đạt, Bùi Mạnh Cường, Lê Duy Cương.

## Đọc repo theo thứ tự

1. [`Reference/`](Reference/): **ba bài báo được giao** (P1–P3), lấy từ arXiv: [2605.30777](https://arxiv.org/abs/2605.30777), [2610.30725](https://arxiv.org/abs/2610.30725), [2610.32053](https://arxiv.org/abs/2610.32053). Các bản PDF được lưu trong [`Reference/papers/`](Reference/papers/). Thông báo lần 2 của môn ([`Reference/ThongbaoLan2.IT5440.20261.pdf`](Reference/ThongbaoLan2.IT5440.20261.pdf)) được lưu kèm làm căn cứ đánh giá; bản tự đánh giá theo thông báo ở [`docs/danh-gia-cham-diem.md`](docs/danh-gia-cham-diem.md).
2. [`docs/`](docs/): các tài liệu về quá trình nghiên cứu, đọc bài báo, xây dựng ý tưởng, thiết kế và thực nghiệm, làm việc với AI, phản biện và sửa bài. Các tài liệu được đặt chung ở một cấp để dễ tra cứu.
3. [`Paper/`](Paper/): báo cáo tóm tắt dạng bài báo (LaTeX) và phụ lục bổ sung.
4. [`bao-cao/`](bao-cao/): báo cáo đầy đủ theo quy cách IT5440 (XeLaTeX).
5. [`Presentation/`](Presentation/): slide trình bày cuối và slide báo cáo tiến độ.
6. [`Code/`](Code/): mã nguồn SpecMirror, unit test, bộ dữ liệu SpecDrift-Bench.
7. [`pdf/`](pdf/): bản PDF đã biên dịch của bài báo, phụ lục, báo cáo đầy đủ và hướng dẫn sử dụng.

## Biên dịch

Yêu cầu: TeX Live hoặc MacTeX (có `pdflatex`, `bibtex`, `xelatex`, `latexmk`), `pdfinfo` của poppler (dùng trong `Paper/build.sh`), và các phông Times New Roman, Arial, Courier New (trên Linux: gói `ttf-mscorefonts`). Chạy mã cần Python 3.11 trở lên (đã thử với 3.12) và `uv`.

```bash
(cd Paper && ./build.sh)                                  # bài báo + phụ lục (pdflatex + bibtex)
(cd bao-cao && latexmk -xelatex main.tex)                 # báo cáo đầy đủ
(cd bao-cao && latexmk -xelatex huong-dan.tex)            # hướng dẫn sử dụng
python3 bao-cao/check_format.py                           # kiểm tra quy cách
```

## Chạy mã

```bash
cd Code
uv sync --extra dev --extra cpg --extra corpus
uv run pytest
```

Thí nghiệm có gọi mô hình cần một khóa API: chép `Code/.env.example` thành `Code/.env` rồi điền khóa. File `.env`, log chạy thô (`Code/data/runs*/`) và lời giải do LLM sinh (`Code/data/corpus/llm_generated/`) **không** nằm trong repo; script trong `Code/specmirror/harness/` sinh lại chúng (cần khóa API). Nhãn mệnh đề (`Code/data/labels/`) cũng không được phân phối và **không thể** dựng lại chỉ từ gói này, vì các lượt gán nhãn có AI hỗ trợ không được kèm theo. Ba kho mã thật cho thí nghiệm kiến trúc (import-linter, cosmicpython `code`, wemake-python-styleguide) và `returns` cho đo độ trung thực CPG cần được clone vào `Code/data/realrepos/` (URL và commit đã dùng cho số liệu trong bài ghi ở `Code/README.md`). Tóm tắt kết quả các thí nghiệm kiểm chứng bổ sung E0–E9 ở [`Code/results/`](Code/results/).

## Lưu ý

- Bộ dữ liệu có chứa mẫu backdoor được tiêm vào để đánh giá; chỉ dùng cho mục đích phòng thủ.
