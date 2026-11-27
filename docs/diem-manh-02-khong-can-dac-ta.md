# Điểm mạnh 2: Kiểm định không cần đặc tả viết sẵn

## Điểm mạnh

Phần lớn các công cụ kiểm tra tính phù hợp đều giả định có sẵn một đặc tả: yêu cầu, quy tắc kiến trúc hay test chấp nhận. Trong thực tế, ý định đằng sau một thay đổi do AI sinh **hiếm khi được lưu lại**. SpecMirror đảo ngược quy trình: **tái dựng ý định từ chính mã nguồn**, gồm prompt ngầm định và các mệnh đề sản phẩm, kiến trúc, hành vi. Sau đó mỗi mệnh đề được định tuyến tới một **hỗn hợp các expert đúng đắn (mixture of sound experts)**.

## Bằng chứng trong bài

- Mỗi expert **chính xác khi bác bỏ và im lặng ngoài miền** của mình: thực thi trong sandbox, bất biến đồ thị, phân rã mệnh đề.
- Cách gộp kết luận có nguyên tắc: các bác bỏ gộp bằng **phép hợp** (vì mỗi bác bỏ đều đúng đắn), các chấp nhận phải vượt một **quorum có trọng số**.
- Một **cổng tương tác** quyết định năm kết cục (trust, violation, anomaly, rescue, abstain), có so sánh với các bản sinh lại từ những mô hình độc lập.
- Nếu có prompt hoặc đặc tả viết sẵn, chúng trở thành **một nhân chứng được trọng tài**, chứ không được tin vô điều kiện. Điều này giải quyết giới hạn L4 (đặc tả bị lỗi thời).

## Vì sao có giá trị

- Phù hợp với thực tế doanh nghiệp: phần lớn codebase không có đặc tả hình thức, và mã do AI sinh càng ít có hơn.
- Thiết kế "đúng khi bác bỏ, im lặng khi không chắc" là lựa chọn kỹ thuật tinh tế. Công cụ **biết khi nào nên từ chối kết luận** thay vì đoán (RQ2 cho thấy từ chối đúng chỗ giảm rủi ro 13–18% theo nhãn mức hàm và 39–57% theo nhãn mức mệnh đề).
- Kiến trúc mở: thêm expert mới (ví dụ expert kiểm thử thuộc tính ở phụ lục) không phá vỡ các bảo đảm đã chứng minh.
