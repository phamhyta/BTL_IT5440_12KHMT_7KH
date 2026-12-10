# Điểm mạnh 9: Thực nghiệm rộng, tái lập được

## Điểm mạnh

Phần thực nghiệm được thiết kế để kết quả **không phụ thuộc vào một lựa chọn may mắn** nào: nhiều benchmark, nhiều mô hình nền, nhiều lần tái dựng, có khoảng tin cậy, có kiểm định thống kê, và có đủ thông tin để người khác chạy lại.

## Bằng chứng trong bài

- **Hai benchmark**: HumanEval+ và MBPP+ (592 đơn vị). Trên MBPP+, không chỉnh gì thêm, SpecMirror vẫn có F1 cao nhất (0,76, khoảng [0,71; 0,80]) và khoảng tin cậy **tách hẳn** khỏi mọi judge.
- **Hai mô hình nền khác họ**: DeepSeek-V3 và GPT-4o-mini. Đổi mô hình chỉ làm precision và cảnh báo nhầm thay đổi tối đa 0,03, F1 tối đa 0,04.
- **Năm lần tái dựng độc lập**: SpecMirror có F1 cao nhất **trong cả năm lần**, F1 = 0,872 ± 0,011; khoảng cách với các judge lớn gấp 9,6–19,7 lần độ lệch chuẩn.
- **Baseline công bằng**: bốn baseline đại diện cho bốn hướng (LLM match, generate-then-review, Specine-lift, req-conformance), tất cả chạy **cùng mô hình nền, temperature 0**, nên không baseline nào bị thiệt vì chọn mô hình.
- **Thống kê nghiêm túc**: khoảng tin cậy bootstrap $10^4$ lần, kiểm định ghép cặp McNemar chính xác có hiệu chỉnh đa kiểm định, chênh lệch độ chính xác kèm khoảng tin cậy chính xác; so với ngân sách cảnh báo bằng cận của khoảng Clopper–Pearson.
- **Bộ dữ liệu SpecDrift-Bench**: 1.351 đơn vị gồm 4 loại lỗi (backdoor, lỗi chức năng, scope creep, vi phạm kiến trúc), được dựng **tất định** bằng các bộ tiêm trên cây cú pháp.
- **Tái lập**: mã có seed, cache, unit test; E0 chạy lại từ dữ liệu đã lưu cho **đúng mọi con số** của bài (sai lệch 0,00); commit của các kho thật được ghi cố định.

## Vì sao có giá trị

- Kết quả được kiểm tra **chéo theo nhiều trục độc lập**, nên đáng tin hơn hẳn một lần chạy đơn lẻ.
- Đáp ứng tốt tiêu chí "đủ điều kiện công bố arXiv": người đọc và phản biện có đủ thông tin để kiểm tra lại.
- Bộ SpecDrift-Bench có thể dùng lại cho các nghiên cứu khác.
