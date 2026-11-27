# Điểm mạnh 11: Quy tắc thực hành rút ra cho kỹ sư

## Điểm mạnh

Bài không dừng ở "phương pháp của chúng tôi tốt hơn" mà trả lời câu hỏi hữu ích hơn: **khi nào** nên dùng LLM judge và **khi nào** cần kiểm định có căn cứ. Phần Discussion tổng hợp bốn RQ thành một **phân loại có tính dự đoán** mà kỹ sư có thể áp dụng *trước khi* chọn công cụ.

## Bằng chứng trong bài

Hai thuộc tính của tính chất cần kiểm tra quyết định lựa chọn (bảng `tab_domain`):

1. **Có quyết định được bằng cách đọc không?**
   - Tính chất *cục bộ*, quen thuộc (một mệnh đề có thỏa không): LLM đọc tốt, judge cạnh tranh được.
   - Tính chất *phi cục bộ* (có đường nào bỏ qua tầng repository không): cần duyệt toàn cục, judge không làm tin cậy được khi mã lớn.
   - Tính chất *định nghĩa bằng sự vắng mặt* (backdoor không ai yêu cầu): không thể quyết định bằng cách đọc văn bản mà kẻ tấn công kiểm soát.
2. **Có gộp kết luận không?** Ngay cả tính chất đọc được, khi gộp qua khoảng 5 mệnh đề mỗi hàm, bộ kiểm tra *chính xác* sẽ thắng, vì cảnh báo nhầm khuếch đại theo $1-(1-f)^k$.

Quy tắc ngắn gọn của bài: *dùng LLM judge cho kiểm tra cục bộ, một lần, quen thuộc; dùng kiểm định có căn cứ khi tính chất là phi cục bộ, được gộp, hoặc được định nghĩa bằng sự vắng mặt khỏi ý định.*

## Vì sao có giá trị

- Biến kết quả nghiên cứu thành **hướng dẫn hành động** cho người làm phần mềm, đúng tinh thần "có thể triển khai thực tế" của môn học.
- Quy tắc **có thể bị kiểm chứng sai**: nó đưa ra dự đoán cụ thể cho các loại tính chất chưa được thử, phù hợp với triết lý phản chứng của nhóm.
- Cách trình bày cân bằng: bài thừa nhận LLM judge vẫn có chỗ đứng, không phủ nhận hoàn toàn hướng tiếp cận khác.
