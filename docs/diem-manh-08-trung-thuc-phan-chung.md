# Điểm mạnh 8: Trung thực khoa học và tinh thần phản chứng

## Điểm mạnh

Nhóm theo **chủ nghĩa phản chứng của Karl Popper**: một giả thuyết không bao giờ được chứng minh là đúng, chỉ có thể bị bác bỏ, và giá trị của nó nằm ở chỗ đã vượt qua các phép thử nghiêm ngặt. Điểm đáng khen là triết lý này **được thực hành thật**, không chỉ được tuyên bố.

## Bằng chứng trong bài và repo

- Mỗi RQ có một **dự đoán có thể bị bác bỏ** được ghi trước (`docs/rq-dong-gop.md`). Ví dụ RQ1: nếu một baseline thắng ở bất kỳ mẫu tái dựng nào thì dự đoán sai.
- Mười thí nghiệm kiểm chứng **E0–E9** ghi dự đoán **trước khi chạy** (`Code/results/`). Hai dự đoán bị **bác bỏ** (E1, E5) và vẫn được báo cáo đầy đủ.
- Bài **tự nói ra những chỗ mình thua**:
  - Câu trả lời RQ1 và RQ3 là "Partly", không phải "Yes".
  - Khoảng cách với baseline mạnh nhất không có ý nghĩa thống kê ($p_{adj} = 0{,}13$), và lợi thế có ý nghĩa biến mất khi bỏ docstring.
  - Expert phân rã có giá trị Shapley bằng 0.
  - Kênh cấu trúc mù trên họ backdoor held-out (0/64), và một truy vấn tĩnh kiểu CodeQL/Semgrep bằng hoặc hơn nó.
- Các con số bất lợi xuất hiện **ngay trong tóm tắt**, không bị giấu vào phụ lục.
- Lịch sử phản biện (`docs/review-sua-bai.md`) ghi lại nhận định quan trọng: "điểm cao trên số minh họa không có giá trị", và điểm chỉ thật sự tăng khi khẳng định được thu hẹp đúng bằng phạm vi số đo hỗ trợ.

## Vì sao có giá trị

- Rất ít bài báo dám báo cáo kết quả bất lợi của chính mình rõ như vậy. Một phản biện độc lập đã gọi cách báo cáo này là "exemplary and rare" và cho điểm tái lập 8/10.
- Người đọc có thể **tin các khẳng định còn lại**, vì biết rằng tác giả đã chủ động tìm cách bác bỏ chúng.
- Đáp ứng xuất sắc yêu cầu của môn học: "Làm rõ triết lý khoa học mà nhóm đã áp dụng", vì triết lý hiện diện trong cách thiết kế từng thí nghiệm.
