# Bước 0 — Đề tài và yêu cầu

## Đề tài

- **Môn học:** IT5440 – Nguyên lý và kỹ thuật phân tích chương trình, lớp cao học kỳ 2026.1, Đại học Bách khoa Hà Nội.
- **Đề tài 7:** Chương 15 – *Phân tích chương trình cho mã nguồn do trí tuệ nhân tạo sinh ra*.
- **Hướng:** nghiên cứu khoa học (mã **7KH**).
- **Đầu vào:** ba bài báo arXiv do giảng viên chọn (bản PDF trong [`references/papers/`](../../references/papers/)):

| Ký hiệu | Bài báo | arXiv |
|---|---|---|
| P1 | What Breaks When LLMs Code? Characterizing Operational Safety Failures of Agentic Code Assistants | 2605.30777 |
| P2 | From Natural Language to Verified C: Verification-Guided Generation with ACSL Specifications | 2610.30725 |
| P3 | Are LLM-Generated Formal Specifications Faithful to Their Requirements? A Study on Bimodal Formal Specification Generation | 2610.32053 |

## Bốn nội dung bắt buộc của hướng KH (mục I.3 hướng dẫn)

| # | Nội dung | Nằm ở đâu trong repo |
|---|---|---|
| 1 | Nghiên cứu tài liệu, xác định từ khóa, tìm thêm tài liệu liên quan | `docs/01`, `docs/02`; Chương 2 báo cáo |
| 2 | Xây dựng ít nhất 3 RQ, cách thực hiện, thử nghiệm với công cụ | `docs/04`, `docs/05`; Chương 1, 5 báo cáo; `code/` |
| 3 | Đóng góp khoa học và triết lý khoa học | `docs/04`; mục 1.6–1.7 báo cáo |
| 4 | Một công bố khoa học đủ để đăng arXiv | `paper/` (báo cáo tóm tắt dạng bài báo) |

## Sản phẩm nộp (mục IV hướng dẫn)

| Sản phẩm | Vị trí |
|---|---|
| Báo cáo đầy đủ | `bao-cao/` (LaTeX, XeLaTeX; tiếng Anh) |
| Báo cáo tóm tắt (dạng bài báo) | `paper/` |
| Slide trình bày | `slides/SpecMirror-HUST-VI.pptx`; slide tiến độ `slides/SpecMirror-KetQuaSoBo-VI.pptx` |
| Tài liệu hướng dẫn | Phụ lục B của báo cáo; `bao-cao/huong-dan.tex` → `pdf/HuongDan_SpecMirror.pdf`; `code/README.md` |
| Mã nguồn + dữ liệu | `code/` (mã, unit test, benchmark đầu vào) |

## Các mốc

| Thời gian | Mốc | Yêu cầu |
|---|---|---|
| Tuần 4–5/11 | Chia nhóm, chọn đề tài | Chọn 7KH |
| Tuần 18–19/11 | Báo cáo lần 1 | Xong ít nhất 2/4 nội dung |
| Tuần 25–26/11 | Báo cáo lần 2 | Xong ít nhất 3/4 nội dung |
| Tháng 12/2026 | Nộp và bảo vệ | Đủ 4 nội dung, đủ sản phẩm |

## Quy cách báo cáo cần tuân thủ

Times New Roman 13pt, giãn dòng 1.5, lề trên 3.5 cm / dưới 3 cm / trái 2.5 cm / phải 2.5 cm; tiêu đề chương 16pt đậm; tối đa 4 cấp đánh số, mỗi nhóm tiểu mục có ít nhất 2 tiểu mục; hình, bảng, công thức đánh số theo chương (tên bảng ở trên, tên hình ở dưới); thứ tự: bìa, cam đoan, mục lục, danh sách hình/bảng/viết tắt, nội dung, phụ lục, tài liệu tham khảo. Script `bao-cao/check_format.py` kiểm tra các quy tắc có thể kiểm tra tự động.
