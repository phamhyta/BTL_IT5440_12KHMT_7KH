# Bước 4 — Câu hỏi nghiên cứu, đóng góp, triết lý khoa học

## 4.1 Câu hỏi nghiên cứu

| RQ | Câu hỏi | Nguồn gốc | Dự đoán có thể bị bác bỏ |
|---|---|---|---|
| RQ1 | Khi mỗi mệnh đề tái dựng được phán quyết bằng cách chạy phép kiểm tra (test chấp nhận hoặc truy vấn đồ thị) thay vì hỏi LLM, có phát hiện hàm không phù hợp đáng tin cậy hơn các cách dựa trên LLM không, khi không có lời nhắc hay đặc tả? (Mệnh đề và test vẫn do LLM viết; chỉ phán quyết không do LLM đưa ra.) | G1, G2 (P3, P2) | F1 mức hàm của SpecMirror cao hơn cả bốn baseline LLM trong từng mẫu tái dựng; nếu một baseline thắng ở bất kỳ mẫu nào thì dự đoán sai |
| RQ2 | Từ chối kết luận với các mệnh đề không phép kiểm tra nào quyết định được có làm giảm rủi ro của các kết luận còn lại không? | G3 (P3) | Đường risk–coverage khi ưu tiên mệnh đề đã kiểm chứng nằm dưới đường không chọn lọc |
| RQ3 | Sinh lại mã bằng mô hình độc lập có bắt được backdoor mà forward checker bỏ sót không? | G4 (P1) | Recall trên backdoor tàng hình > 0 với tỷ lệ cảnh báo sai trong ngân sách |
| RQ4 | Mỗi expert đóng góp bao nhiêu vào chất lượng quyết định, có expert nào thừa không? | G1 (P1, P2) | Mọi expert có giá trị Shapley dương. Kết quả: mọi expert nhận được mệnh đề đều có đóng góp; expert phân rã không nhận mệnh đề nào trên bộ dữ liệu này (Shapley 0) |

## 4.2 Đóng góp khoa học

| # | Đóng góp | Loại |
|---|---|---|
| C1 | Tách hai loại sai số của một bộ kiểm tra (tin nhầm và cảnh báo nhầm) và chứng minh gộp lên mức hàm khuếch đại cảnh báo nhầm → ngân sách cảnh báo cho mỗi mệnh đề | Lý thuyết |
| C2 | Chứng minh một LLM judge có sai số tương quan với mô hình sinh mã không thể đạt mục tiêu tin cậy trong ngân sách đó chỉ bằng cách đổi lời nhắc | Lý thuyết |
| C3 | Công cụ SpecMirror: tái dựng ý định, định tuyến mệnh đề tới expert đúng đắn, cổng tương tác, mọi kết luận chạy lại được | Công cụ |
| C4 | Đánh giá trên HumanEval+, MBPP+ có lỗi tiêm, kiến trúc tổng hợp và ba kho mã thật, so với bốn baseline dựa trên LLM; bộ dữ liệu SpecDrift-Bench | Thực nghiệm |

## 4.3 Triết lý khoa học: chủ nghĩa phản chứng (Popper)

1. **Chỉ tin bằng chứng bác bỏ.** Không cố chứng minh mã đúng; tìm bằng chứng mã sai mà không thể đến từ mã đúng (test thất bại, cạnh bị cấm).
2. **Bằng chứng phải độc lập với đối tượng được kiểm tra.** Không giao quyền quyết định cho mô hình có cùng "thế giới quan" với mô hình sinh mã (bài học từ P2, P3).
3. **Nêu dự đoán trước, kiểm chứng sau.** Tách phần thăm dò và phần kiểm chứng: ngân sách cảnh báo được suy ra *sau* các vòng thăm dò đầu tiên (V4–V7, dùng k̄ = 4,9 đo được); từ đó, dự đoán và điều kiện bác bỏ của mỗi đợt kiểm chứng sau (T1–T8, E0–E9: judge có đạt ngân sách không, grain law, thứ tự theo K) được ghi *trước khi* chạy đợt đó; các dự đoán được kiểm tra chứ không được khớp theo dữ liệu, và các dự đoán bị bác bỏ vẫn được báo cáo.
4. **Mọi kết luận phải chạy lại được** và báo cáo trung thực cả chỗ phương pháp thua.
