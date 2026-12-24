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
| Viết bài, báo cáo, slide, tài liệu trong repo | Soạn thảo và chỉnh sửa, gồm cả phần lớn nội dung của các đợt sửa 07–24/12, kế hoạch, bảng giải trình, nhật ký, ghi chú thuyết trình và file này | Đối chiếu số với log |
| Commit | Tạo commit cho phần việc AI thực hiện | |

**Ai đã kiểm phần nào do AI viết**

Bảng này chỉ ghi việc kiểm đã làm thật. Cột cuối ghi theo lời người kiểm báo; ô để trống nghĩa là ngoài phép kiểm bằng máy, chưa có người kiểm.

| Phần do AI viết | Kiểm bằng máy, đã chạy | Người kiểm, ngày, cách kiểm |
|---|---|---|
| Số liệu trong bài, báo cáo, README, slide | `verify_claims --hashes` tính lại 22 nhóm số từ log và so với số ghi trong bài | Nhóm trưởng và các thành viên, mỗi người kiểm phần của mình theo [bảng phân công](CONTRIBUTIONS.md). Nhóm trưởng báo ngày 24/12/2026: đều ổn |
| Bảng sinh từ log | `emit_all --check` dựng lại từng bảng và so số với bảng trong bài | Như dòng trên |
| Mã nguồn và test | Toàn bộ test, trên macOS và trên Linux (kết quả ở [Code/INSTALL.md](Code/INSTALL.md)) | Như dòng trên |
| Mệnh đề và chứng minh | Hai phản ví dụ của định luật hạt và ngưỡng của mục S2.5 có test | Như dòng trên |
| Phần diễn giải của bản nộp 20/12 | | Trần Xuân Hương đọc lại trước khi nộp ngày 20/12 |
| Câu chữ của đợt sửa 23–24/12 | | Nhóm trưởng và các thành viên, mỗi người đọc lại phần của mình trong bài, phụ lục, báo cáo và slide. Nhóm trưởng báo ngày 23/12/2026: đều ổn |
| Các chỗ sửa trên slide đêm 23/12, sau lượt đọc lại ở dòng trên (năm chỗ nhỏ; slide 14 xếp lại, có ảnh kết quả chạy), và [ghi chú thuyết trình](Presentation/ghi-chu-thuyet-trinh.md) | `verify_claims` tính lại 22 nhóm số, 0 chỗ lệch; hai lệnh ở slide 14 chạy được, ảnh trên slide dựng từ đúng văn bản hai lệnh in ra. Việc đối chiếu số trên slide và trong ghi chú với bài do trợ lý AI làm | Nhóm trưởng và các bạn trình bày đã đọc lại slide và ghi chú phần mình. Nhóm trưởng báo ngày 24/12/2026: đều ổn |
| Nhãn mệnh đề | `verify_witnesses` chạy lại nhân chứng của các nhãn "violated" trên mã lỗi và lời giải chuẩn (23/12). Luật hẹp: 79/87 nhãn xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy. Luật rộng: 97/112, 0 và 15. Phép kiểm chỉ xét phần chạy, không xét việc chỗ lệch có thuộc mệnh đề hay không | Nguyễn Thành Đạt đọc lại kết quả chạy lại nhân chứng; nhóm trưởng báo ngày 23/12/2026. Chưa có người gán độc lập |
| Bảng nhỏ kiểm lại từ log, theo đề nghị đếm tay của thầy: số hàm đúng bị báo nhầm của SpecMirror và B3, trên mã gốc và mã in lại (Bảng 5 của bài) | Phiếu được tạo từ log bằng một script riêng, không dùng mã của SpecMirror. Trợ lý AI chép hai phiếu vào một bảng tính và viết công thức đếm; bảng tính ra 7 và 4 hàm (SpecMirror), 16 và 3 hàm (B3), trùng số trong bài | Trần Xuân Hương, 23/12/2026: kiểm công thức và bảng tính, đối chiếu lại một số trường hợp; thấy đều đúng. Nhóm trưởng báo ngày 24/12/2026: đã đếm lại, ra 7 và 4 hàm (SpecMirror), 16 và 3 hàm (B3), trùng với bài |

**Giới hạn cần biết**

- Script và phần lớn diễn giải cùng do một trợ lý soạn, nên có thể sai cùng chiều. Đây cũng là vấn đề bài báo nghiên cứu.
- Số trong bài lấy từ log thực nghiệm, không do AI ước lượng. Số nào là ước tính hoặc ngoại suy đều ghi rõ.
- Nhật ký làm việc với AI: [`docs/nhat-ky.md`](docs/nhat-ky.md). Quy trình: Phụ lục C của báo cáo.
