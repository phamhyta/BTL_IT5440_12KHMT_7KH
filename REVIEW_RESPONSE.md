# Giải trình tiếp thu nhận xét

**Căn cứ:** [đánh giá lần 1](Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror.docx) (07/12/2026), [đánh giá lần 2](Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror_Lan2.docx) (15/12/2026), thông báo cho các nhóm KH (không đưa lên repo công khai vì có nhận xét về các nhóm khác), [góp ý trên bản nộp 20/12](Reference/GopY_Nhom12KHMT_7KH_SpecMirror.docx). **Cập nhật:** 23/12/2026.

**Mới nhất:** phần giải trình cho góp ý trên bản nộp 20/12 nằm ở [mục 5](#5-góp-ý-trên-bản-nộp-20122026). Các mục 1–4 được viết cho bản nộp 20/12; chỗ nào đã đổi sau đó thì có ghi.

**Trạng thái:** ✅ đã làm · ◐ làm một phần · ⏸ chưa làm, có lý do · ✖ không làm, có lý do.

## 1. Ba trọng tâm thầy giao cho nhóm 07KH

| Yêu cầu | Trạng thái | Nhóm đã làm | Xem ở |
|---|---|---|---|
| Rà giả thiết và tính đúng của các mệnh đề xác suất | ✅ | Phát hiện Mệnh đề 2 ngầm dùng **một tỷ lệ báo nhầm chung**. Đã ghi rõ giả thiết, thêm hai phản ví dụ khi giả thiết sai, và cận hợp đúng trong mọi trường hợp. Mệnh đề 1 và 3 không cần giả thiết này. Phương trình 7 được ghi rõ là lạc quan khi các mô hình sinh lại sai cùng nhau. Bảng S2 liệt kê giả thiết của từng kết quả | Bài 4.3, phụ lục S2; báo cáo chương 3, phụ lục A |
| Phân tích sai số không đồng nhất và phụ thuộc | ✅ | Trên MBPP+ (393 hàm sạch), tỷ lệ báo nhầm của cả bốn judge **tăng theo số mệnh đề** (p < 0,001), nên giả thiết tỷ lệ chung bị bác bỏ. Số đo vẫn không vượt giá trị của định luật ở cả 10 ô vì báo nhầm dồn cụm trong cùng hàm (p < 0,001). Đây là phân tích thăm dò và là so sánh số đo: bản cuối thêm khoảng tin cậy cho số đo (mục 5.2 dưới đây) | Bài 5.2, phụ lục bảng S13 (ở bản nộp 20/12 là S12); báo cáo 5.2 |
| Hoàn thiện dữ liệu để tái lập | ◐ | Bộ kiểm chứng đếm lại 22 nhóm số từ log (19 ở bản nộp 20/12), tất cả khớp; mọi bảng dựng lại được đều khớp; benchmark 0.1 đã trở lại repo; có mã băm của log và nhãn. **Chưa có trong repo:** log và nhãn. Vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy. | [Evidence/](Evidence/), [Code/REPRODUCE.md](Code/REPRODUCE.md) |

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

## 5. Góp ý trên bản nộp 20/12/2026

**Căn cứ:** [góp ý của thầy](Reference/GopY_Nhom12KHMT_7KH_SpecMirror.docx) trên commit `c9059de` (tag `IT5440-R3-20261220`). Việc cần làm và phân công: [kế hoạch bản cuối](docs/ke-hoach-ban-cuoi.md). Số bảng và số mục dưới đây theo bản cuối.

### 5.1 Mười việc phải làm

| TT | Góp ý | Trạng thái | Nhóm đã làm | Xem ở |
|---|---|---|---|---|
| 1 | Bài báo cáo F1 sau khi in lại mã nhưng không báo cáo tỷ lệ báo nhầm | ✅ | Đếm lại từ log cho năm phương pháp, trên 69 hàm ghép cặp và 168 hàm in lại: tỷ lệ mức mệnh đề, số mệnh đề mỗi hàm, tỷ lệ mức hàm, khoảng tin cậy. Số thầy suy ra từ F1 khớp log: trên 41 hàm đúng, B3 báo nhầm 16 hàm ở mã gốc và 3 hàm sau khi in lại; SpecMirror 7 và 4. Chỗ lệch: số mệnh đề mỗi hàm là 4,93 và 3,68, thầy ước khoảng 5,0 và 4,3 | Bài: Bảng 5, mục 5.2. Phụ lục: Bảng S11. `emit_format_fa`; Evidence C22, C22b |
| 2 | Nói judge thất bại khi gộp mà không nêu điều kiện mã giữ định dạng gốc | ✅ | Điều kiện được ghi ở tóm tắt, mục 5.2 và tổng kết RQ1, kết luận, phần thảo luận của phụ lục, README, báo cáo (tóm tắt, chương 1, 5, 7), slide 4, 9, 13, 15 và các dòng C01, C03, C06, C11 của Evidence. Bài có đoạn riêng về kết quả in lại, với hai cách giải thích | Bài: mục 5.2, mục 7. [Evidence/](Evidence/) |
| 3 | Người chấm không có log và nhãn | ◐ | Đã đóng gói `runs/` và `labels/` thành một file zip kèm hướng dẫn một trang, và thử trên một bản clone mới: mã băm khớp, các nhóm số tính lại không lệch. Gói được đóng lại theo tag bản cuối. Nhóm trưởng gửi riêng cho thầy cùng thư nộp bài và mang một bản đến buổi bảo vệ. Repo công khai vẫn chỉ có mã băm | [Evidence/SHA256SUMS](Evidence/SHA256SUMS) |
| 4 | Test hỏng trên Linux | ✅ | Sửa chữ hoa của đường dẫn `Paper`. Chạy toàn bộ test trong container Linux (Debian 13) từ bản clone mới lấy từ GitHub (commit `15a6c91`): 349 đạt, 1 mục bỏ qua vì cần nhóm gói `harden`, 0 hỏng. Lệnh kiểm tra trong hướng dẫn nay in dòng tổng kết. Chưa chạy trên Windows | [Code/INSTALL.md](Code/INSTALL.md) |
| 5 | `emit_all --check` báo "ok" cho script bị bỏ qua | ✅ | Dòng SKIP được tính là bỏ qua; lệnh nhận cả file log khai báo ở mô-đun khác; có test chạy không có log. Trên bản clone không có log, lệnh báo đúng số script bị bỏ qua. Đã sửa câu về số bảng sinh lại ở kế hoạch trước | `emit_all.py`, `tests/test_emit_all_check.py` |
| 6 | `CONTRIBUTIONS.md` chưa ghi việc đã làm | ◐ | Ghi các đầu việc của từng người, kèm file chính; thêm bảng đối chiếu số RQ giữa bản đăng ký trước và bài. Cả bảy người đã xác nhận file này và `AI_USAGE.md`; nhóm trưởng ghi nhận ngày 23/12/2026. Phần AI viết và cách kiểm ghi chung cho cả nhóm ở `AI_USAGE.md`; ghi riêng từng người thì mới có dòng của nhóm trưởng | [CONTRIBUTIONS.md](CONTRIBUTIONS.md) |
| 7 | Thiếu tài liệu về LLM judge nhạy với bề ngoài của mã | ◐ | Trích Moon và cộng sự và "Bias in the Loop" ở mục 5.2, phần công trình liên quan, phụ lục và chương 2, chương 5 của báo cáo. Bài của Moon không thử cách trình bày mã, nên chỉ được dùng làm bằng chứng về độ nhạy với bề ngoài nói chung. Ghi chú đọc nêu phần nào đã đọc trực tiếp; việc một thành viên đọc toàn văn còn chờ xác nhận | [ghi chú đọc](docs/ghi-chu-doc-moon2026.md) |
| 8 | Repo công khai chứa toàn văn 23 bài báo | ✅ | Tra giấy phép từng bài. Giữ PDF của 10 bài theo CC BY 4.0; gỡ 13 PDF theo giấy phép mặc định của arXiv, thay bằng liên kết và DOI. 13 file này vẫn còn trong lịch sử git và trong bản gắn tag 20/12, vì bản đã nộp phải giữ nguyên | [Reference/README.md](Reference/README.md) |
| 9 | Đề xuất nghiên cứu thiếu nơi công bố dự kiến và mốc thời gian | ✅ | Thêm mục "Dự kiến bài báo và nơi công bố" (loại nơi công bố, điều kiện cần có trước khi nộp) và bảng mốc, đều ghi là dự kiến và chờ thống nhất với thầy. Hiện nhóm chưa có thành viên đăng ký tiếp tục nên không ghi tên | [Research/blueprint.md](Research/blueprint.md) |
| 10 | Kế hoạch ghi hạn 23/12 và tên tag khác thông báo | ◐ | Kế hoạch nay dùng hạn 23h00 ngày 24/12. Tag `IT5440-R3-20261220` giữ nguyên. Bản cuối mang tag `IT5440-FINAL-20261224`, đặt tối 24/12 sau lần kiểm cuối. Đây là tên nhóm đề xuất; thư nộp bài hỏi lại thầy, nếu thầy muốn tên khác thì nhóm đặt thêm tên đó ở cùng commit | [kế hoạch bản cuối](docs/ke-hoach-ban-cuoi.md) |

### 5.2 Câu chữ và số liệu (mục 3 và mục 4 của góp ý)

| Vị trí | Trạng thái | Đã sửa thế nào |
|---|---|---|
| Tóm tắt: "39–66%" | ✅ | Dùng câu thầy gợi ý sau khi kiểm số trên log: 15–23% thành 39–66% trên mã gốc; in lại thì B3 còn 3 trên 41, SpecMirror 4 trên 41 |
| Tóm tắt và tổng kết RQ1: "1,4–2,8 lần" | ✅ | Mục 5.2 và tổng kết RQ1 ghi "on code in its original layout"; mục 5.2 nêu cả số trên 81 hàm chung (1,3–2,8 lần). Tóm tắt sau khi rút gọn không còn con số này |
| Kết luận | ✅ | Tách hai lời khuyên có độ chắc khác nhau. Tính chất phi cục bộ là bằng chứng chắc nhất. Với phán quyết được gộp: đo tỷ lệ báo nhầm mức mệnh đề ở một định dạng cố định rồi so với ngân sách |
| Mục 5.4 và bảng đường biên của judge (nay là Bảng 6) | ✅ | Tính lại từ chính tập được đo: 5,2 mệnh đề mỗi hàm, ngân sách 0,0202; cấu hình tốt nhất (0,125) vượt 6,2 lần. Số này thấp hơn mức 6,3 thầy ước vì log đặt tên đơn vị theo tên hàm, và sáu tên hàm của HumanEval+ được hai bài dùng chung: 292 tên ứng với nhiều hàm hơn. Trên các hàm đúng thực được chấm có 905 mệnh đề trên 175 hàm (DeepSeek-V3) và 919 trên 178 (GPT-4o-mini). So sánh với SpecMirror vẫn dùng tập 69 hàm của RQ1 (4,9 mệnh đề, ngân sách 0,0213), bài ghi rõ điều đó. Bài cũng ghi sáu cấu hình chỉ được đo trên mã gốc, nên việc một judge có đạt ngân sách trên mã in lại hay không còn để ngỏ |
| Phụ lục, mục S2.5 | ✅ | Giới hạn nhận định ở hai ví dụ và thêm phản ví dụ (0,6; 0,6; 0). Nhóm tìm được ngưỡng chính xác cho K = 3: mô hình không đều không làm tăng tỷ lệ bỏ sót khi trung bình không quá 3/8, và không làm giảm khi trung bình từ 5/8 trở lên. Điều kiện 1/3 thầy nêu nằm trong đó. Có test quét lưới |
| Phụ lục, Bảng S12 (nay là Bảng S13) | ✅ | Thêm khoảng tin cậy 95% cho cột số đo. Trên HumanEval+ khoảng này chứa giá trị của định luật ở 4 trên 5 phương pháp (trừ B3); trên MBPP+ khoảng của bốn judge nằm hẳn dưới giá trị đó. Các câu "bounds" ở tóm tắt, giới thiệu, mục 5.2, chú thích Hình 3, README, Evidence và báo cáo được viết lại thành so sánh số đo |
| README, mục Kết quả chính | ✅ | Có điều kiện mã gốc và số sau khi in lại |
| Slide 4, 9, 15 và slide 13 | ✅ | Thêm dòng về kết quả in lại; slide 13 có số hàm bị báo nhầm (3 và 4 trên 41) |
| Slide 10 | ✅ | 39–57%. Sửa cùng chỗ ở Evidence C18 và `Code/results/README.md` |
| Slide 18 | ✅ | "Tái lập được khi có log và nhãn"; ghi rõ log và nhãn chưa công khai |
| Tóm tắt dài khoảng 330 từ | ✅ | Còn 248 từ: câu hỏi, định luật và giả thiết, kết quả ở hai điều kiện định dạng, kết quả phi cục bộ, giới hạn chính |
| Coi thay đổi của B3 sau khi in lại là một kết quả | ✅ | Đoạn riêng có bảng ở mục 5.2, bàn hai cách giải thích. Định luật hạt được trình bày như công cụ đo, dùng được ở mọi định dạng |
| Chưa gửi arXiv hay nơi khác | ✅ | Giữ nguyên: chưa gửi đâu trước khi thống nhất với thầy |

### 5.3 Việc trước buổi bảo vệ (mục 5 của góp ý)

| Việc | Trạng thái | Ghi chú |
|---|---|---|
| Chạy lại bằng máy các nhân chứng của nhãn "violated" (F6) | ✅ | Đã chạy tối 23/12, không gọi mô hình. Script `verify_witnesses` chạy mã lỗi và lời giải chuẩn trong tiến trình con có giới hạn thời gian. 159/159 nhân chứng ghi sẵn của 28 hàm lỗi cho lại đúng kết quả đã ghi. Luật hẹp, 87 nhãn "violated": 79 (90,8%) xác nhận được, 0 không xác nhận, 8 (9,2%) không chạy được bằng máy. Luật rộng, 112 nhãn: 97 (86,6%), 0 và 15 (13,4%). "Xác nhận được" nghĩa là ghi chú của nhãn nêu một đầu vào máy trích được chắc chắn, và trên đầu vào đó hai chương trình lệch nhau đúng như ghi chú. **Giới hạn:** phép kiểm chỉ xét phần chạy, không xét việc chỗ lệch có thuộc mệnh đề hay không; 8 và 15 nhãn còn lại vẫn cần người đọc; chưa có người gán nhãn độc lập. Kết quả ghi cạnh Bảng 3 (mục 5.2 của bài), mục S5.1 của phụ lục, mục 5.2.2 của báo cáo và nhóm số C23 ở [Evidence](Evidence/README.md). Sau việc này `verify_claims` có 22 nhóm số và phụ lục dài 19 trang |
| Nhật ký cho giai đoạn 15–20/12 | ✅ | Khôi phục mục 140–142 và viết tiếp tới mục 164: phân tích không đồng nhất, `verify_claims`, `shape_check`, rút bài còn 11 trang, đợt tự rà ngày 20/12 và đợt sửa này. [docs/nhat-ky.md](docs/nhat-ky.md) |
| Ai đã kiểm phần nào do AI viết; đếm tay một bảng nhỏ | ✅ | [AI_USAGE.md](AI_USAGE.md) có bảng ghi phép kiểm bằng máy và người kiểm, ghi theo lời nhóm trưởng báo ngày 23 và 24/12. Số liệu, bảng sinh từ log, mã và test, mệnh đề: mỗi người kiểm phần của mình. Phần sửa ngày 23–24/12, slide và ghi chú thuyết trình: nhóm trưởng và các thành viên đã đọc lại phần của mình. Bảng 5 (SpecMirror và B3, mã gốc và mã in lại): nhóm trưởng kiểm một bảng tính có sẵn công thức, đối chiếu lại một số trường hợp, rồi đếm lại; ra 7 và 4 hàm (SpecMirror), 16 và 3 hàm (B3), trùng với bài. Bảng tính và công thức do trợ lý AI tạo |
| Tập trình bày; năm câu hỏi | ◐ | Bản nháp trả lời kèm nơi chỉ ra bằng chứng: [docs/chuan-bi-bao-ve.md](docs/chuan-bi-bao-ve.md). Lời nói từng slide và tên người nói: [Presentation/ghi-chu-thuyet-trinh.md](Presentation/ghi-chu-thuyet-trinh.md). Các bạn trình bày đã đọc slide và ghi chú phần mình (nhóm trưởng báo ngày 24/12); chưa ghi nhận việc tập và bấm giờ |

### 5.4 Hướng sau học phần (mục 6 của góp ý)

Chưa làm. Đã ghi vào mục 5 của [đề xuất nghiên cứu](Research/blueprint.md): bổ sung bản đăng ký trước với tỷ lệ báo nhầm mức hàm là một chỉ số chính của RQ1; lô thử 50 đơn vị; RQ1 trên benchmark 0.2; điều kiện định dạng thứ hai; benchmark 0.3 với cửa sau nhiều hình dạng; khớp mô hình Beta trên log hiện có.

### 5.5 Tự kiểm trước khi nộp (mục 7 của góp ý)

Kết quả kiểm tối 24/12/2026, tại commit `1ef6f63`. Đây là lần kiểm cuối trước khi đặt tag; sau commit đó chỉ còn một commit tài liệu ghi lại kết quả này.

| Mục tự kiểm | Trạng thái | Kết quả |
|---|---|---|
| Bảng báo nhầm ở hai định dạng có trong bài, báo cáo và Evidence, số trùng nhau | ✅ | `verify_claims --hashes`: 22 nhóm số, 0 chỗ lệch. `emit_all --check`: 23 script chạy, mọi bảng dựng lại khớp bài |
| Tìm "39–66", "39--66", "0.39", "1.4–2.8": chỗ nào cũng kèm điều kiện mã gốc | ✅ | Lần rà tối 23/12 thêm điều kiện vào chú thích Bảng 4, đoạn tái lập trên MBPP+ và mục hạn chế của bài và báo cáo. Ngày 24/12 rà thêm slide và ghi chú thuyết trình: cũng kèm điều kiện. Các mục nhật ký cũ giữ nguyên chữ, có lưu ý ở đầu file |
| Toàn bộ test đạt trên Linux từ bản clone mới | ✅ | Bản clone mới từ GitHub tại commit `1ef6f63`: 349 đạt, 1 bỏ qua, 0 hỏng, giống lần chạy tại `15a6c91`. Ghi ở [Code/INSTALL.md](Code/INSTALL.md) |
| `emit_all --check` không báo "ok" cho script bị bỏ qua | ✅ | Trên bản không có log: 1 script chạy, 24 ghi là bỏ qua |
| Thầy đã nhận log và nhãn; mã SHA-256 khớp | ⏸ | Gửi riêng cùng thư nộp bài; thư ghi mã SHA-256 của file zip |
| `CONTRIBUTIONS.md` được cả bảy người xác nhận | ✅ | Cả bảy người đã xác nhận; nhóm trưởng ghi nhận ngày 23/12/2026 |
| PDF bài báo, phụ lục, báo cáo và slide được dựng lại | ✅ | Bài 12 trang, phụ lục 19 trang, báo cáo 107 trang, slide 20 trang |
| Đặt tag và gửi mã commit | ◐ | Tag `IT5440-FINAL-20261224` đặt tối 24/12 sau lần kiểm này. Nhóm trưởng gửi mã commit trong thư nộp bài |
