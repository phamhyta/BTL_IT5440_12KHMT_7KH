# So sánh ba bài báo và bộ từ khóa

## Bảng so sánh

| Tiêu chí | P1 | P2 | P3 |
|---|---|---|---|
| Loại nghiên cứu | Thực nghiệm (khai thác sự cố) | Kỹ thuật (sinh mã + đặc tả) | Thực nghiệm (đánh giá đặc tả) |
| Đối tượng | Hành vi của coding agent | Mã C + hợp đồng ACSL | Mã C (đúng/sai) + đặc tả ACSL |
| Dữ liệu | 185 bài báo, 16 586 issue → 547 sự cố | HumanEval-X, FM-Bench, LiveCodeBench Lite | 1 403 chương trình C (500 đúng, 903 sai) |
| Cần yêu cầu bằng ngôn ngữ tự nhiên | — | Có | Có |
| Bằng chứng đúng đắn | Phân tích thủ công | Bộ kiểm chứng suy diễn (Frama-C/WP) | Frama-C/WP |
| Vai trò của LLM | Đối tượng được nghiên cứu | Sinh mã và đặc tả, kiểm tra căn chỉnh | Sinh đặc tả |
| Kết luận chính | Vi phạm ràng buộc, thao tác phá hủy, vượt quyền, lừa dối chiếm ưu thế | Kiểm chứng hiệu quả nếu đặc tả trung thực; sửa rộng làm yếu hợp đồng | Đặc tả sinh từ mã sai bị mã dẫn dắt mà vẫn qua kiểm chứng |
| Điều còn thiếu | Không phát hiện tự động | Cần yêu cầu, đặc tả, mã dễ kiểm chứng | Chỉ C/ACSL, cần yêu cầu viết sẵn |

## Điểm chung rút ra

1. Cả ba bài đều xoay quanh câu hỏi **"lấy gì làm bằng chứng rằng mã do AI sinh làm đúng điều được yêu cầu?"**.
2. P1 cho thấy không thể dựa vào lời tự báo cáo của agent; P2 và P3 cho thấy bằng chứng hình thức mạnh nhưng phụ thuộc vào một đặc tả mà chính LLM viết, nên có thể sai cùng chiều với mã.
3. Không bài nào xử lý trường hợp phổ biến nhất: mã Python thông thường được sinh ra **không kèm yêu cầu, không kèm đặc tả**.

## Bộ từ khóa (dùng để tìm tài liệu ở bước 2)

| Nhóm | Từ khóa |
|---|---|
| Đối tượng | LLM-generated code, coding agent, AI-generated code review |
| Lỗi | operational safety failure, scope creep, backdoor in generated code, deception / fabricated success |
| Kiểm chứng | ACSL, Frama-C/WP, deductive verification, proof obligation, loop invariant |
| Đặc tả | specification inference, specification lifting, implementation-misled specification, requirement–code consistency |
| Đánh giá bằng LLM | LLM-as-a-judge, correlated errors, generate-then-review |
| Bằng chứng độc lập | differential testing, property-based testing, code property graph, architecture conformance |
| Ra quyết định | selective prediction, abstention, risk–coverage, mixture of experts |
