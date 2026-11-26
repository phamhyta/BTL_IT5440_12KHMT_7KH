# Bug và bẫy đã gặp

| # | Triệu chứng | Nguyên nhân | Cách sửa | Ảnh hưởng tới số liệu |
|---|---|---|---|---|
| 1 | Judge "thắng" F1 ở mức mệnh đề | Nhãn của hàm được sao cho mọi mệnh đề | Gán nhãn lại 144 mệnh đề theo nhân chứng thực thi (hẹp/rộng; hai lượt độc lập có AI hỗ trợ, κ = 0,94); ghi rõ chế độ nhãn ở mọi con số | Phần lớn lợi thế của judge biến mất; rủi ro RQ2 0,206 → 0,039/0,081 |
| 2 | Recall và cảnh báo sai "lõm" ở K = 2 | `sum >= k/2` chấp nhận hòa 1/2 | Đa số nghiêm ngặt `sum*2 > k` | Chạy lại quét K |
| 3 | pytest ERROR bị tính là bác bỏ | Expert rơi vào nhánh `violated` khi test không pass | ERROR → `unverifiable`, thêm test hồi quy | β_exec 0,073 → 0,057 |
| 4 | Bản sinh lại lỗi/quá thời gian vẫn bỏ phiếu "không tái tạo" | Chỉ xét `.passed` | Bản sinh lại lỗi thì không bỏ phiếu; σ_R = ⊥ nếu không bản nào đánh giá được | K = 2: cảnh báo sai 0,451 → 0,332; "15×" → "13×" (cảnh báo sai kênh hành vi 0,17 so với kênh cấu trúc 0,013) |
| 5 | φ_reg = −0,250 trên mô-đun phân tầng | Expert sinh lại bị gọi ngoài miền của nó | Kiểm tra miền, σ_R = None ngoài miền | Độ chính xác toàn liên minh 0,774 → 0,935 |
| 6 | Shapley của "sinh lại" bị thổi phồng | Một công tắc bật cả kênh hành vi lẫn kênh cấu trúc | Tách thành hai "người chơi" (32 liên minh) | Phân bổ đổi thành 32/30/30/8/0% |
| 7 | K = 5 cho kết quả y hệt K = 3 | `generators[:K]` âm thầm cắt còn 3 | Báo lỗi thay vì cắt | Tránh được các dòng K = 4/5 giả |
| 8 | Báo 5 giá trị K nhưng thực tế chỉ quét 1 | argparse `--k` với `type=int` | `action="append"` | Tránh được nhãn quét sai |
| 9 | Dòng của luật cũ lẫn vào kho kết quả mới | Hàm migrate nhập lại các dòng K chẵn | Bỏ qua K chẵn; xóa 316 dòng | Bỏ một ô K = 2 bị nhiễm |
| 10 | Bảng sửa tay bị ghi đè | Script sinh bảng bỏ qua tùy chọn | Bắt buộc `--force` | — |
| 11 | Chạy lại script sinh bảng làm mất caption đã sửa | Script sinh bảng không "vô hại" | So bằng diff, không commit mù | — |
| 12 | Kiểu trích dẫn sai khi build | `latexmk` không chạy lại bibtex | Script build chạy bibtex hai lần | — |
| 13 | Kiểm tra nhất quán bỏ lọt bảng đã comment | Không phân biệt LaTeX bị comment và LaTeX thật | Thêm bộ lọc nội dung | Bắt được 4 bảng "ma" |
| 14 | Kiểm tra nhất quán qua được vì lý do sai | Kiểm tra F1 khớp nhầm một số 0,75 khác | Sửa thành 0,76 kèm khoảng tin cậy | — |
| 15 | Harness judge không chạy được mô hình khác mặc định | Tên mô hình truyền sai tham số | Sửa, thêm worker (3,5 phút → ~40 giây mỗi hàm) | Mới chạy được T1 |
| 16 | Bảng frontier cũ sai | Chỉ tính 663 bản ghi | Bỏ bảng cũ | 0,048/0,250 → 0,132/0,190 |
| 17 | Bài viết nói trọng số router "được đo" | Mã đặt cứng {exec 0,03, arch 0,10} | Sửa văn bản: trọng số không ảnh hưởng khi mỗi mệnh đề chỉ có một expert | Không đổi số |
| 18 | τ = 0 tin cả mệnh đề không kiểm tra được | Quorum suy biến | Ép τ ∈ (0, 1] | Không đổi số |
| 19 | RESCUE được tính là đáng tin | Hàm metric tính nhầm | Chỉ tin TRUST | Không đổi số; sau đó chứng minh RESCUE không xảy ra |
| 20 | Kho δ bị nhiễm | Trạng thái tái tạo không được xóa giữa các hàm | Không dùng kho đó | — |
| 21 | Tưởng "50% không tất định" | Lấy mẫu song song khi cache lạnh ở nhiệt độ 0,2 | Kiểm tra lại: 0/41 lần lật | Sửa lại khẳng định |
| 22 | Lệnh tái lập dùng sai giới hạn | Dùng `--limit 164` cho kho kết quả của bài chính, vốn chỉ có 40 task | Sửa lệnh | Tránh làm hỏng so sánh trước/sau |
| 23 | `manifest.json` của SpecDrift-Bench không khớp với các đơn vị hiện có | Sinh bộ dữ liệu xong nhưng chưa sinh lại manifest | Sinh lại `code/data/benchmark/manifest.json` bằng `code/specmirror/benchmark/build.py` | — |
