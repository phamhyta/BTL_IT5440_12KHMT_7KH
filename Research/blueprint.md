# Đề xuất nghiên cứu tiếp theo

## 1. Kết quả có thể kế thừa

- Định luật hạt kèm giả thiết, phản ví dụ, cận không cần giả thiết, và phân tích không đồng nhất trên hai kho dữ liệu.
- Công cụ SpecMirror, bộ test, SpecDrift-Bench 0.1 và 0.2, bộ kiểm chứng số liệu.
- [Bản đăng ký trước](../PREREGISTRATION.md) cho năm câu hỏi, có điều kiện bác bỏ.
- Các kết quả bất lợi đã biết, giúp tránh lặp lại hướng không hiệu quả.

## 2. Hạn chế cần giải quyết

1. Lợi thế ở mức hàm chưa được xác lập và phụ thuộc cách trình bày mã. Trên mã giữ định dạng gốc, các judge báo nhầm 39–66% số hàm đúng, SpecMirror 17%. Khi in lại chính các hàm đó, B3 chỉ còn 3 trên 41, SpecMirror 4 trên 41, và F1 của B3 cao hơn (168 hàm, p = 0,077). Chưa tách được hai nguyên nhân: judge nhạy với cách trình bày, hay bước tái dựng sinh ra tập mệnh đề khác.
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
| Q5 | Khi chỉ đổi cách trình bày mã và giữ nguyên tập mệnh đề, tỷ lệ báo nhầm của judge đổi bao nhiêu? | Tỷ lệ không đổi khi tập mệnh đề được giữ nguyên (khi đó thay đổi đã thấy là do bước tái dựng) |

## 4. Mô hình và thuật toán dự kiến

- **Mô hình phân cấp cho báo nhầm.** Mỗi hàm $u$ có tỷ lệ $P_u \sim \mathrm{Beta}(\mu(k)/\theta,\,(1-\mu(k))/\theta)$, với $\mathrm{logit}\,\mu(k)=\beta_0+\beta_1 k$. Khi $\theta\to0$ và $\beta_1=0$ thì trở về định luật hạt. $\beta_1$ đo không đồng nhất theo $k$, $\theta$ đo phụ thuộc trong cùng hàm; hai hiệu ứng ngược chiều đã thấy trên MBPP+.
- **Ngân sách thích nghi.** Phân bổ ngân sách $\alpha$ cho các mệnh đề theo chi phí và độ tin cậy, giữ $\sum_i b_i\le\alpha$ nên bảo đảm đúng với mọi kiểu phụ thuộc.
- **Sinh lại có tương quan.** Thay nhị thức bằng hỗn hợp theo mệnh đề, ước lượng số mô hình độc lập *hiệu dụng*.

## 5. Thực nghiệm cần bổ sung

| Bước | Nội dung | Cần |
|---|---|---|
| 1 | Khớp mô hình phân cấp (Beta theo số mệnh đề) trên log HumanEval+, kiểm trên MBPP+ | Log hiện có, không cần API |
| 2 | Bổ sung bản đăng ký trước: tỷ lệ báo nhầm mức hàm là một chỉ số chính của RQ1, có điều kiện bác bỏ và điều kiện tương đương riêng. Phân tích trên log đợt một chỉ tính là thăm dò | Chốt ngưỡng trước khi chạy đợt hai |
| 3 | Lô thử 50 đơn vị để đo chi phí thật | API, chưa tới 1 USD |
| 4 | RQ1, RQ2 trên 0.2, ≥ 230 hàm ghép cặp, có lỗi tự nhiên | API, ước 35–95 USD cho cả đợt |
| 5 | Thêm một điều kiện định dạng thứ hai, khác `ast.unparse`, và một lượt giữ nguyên tập mệnh đề giữa các định dạng, để biết judge nhạy với riêng `ast.unparse` hay với việc đổi định dạng nói chung | API cho phần judge |
| 6 | SpecDrift-Bench 0.3: cửa sau không theo khuôn "so sánh với hằng số rồi trả về hằng số" (gán cờ rồi xử lý sau, sửa giá trị trả về, điều kiện đặt trong vòng lặp); mã sạch có thêm câu lệnh bảo vệ và chú thích bình thường; rồi RQ4 | Công sức dựng; API |
| 7 | Hai người gán 120 mệnh đề | Hai người đọc được Python |
| 8 | ≥ 10 kho có hợp đồng import-linter, vi phạm lấy từ lịch sử commit | Công sức thu thập |

## 6. Dự kiến bài báo và nơi công bố

Phần này là dự kiến và chờ thống nhất với thầy.

- **Loại nơi công bố phù hợp.** Bài thuộc hướng công nghệ phần mềm thực nghiệm: đo và so sánh các cách kiểm tra mã do AI sinh ra. Với kết quả hiện có, trong đó một phần là kết quả bất lợi, loại phù hợp là hội thảo chuyên đề về mô hình ngôn ngữ cho mã nguồn, hoặc tuyến bài ngắn, bài tái lập và kết quả âm tính của một hội nghị công nghệ phần mềm. Nếu làm xong các thực nghiệm ở mục 5 thì có thể hướng tới bài đầy đủ ở hội nghị hoặc tạp chí về công nghệ phần mềm thực nghiệm. Tên hội nghị hoặc tạp chí cụ thể sẽ chọn cùng thầy.
- **Nội dung dự kiến của bài.** Định luật hạt và ngân sách cảnh báo như một công cụ đo; tỷ lệ báo nhầm mức hàm của judge ở nhiều điều kiện định dạng; kết quả về tính chất phi cục bộ.
- **Điều kiện cần có trước khi nộp.**
  1. Chỉ số báo nhầm mức hàm đã được đăng ký trước, và đợt hai chạy đúng theo bản đăng ký (bước 2–4 ở mục 5).
  2. Có ít nhất hai điều kiện định dạng, và tách được ảnh hưởng của định dạng với ảnh hưởng của tập mệnh đề (bước 5).
  3. Có nhãn do hai người gán độc lập trên 120 mệnh đề, kèm độ đồng thuận (bước 7).
  4. Log và nhãn nằm ở nơi người phản biện truy cập được. Hiện repo công khai chỉ có mã băm; việc công bố log và nhãn cần thầy đồng ý.
  5. Thầy đồng ý về nơi gửi, danh sách tác giả và việc đăng bản thảo.

## 7. Kế hoạch thực hiện và thành viên tiếp tục

Hiện tại nhóm không có thành viên nào đăng ký tiếp tục nghiên cứu. Nếu sau này có thời gian và mong muốn, nhóm sẽ tự hoàn thiện thêm.

Các mốc dưới đây là dự kiến, tính từ lúc có người nhận làm tiếp, và chờ thống nhất với thầy.

| Mốc | Việc (bước ở mục 5) | Xong khi |
|---|---|---|
| Tuần 1–2 | Bước 1 và 2: khớp mô hình trên log hiện có; bổ sung bản đăng ký trước | Bản đăng ký trước có chỉ số mới, có ngày và mã commit |
| Tuần 3–4 | Bước 3 và 5: lô thử 50 đơn vị; điều kiện định dạng thứ hai | Biết chi phí thật; có bảng báo nhầm ở ba điều kiện định dạng |
| Tháng 2–3 | Bước 4 và 7: RQ1, RQ2 trên benchmark 0.2; hai người gán nhãn | Kết quả đợt hai được đối chiếu với điều kiện bác bỏ đã đăng ký |
| Tháng 4 | Bước 6 và 8: SpecDrift-Bench 0.3 và RQ4; thêm kho mã thật | Benchmark 0.3 được phát hành kèm mã băm |
| Tháng 5 | Viết bài, xin ý kiến thầy, chọn nơi gửi | Bản thảo đạt các điều kiện ở mục 6 |
