# Giải trình tiếp thu nhận xét

**Căn cứ:** [đánh giá lần 1](Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror.docx) (07/12/2026), [đánh giá lần 2](Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror_Lan2.docx) (15/12/2026), thông báo cho các nhóm KH (không đưa lên repo công khai vì có nhận xét về các nhóm khác). **Cập nhật:** 19/12/2026.

**Trạng thái:** ✅ đã làm · ◐ làm một phần · ⏸ chưa làm, có lý do · ✖ không làm, có lý do.

## 1. Ba trọng tâm thầy giao cho nhóm 07KH

| Yêu cầu | Trạng thái | Nhóm đã làm | Xem ở |
|---|---|---|---|
| Rà giả thiết và tính đúng của các mệnh đề xác suất | ✅ | Phát hiện Mệnh đề 2 ngầm dùng **một tỷ lệ báo nhầm chung**. Đã ghi rõ giả thiết, thêm hai phản ví dụ khi giả thiết sai, và cận hợp đúng trong mọi trường hợp. Mệnh đề 1 và 3 không cần giả thiết này. Phương trình 7 được ghi rõ là lạc quan khi các mô hình sinh lại sai cùng nhau. Bảng S2 liệt kê giả thiết của từng kết quả | Bài 4.3, phụ lục S2; báo cáo chương 3, phụ lục A |
| Phân tích sai số không đồng nhất và phụ thuộc | ✅ | Trên MBPP+ (393 hàm sạch), tỷ lệ báo nhầm của cả bốn judge **tăng theo số mệnh đề** (p < 0,001), nên giả thiết tỷ lệ chung bị bác bỏ. Cận vẫn đúng ở cả 10 ô vì báo nhầm dồn cụm trong cùng hàm (p < 0,001). Đây là phân tích thăm dò | Bài 5.2, phụ lục bảng S12; báo cáo 5.2 |
| Hoàn thiện dữ liệu để tái lập | ◐ | Bộ kiểm chứng đếm lại 19 nhóm số từ log, tất cả khớp; mọi bảng dựng lại được đều khớp; benchmark 0.1 đã trở lại repo; có mã băm của log và nhãn. **Chưa có trong repo:** log và nhãn. Vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy. | [Evidence/](Evidence/), [Code/REPRODUCE.md](Code/REPRODUCE.md) |

## 2. Đánh giá lần 2

| Nhận xét | Trạng thái | Phản hồi |
|---|---|---|
| Tóm tắt mở bằng F1 của điều kiện mà Nguyên tắc 5 đã loại | ✅ | Tóm tắt, tổng kết RQ1 và kết luận nay mở bằng định luật hạt và kiểm tra phi cục bộ. F1 được nêu là câu hỏi còn mở |
| Mọi cửa sau có cùng hình dạng câu lệnh, kể cả họ held-out | ◐ | Nhóm viết lại quy tắc AST độc lập và xác nhận: độ chính xác cân bằng 0,91–0,95. Đã đưa vào phần hạn chế và thành phép kiểm `shape_check`. Benchmark 0.3 với hình dạng đa dạng chưa làm |
| Thêm truy vấn tĩnh rộng làm baseline thứ hai của RQ4 | ✅ | `shape_check.flag`, đã ghi vào nhật ký thay đổi của bản đăng ký trước |
| Thêm điều kiện tương đương cho RQ1 (±5 điểm) | ✅ | Đã ghi vào bản đăng ký trước, trước khi chạy đợt hai |
| Bài và slide nói khác nhau về B3 khi in lại mã | ✅ | Thống nhất: B3 cao hơn, chưa có ý nghĩa thống kê |
| Dòng R1 của kế hoạch nói đánh giá lần 1 bỏ sót lỗi vị trí docstring | ✅ | Đã sửa: đánh giá lần 1 có nêu lỗi này |
| `tab_decouple` dựa trên log không có | ✅ | Thay bằng số tính từ log hiện có, theo đúng luật abstain của bài. Kết luận không đổi |
| DOI của Galápagos | ✅ | Đã đối chiếu Crossref và arXiv: 10.1145/3785363 đúng, là bản TOSEM của arXiv 2408.09536 |
| Chạy thử 50 đơn vị, rồi RQ1 và RQ2 trên 0.2 | ⏸ | Cần API. Mọi số trong bài vẫn là của 0.1 và bài ghi rõ điều này |
| Người thứ hai lọc lại 190 tiêu đề; nhãn người | ⏸ | Chưa đủ người. Bài ghi rõ nhãn có AI hỗ trợ và chưa có người kiểm |
| Tài liệu về bộ dữ liệu cửa sau có điều kiện kích hoạt đa dạng | ⏸ | Làm cùng benchmark 0.3 |
| Phát hành log, nhãn | ◐ | Xem mục 1 |
| Ít nhất 10 kho mã thật | ⏸ | Sau học phần |

## 3. Đánh giá lần 1

| Nhận xét chính | Trạng thái | Phản hồi |
|---|---|---|
| Benchmark lộ nhãn qua định dạng | ◐ | Bản 0.2 đã khử tín hiệu định dạng; chưa chạy lại thí nghiệm trên 0.2 |
| Kết quả RQ1 không bền khi in lại mã | ◐ | Nêu ngay trong tóm tắt. Nhóm bổ sung kết quả **trên toàn bộ log**: 168 hàm, B3 0,925 so với 0,872, p = 0,077 |
| Tiêu đề và đóng góp nói quá | ✅ | Đổi tiêu đề, viết lại đóng góp |
| Kiểm định và khoảng tin cậy | ✅ | McNemar chính xác, Holm, khoảng Clopper–Pearson |
| Shapley phụ thuộc kích thước lát cắt | ✅ | Thay bằng phân tích loại bỏ; Shapley ở phụ lục |
| Thiếu mảng N-version, hậu điều kiện, thiên lệch judge | ✅ | Đã bổ sung |
| RQ1 chỉ 69 đơn vị, cần khoảng 230 | ⏸ | Cần API |

Từng việc và lý do chi tiết: [kế hoạch, mục 3, 7 và 9](docs/ke-hoach-hoan-thien-theo-danh-gia.md).

## 4. Thí nghiệm lớn chưa hoàn thành

| Việc | Hiện trạng | Còn thiếu | Thời gian dự kiến |
|---|---|---|---|
| RQ1, RQ2 trên benchmark 0.2, ≥ 230 hàm ghép cặp | Benchmark, bản đăng ký trước và script đã có | Thời gian chạy và viết lại kết quả; tiền API ước 35–95 USD cho cả đợt | 2–3 tuần từ khi bắt đầu |
| RQ4 với cửa sau đa dạng | Có phép kiểm hình dạng và baseline | Benchmark 0.3 | 1–2 tuần dựng, rồi chạy |
| Nhãn người, 120 mệnh đề | Có mẫu mù, hướng dẫn, script tính κ | Hai người đọc được Python | 1 tuần khi có người |

Trong khi chờ, phạm vi khẳng định của bài đã được thu hẹp theo bằng chứng hiện có.
