# Bước 7 — Tự phản biện và sửa bài

## 7.0 Các vòng phản biện trong quá trình làm

Bài được phản biện nhiều lần trước bản cuối. Chi tiết từng vòng ở [`docs/05-ke-hoach/vong-lap.md`](../05-ke-hoach/vong-lap.md).

| Dòng phản biện | Diễn biến điểm (thang 10) | Ghi chú |
|---|---|---|
| Phản biện ý tưởng (V1) | 5,3 → 6,7 | Panel giả lập do AI đóng vai |
| Bản nháp phạm vi rộng (V2) | 4,7 → 6,0 → 7,3 | Panel giả lập; số liệu còn là minh họa |
| Thiết kế lại cho mã do LLM sinh (V3) | 5,7 → 7,0 | Panel giả lập; số liệu còn là minh họa |
| Bài có số đo thật (V4) | ~4,0 → ~5,1 → ~6,1 → ~6,6 | Điểm chỉ tăng sau khi xóa hẳn số minh họa |
| Phản biện độc lập khắt khe (V5) | ~5,4 | Đọc mã của bộ dò cạnh mã của bộ tiêm lỗi; hạ vai trò kênh cấu trúc |
| Kiểm toán kỹ thuật (V6, V10) | — | 17 vấn đề T1–T17; kiểm toán lý thuyết, thuật toán, mô hình |
| Phản biện "mắt mới" khi viết lại (V9) | 21 lỗi nghiêm trọng | Định lý 1(a) sai, Định lý 3 bị đảo, Thuật toán 1 thiếu nhánh |

Điểm chung rút ra: điểm cao trên số minh họa không có giá trị. Điểm chỉ thật sự tăng khi khẳng định được thu hẹp đúng bằng phạm vi mà số đo hỗ trợ.

## 7.1 Tự đánh giá theo yêu cầu của môn học

| Yêu cầu (hướng dẫn IT5440) | Đáp ứng ở đâu | Tự đánh giá |
|---|---|---|
| Nghiên cứu tài liệu, từ khóa, tài liệu mở rộng | `docs/01`, `docs/02`; Chương 2 báo cáo (mục 2.1–2.3) | Đạt: ba bài được phân tích sâu, có bảng so sánh và khoảng trống G1–G4 |
| Ít nhất 3 RQ, cách thực hiện, thử nghiệm với công cụ | `docs/04`, `docs/05`; Chương 1, 5; `code/` | Đạt: 4 RQ, mỗi RQ có nguồn gốc (Bảng 1.1) và dự đoán có thể bị bác bỏ |
| Đóng góp khoa học, triết lý khoa học | `docs/04`; mục 1.6–1.7 | Đạt |
| Bài báo đủ để đăng arXiv | `paper/`, `pdf/SpecMirror_paper.pdf` | Đạt mức bản thảo hoàn chỉnh; còn hạn chế về tính tổng quát (mục 6.3–6.4) |
| Liên hệ nội dung môn học | Mục 3.1 (phân tích tĩnh, động, differential testing, phân tích lai) | Đạt |
| Thể hiện việc dùng AI | Phụ lục C; `docs/06` | Đạt |
| Quy cách trình bày | `bao-cao/`; `check_format.py` | Đạt các quy tắc kiểm tra tự động được; font, lề, cỡ tiêu đề đúng hướng dẫn |
| Sản phẩm nộp | Báo cáo đầy đủ, báo cáo tóm tắt, slide, hướng dẫn, mã nguồn + dữ liệu | Đủ |

## 7.2 Những điểm còn yếu (ghi nhận, chưa khắc phục)

- Lỗi trong bộ dữ liệu là lỗi **tiêm**, chưa thử trên lỗi tự nhiên của mã do agent sinh ra như các sự cố trong P1.
- Lợi thế ở RQ1 không bền khi bỏ docstring khỏi mã được kiểm định (phụ lục của bài báo (supplement); báo cáo mục 6.3).
- Kênh cấu trúc chỉ bắt được các mẫu trigger đã biết: recall 1,00 chỉ đúng trong tập mẫu của nó, họ backdoor held-out đạt 0/64.
- Chưa xuất mệnh đề thành hợp đồng ACSL để nối với hướng của P2, P3 (hướng phát triển).
- Thí nghiệm E7 (bộ dữ liệu chống nhiễm) chưa chạy.
