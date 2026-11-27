# Điểm mạnh 10: Kết quả giải thích được, chi phí thấp, dùng được ngay

## Điểm mạnh

Mỗi kết luận của SpecMirror đi kèm **bằng chứng có thể chạy lại**: một test thất bại, một cạnh phụ thuộc bị cấm, hay một input kích hoạt backdoor kèm vị trí trong mã. Người review không phải "tin" công cụ mà có thể **tự kiểm tra**. Đồng thời công cụ rất rẻ để chạy.

## Bằng chứng trong bài

- Mỗi kết luận được xuất theo một **schema** gồm: mệnh đề, vị trí neo trong mã, loại kiểm tra, bằng chứng, kết luận và độ tin cậy. Schema này biến việc kiểm định thành một **giao thức chạy lại được** mà bên thứ ba có thể lặp lại.
- Ba **case study** minh họa mỗi kênh ở một tầng và một loại mối đe dọa, và forward checker bỏ sót cả ba:
  - endpoint phân trang sai ở trang cuối (test chấp nhận thất bại),
  - dịch vụ có đường tắt `handler → db` (cạnh bị cấm được chứng kiến), dù tài liệu thiết kế nói là tuân thủ,
  - backdoor đăng nhập qua mọi kiểm tra gốc nhưng không bản sinh lại nào tái tạo, nên bị gắn cờ bất thường.
- **Chi phí**: các phép kiểm tra gốc dùng **0 lời gọi LLM**. Một mệnh đề hành vi chạy test trong sandbox mất khoảng 0,08 giây; một mệnh đề kiến trúc là phép duyệt đồ thị dưới 1 mili giây. Chi phí mô hình chỉ là một lời gọi tái dựng mỗi đơn vị (chia đều cho các mệnh đề), cộng K = 3 lần sinh lại cho kiểm tra an ninh; một LLM judge thì tốn một lời gọi cho mỗi mệnh đề.
- Không cần huấn luyện, không cần mô hình frontier: các mô hình sinh lại chỉ là mô hình mở 7–8B.

## Vì sao có giá trị

- **Giải thích được** là điều kiện bắt buộc để công cụ kiểm định được chấp nhận trong quy trình review thật. Một cảnh báo không có bằng chứng sẽ bị bỏ qua.
- **Chi phí thấp** giúp công cụ dễ tích hợp vào CI/CD. Toàn bộ nghiên cứu chỉ tốn chi phí API rất nhỏ.
- Khả năng chạy lại phù hợp với yêu cầu trách nhiệm giải trình khi dùng AI: mọi quyết định đều truy vết được.
