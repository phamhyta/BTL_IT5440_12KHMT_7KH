# Phân công và đóng góp

Mục 1 là bảng phân công, giống bảng trong báo cáo đầy đủ. Mục 2 là việc từng người đã làm, tổng hợp từ lịch sử commit. Mục 3 đối chiếu cách đánh số RQ.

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

Tổng hợp từ `git log` đến commit `79697a0` (23/12/2026) trên nhánh `main`, 211 commit. Hai dòng "Phần AI viết và cách kiểm" và "Xác nhận" do từng người tự ghi trước 12h00 ngày 24/12; dòng còn trống nghĩa là chưa ghi.

### Trần Xuân Hương (`huongtx`), nhóm trưởng: 69 commit, 04/11–20/12

- **Định hướng và kế hoạch (04–14/11):** câu hỏi nghiên cứu và đóng góp, kế hoạch thực nghiệm, danh sách thí nghiệm, kiểm toán mã và số liệu, danh sách ý tưởng bị loại, bug và bẫy.
- **Khung bài báo (14–15/11):** tóm tắt, giới thiệu, phát biểu bài toán, khung mục thực nghiệm, hạn chế, kết luận, phụ lục chứng minh và phụ lục kết quả.
- **Báo cáo (22–24/11):** bìa, cam đoan, chương 1, 3, 7, tóm tắt, phụ lục A (chứng minh) và C (AI), bảng phân công.
- **Nhật ký và hồ sơ (26–27/11):** nhật ký thực nghiệm, nhật ký prompt, sắp lại thư mục theo hướng dẫn học phần, tự đánh giá hai vòng, tổng hợp kết quả E0–E9, đưa PDF tài liệu tham khảo vào `Reference/`.
- **Sửa theo đánh giá 07/12 (C1–C4):** đổi tên bài, viết lại đóng góp quanh định luật hạt, mở rộng phần triết lý khoa học, soạn bản đăng ký trước và đóng băng ngày 14/12 sau khi năm người phụ trách RQ xác nhận.
- **Sửa theo đánh giá lần hai (N1, N3–N5, 19/12):** nêu giả thiết tỷ lệ chung của Mệnh đề 2, hai phản ví dụ và cận hợp; đưa bài về năm phương pháp; rút bài còn 11 trang, chuyển chi tiết sang phụ lục.
- **Tích hợp bản nộp 20/12:** giải trình góp ý, `AI_USAGE.md`, README có kết quả chính, slide rút gọn, dựng lại PDF.
- **Sửa theo góp ý 20/12 (việc 3, 9, 10 và các mục 3–5 của bản góp ý, 23–24/12):** kế hoạch bản cuối; tính lại bảng đường biên của judge theo số mệnh đề đo được (5,2 mệnh đề mỗi hàm, ngân sách 0,0202); khoảng tin cậy cho Bảng S13 của phụ lục (Bảng S12 ở bản nộp 20/12); sửa mục S2.5; rút tóm tắt còn 248 từ; nơi công bố dự kiến và các mốc trong đề xuất nghiên cứu; gói log và nhãn để gửi riêng cho thầy; nhật ký mục 140–159; slide 4, 9, 10, 13, 14, 15, 18; bảng giải trình; tài liệu chuẩn bị bảo vệ; rà điều kiện mã gốc theo danh sách tự kiểm của thầy; chạy lại test trên Linux và sửa số ghi trong `Code/INSTALL.md`.
- **File và commit chính:** `Paper/tex/{abstract,intro,formulation,supp_proofs,threats,conclusion}.tex`; `PREREGISTRATION.md`; `REVIEW_RESPONSE.md`; `docs/`. Commit `8f4f58d`, `d30fe35`, `5170b62`, `6574653`, `4582049`, `c9059de`; đợt 23/12: `6c31908`, `dd296eb`, `4c18430`, `e03e145`.
- **Phần AI viết và cách kiểm:** Trợ lý AI soạn phần lớn câu chữ và mã của các đợt sửa từ 07/12 đến 24/12 thuộc phần này, cùng hai bản kế hoạch, bảng giải trình, `AI_USAGE.md` và nhật ký. Kiểm bằng máy sau mỗi đợt sửa: `verify_claims`, `emit_all --check`, toàn bộ test, dựng lại PDF. Nhóm trưởng đọc lại phần diễn giải trước khi nộp ngày 20/12. Phần sửa ngày 23–24/12: nhóm trưởng ghi sau khi đọc lại.
- **Xác nhận:** ☐

### Bùi Thị Hoàng Lan: 19 commit, 04/11–23/12

- **Đọc tài liệu (04–05/11):** ghi chú đọc ba bài báo gốc P1, P2, P3; bảng so sánh và từ khóa; tìm hiểu mở rộng; brainstorm; chỉ mục `Reference/`.
- **Bài báo (15–16/11):** mục công trình liên quan, bảng so sánh `tab_related`, danh mục `ref.bib`.
- **Báo cáo (24/11):** chương 2 (tổng quan), kiểu trích dẫn, script kiểm quy cách `check_format`.
- **Sửa theo đánh giá 07/12 (L1–L5):** kiểm độ phủ tìm kiếm tài liệu có số truy vấn và lọc tiêu đề; thêm các công trình về N-version, suy diễn hậu điều kiện, thiên lệch của judge; sửa hai khóa BibTeX.
- **Sửa theo đánh giá lần hai (N12, N13):** ma trận tính mới, tiêu chí tìm kiếm, đề xuất nghiên cứu `Research/blueprint.md`.
- **Sửa theo góp ý 20/12 (việc 7, 8):** trích dẫn công trình về judge nhạy với bề ngoài của mã; gỡ 13 PDF không được phân phối lại, thay bằng liên kết arXiv.
- **File và commit chính:** `docs/P1…P3-*.md`; `Paper/tex/related.tex`; `ref.bib`; `Reference/novelty-matrix.md`; `Research/blueprint.md`. Commit `6687186`, `1799b06`, `f8c5050`, `3336b4e`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

### Phạm Việt Dũng: 37 commit, 05/11–23/12

- **Lõi SpecMirror (05–07/11):** cấu hình, pipeline, router, gate, auditor; các expert ADR, BDD, PRD, PBT, differential, regeneration; CPG và bất biến; tái dựng đặc tả; sandbox; độ đo và bootstrap; bộ dựng và chấm benchmark.
- **Baseline và harness nền:** B1, B2, B4, B5; cache, kho log, kiểm tính tất định khi tái lập, `verify_experiments`.
- **Bộ test nền (07–09/11):** khoảng 30 file test cho các mô-đun trên.
- **Bài báo và báo cáo:** mục phương pháp, hình tổng quan, script dựng bài; báo cáo chương 4 và bảng mô-đun.
- **Sửa theo đánh giá 07/12 (R1, R4):** phát hành SpecDrift-Bench 0.2 không còn tín hiệu định dạng; một lệnh dựng lại mọi bảng từ log và so với bài báo.
- **Sửa theo đánh giá lần hai (N8, N9):** `INSTALL` và `REPRODUCE` với ba chế độ chạy; phép kiểm bảng so số và không sửa bài báo.
- **Sửa theo góp ý 20/12 (việc 4, 5):** `emit_all` tính dòng `SKIP` là bỏ qua và nhận đường dẫn log khai báo ở mô-đun khác; sửa chữ hoa đường dẫn `Paper` trong test; ghi kết quả chạy test trên Linux từ bản clone mới.
- **File và commit chính:** `Code/specmirror/`; `Code/tests/`; `emit_all`; `Code/INSTALL.md`. Commit `453ce10`, `30639df`, `bd11ceb`, `5d28672`, `6b9a91a`, `79697a0`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

### Lê Văn Đức: 27 commit, 09/11–23/12

- **Harness RQ1 (09–10/11):** các lần chạy `run_rq1_*` (đầy đủ, kiến trúc, backbone thứ hai, kiểm thử vi sai), các script sinh bảng, xuất nhân chứng và gộp nhãn mệnh đề; backbone LLM có cache; mệnh đề tĩnh; test đi kèm.
- **Bài báo (16–17/11):** khoảng 25 bảng và hình của RQ1; mục thiết lập thực nghiệm và mục phát hiện sai lệch.
- **Báo cáo (25/11):** chương 5 (thực nghiệm), bảng mệnh đề đã gán nhãn.
- **Sửa theo đánh giá 07/12 (R6):** McNemar chính xác và khoảng tin cậy chính xác cho so sánh ghép cặp; benchmark 0.2 đánh khóa theo mã bài HumanEval.
- **Sửa theo đánh giá lần hai (N2, N6):** kiểm giả thiết tỷ lệ bằng nhau và độc lập của định luật hạt trên HumanEval+ và MBPP+; đếm lại các kết luận chính từ log thô, bảng truy vết, mã băm của log và nhãn.
- **Sửa theo góp ý 20/12 (việc 1, 2):** bảng báo nhầm trên mã gốc và mã in lại cho năm phương pháp, 69 và 168 hàm (C22, C22b); nêu điều kiện mã gốc ở mọi chỗ ghi 39–66% và 1,4–2,8 lần.
- **File và commit chính:** `run_rq1_*`, `emit_rq1_*`, `emit_grain_dependence`; `exp_conformance_detection.tex`; `Evidence/`. Commit `e30edf3`, `8f4d631`, `799225f`, `3b0b0d8`, `177c707`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

### Nguyễn Thành Đạt: 19 commit, 10/11–11/12

- **Harness RQ2 và judge (10–11/11):** rủi ro và độ phủ, đường biên của judge, ma trận mô hình sinh và judge, quét K, kết quả của gate, nhãn mệnh đề RQ2; baseline `arch_judge`; test đi kèm.
- **Bài báo (17–19/11):** bảng đường biên, bảng mô hình sinh và judge, bảng độ nhạy, hình rủi ro và độ phủ; ba mục đường biên của judge, phân tích độ nhạy, đánh đổi rủi ro và độ phủ.
- **Sửa theo đánh giá 07/12 (R3):** thang bốn mức văn bản ý định cho RQ2; xác nhận dòng RQ2 và RQ5 của bản đăng ký trước.
- **RQ5:** E4 lấy mẫu lại theo bài; so sánh judge cùng họ với mô hình sinh báo cáo ở mức thăm dò.
- **File và commit chính:** `run_rq2_riskcov`, `run_judge_frontier`, `emit_judge_frontier`; `exp_the_judges_frontier.tex`, `exp_risk_coverage_trade_off.tex`. Commit `3f69dd4`, `8f3ecfe`, `d5d512c`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

### Bùi Mạnh Cường: 21 commit, 11/11–18/12

- **Bộ tiêm lỗi (11/11):** cửa sau, vượt phạm vi, lỗi tinh vi, lỗi sát thực tế; chú thích đánh lừa và baseline phòng thủ cửa sau.
- **Expert và harness RQ3 (12–13/11):** sinh lại theo cấu trúc, bộ phát hiện lai; các lần chạy RQ3 (đánh lừa, phòng thủ, họ giữ lại, quy mô, nhiều seed, truy vấn tĩnh, tỷ lệ xuất hiện); 12 file test.
- **Bài báo (19–20/11):** hình mở đầu, các bảng và hình RQ3; mục phát hiện bất thường bằng sinh lại và mục nghiên cứu tình huống.
- **Sửa theo đánh giá 07/12 (R9):** năm họ cửa sau đa dạng và chú thích đánh lừa trung tính theo ngữ cảnh cho benchmark 0.2; truy vấn tĩnh trên các họ mới; xác nhận dòng RQ4 của bản đăng ký trước.
- **Sửa theo đánh giá lần hai (N7, F4, F5):** khôi phục benchmark 0.1 mà bài báo dùng; `shape_check` cho dạng cửa sau được tiêm; nhật ký thay đổi của bản đăng ký trước.
- **File và commit chính:** `Code/specmirror/corpus/inject/`; `run_rq3_*`; `exp_regeneration_based_anomaly_detection.tex`; `shape_check`. Commit `9bfa66e`, `88b8b36`, `5353d94`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

### Lê Duy Cương: 19 commit, 13/11–19/12

- **Harness RQ4 (13/11):** phân bổ Shapley, định tuyến chồng lấn, test đi kèm.
- **Bài báo (21–22/11):** bảng và hình RQ4; các mục hiệu năng, đóng góp của từng expert, thảo luận.
- **Báo cáo và hướng dẫn (25–27/11):** chương 6 (thảo luận), phụ lục B, tài liệu hướng dẫn sử dụng và bản PDF.
- **Slide (26/11, 13/12, 19/12):** bản trình bày chính và bản kết quả sơ bộ; cập nhật giả thiết định luật hạt, kết luận RQ1, giá trị p đã sửa; xuất PDF.
- **Sửa theo đánh giá 07/12 (R10, R11):** thay Shapley bằng phép bỏ từng expert theo lát dữ liệu; mẫu gán nhãn mù hai người, hướng dẫn gán nhãn, script tính kappa.
- **Sửa theo đánh giá lần hai:** công bố kết quả trên mọi hàm đã lưu và việc chỉ có một dạng cửa sau.
- **File và commit chính:** `run_rq4_shapley`; `exp_efficiency.tex`, `discussion.tex`; `Presentation/SpecMirror-HUST-VI.pptx`; `docs/huong-dan-gan-nhan.md`. Commit `c1269fa`, `0c91286`, `0e465f9`, `71bf846`.
- **Phần AI viết và cách kiểm:**
- **Xác nhận:** ☐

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
