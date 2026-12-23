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

Tổng hợp từ `git log` đến commit `79697a0` (23/12/2026) trên nhánh `main`, 211 commit. Cột "Phần AI viết và cách kiểm" do từng người tự ghi và xác nhận trước 12h00 ngày 24/12; ô còn trống nghĩa là chưa ghi.

| Thành viên | Commit | Thời gian | Việc đã làm | File hoặc commit chính | Phần AI viết và cách kiểm | Xác nhận |
|---|---|---|---|---|---|---|
| Trần Xuân Hương (`huongtx`) | 69 | 04/11–20/12 | Khung bài báo: tóm tắt, giới thiệu, phát biểu bài toán, chứng minh, hạn chế, kết luận. Báo cáo chương 1, 3, 7 và phụ lục A, C. Kế hoạch và nhật ký thực nghiệm. Bản đăng ký trước và việc đóng băng ngày 14/12. Giả thiết của Mệnh đề 2, phản ví dụ, cận hợp. Rút bài báo còn 11 trang. Giải trình góp ý, tự đánh giá, README, dựng PDF. | `Paper/tex/{abstract,intro,formulation,supp_proofs,threats,conclusion}.tex`; `PREREGISTRATION.md`; `REVIEW_RESPONSE.md`; `docs/`. Commit `5170b62`, `6574653`, `d30fe35`, `4582049`, `c9059de` | | ☐ |
| Bùi Thị Hoàng Lan | 19 | 04/11–23/12 | Ghi chú đọc ba bài báo gốc, so sánh và từ khóa, tìm hiểu mở rộng, brainstorm. Phần công trình liên quan, `ref.bib`, bảng so sánh. Báo cáo chương 2 và kiểm quy cách. Kiểm độ phủ tìm kiếm tài liệu. Ma trận tính mới và đề xuất nghiên cứu. Trích dẫn về judge nhạy với bề ngoài mã; gỡ 13 PDF không được phân phối lại. | `docs/P1…P3-*.md`; `Paper/tex/related.tex`; `ref.bib`; `Reference/novelty-matrix.md`; `Research/blueprint.md`. Commit `6687186`, `1799b06`, `f8c5050`, `3336b4e` | | ☐ |
| Phạm Việt Dũng | 37 | 05/11–23/12 | Cài đặt lõi SpecMirror: pipeline, router, gate, các expert, CPG, tái dựng đặc tả, sandbox, độ đo, baseline B1, B2, B4, B5. Bộ test nền. Báo cáo chương 4. SpecDrift-Bench 0.2. Lệnh `emit_all` dựng lại và kiểm mọi bảng. `INSTALL` và `REPRODUCE`. Sửa `emit_all` về script bị bỏ qua, sửa test hỏng trên Linux, ghi kết quả chạy trên Linux. | `Code/specmirror/`; `Code/tests/`; `emit_all`; `Code/INSTALL.md`. Commit `453ce10`, `30639df`, `bd11ceb`, `5d28672`, `6b9a91a`, `79697a0` | | ☐ |
| Lê Văn Đức | 27 | 09/11–23/12 | Harness và bảng của RQ1, backbone LLM, mệnh đề tĩnh. Mục thiết lập và mục phát hiện sai lệch của bài báo, báo cáo chương 5. McNemar chính xác và khoảng tin cậy chính xác. Kiểm giả thiết của định luật hạt trên HumanEval+ và MBPP+. Đếm lại các kết luận từ log, bảng truy vết, mã băm. Bảng báo nhầm ở hai định dạng (C22, C22b) và điều kiện mã gốc cho 39–66% và 1,4–2,8 lần. | `run_rq1_*`, `emit_rq1_*`, `emit_grain_dependence`; `exp_conformance_detection.tex`; `Evidence/`. Commit `e30edf3`, `8f4d631`, `799225f`, `3b0b0d8`, `177c707` | | ☐ |
| Nguyễn Thành Đạt | 19 | 10/11–11/12 | Harness RQ2 (rủi ro và độ phủ), đường biên của judge, ma trận mô hình sinh và judge, quét K, baseline `arch_judge`. Các mục đường biên, độ nhạy, rủi ro và độ phủ của bài báo. Thang bốn mức văn bản ý định cho RQ2. E4 lấy mẫu lại theo bài, so sánh cùng họ mô hình báo cáo ở mức thăm dò. | `run_rq2_riskcov`, `run_judge_frontier`, `emit_judge_frontier`; `exp_the_judges_frontier.tex`, `exp_risk_coverage_trade_off.tex`. Commit `3f69dd4`, `8f3ecfe` | | ☐ |
| Bùi Mạnh Cường | 21 | 11/11–18/12 | Bộ tiêm lỗi: cửa sau, vượt phạm vi, lỗi tinh vi, chú thích đánh lừa. Expert sinh lại theo cấu trúc và bộ phát hiện lai. Harness RQ3 và các bảng, hình. Mục sinh lại và nghiên cứu tình huống của bài báo. Năm họ cửa sau của benchmark 0.2. Khôi phục benchmark 0.1, `shape_check`, nhật ký thay đổi của bản đăng ký trước. | `Code/specmirror/corpus/inject/`; `run_rq3_*`; `exp_regeneration_based_anomaly_detection.tex`; `shape_check`. Commit `9bfa66e`, `88b8b36`, `5353d94` | | ☐ |
| Lê Duy Cương | 19 | 13/11–19/12 | Harness RQ4 (Shapley, định tuyến chồng lấn) và test. Các mục hiệu năng, đóng góp của từng expert, thảo luận của bài báo. Báo cáo chương 6, phụ lục B và tài liệu hướng dẫn. Thay Shapley bằng bỏ từng expert theo lát dữ liệu. Mẫu gán nhãn mù hai người, hướng dẫn gán nhãn, script kappa. Slide và bản PDF. | `run_rq4_shapley`; `exp_efficiency.tex`, `discussion.tex`; `Presentation/SpecMirror-HUST-VI.pptx`; `docs/huong-dan-gan-nhan.md`. Commit `c1269fa`, `0c91286`, `0e465f9`, `71bf846` | | ☐ |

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
