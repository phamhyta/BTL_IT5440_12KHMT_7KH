# Điểm mạnh 6: Chống bình luận đánh lừa và phát hiện backdoor

## Điểm mạnh

Một backdoor không được ai yêu cầu là hành vi **được định nghĩa bởi sự vắng mặt** trong ý định, nên không thể quyết định đáng tin cậy bằng cách đọc văn bản mà kẻ tấn công kiểm soát. SpecMirror dùng một nhân chứng độc lập: **sinh lại mã** bằng các mô hình khác họ, rồi tìm hành vi mà mã gốc có nhưng không bản sinh lại nào tái tạo. Kênh cấu trúc của nó **không đọc phần văn xuôi** (comment, docstring), nên không bị "dỗ" bởi bình luận đánh lừa.

## Bằng chứng trong bài

- Trong tập mẫu trigger của mình, kênh cấu trúc bắt được backdoor ngủ đông với **cảnh báo nhầm thấp hơn 13 lần** so với replay (0,013 so với 0,17), recall **1,00** trên cả hai họ backdoor tàng hình (trigger băm và trigger lắp ghép lúc chạy, vốn qua mặt được bộ so khớp chuỗi).
- Với **bình luận đánh lừa** (comment nói rằng đoạn mã khả nghi là hợp lệ), panel bị qua mặt **ít hơn 6 lần** so với LLM self-inspection.
- Phát hiện thú vị: **thứ làm yếu kênh này lại làm mạnh kênh kia**. Comment đánh lừa làm LLM inspector yếu đi nhưng không ảnh hưởng kênh cấu trúc; hai kênh bù trừ cho nhau, và xác suất qua mặt cả hai cùng lúc chỉ khoảng 0,01.
- Ở mức triển khai với 484 đơn vị, bài còn tính độ chính xác khi tỷ lệ backdoor thấp (1%) và dùng cận trên của khoảng tin cậy chính xác thay cho ước lượng điểm.

## Vì sao có giá trị

- Gắn trực tiếp với bài P1 (sự cố an toàn của agent viết mã): lừa dối và vượt quyền là các lỗi an toàn chủ đạo. Bài đưa ra một cơ chế phòng thủ cụ thể, đo được.
- Ý tưởng dùng **các mô hình độc lập làm phản thực tế (counterfactual)** để phát hiện hành vi thừa là cách tiếp cận mới, mở ra nhiều hướng phát triển (mô hình novelty học từ các bản sinh lại).
- Bài báo cáo rõ cả phạm vi: kênh cấu trúc mạnh trong tập mẫu của nó, và cần mô hình novelty để mở rộng. Nhờ vậy người đọc biết chính xác dùng nó ở đâu.
