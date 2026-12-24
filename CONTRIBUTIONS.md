# Phân công và đóng góp

Mục 1 là bảng phân công, giống bảng trong báo cáo đầy đủ. Mục 2 là các đầu việc từng người đã làm. Mục 3 đối chiếu cách đánh số RQ.

## 1. Phân công

| STT | Thành viên | MSHV | Phần phụ trách | Review chéo |
|---|---|---|---|---|
| 1 | Trần Xuân Hương (nhóm trưởng) | 20261096M | Hướng đề tài; phát biểu bài toán và các mệnh đề; câu hỏi nghiên cứu, triết lý khoa học; tích hợp báo cáo và bài báo | Chương 4 |
| 2 | Bùi Thị Hoàng Lan | 20261232M | Phân tích ba bài báo gốc và khoảng trống; từ khóa, công trình liên quan; tài liệu tham khảo, quy cách | Chương 1 |
| 3 | Phạm Việt Dũng | 20261090M | Kiến trúc và cài đặt SpecMirror; mã nguồn, môi trường chạy | Chương 5 |
| 4 | Lê Văn Đức | 20261233M | Thực nghiệm RQ1: dữ liệu, baseline, so sánh mức mệnh đề và mức hàm, kiểm định định luật hạt | Chương 3 |
| 5 | Nguyễn Thành Đạt | 20261085M | Thực nghiệm RQ2, đường biên của LLM judge, độ nhạy theo K và τ | Chương 6 |
| 6 | Bùi Mạnh Cường | 20261094M | Thực nghiệm RQ3: bộ tiêm cửa sau, các kênh sinh lại, tấn công bằng chú thích; nghiên cứu tình huống | Chương 7 |
| 7 | Lê Duy Cương | 20261226M | Thực nghiệm RQ4, hiệu năng; thảo luận, hạn chế; slide và hướng dẫn sử dụng | Chương 2 |

## 2. Việc đã làm

Mỗi người có một danh sách đầu việc và các file chính. Mã trong ngoặc như C1, R6, N2 là mã việc trong [kế hoạch sửa theo đánh giá](docs/ke-hoach-hoan-thien-theo-danh-gia.md); "việc 1" đến "việc 10" là mười việc trong [góp ý của thầy](Reference/GopY_Nhom12KHMT_7KH_SpecMirror.docx) trên bản nộp 20/12.

Phần nào do AI viết và đã kiểm bằng cách nào được ghi chung cho cả nhóm ở [AI_USAGE.md](AI_USAGE.md).

**Xác nhận.** Cả bảy thành viên đã xác nhận nội dung file này và `AI_USAGE.md`. Nhóm trưởng ghi nhận ngày 23/12/2026. Dòng về việc F6 ở phần của Nguyễn Thành Đạt được thêm sau đó, tối 23/12, theo yêu cầu của nhóm trưởng. Câu về việc đếm lại Bảng 5 ở phần của nhóm trưởng và các ô người kiểm mới trong `AI_USAGE.md` được thêm ngày 24/12, theo lời nhóm trưởng báo.

### Trần Xuân Hương (nhóm trưởng)

- Định hướng đề tài: câu hỏi nghiên cứu, đóng góp, kế hoạch và danh sách thí nghiệm, kiểm toán mã và số liệu.
- Khung bài báo: tóm tắt, giới thiệu, phát biểu bài toán, hạn chế, kết luận, phụ lục chứng minh và phụ lục kết quả.
- Báo cáo: chương 1, 3, 7, tóm tắt, phụ lục A và C, bảng phân công.
- Nhật ký và hồ sơ: nhật ký thực nghiệm, sắp lại thư mục theo hướng dẫn học phần, tự đánh giá, tổng hợp kết quả thí nghiệm.
- Sửa theo đánh giá 07/12 (C1–C4): đổi tên bài, viết lại đóng góp quanh định luật hạt, mở rộng phần triết lý khoa học, soạn bản đăng ký trước (đóng băng 14/12).
- Sửa theo đánh giá lần hai (N1, N3–N5): nêu giả thiết của Mệnh đề 2, hai phản ví dụ và cận hợp; đưa bài về năm phương pháp; rút bài còn 11 trang, chuyển chi tiết sang phụ lục.
- Tích hợp bản nộp 20/12: bảng giải trình, `AI_USAGE.md`, README, slide rút gọn, dựng lại PDF.
- Sửa theo góp ý 20/12 (việc 3, 9, 10 và các mục 3–5 của bản góp ý): kế hoạch bản cuối; tính lại bảng đường biên của judge theo số mệnh đề đo được; khoảng tin cậy cho Bảng S13 của phụ lục; sửa mục S2.5; rút tóm tắt; nơi công bố dự kiến trong đề xuất nghiên cứu; gói log và nhãn gửi riêng cho thầy; nhật ký, slide, bảng giải trình, tài liệu chuẩn bị bảo vệ; rà theo danh sách tự kiểm của thầy và chạy lại test trên Linux.
- **File chính:** `Paper/tex/{abstract,intro,formulation,supp_proofs,threats,conclusion}.tex`; `PREREGISTRATION.md`; `REVIEW_RESPONSE.md`; `docs/`.
- **Phần AI viết và cách kiểm:** Trợ lý AI soạn phần lớn câu chữ và mã của các đợt sửa từ 07/12 đến 24/12 thuộc phần này, cùng hai bản kế hoạch, bảng giải trình, `AI_USAGE.md` và nhật ký. Kiểm bằng máy sau mỗi đợt sửa: `verify_claims`, `emit_all --check`, toàn bộ test, dựng lại PDF. Nhóm trưởng đọc lại phần diễn giải trước khi nộp ngày 20/12. Phần sửa ngày 23–24/12: nhóm trưởng đã đọc lại phần của mình (23/12). Bảng 5: nhóm trưởng kiểm lại bảng tính có sẵn công thức do trợ lý AI tạo và đối chiếu lại một số trường hợp (23/12), rồi đếm lại, ra đúng bốn số của bài (báo ngày 24/12).
- **Xác nhận:** ☑

### Bùi Thị Hoàng Lan

- Đọc tài liệu: ghi chú đọc ba bài báo gốc P1, P2, P3; bảng so sánh và từ khóa; tìm hiểu mở rộng; chỉ mục `Reference/`.
- Bài báo: mục công trình liên quan, bảng so sánh, danh mục tài liệu tham khảo.
- Báo cáo: chương 2 (tổng quan), kiểu trích dẫn, script kiểm quy cách.
- Sửa theo đánh giá 07/12 (L1–L5): kiểm độ phủ tìm kiếm tài liệu; thêm các công trình về N-version, suy diễn hậu điều kiện, thiên lệch của judge; sửa hai khóa BibTeX.
- Sửa theo đánh giá lần hai (N12, N13): ma trận tính mới, tiêu chí tìm kiếm, đề xuất nghiên cứu.
- Sửa theo góp ý 20/12 (việc 7, 8): trích dẫn công trình về judge nhạy với bề ngoài của mã; gỡ 13 PDF không được phân phối lại, thay bằng liên kết arXiv.
- **File chính:** `docs/P1…P3-*.md`; `Paper/tex/related.tex`; `ref.bib`; `Reference/novelty-matrix.md`; `Research/blueprint.md`.
- **Xác nhận:** ☑

### Phạm Việt Dũng

- Lõi SpecMirror: cấu hình, pipeline, router, gate, auditor; các expert; CPG và bất biến; tái dựng đặc tả; sandbox; độ đo; bộ dựng và chấm benchmark.
- Baseline B1, B2, B4, B5 và harness nền: cache, kho log, kiểm tính tất định khi tái lập.
- Bộ test nền cho các mô-đun trên.
- Bài báo và báo cáo: mục phương pháp, hình tổng quan, script dựng bài; chương 4 và bảng mô-đun của báo cáo.
- Sửa theo đánh giá 07/12 (R1, R4): SpecDrift-Bench 0.2 không còn tín hiệu định dạng; một lệnh dựng lại mọi bảng từ log và so với bài báo.
- Sửa theo đánh giá lần hai (N8, N9): `INSTALL` và `REPRODUCE` với ba chế độ chạy; phép kiểm bảng chỉ so số, không sửa bài báo.
- Sửa theo góp ý 20/12 (việc 4, 5): `emit_all` tính dòng `SKIP` là bỏ qua; sửa chữ hoa đường dẫn `Paper` trong test; chạy test trên Linux từ bản clone mới.
- **File chính:** `Code/specmirror/`; `Code/tests/`; `emit_all`; `Code/INSTALL.md`.
- **Xác nhận:** ☑

### Lê Văn Đức

- Harness RQ1: các lần chạy thực nghiệm, script sinh bảng, xuất nhân chứng và gộp nhãn mệnh đề, backbone LLM có cache, test đi kèm.
- Bài báo: các bảng và hình của RQ1; mục thiết lập thực nghiệm và mục phát hiện sai lệch.
- Báo cáo: chương 5 (thực nghiệm), bảng mệnh đề đã gán nhãn.
- Sửa theo đánh giá 07/12 (R6): McNemar chính xác và khoảng tin cậy chính xác cho so sánh ghép cặp.
- Sửa theo đánh giá lần hai (N2, N6): kiểm giả thiết của định luật hạt trên HumanEval+ và MBPP+; đếm lại các kết luận chính từ log thô; bảng truy vết; mã băm của log và nhãn.
- Sửa theo góp ý 20/12 (việc 1, 2): bảng báo nhầm trên mã gốc và mã in lại cho năm phương pháp; nêu điều kiện mã gốc ở mọi chỗ ghi 39–66% và 1,4–2,8 lần.
- **File chính:** `run_rq1_*`, `emit_rq1_*`, `emit_grain_dependence`; `exp_conformance_detection.tex`; `Evidence/`.
- **Xác nhận:** ☑

### Nguyễn Thành Đạt

- Harness RQ2 và judge: rủi ro và độ phủ, đường biên của judge, ma trận mô hình sinh và judge, quét K, nhãn mệnh đề RQ2, test đi kèm.
- Bài báo: bảng đường biên, bảng mô hình sinh và judge, bảng độ nhạy, hình rủi ro và độ phủ; ba mục đường biên của judge, phân tích độ nhạy, đánh đổi rủi ro và độ phủ.
- Sửa theo đánh giá 07/12 (R3): thang bốn mức văn bản ý định cho RQ2; xác nhận dòng RQ2 và RQ5 của bản đăng ký trước.
- RQ5: thí nghiệm E4 lấy mẫu lại theo bài; so sánh judge cùng họ với mô hình sinh, báo cáo ở mức thăm dò.
- Sửa theo góp ý 20/12 (mục 5 của bản góp ý, việc F6): chạy lại bằng máy nhân chứng của các nhãn "violated", không gọi mô hình; thêm nhóm số C23; ghi kết quả cạnh Bảng 3 của bài, ở mục S5.1 của phụ lục và mục 5.2.2 của báo cáo.
- **File chính:** `run_rq2_riskcov`, `run_judge_frontier`, `emit_judge_frontier`, `verify_witnesses`; `exp_the_judges_frontier.tex`, `exp_risk_coverage_trade_off.tex`.
- **Xác nhận:** ☑

### Bùi Mạnh Cường

- Bộ tiêm lỗi: cửa sau, vượt phạm vi, lỗi tinh vi, lỗi sát thực tế; chú thích đánh lừa và baseline phòng thủ cửa sau.
- Expert và harness RQ3: sinh lại theo cấu trúc, bộ phát hiện lai, các lần chạy RQ3, test đi kèm.
- Bài báo: hình mở đầu, các bảng và hình RQ3; mục phát hiện bất thường bằng sinh lại và mục nghiên cứu tình huống.
- Sửa theo đánh giá 07/12 (R9): năm họ cửa sau và chú thích đánh lừa trung tính theo ngữ cảnh cho benchmark 0.2; truy vấn tĩnh trên các họ mới; xác nhận dòng RQ4 của bản đăng ký trước.
- Sửa theo đánh giá lần hai (N7, F4, F5): khôi phục benchmark 0.1 mà bài báo dùng; `shape_check` cho dạng cửa sau được tiêm; nhật ký thay đổi của bản đăng ký trước.
- **File chính:** `Code/specmirror/corpus/inject/`; `run_rq3_*`; `exp_regeneration_based_anomaly_detection.tex`; `shape_check`.
- **Xác nhận:** ☑

### Lê Duy Cương

- Harness RQ4: phân bổ Shapley, định tuyến chồng lấn, test đi kèm.
- Bài báo: bảng và hình RQ4; các mục hiệu năng, đóng góp của từng expert, thảo luận.
- Báo cáo và hướng dẫn: chương 6 (thảo luận), phụ lục B, tài liệu hướng dẫn sử dụng.
- Slide: bản trình bày chính và bản kết quả sơ bộ; cập nhật giả thiết định luật hạt, kết luận RQ1, giá trị p đã sửa.
- Sửa theo đánh giá 07/12 (R10, R11): thay Shapley bằng phép bỏ từng expert theo lát dữ liệu; mẫu gán nhãn mù hai người, hướng dẫn gán nhãn, script tính kappa.
- Sửa theo đánh giá lần hai: công bố kết quả trên mọi hàm đã lưu và việc chỉ có một dạng cửa sau.
- **File chính:** `run_rq4_shapley`; `exp_efficiency.tex`, `discussion.tex`; `Presentation/SpecMirror-HUST-VI.pptx`; `docs/huong-dan-gan-nhan.md`.
- **Xác nhận:** ☑

## 3. Đối chiếu số RQ

Bản đăng ký trước ([PREREGISTRATION.md](PREREGISTRATION.md), đóng băng 14/12) đánh số RQ khác bảng phân công ở mục 1 và bài hiện tại. Người phụ trách từng dòng kiểm lại trước khi nộp.

| Bản đăng ký trước (đợt hai) | Người phụ trách | Trong bảng phân công và bài hiện tại |
|---|---|---|
| RQ1 Định luật hạt | Lê Văn Đức | RQ1 |
| RQ2 Lượng văn bản ý định | Nguyễn Thành Đạt | RQ2 của Đạt, nội dung mở rộng thành thang bốn mức |
| RQ3 Tính phi cục bộ trên repo thật | Lê Duy Cương | Chưa chạy, chờ đủ 10 repo |
| RQ4 Hành vi không được yêu cầu | Bùi Mạnh Cường | RQ3 (cửa sau, sinh lại) |
| RQ5 Lỗi tương quan cùng họ mô hình | Nguyễn Thành Đạt | Thí nghiệm E4, mức thăm dò |
| Phép bỏ từng expert, nằm trong RQ4 | Lê Duy Cương | RQ4 (trước là Shapley) |

Phạm vi hỗ trợ của trợ lý AI: [AI_USAGE.md](AI_USAGE.md).
