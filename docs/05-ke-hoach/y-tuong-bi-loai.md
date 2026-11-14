# Ý tưởng và hướng đi bị loại trong quá trình làm

Ngoài các ý tưởng I1–I5 bị loại ở bước brainstorm (`docs/03-brainstorm`), trong lúc phát triển còn nhiều thiết kế và khẳng định bị loại hoặc bị hạ vai trò:

| Ý tưởng / khẳng định | Vì sao bị loại hoặc hạ vai trò |
|---|---|
| Bắt buộc có đặc tả PRD/ADR/BDD viết sẵn | Phần lớn mã không có; chuyển thành lớp phủ tùy chọn (G2) |
| Phạm vi "kiểm định mọi loại mã" | Thu về mã do LLM sinh để cơ chế sinh lại thật sự có vai trò |
| "Bảo đảm phi tương quan" | Phụ thuộc εΛ chưa đo, không bao được kênh bỏ sót; thành "tính chất", rồi thành cận có điều kiện |
| Lớp số liệu minh họa | Mâu thuẫn với số đo thật; xóa hoàn toàn |
| Tên "Mixture of Grounding Experts" | Không có cổng học được nên nói quá; đổi tên, rồi chốt "Mixture of Sound Experts" với nghĩa được định nghĩa lại |
| Kênh cấu trúc làm "bộ dò backdoor tổng quát" | Đồng thiết kế với bộ tiêm lỗi; 0/64 trên họ held-out; truy vấn tĩnh là đủ |
| Expert phân rã (PRD) trong panel hoạt động | Shapley đúng bằng 0 |
| Kết luận "đa dạng hơn số lượng" từ quét K | Sản phẩm của luật `>= k/2`; rút lại |
| Cận δ^K | Đại lượng sai; thay bằng đuôi nhị thức |
| Quan sát 1 / Định lý 1(a) dạng max | Sai; thay bằng cận hợp trên các tập tối thiểu |
| Gọi các kết quả là "Định lý" | Kết quả sơ cấp; đổi thành "Mệnh đề" |
| Khẳng định "điểm giao" F1 dạng đóng | Không hợp lệ; bỏ |
| "Sai lệch 0,003" của luật recall | Dựa trên m = 1 giả định; thay bằng 0,032 với m đo được |
| "Sinh lại chiếm 43% đóng góp" | Gộp nhầm kênh cấu trúc và bị bug định tuyến làm sai |
| Self-consistency là cải tiến chắc chắn | Hiệu ứng do mẫu nhỏ; biến mất khi đủ dữ liệu |
| Mục tiêu tin cậy ε ≤ 0,10 | Không có căn cứ; bỏ |
| RESCUE là kết quả đáng tin | Có thể "chứng nhận" cả khi phép kiểm tra bị lỗi; bỏ |
| Baseline ADR-RAG (B3 theo cách đánh số cũ) | Không cài; bỏ. Fidelity Probes (B4 cũ) thành biến thể ablation exec-only. Cách đánh số cuối: B1 LLM match, B2 generate-then-review, B3 Specine-lift, B4 Req-conformance |
| Biên RQ1 ở nhiệt độ 0 và khẳng định ý nghĩa thống kê theo cặp | Không bền (E1, E6); thay bằng trung bình 5 mẫu |
| Precision chứng thực "gần 1,0" | Ước lượng điểm khi đếm bằng 0; giá trị có khoảng tin cậy là 0,24 |
| Điểm k = 8, 12 trong quét grain | Không thể có (tối đa 7 mệnh đề/hàm); gộp vào sẽ làm sai kết quả bác bỏ |
