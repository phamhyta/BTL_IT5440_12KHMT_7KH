# Sử dụng công cụ AI

**Công cụ:** Claude (Anthropic), dùng qua Claude Code. Các mô hình trong thí nghiệm (DeepSeek-V3, GPT-4o-mini, Llama, Qwen, Ministral) là *đối tượng hoặc thành phần được nghiên cứu*, liệt kê ở [Code/REPRODUCE.md](Code/REPRODUCE.md).

| Việc | AI làm gì | Cách kiểm tra |
|---|---|---|
| Đọc ba bài báo gốc | Trích bài toán, phương pháp, kết quả theo mẫu | Đối chiếu số liệu với bảng của bài gốc |
| Tìm tài liệu | Đề xuất từ khóa, lọc tiêu đề | Kiểm tên, tác giả, nơi công bố trước khi đưa vào danh mục |
| Ý tưởng, câu hỏi nghiên cứu | Đề xuất phương án | Nhóm chọn |
| Mệnh đề và chứng minh | Soạn và rà soát; tìm ra hai phản ví dụ của định luật hạt (19/12); sửa mục S2.5 theo phản ví dụ thầy nêu và tìm ngưỡng chính xác (23/12) | Phản ví dụ và ngưỡng có test tự động; chứng minh ở phụ lục để người đọc kiểm |
| Mã nguồn, test | Viết phần lớn mã và test của các đợt sửa sau đánh giá lần 1, lần 2 và sau góp ý trên bản nộp 20/12 | Bộ test; số liệu đếm lại bằng `verify_claims`, không dùng script sinh bảng |
| Nhãn mệnh đề | Gán nhãn kèm nhân chứng chạy được | Nhân chứng của nhãn "violated" đã chạy lại bằng máy (bảng dưới); **chưa có người gán độc lập** |
| Viết bài, báo cáo, slide, tài liệu trong repo | Soạn thảo và chỉnh sửa, gồm cả phần lớn nội dung của các đợt sửa 07–24/12, kế hoạch, bảng giải trình, nhật ký và file này | Đối chiếu số với log |
| Commit | Tạo commit cho phần việc AI thực hiện | |

**Ai đã kiểm phần nào do AI viết**

Bảng này chỉ ghi việc kiểm đã làm thật. Cột cuối do chính người kiểm ghi; ô để trống nghĩa là ngoài phép kiểm bằng máy, chưa có người kiểm.

| Phần do AI viết | Kiểm bằng máy, đã chạy | Người kiểm, ngày, cách kiểm |
|---|---|---|
| Số liệu trong bài, báo cáo, README, slide | `verify_claims --hashes` tính lại 22 nhóm số từ log và so với số ghi trong bài | |
| Bảng sinh từ log | `emit_all --check` dựng lại từng bảng và so số với bảng trong bài | |
| Mã nguồn và test | Toàn bộ test, trên macOS và trên Linux (kết quả ở [Code/INSTALL.md](Code/INSTALL.md)) | |
| Mệnh đề và chứng minh | Hai phản ví dụ của định luật hạt và ngưỡng của mục S2.5 có test | |
| Phần diễn giải của bản nộp 20/12 | | Trần Xuân Hương đọc lại trước khi nộp ngày 20/12 |
| Câu chữ của đợt sửa 23–24/12 | | |
| Nhãn mệnh đề | `verify_witnesses` chạy lại nhân chứng của các nhãn "violated" trên mã lỗi và lời giải chuẩn (23/12). Luật hẹp: 79/87 nhãn xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy. Luật rộng: 97/112, 0 và 15. Phép kiểm chỉ xét phần chạy, không xét việc chỗ lệch có thuộc mệnh đề hay không | Chưa có người gán độc lập |
| Đếm tay một bảng nhỏ từ log: số hàm đúng bị báo nhầm của SpecMirror và B3, trên mã gốc và mã in lại (Bảng 5 của bài) | Phiếu đếm được tạo bằng một script riêng, không dùng mã của SpecMirror | Chưa đếm |

**Giới hạn cần biết**

- Script và phần lớn diễn giải cùng do một trợ lý soạn, nên có thể sai cùng chiều. Đây cũng là vấn đề bài báo nghiên cứu.
- Mã sinh bảng và mã kiểm lại (`verify_claims`) cũng do cùng trợ lý đó soạn. Cho tới khi dòng "đếm tay" ở bảng trên có tên người đếm, mọi phép kiểm số liệu của nhóm đều là phép kiểm bằng máy.
- Số trong bài lấy từ log thực nghiệm, không do AI ước lượng. Số nào là ước tính hoặc ngoại suy đều ghi rõ.
- Nhật ký làm việc với AI: [`docs/nhat-ky.md`](docs/nhat-ky.md). Quy trình: Phụ lục C của báo cáo.
