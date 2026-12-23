# Điểm mạnh 4: Định lý "thế khó của LLM judge", kiểm chứng bằng lỗi thật

## Điểm mạnh

Bài chứng minh **Mệnh đề Judge's dilemma**: một LLM judge có sai số tương quan với mô hình sinh mã **không thể** đồng thời đạt mục tiêu tin cậy và nằm trong ngân sách cảnh báo, **dù thay đổi prompt thế nào**. Đổi prompt chỉ đẩy judge trượt dọc một đường đánh đổi duy nhất: giảm tin nhầm thì tăng cảnh báo nhầm và ngược lại. Ngược lại, một expert đúng đắn khi bác bỏ thoát khỏi thế khó này vì nó đặt cảnh báo nhầm bằng 0 một cách độc lập.

## Bằng chứng trong bài

- Ba phần của mệnh đề: (a) sàn sai số do tương quan, (b) đường biên đánh đổi, (c) không có điểm chấp nhận được khi vi phạm "vô hình với judge" đủ phổ biến.
- **Kiểm chứng thực nghiệm (judge frontier)**: đo hai họ judge ở ba chế độ (kết luận một từ, giải thích rồi kết luận, self-consistency). **Không có cấu hình nào trong sáu cấu hình** đạt ngân sách; gần nhất vẫn vượt **6,2 lần** (đo trên mã giữ định dạng gốc; ngân sách 0,0202 tính theo số mệnh đề mỗi hàm của chính tập đo), trong khi pipeline của SpecMirror vượt 2,1 lần ngân sách của tập 69 hàm ở RQ1 (do giới hạn của bước tái dựng chứ không phải của phép kiểm tra).
- **Kiểm chứng trên lỗi thật**: nhóm dựng bộ **450 lỗi thật do chính các mô hình sinh mã tạo ra** (không phải lỗi tiêm). Ở chế độ giải thích, judge cùng họ chấp nhận nhầm lỗi của họ mình nhiều hơn ở **cả ba** mô hình sinh mã, đúng chiều phần (a) dự đoán.

## Vì sao có giá trị

- Đây là kết quả **phủ định có chứng minh**: nó không nói judge "kém" mà chỉ ra *giới hạn cấu trúc* mà không kỹ thuật prompt nào vượt qua được. Kết quả kiểu này hiếm và có sức thuyết phục cao.
- Trả lời trực tiếp câu hỏi thời sự: "có nên dùng LLM để review mã do LLM viết không?". Câu trả lời của bài có điều kiện, có định lượng, và có thực nghiệm đi kèm.
- Nhóm không dừng ở lý thuyết mà tự xây bộ dữ liệu lỗi thật để kiểm định, thể hiện tinh thần thực nghiệm nghiêm túc.
