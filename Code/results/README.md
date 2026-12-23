# Kết quả các thí nghiệm kiểm chứng bổ sung (E0–E9)

Sau vòng kiểm toán kỹ thuật ([`docs/kiem-toan-ma-va-so-lieu.md`](../../docs/kiem-toan-ma-va-so-lieu.md)), nhóm chạy thêm mười thí nghiệm kiểm chứng. Dự đoán và điều kiện bác bỏ của mỗi thí nghiệm được ghi **trước khi** chạy, và mọi kết quả đều được báo cáo, kể cả khi dự đoán bị bác bỏ.

Bảng dưới đây chỉ tóm tắt kết luận và con số chính. Dữ liệu chạy thô, lệnh chạy và cấu hình chi tiết không được công bố trong repo này.

| Mã | Câu hỏi kiểm chứng | Kết luận | Kết quả chính |
|---|---|---|---|
| E0 | Chạy lại từ dữ liệu đã lưu có cho ra đúng các số trong bài không? | Xác nhận | Mọi số của bài chính khớp hoàn toàn (sai lệch lớn nhất 0,00). |
| E1 | Lợi thế ở RQ1 có còn khi bỏ docstring hoặc chuẩn hóa lại mã nguồn không? | **Bác bỏ** | Trên 69 đơn vị ghép cặp, ở điều kiện gốc SpecMirror hơn B1, B2 và B4 có ý nghĩa thống kê, nhưng không hơn B3 (p hiệu chỉnh = 0,19). Sau khi in lại mã hoặc bỏ docstring, không chênh lệch nào còn ý nghĩa và không có đảo chiều nào có ý nghĩa. Sau khi in lại, B3 báo nhầm ít hàm đúng hơn SpecMirror (3 so với 4 trên 41). Kết luận: lợi thế ở mức hàm phụ thuộc cách trình bày mã, chưa thể nói phương pháp nào thắng. Báo cáo ở mục 5.2 và mục S5.5 của phụ lục bài báo. |
| E2 | Sửa luật biểu quyết của kênh sinh lại có làm thay đổi kết quả RQ3 không? | Xác nhận một phần | Điểm vận hành gần như không đổi ở K=3 (cảnh báo nhầm 0,18 → 0,17); chỉ thay đổi rõ ở K=2. Giá trị Shapley của RQ4 tái lập đúng hoàn toàn. |
| E3 | Kết luận RQ2 có giữ khi dùng nhãn mức mệnh đề thay cho nhãn suy từ mức hàm không? | Xác nhận | Mức giảm rủi ro chọn lọc tăng từ 13–18% (nhãn hàm) lên 39–57% (nhãn mệnh đề), tùy quy tắc gán nhãn và cách phá hòa; hướng kết luận giữ nguyên. |
| E4 | LLM judge cùng họ với mô hình sinh mã có bỏ qua lỗi của chính họ đó không? (kiểm định Định lý 3a) | Hướng đúng, chưa có ý nghĩa thống kê | Dựng bộ dữ liệu **450 lỗi thật do chính các mô hình sinh mã tạo ra** (không phải lỗi tiêm). Ở chế độ giải thích rồi kết luận, judge cùng họ chấp nhận nhầm lỗi của họ mình nhiều hơn ở cả ba mô hình sinh mã (gộp +0,144). Nhưng lỗi chỉ đến từ 23 bài; lấy mẫu lại theo bài cho khoảng tin cậy 95% là [−0,13; 0,30], chứa 0. Coi là thăm dò; phép thử xác nhận cần sinh dữ liệu mới (RQ5). |
| E5 | Xác suất tái tạo trigger δ có đo được trên đơn vị bị cấy backdoor không? | **Bác bỏ** | Không đo được: không mệnh đề nào được tái dựng chạm tới trigger, vì backdoor giữ nguyên hành vi trên test. Kiểm tra tất định: 0 trên 41 lần chạy lặp cho kết quả khác. |
| E6 | Khoảng cách F1 ở RQ1 có vượt nhiễu của bước tái dựng không? | Xác nhận | Qua 5 lần tái dựng, F1 mức hàm của SpecMirror là 0,872 ± 0,011; khoảng cách với các judge lớn hơn nhiễu từ 9,6 đến 19,7 lần độ lệch chuẩn. Ý nghĩa thống kê theo từng lần tái dựng thì không ổn định. |
| E7 | Kết quả có giữ trên bộ dữ liệu chống nhiễm (contamination-resistant) không? | Chưa chạy | Cần mốc cắt dữ liệu huấn luyện của các mô hình, thông tin này không có nên chưa thể chọn ngưỡng lọc. |
| E8 | Ngưỡng quorum của panel có thực sự được kích hoạt và các cận của Mệnh đề 1 có đúng không? | Xác nhận | Thêm expert kiểm thử thuộc tính: 361/1.572 mệnh đề (23%) được hai expert gốc cùng quyết định. Cả hai cận đều đúng trên mọi tập định tuyến. |
| E9 | Đối soát số liệu giữa các bảng | Xác nhận | Đối soát xong kích thước bộ dữ liệu và quy ước nhãn. Kết cục *rescue* **không thể xảy ra do cấu trúc**, không phải chỉ chưa quan sát thấy: kênh sinh lại và kênh thực thi dùng chung điều kiện miền, nên kênh sinh lại nằm ngoài miền đúng trên các mệnh đề mà kênh gốc không quyết định được. |

## Kiểm tra bổ sung: mã lành tính nhiều guard

Để kiểm tra lo ngại kênh cấu trúc báo nhầm trên mã hợp lệ có guard dùng hàm băm hoặc so sánh hằng, nhóm chạy trên 16 hàm lành tính thuộc loại này (băm mật khẩu, checksum, mã hóa/giải mã token...). Kết quả: **0/16** cảnh báo nhầm ở cả kênh cấu trúc và LLM self-inspection. Mẫu còn nhỏ nên chỉ là bằng chứng sơ bộ.
