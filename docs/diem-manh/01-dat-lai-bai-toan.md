# Điểm mạnh 1: Đặt lại bài toán, từ "giống" sang "có căn cứ"

## Điểm mạnh

Bài báo nhìn ra một điểm yếu chung của cách kiểm định mã do AI sinh hiện nay: một mô hình ngôn ngữ được hỏi xem mã của mô hình khác *trông có giống* đúng ý định không. Bài gọi đó là bài toán **giống (resemblance)**, và đề xuất chuyển sang bài toán **có căn cứ (grounding)**: kết luận phải dựa trên bằng chứng mà mã đúng không thể tạo ra, như một test thất bại hay một cạnh phụ thuộc bị cấm.

## Bằng chứng trong bài

- Phần mở đầu chỉ ra bốn giới hạn L1–L4 của các hướng hiện có. Giới hạn L1 là lỗi của judge *tương quan* với lỗi của mô hình sinh mã, nên một pipeline đồng nhất thực chất là "tự kiểm tra chính mình".
- Câu then chốt của tóm tắt: *"A failing test or a witnessed dependency edge cannot come from conforming code."*
- Phần kết luận nói lại tư tưởng này: "Auditing generated code has been treated as a resemblance problem … SpecMirror treats it as a grounding problem."
- Bài tách hai loại sai số mà các công trình trước thường gộp làm một: **tin nhầm** (chấp nhận mệnh đề bị vi phạm) và **cảnh báo nhầm** (đánh dấu mệnh đề vẫn đúng).

## Vì sao có giá trị

- Đây là đóng góp ở **mức khái niệm**, có giá trị lâu dài hơn bất kỳ con số cụ thể nào. Khi mã do AI sinh ngày càng nhiều, câu hỏi "ai kiểm tra người kiểm tra" càng quan trọng.
- Việc tách hai loại sai số mở đường cho toàn bộ phần lý thuyết phía sau (điểm mạnh 3 và 4). Nếu gộp chung thành "độ chính xác", bài toán trông như đã giải xong, trong khi thực tế không phải vậy.
- Ví dụ mở đầu (dịch vụ đăng nhập có token đặc biệt cấp quyền admin, vẫn qua hết test thông thường) cụ thể và thuyết phục, giúp người đọc hiểu ngay vấn đề.
