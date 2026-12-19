# Sử dụng công cụ AI

**Công cụ:** Claude (Anthropic), dùng qua Claude Code. Các mô hình trong thí nghiệm (DeepSeek-V3, GPT-4o-mini, Llama, Qwen, Ministral) là *đối tượng hoặc thành phần được nghiên cứu*, liệt kê ở [Code/REPRODUCE.md](Code/REPRODUCE.md).

| Việc | AI làm gì | Cách kiểm tra |
|---|---|---|
| Đọc ba bài báo gốc | Trích bài toán, phương pháp, kết quả theo mẫu | Đối chiếu số liệu với bảng của bài gốc |
| Tìm tài liệu | Đề xuất từ khóa, lọc tiêu đề | Kiểm tên, tác giả, nơi công bố trước khi đưa vào danh mục |
| Ý tưởng, câu hỏi nghiên cứu | Đề xuất phương án | Nhóm chọn |
| Mệnh đề và chứng minh | Soạn và rà soát; tìm ra hai phản ví dụ của định luật hạt (19/12) | Phản ví dụ có test tự động; chứng minh ở phụ lục để người đọc kiểm |
| Mã nguồn, test | Viết phần lớn mã và test của đợt sửa sau đánh giá lần 1 và lần 2 | Bộ test; số liệu đếm lại bằng script độc lập với script sinh bảng |
| Nhãn mệnh đề | Gán nhãn kèm nhân chứng chạy được | Nhân chứng chạy lại được; **chưa có người gán độc lập** |
| Viết bài, báo cáo, slide, tài liệu trong repo | Soạn thảo và chỉnh sửa, gồm cả phần lớn nội dung của đợt sửa 07–19/12, bảng giải trình và file này | Đối chiếu số với log; phần diễn giải cần người đọc lại |
| Commit | Tạo commit cho phần việc AI thực hiện | |

**Giới hạn cần biết**

- Script và phần lớn diễn giải cùng do một trợ lý soạn, nên có thể sai cùng chiều. Đây cũng là vấn đề bài báo nghiên cứu.
- Số trong bài lấy từ log thực nghiệm, không do AI ước lượng. Số nào là ước tính hoặc ngoại suy đều ghi rõ.
- Nhật ký làm việc với AI: [`docs/nhat-ky.md`](docs/nhat-ky.md). Quy trình: Phụ lục C của báo cáo.
