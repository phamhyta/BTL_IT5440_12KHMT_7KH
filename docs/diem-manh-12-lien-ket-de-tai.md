# Điểm mạnh 12: Gắn chặt với ba bài báo được giao và nội dung môn học

## Điểm mạnh

Đề tài 7 (Chương 15: *Phân tích chương trình cho mã nguồn do AI sinh ra*) giao ba bài báo đầu vào. SpecMirror không chỉ tóm tắt ba bài này mà **rút ra khoảng trống từ chúng** và xây phương pháp để lấp khoảng trống đó. Đồng thời bài vận dụng đúng các kỹ thuật cốt lõi của môn học.

## Bằng chứng

**Liên kết với ba bài được giao:**

| Bài | Nội dung | SpecMirror dùng vào đâu |
|---|---|---|
| P1 – *What Breaks When LLMs Code?* | Sự cố an toàn của agent viết mã: vi phạm ràng buộc, vượt quyền, lừa dối | Động cơ của bài; RQ3 (backdoor, bình luận đánh lừa) |
| P2 – *From Natural Language to Verified C* | Sinh mã C kèm hợp đồng ACSL được kiểm chứng | Hướng phát triển: xuất mệnh đề đã có căn cứ thành hợp đồng ACSL/JML để bộ kiểm chứng suy diễn xử lý |
| P3 – *Are LLM-Generated Formal Specs Faithful?* | Đặc tả do LLM viết qua được kiểm chứng trên mã sai vì bị "dẫn dắt bởi cài đặt" | Giới hạn L3 của bài; lý do cần nhân chứng độc lập với mã (sinh lại) |

Bốn khoảng trống G1–G4 rút ra từ ba bài, và mỗi RQ đều truy được về một khoảng trống (`docs/rq-dong-gop.md`).

**Vận dụng nội dung môn học** (báo cáo đầy đủ, mục 3.1):
- *Phân tích động*: thực thi test chấp nhận trong sandbox, kiểm thử thuộc tính.
- *Phân tích tĩnh*: đồ thị thuộc tính mã (CPG) rút gọn gồm cạnh chứa, import, gọi hàm; truy vấn khả năng tới được.
- *Differential testing*: so sánh mã gốc với các bản sinh lại từ mô hình độc lập.
- *Phân tích lai*: kết hợp các kênh qua quorum và cổng tương tác.

## Vì sao có giá trị

- Cho thấy nhóm **thực sự đọc hiểu và phản biện** tài liệu được giao, không chỉ tóm tắt.
- Đóng góp nằm đúng trong phạm vi môn học: các kỹ thuật phân tích chương trình kinh điển được đặt vào bài toán mới (mã do AI sinh), với kết quả đo được.
- Hướng phát triển (nối với ACSL của P2, chống đặc tả bị dẫn dắt của P3) cho thấy nhóm có tầm nhìn tiếp nối nghiên cứu sau môn học.
