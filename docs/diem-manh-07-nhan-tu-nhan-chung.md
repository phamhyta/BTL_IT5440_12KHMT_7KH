# Điểm mạnh 7: Sửa lỗi đo lường bằng nhãn dựng từ nhân chứng thực thi

## Điểm mạnh

Bài phát hiện một **lỗi đo lường âm thầm** mà cách đánh giá thông thường mắc phải: nhãn mức mệnh đề thường được *suy ra* từ kết quả test của cả hàm, nên **mọi mệnh đề của một hàm lỗi đều bị gán "vi phạm"**, kể cả những mệnh đề vẫn đúng. Cách gán nhãn này vô tình thưởng cho bộ kiểm tra cảnh báo bừa bãi. Nhóm dựng lại nhãn từ **nhân chứng thực thi**: chạy mã lỗi và lời giải chuẩn trên khoảng 900 input để thấy chính xác mã sai ở đâu.

## Bằng chứng trong bài

- 144 mệnh đề của 28 hàm lỗi được gán nhãn lại theo hai quy tắc: **narrow** (chỉ vi phạm khi bằng chứng phá đúng điều mệnh đề nói) và **broad** (vi phạm khi lỗi chạm tới mệnh đề).
- Bài **báo cáo cả hai quy tắc** chứ không chọn một quy tắc sau khi đã thấy kết quả, vì làm vậy là "quyết định bằng mệnh lệnh".
- Kết quả: lợi thế F1 của baseline mạnh nhất so với SpecMirror **giảm từ +0,20 xuống +0,02** (broad) và **đảo chiều** (narrow). Precision của các judge giảm khoảng một phần ba, còn của SpecMirror gần như không đổi.
- Ví dụ minh họa: hàm `is_prime` với guard `n < 1` thay vì `n < 2` chỉ sai trên 1/154 input, nhưng cả 5 mệnh đề đều bị gán "vi phạm" dù 3 mệnh đề vẫn đúng.

## Vì sao có giá trị

- Đây là đóng góp về **phương pháp luận đánh giá**, có ích cho cả lĩnh vực chứ không chỉ cho bài này: nhiều nghiên cứu dùng LLM judge có thể đang đánh giá quá cao judge vì cùng lỗi gán nhãn này.
- Thể hiện thái độ nghiên cứu đúng đắn: nghi ngờ chính thước đo của mình, rồi sửa thước đo trước khi kết luận.
- Ví dụ `is_prime` cụ thể, dễ hiểu, dễ dùng khi trình bày.
