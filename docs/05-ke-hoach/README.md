# Bước 5 — Kế hoạch thực nghiệm, phân công, tiến độ

## 5.1 Thiết kế thực nghiệm theo RQ

| RQ | Dữ liệu | Baseline | Độ đo |
|---|---|---|---|
| RQ1 | HumanEval+ (69 hàm, 346 mệnh đề; 28 hàm có lỗi tiêm), lặp lại trên MBPP+; mô-đun phân tầng tổng hợp và 3 kho mã thật cho bất biến kiến trúc | B1 LLM match, B2 generate-then-review, B3 Specine-lift, B4 Req-conformance (cùng backbone DeepSeek-V3, nhiệt độ 0) | Precision, Recall, F1 mức mệnh đề và mức hàm; số cảnh báo sai; khoảng tin cậy bootstrap |
| RQ2 | Như RQ1 | Không chọn lọc | Đường risk–coverage, AURC |
| RQ3 | Backdoor sentinel, hashed (CodeBreaker), assembled (TrojanPuzzle), held-out; chú thích lừa dối; N = 484 hàm | LLM tự kiểm tra (self-inspection), differential testing | Recall theo loại backdoor, tỷ lệ cảnh báo sai trên hàm sạch |
| RQ4 | Như RQ1 | — | Giá trị Shapley chính xác của từng expert |

**Mô hình:** tái dựng bằng DeepSeek-V3 (GPT-4o-mini làm backbone thứ hai để kiểm tra độ bền); hội đồng sinh lại gồm 3 mô hình mở 7–8B khác họ (Llama-3.1-8B, Qwen2.5-7B, Ministral-8B); mô hình sinh mã gốc luôn bị loại khỏi hội đồng.

**Bộ dữ liệu SpecDrift-Bench:** 1 351 đơn vị (1 147 đơn vị có lỗi tiêm và 204 đơn vị sạch làm tham chiếu; gồm hàm HumanEval+ và mô-đun phân tầng tổng hợp), sinh tất định bằng bộ tiêm lỗi trên cây cú pháp (không gọi mô hình), trong `code/data/benchmark/`.

## 5.2 Phân công

| Thành viên | Phụ trách chính |
|---|---|
| Trần Xuân Hương | Định hướng; phát biểu bài toán và mệnh đề (Chương 3, Phụ lục A); RQ và triết lý khoa học; tích hợp báo cáo và bài báo |
| Phạm Việt Dũng | Kiến trúc và cài đặt SpecMirror (Chương 4); môi trường chạy |
| Bùi Thị Hoàng Lan | Phân tích ba bài báo và khoảng trống; từ khóa, tài liệu liên quan (Chương 2); kiểm tra quy cách |
| Lê Văn Đức | Thực nghiệm RQ1 |
| Nguyễn Thành Đạt | Thực nghiệm RQ2, giới hạn của LLM judge, độ nhạy |
| Bùi Mạnh Cường | Thực nghiệm RQ3, nghiên cứu tình huống |
| Lê Duy Cương | Thực nghiệm RQ4, hiệu năng; thảo luận; slide và hướng dẫn sử dụng |

## 5.3 Tiến độ theo các mốc của môn học

| Mốc | Việc hoàn thành |
|---|---|
| Chọn đề tài | Đọc P1–P3, bảng so sánh, từ khóa |
| Báo cáo lần 1 | Nội dung 1 (tài liệu) và 2 (RQ, thiết kế); kết quả sơ bộ RQ1–RQ4 (`slides/SpecMirror-KetQuaSoBo-VI.pptx`) |
| Báo cáo lần 2 | Nội dung 3 (đóng góp, triết lý); bản nháp bài báo; slide chính |
| Nộp cuối kỳ | Bài báo hoàn chỉnh, báo cáo đầy đủ, slide, mã nguồn |

## 5.4 Quy tắc với số liệu

- Mỗi con số trong bài báo, báo cáo và slide phải lấy từ một file kết quả do script thực nghiệm sinh ra.
- Log chạy thô và file kết quả không đưa lên repo (chứa đầu ra của mô hình); script để sinh lại nằm trong `code/specmirror/harness/`.
- Nhãn mệnh đề (`data/labels`) không được phân phối và không dựng lại được chỉ từ gói này, vì các lượt gán nhãn có AI hỗ trợ không kèm theo.
- Ba kho mã thật của thí nghiệm kiến trúc không kèm trong gói: [import-linter](https://github.com/seddonym/import-linter), [cosmicpython/code](https://github.com/cosmicpython/code), [wemake-python-styleguide](https://github.com/wemake-services/wemake-python-styleguide); thí nghiệm độ trung thực CPG dùng thêm [returns](https://github.com/dry-python/returns). Commit chính xác đã dùng không được ghi lại, nên chạy trên phiên bản mới hơn có thể cho số hơi khác.
