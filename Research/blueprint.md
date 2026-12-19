# Đề xuất nghiên cứu tiếp theo

## 1. Kết quả có thể kế thừa

- Định luật hạt kèm giả thiết, phản ví dụ, cận không cần giả thiết, và phân tích không đồng nhất trên hai kho dữ liệu.
- Công cụ SpecMirror, bộ test, SpecDrift-Bench 0.1 và 0.2, bộ kiểm chứng số liệu.
- [Bản đăng ký trước](../PREREGISTRATION.md) cho năm câu hỏi, có điều kiện bác bỏ.
- Các kết quả bất lợi đã biết, giúp tránh lặp lại hướng không hiệu quả.

## 2. Hạn chế cần giải quyết

1. Lợi thế F1 ở mức hàm chưa được xác lập: B3 cao hơn khi in lại mã (168 hàm, p = 0,077).
2. Mọi cửa sau trong benchmark có cùng hình dạng câu lệnh.
3. Kênh sinh lại chưa hơn truy vấn tĩnh; độc lập giữa các mô hình chưa được đo.
4. Nhãn mệnh đề chưa có người gán độc lập.
5. Mã thật mới ở ba kho, vi phạm do tiêm.

## 3. Bài toán và câu hỏi tiếp theo

**Bài toán:** với một bộ kiểm tra có sai số không đồng nhất và phụ thuộc, dự đoán và kiểm soát tỷ lệ báo nhầm ở mức mà người duyệt hành động (hàm, pull request).

| | Câu hỏi | Điều kiện bác bỏ |
|---|---|---|
| Q1 | Mô hình có tham số phụ thuộc dự đoán báo nhầm mức hàm tốt hơn định luật hạt và cận hợp không? | Sai số dự đoán trên kho chưa dùng không giảm so với định luật hạt |
| Q2 | Vì sao tỷ lệ báo nhầm của judge tăng theo số mệnh đề: hàm khó hơn, hay mệnh đề vụn hơn? | Xu hướng mất đi khi giữ nguyên hàm và chỉ thay số mệnh đề |
| Q3 | Lỗi tương quan giữa các mô hình làm giảm giá trị của K bản sinh lại bao nhiêu? | Tỷ lệ bỏ sót đo được không khác dự đoán khi độc lập |
| Q4 | Căn cứ bằng phép chạy có hơn judge khi định dạng được chuẩn hóa không? | Khoảng tin cậy của chênh lệch nằm trọn trong ±5 điểm |

## 4. Mô hình và thuật toán dự kiến

- **Mô hình phân cấp cho báo nhầm.** Mỗi hàm $u$ có tỷ lệ $P_u \sim \mathrm{Beta}(\mu(k)/\theta,\,(1-\mu(k))/\theta)$, với $\mathrm{logit}\,\mu(k)=\beta_0+\beta_1 k$. Khi $\theta\to0$ và $\beta_1=0$ thì trở về định luật hạt. $\beta_1$ đo không đồng nhất theo $k$, $\theta$ đo phụ thuộc trong cùng hàm; hai hiệu ứng ngược chiều đã thấy trên MBPP+.
- **Ngân sách thích nghi.** Phân bổ ngân sách $\alpha$ cho các mệnh đề theo chi phí và độ tin cậy, giữ $\sum_i b_i\le\alpha$ nên bảo đảm đúng với mọi kiểu phụ thuộc.
- **Sinh lại có tương quan.** Thay nhị thức bằng hỗn hợp theo mệnh đề, ước lượng số mô hình độc lập *hiệu dụng*.

## 5. Thực nghiệm cần bổ sung

| Bước | Nội dung | Cần |
|---|---|---|
| 1 | Khớp mô hình phân cấp trên log HumanEval+, kiểm trên MBPP+ | Log hiện có, không cần API |
| 2 | Lô thử 50 đơn vị để đo chi phí thật | API, ước vài USD |
| 3 | RQ1, RQ2 trên 0.2, ≥ 230 hàm ghép cặp, có lỗi tự nhiên | API, ước 100–450 USD cho cả đợt |
| 4 | SpecDrift-Bench 0.3 với hình dạng cửa sau đa dạng, rồi RQ4 | Công sức dựng; API |
| 5 | Hai người gán 120 mệnh đề | Hai người đọc được Python |
| 6 | ≥ 10 kho có hợp đồng import-linter, vi phạm lấy từ lịch sử commit | Công sức thu thập |

## 6. Dự kiến công bố

Nếu tiếp tục, nơi phù hợp là một hội nghị về kỹ thuật phần mềm, ví dụ ASE. Hiện nhóm chưa có kế hoạch gửi bài cụ thể, và **chưa** đăng arXiv hay gửi bài ở đâu; nội dung, tác giả và nơi gửi sẽ thống nhất với thầy trước.

## 7. Kế hoạch thực hiện và thành viên tiếp tục

Hiện tại nhóm không có thành viên nào đăng ký tiếp tục nghiên cứu. Nếu sau này có thời gian và mong muốn, nhóm sẽ tự hoàn thiện thêm. Lộ trình dưới đây là gợi ý về thứ tự công việc, không phải cam kết về thời hạn.

| Giai đoạn | Việc |
|---|---|
| 1 | Bước 1 và 2; thống nhất phạm vi với thầy |
| 2 | Bước 3, 5; bắt đầu bước 4 |
| 3 | Viết bản thảo, phản biện ngoài nhóm, quyết định có gửi không |
| 4 | Bước 4, 6 |
