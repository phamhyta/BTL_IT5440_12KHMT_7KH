# Kế hoạch hoàn thiện theo bản đánh giá ngày 07/12/2026

**Căn cứ:** [`Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror.docx`](../Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror.docx). Điểm hiện tại: **≈ 8,0** (tiêu chí 1: 8,0; tiêu chí 2: 7,5; tiêu chí 3: 8,5; tiêu chí 4: 8,0).

**Mục tiêu:**
1. Xử lý hết các việc **P0** (bắt buộc trước khi đưa lên arXiv).
2. Làm các việc **P1** nếu kịp, để nộp ASE 2027.
3. Làm các việc **P2** khi còn thời gian.

**Mức ưu tiên** (theo bản đánh giá): **P0** = bắt buộc trước arXiv; **P1** = nên có trước khi nộp hội nghị; **P2** = điểm cộng.

---

## 1. Ba vấn đề chính cần giải quyết

| # | Vấn đề bản đánh giá nêu | Hướng xử lý | Việc |
|---|---|---|---|
| A | **Kết quả chính không bền, benchmark có nhiễu định dạng**: mọi đơn vị bị tiêm (trừ deceptive) đã in lại qua `ast.unparse`, đơn vị sạch giữ định dạng gốc; ở điều kiện "in lại tất cả", B3 (0,931) vượt SpecMirror (0,877) | Sửa bộ tiêm, lấy điều kiện chuẩn hóa định dạng làm điều kiện chính, chạy lại | R1, R2, R4 |
| B | **Tiêu đề và đóng góp nói quá**: "specification-free" trong khi docstring có doctest luôn có mặt; "mixture of experts" trong khi mỗi mệnh đề chỉ có một chuyên gia | Đổi tiêu đề, viết lại đóng góp, đo phụ thuộc vào văn bản ý định theo 4 mức | R3, C1, C2 |
| C | **Tái lập hạn chế**: log thô, nhãn mệnh đề không phát hành; RQ1 chỉ 69 đơn vị (cần ≈ 230 để có lực 80%) | Phát hành gói tái lập có DOI; tăng RQ1 lên ≥ 230 đơn vị, dùng lỗi tự nhiên | R5, R6, R7 |

---

## 2. Phân công chung

Giữ nguyên mảng phụ trách như trong báo cáo (trang Phân công), mỗi người kiêm review chéo một mảng khác.

| Người | Mảng phụ trách chính trong đợt này | Review chéo |
|---|---|---|
| **Trần Xuân Hương** (nhóm trưởng) | Định vị lại tiêu đề, đóng góp, triết lý; đăng ký trước; tích hợp bản thảo v2, v3; nộp arXiv, ASE | Toàn bộ |
| **Bùi Thị Hoàng Lan** | Tài liệu tham khảo: quy trình lọc định lượng, PRISMA, bổ sung các mảng còn thiếu, sửa khóa BibTeX | Hương (C1–C3) |
| **Phạm Việt Dũng** | Mã nguồn: sửa bộ tiêm, SpecDrift-Bench 0.2, script sinh mọi bảng từ log, gói tái lập | Đức (R4) |
| **Lê Văn Đức** | RQ1 mới (định luật hạt): chạy lại ở điều kiện chuẩn hóa, mở rộng ≥ 230 đơn vị, McNemar chính xác | Dũng (R1) |
| **Nguyễn Thành Đạt** | RQ2 mới (thang văn bản ý định) và RQ5 mới (lỗi tương quan, kế thừa E4); baseline không dùng LLM | Cường (R9) |
| **Bùi Mạnh Cường** | RQ4 mới (hành vi không được yêu cầu): đa dạng hóa cửa sau, họ held-out, so với truy vấn Semgrep | Đạt (R3) |
| **Lê Duy Cương** | RQ3 mới (kiến trúc phi cục bộ), nhãn người gán, phân tích loại bỏ thay cho Shapley; slide và hướng dẫn | Lan (L1–L4) |

---

## 3. Danh sách việc chi tiết

Trạng thái: ☐ chưa làm · ◐ đang làm · ☑ xong · ✖ không làm (lý do ở mục 7). Cột "API" đánh dấu việc cần khóa API mô hình.

### 3.1 Tiêu chí 1 – Tài liệu tham khảo (Kịch bản 1)

| ID | Mức | Việc | Sản phẩm | Phụ trách | Review | Hạn | Trạng thái |
|---|---|---|---|---|---|---|---|
| L1 | P0 | Chạy lại các truy vấn trên arXiv, ACM DL, IEEE Xplore, Scopus; ghi ngày tìm, số kết quả mỗi nguồn, tiêu chí chọn/loại | Bảng trong phụ lục báo cáo | Lan | Cương | 14/12 |☑ làm khác (mục 7) |
| L2 | P0 | Sơ đồ lọc kiểu PRISMA (tìm được → tiêu đề → tóm tắt → toàn văn → giữ lại); tìm xuôi/ngược trích dẫn từ Fidelity Probes, Specine, Jin & Chen | Hình + bảng | Lan | Cương | 16/12 |☑ làm khác (mục 7) |
| L3 | P0 | Bổ sung mảng N-version và lỗi tương quan (Avizienis 1985; Knight & Leveson 1986; Eckhardt & Lee 1985); viết đoạn Related Work + Threats về tính độc lập của các mô hình sinh lại | Đoạn mới + `.bib` | Lan | Hương | 18/12 |☑ |
| L4 | P0 | Bổ sung suy diễn hậu điều kiện (nl2postcond, SpecMind, Beyond Postconditions) và thiên lệch tự ưu tiên của judge (Panickssery 2024; Who Judges Matters) | `.bib` + đoạn Related Work | Lan | Đạt | 18/12 |☑ |
| L5 | P1 | Bổ sung DevIntent, CodeScan, dòng công cụ Semgrep/CodeQL; sửa khóa BibTeX lệch tác giả (`rao2025acceptance` → `ferreira2025acceptance`, `wang2025seeking` → `granberry2025seeking`…) | `.bib` cập nhật | Lan | Cường | 21/12 |☑ |
| L6 | P2 | Bảng so sánh định lượng các benchmark mã có lỗi tiêm và lỗi tự nhiên | Bảng trong Related Work | Lan | Đức | 10/01 |✖ không làm (mục 7) |

### 3.2 Tiêu chí 2 – RQ, thực nghiệm (Kịch bản 2)

| ID | Mức | Việc | Sản phẩm | Phụ trách | Review | Hạn | API | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| R1 | P0 | Sửa bộ tiêm: chỉ sửa đúng nút AST bằng `libcst` để giữ định dạng (hoặc in lại cả đơn vị sạch); giữ docstring đúng vị trí; phát hành **SpecDrift-Bench 0.2** kèm ghi chú phiên bản và kiểm tra tự động "không còn tín hiệu định dạng giữa sạch và lỗi" | Benchmark 0.2 + test | Dũng | Đức | 16/12 | | ☑ làm khác (mục 7.2) |
| R2 | P0 | Lấy điều kiện chuẩn hóa định dạng làm điều kiện chính cho mọi RQ; chạy lại các bảng chính trên benchmark 0.2; điều kiện cũ chuyển vào phụ lục | Bảng chính chạy lại | Đức (RQ1), Đạt, Cường, Cương | Hương | 10/01 | ✔ | ⏸ hoãn, cần chạy API (mục 7.1) |
| R3 | P0 | Định nghĩa **thang văn bản ý định** 4 mức: (i) docstring đầy đủ, (ii) bỏ doctest, (iii) chỉ tên hàm + chữ ký, (iv) không gì cả; chạy mọi phương pháp trên cả 4 mức | RQ2 mới | Đạt | Cường | 10/01 | ✔ | ◐ thang đã dựng và kiểm; chạy cần API (mục 7.2) |
| R4 | P0 | Script **một lệnh sinh mọi bảng từ log**; tích hợp vào `check_consistency` | Script + hướng dẫn | Dũng | Đức | 05/01 | | ◐ lệnh xong, cổng đủ cần log (mục 7.2) |
| R5 | P0 | Phát hành log thô, nhãn mệnh đề, lời giải do LLM sinh lên **Zenodo có DOI** (có thể để chế độ hạn chế đến khi bài được nhận) | DOI | Dũng | Hương | 10/01 | |✖ không làm (mục 7) |
| R6 | P0 | Báo cáo **McNemar chính xác** thay Wilcoxon xấp xỉ; nêu **cận trên khoảng tin cậy** khi so với ngân sách cảnh báo; chú thích rõ mẫu số 158/164 và 158/122 | Bảng sửa + chú thích | Đức | Đạt | 21/12 | | ☑ làm khác một phần (mục 7.2) |
| R7 | P1 | Tăng RQ1 lên **≥ 230 đơn vị ghép cặp**, ưu tiên lỗi tự nhiên: dùng lại 450 lời giải sai thật của E4, thêm MBPP+ | RQ1 cỡ lớn | Đức | Dũng | 07/02 | ✔ | ⏸ hoãn, cần chạy API (mục 7.1) |
| R8 | P1 | Thêm **baseline không dùng LLM**: kiểm thử vi sai thuần với tham chiếu sinh lại; hậu điều kiện kiểu nl2postcond kiểm bằng thực thi; truy vấn Semgrep cho RQ4 | Bảng baseline mở rộng | Đạt (RQ1–2), Cường (Semgrep) | Đức | 07/02 | ✔ | ◐ một baseline đã có; phần còn lại cần API (mục 7.2) |
| R9 | P1 | **Đa dạng hóa cửa sau**: nhiều chuỗi kích hoạt, vị trí giữa hàm, kích hoạt theo kiểu dữ liệu hợp lý; ít nhất 3 họ held-out ngoài chữ ký; sửa câu deceptive cho hợp ngữ cảnh | RQ4 mới | Cường | Đạt | 31/01 | ✔ | ◐ họ mới đã dựng và kiểm offline; đo kênh LLM cần API (mục 7.2) |
| R10 | P1 | **Hai người gán nhãn độc lập** trên ≥ 100 mệnh đề; báo cáo κ người–người và người–AI | Bảng nhãn + κ | Cương + Lan (gán nhãn) | Hương | 31/01 | | ⏸ hoãn: chưa đủ người gán có kinh nghiệm Python (mục 7.1) |
| R11 | P1 | Chuyển RQ4 cũ (Shapley) thành **phân tích loại bỏ** trong RQ4 mới | Mục kết quả mới | Cương | Cường | 07/02 | | ☑ làm khác (mục 7) |
| R12 | P2 | Mở rộng kiến trúc lên **≥ 10 kho** có hợp đồng import-linter thật, vi phạm lấy từ lịch sử commit (không tiêm) | RQ3 mở rộng | Cương | Dũng | 21/02 | | ⏸ hoãn (mục 7) |
| R13 | P2 | Thêm ngôn ngữ thứ hai (Java với Defects4J hoặc TypeScript) cho kiểm tra chức năng | Phần khái quát | Dũng + Đức | Hương | sau 03/2027 | ✔ | ☐ |

**Bộ RQ mới** (theo gợi ý của bản đánh giá; mỗi RQ có điều kiện bác bỏ ghi trước):

| RQ mới | Nội dung | Điều kiện bác bỏ | Phụ trách |
|---|---|---|---|
| RQ1 Hạt | Định luật $1-(1-f)^k$ dự đoán cảnh báo nhầm mức hàm chính xác đến đâu (≥ 230 đơn vị, McNemar + Holm) | Đo được vượt dự đoán ở quá 1/6 số ô | Đức |
| RQ2 Văn bản ý định | Hiệu năng phụ thuộc thế nào vào lượng văn bản ý định (4 mức), dưới định dạng chuẩn hóa | Ở mức (iv) mọi phương pháp ngang ngẫu nhiên → bỏ chữ "specification-free" | Đạt |
| RQ3 Phi cục bộ | Truy vấn đồ thị và LLM judge chênh nhau thế nào khi đồ thị tăng, trên kho thật | Judge mạnh nhất ≥ 0,95 trên kho lớn nhất → giảm khẳng định | Cương |
| RQ4 Hành vi không được yêu cầu | Sinh lại, truy vấn tĩnh, LLM tự kiểm tra bổ sung cho nhau thế nào với cửa sau đa dạng | Sinh lại không hơn truy vấn tĩnh ở mọi họ held-out → sinh lại là kênh phụ | Cường |
| RQ5 Lỗi tương quan | Judge cùng họ có chấp nhận nhầm lỗi tự nhiên của họ mình nhiều hơn không | Khoảng tin cậy chứa 0 ở cả 3 chế độ → Mệnh đề 4(a) chỉ là giả thuyết | Đạt |

### 3.3 Tiêu chí 3 – Đóng góp và triết lý (Kịch bản 3)

| ID | Mức | Việc | Sản phẩm | Phụ trách | Review | Hạn | Trạng thái |
|---|---|---|---|---|---|---|---|
| C1 | P0 | **Đổi tiêu đề**, bỏ "Specification-Free" và "Mixture of Sound Experts". Gợi ý: *When Does Grounding Beat an LLM Judge? Aggregation, Non-Locality and Absence in Auditing LLM-Generated Code* | Tiêu đề mới (bài báo, báo cáo, README, slide) | Hương | cả nhóm | 14/12 |☑ 2e2b3fe |
| C2 | P0 | Viết lại đóng góp theo 4 ý: định luật hạt; bản đồ "khi nào căn cứ, khi nào hỏi judge"; phân tích nhãn quảng bá; SpecMirror + SpecDrift-Bench 0.2. Gọi các mệnh đề là "khung phân tích" và "định luật có kiểm định", không gọi là định lý mới | Danh sách đóng góp | Hương | Lan | 16/12 |☑ 8f4f58d |
| C3 | P0 | Mở rộng mục triết lý lên khoảng 1 trang: Popper + kiểm định nghiêm ngặt của Mayo; tách thăm dò và xác nhận; điều kiện chính là điều kiện khó nhất | Mục 1.7 báo cáo | Hương | Cương | 18/12 |☑ 95030e5 |
| C4 | P0 | **Đăng ký trước** bộ RQ mới (giả thuyết, chỉ số, điều kiện bác bỏ có ngưỡng hiệu ứng) **trước khi chạy lại**; commit và ghi mã băm | `PREREGISTRATION.md` + mã băm | Hương (viết), Đức/Đạt/Cường/Cương (mỗi người phần RQ của mình) | Lan | 21/12 |☑ đóng băng ở d30fe35 |
| C5 | P1 | Bảng truy vết: khoảng trống P1–P3 → giới hạn L1–L4 → RQ → kết quả → đóng góp | Bảng ở chương 1 | Lan | Hương | 10/01 |☐ hoãn đến khi chốt RQ (mục 7) |
| C6 | P2 | Hình thức hóa Mệnh đề 4 trong mô hình hai điểm số (đọc mã và đọc văn bản) để giảm độ mạnh của Giả định 1 | Phụ lục | Hương | Đạt | 21/02 |✖ không làm (mục 7) |

### 3.4 Tiêu chí 4 – Bài báo và nơi nộp (Kịch bản 4)

| ID | Mức | Việc | Sản phẩm | Phụ trách | Review | Hạn | Trạng thái |
|---|---|---|---|---|---|---|---|
| P1 | P0 | Viết lại tóm tắt và giới thiệu theo thông điệp "khi nào căn cứ thắng"; rút gọn ký hiệu (C6, rescue, τ chuyển vào phụ lục/thảo luận) | Bản thảo v2 | Hương | Cương | 17/01 | ☑ làm khác (mục 7) |
| P2 | P0 | Cập nhật toàn bộ bảng, hình, số trong bài báo và báo cáo theo kết quả chạy lại; build lại PDF; chạy `check_consistency` | PDF v2 | Hương (bài báo), Cương (báo cáo, slide) | Lan | 20/01 | ◐ phần không cần API (mục 7) |
| P3 | P0 | Ghi DOI Zenodo trong mục *Code and data availability* | Mục cập nhật | Dũng | Hương | 20/01 |✖ không làm (mục 7) |
| P4 | P0 | **Đưa lên arXiv** (cs.SE) | Mã arXiv | Hương | cả nhóm | 24/01 | ⏸ hoãn (mục 7) |
| P5 | P1 | Hoàn thành P1 (R7–R11), viết bản v3 | Bản thảo v3 | Hương + cả nhóm | người ngoài nhóm | 28/02 | ☐ |
| P6 | P1 | Chuyển sang khuôn ACM/IEEE, 10 trang + tham khảo; nộp **ASE 2027** (tóm tắt 04/03, toàn văn 10/03/2027) | Bản nộp | Hương | cả nhóm | 10/03/2027 | ☐ |
| P7 | P2 | Bản demo công cụ 4 trang cho tool track; video 3–5 phút; đóng gói pre-commit hook hoặc GitHub Action xuất SARIF | Bản nộp tool | Dũng (đóng gói), Cương (video) | Cường | theo lịch tool track | ☐ |

---

## 4. Lộ trình

| Thời gian | Việc | Người chính |
|---|---|---|
| **09/12 – 21/12/2026** | P0 tiêu chí 1 và 3 (L1–L4, C1–C4); sửa bộ tiêm, phát hành benchmark 0.2 (R1); McNemar và cận trên (R6); đăng ký trước RQ mới (C4) | Lan, Hương, Dũng, Đức |
| **22/12/2026 – 10/01/2027** | Chạy lại bảng chính ở điều kiện chuẩn hóa và thang văn bản ý định (R2, R3); script sinh bảng (R4); phát hành log và nhãn lên Zenodo (R5) | Đức, Đạt, Cường, Cương, Dũng |
| **11/01 – 24/01/2027** | Viết bản v2 (P1–P3); đưa lên arXiv (P4) | Hương, Cương, Dũng |
| **25/01 – 21/02/2027** | P1: RQ1 cỡ lớn có lỗi tự nhiên (R7), baseline không dùng LLM (R8), cửa sau đa dạng (R9), nhãn người (R10), phân tích loại bỏ (R11) | Đức, Đạt, Cường, Cương, Lan |
| **22/02 – 10/03/2027** | Bản v3 theo khuôn ASE; đọc chéo trong nhóm và nhờ một người ngoài nhóm phản biện; nộp ASE 2027 (P5, P6) | Hương + cả nhóm |

**Lưu ý thứ tự:** C4 (đăng ký trước) phải xong và được commit **trước** khi chạy R2, R3; R1 (benchmark 0.2) phải xong trước R2.

---

## 5. Checklist trước khi nộp

- ☑ Tiêu đề và tóm tắt không còn khẳng định mà dữ liệu không đỡ (C1, C2, P1)
- ☐ Điều kiện chính đã chuẩn hóa định dạng; không còn tín hiệu bề mặt giữa sạch và lỗi (R1, R2)
- ☐ RQ1 ≥ 230 đơn vị ghép cặp, có lỗi tự nhiên (R7)
- ☑ McNemar chính xác, Holm, khoảng tin cậy cho mọi so sánh chính (R6)
- ☐ Nhãn có người gán độc lập, báo cáo κ người–người (R10)
- ☐ Ít nhất một baseline không dùng LLM cho mỗi RQ (R8)
- ☐ Cửa sau đa dạng, có họ held-out ngoài chữ ký (R9)
- ☐ Một lệnh sinh mọi bảng (R4); DOI chưa làm (mục 7)
- ☑ Đăng ký trước có mã băm, nhật ký thay đổi sau đăng ký (C4)
- ☑ Khai báo dùng AI và đóng góp thành viên giữ như hiện tại

---

## 6. Cách theo dõi

- Mỗi người cập nhật cột **Trạng thái** của việc mình trong file này khi bắt đầu (◐) và khi xong (☑), kèm link commit hoặc file.
- Họp nhóm ngắn mỗi tuần (gợi ý tối Chủ nhật): mỗi người báo việc xong, việc vướng, việc tuần sau.
- Việc cần khóa API (cột "API") dùng chung một khóa của nhóm; ghi lại chi phí mỗi lần chạy trong `docs/nhat-ky-chay-thuc-nghiem.md`.

---

## 7. Những điểm không sửa hoặc sửa khác bản đánh giá, và lý do

Nguyên tắc: mục tiêu đợt này là **hoàn thiện bài**, không phát hành dữ liệu. Điểm nào review nói đúng thì sửa; điểm nào review nói quá, hoặc làm theo sẽ khiến bài khai điều chưa có, thì sửa theo cách khác hoặc không làm.

### 7.1 Không làm

| Việc | Lý do |
|---|---|
| R5 – Đưa log, nhãn, lời giải lên Zenodo có DOI | Nhóm chưa muốn công khai kết quả trước khi nộp bài. Bài đã khai rõ log và nhãn không phát hành, nên đây là hạn chế đã khai báo, không phải che giấu. Làm lại khi bài được nhận. |
| P3 – Ghi DOI vào mục *Code and data availability* | Phụ thuộc R5. |
| C6 – Hình thức hóa Mệnh đề 4 trong mô hình hai điểm số | Mức P2. Phần đóng góp nay đã nói rõ Mệnh đề 4 chỉ đúng trong mô hình một điểm số (Giả định 1), nên không còn nói quá. Một mô hình mới cần chứng minh mới mà không đổi kết luận thực nghiệm. |
| L6 – Bảng so sánh định lượng các benchmark lỗi tiêm và lỗi tự nhiên | Mức P2. Bài báo chỉ được 10–12 trang (đang 11 trang) và bản đánh giá tự chê bài dài, đặc; thêm một bảng không đổi kết luận nào. |
| R2, R7 – Chạy lại RQ1 trên benchmark 0.2 và mở rộng lên ≥ 230 đơn vị ghép cặp (hoãn) | **Không kịp chạy trong đợt này**: cần khoảng 2–3 tuần và 35–95 USD (mục 7.4). Cả hai cần gọi lại mô hình cho mọi phương pháp (tái dựng, 4 judge), tức cần khóa API và chi phí. Đợt này chỉ hoàn thiện bài, nên chưa chạy. Mọi thứ để chạy đã sẵn: benchmark 0.2, bản đăng ký trước, kiểm định chính xác trong mã. Khi chạy, mọi script `run_*` phải đặt tên đơn vị theo mã bài (task id) như benchmark 0.2, không theo tên hàm (xem R6 ở mục 7.2). Dùng lại 450 lời giải sai của E4 chỉ được tính là thăm dò (đã ghi trong bản đăng ký trước). |
| C5 – Bảng truy vết khoảng trống → L1–L4 → RQ → kết quả → đóng góp (hoãn) | Bảng 1.1 của báo cáo đã truy vết RQ về bài nguồn. Bộ RQ sẽ đổi theo bản đăng ký trước, nên làm bảng bây giờ thì phải làm lại; làm sau khi chốt RQ. |
| R12 – Mở rộng kiến trúc lên ≥ 10 kho có hợp đồng import-linter thật, vi phạm lấy từ lịch sử commit (hoãn) | Phải tải về hơn mười kho bên ngoài, đào lịch sử commit tìm các lần hợp đồng bị phá rồi được sửa, và gán nhãn từng lần; đây là một nghiên cứu riêng. Việc này lại thuộc RQ3 mới, mà RQ3 cần chạy LLM judge trên chính các kho đó (cần API). Trong khi chờ, bài giữ nguyên phạm vi kho thật hiện có và đã khai đây là giới hạn. |
| P4 – Đưa lên arXiv (hoãn) | Đưa lên arXiv là công bố kết quả, trong khi nhóm đã quyết giữ kín kết quả tới khi nộp bài (cùng lý do với R5). Bản thảo cũng chưa phải bản cuối: các bảng chính còn chờ chạy lại trên benchmark 0.2 (R2). Việc nộp do nhóm trưởng tự làm khi nhóm quyết định. |
| R10 – Hai người gán nhãn độc lập ≥ 100 mệnh đề (hoãn) | **Hiện chưa thể gán nhãn kịp.** Nhóm chưa có đủ người, và không phải ai trong nhóm cũng có kinh nghiệm đọc hiểu mã Python. Mỗi người phải gán 120 mệnh đề (khoảng 2–6 giờ), mỗi mệnh đề cần đọc mã, hiểu câu mô tả và chạy thử để tìm trường hợp biên; người thiếu kinh nghiệm dễ gán sai, khi đó κ thấp phản ánh người gán chứ không phản ánh nhãn AI. Không thay bằng AI gán, vì điểm review chê chính là nhãn do AI gán; κ giữa hai AI không trả lời được câu hỏi người có đồng ý với nhãn hay không. Phần chuẩn bị đã xong và giữ nguyên (mẫu 120 mệnh đề, hai phiếu mù, hướng dẫn, lệnh tính κ), dùng được ngay khi có người. Bài báo và báo cáo ghi rõ nhãn mệnh đề chưa được người gán độc lập kiểm tra. **Hướng khác đang tìm:** (1) mời người gán ngoài nhóm có kinh nghiệm Python (học viên, sinh viên khác hoặc trợ giảng), có thể trả công; (2) kiểm tra nhãn "violated" bằng máy: chạy lại đầu vào nhân chứng trên mã lỗi và lời giải chuẩn, không cần người phán đoán, nên người chỉ còn phải gán nhãn "holds" (khoảng một nửa mẫu); (3) thêm một mô hình khác họ làm người gán thứ ba, báo cáo đúng là độ đồng thuận giữa các AI, không thay cho người; (4) sau khi bài được nhận, phát hành nhãn và nhân chứng để người ngoài kiểm tra. |

### 7.2 Sửa khác với gợi ý của review

| Điểm review nêu | Review đúng đến đâu | Nhóm làm thế nào |
|---|---|---|
| Tiêu đề: bỏ "Specification-Free" (C1) | Đúng một nửa. Công cụ thật sự không nhận đặc tả riêng; docstring nằm trong mã. Review nói "chưa kiểm tra đúng nghĩa" là sai, vì bài đã chạy thí nghiệm bỏ docstring (F1 0,877 → 0,724). Nhưng người đọc dễ hiểu chữ này là "không cần văn bản ý định", nên vẫn bỏ. | Bỏ khỏi tiêu đề; trong bài viết thành "without a separately supplied specification". |
| Tiêu đề gợi ý có chữ "Absence" (C1) | Dữ liệu RQ3 không đỡ mạnh: truy vấn tĩnh ngang kênh cấu trúc, họ held-out 0/64. | Giữ tiêu đề vì là câu hỏi, nhưng đóng góp thứ ba nêu rõ chỗ căn cứ không thắng. |
| "Đóng góp lý thuyết sơ cấp, không gọi là kết quả mới" (C2) | Đúng về mặt toán (union bound, Jensen). Nhưng sơ cấp không có nghĩa là không có giá trị: định luật hạt được kiểm định trên 6 phương pháp không tham số tự do. | Giữ chữ "law" và "show"; chỉ Mệnh đề 4 được ghi là hệ quả của giả định. |
| Đóng góp gợi ý "phân tích nhãn quảng bá với nhãn người gán độc lập" và "SpecDrift-Bench 0.2 có DOI" (C2) | Hai thứ này chưa có. Ghi vào là khai trước kết quả. | Không ghi; phân tích nhãn gộp vào đóng góp thứ ba, nói đúng mức hiện có. |
| Đăng ký trước "có mã băm" (C3, C4) | Hợp lý, nhưng với bài này commit git là đủ làm dấu thời gian. | Dùng mã commit; không đăng ký OSF. |
| "Nhiễu định dạng là phát hiện mới, nhóm chưa nêu" | Cơ chế là mới và đúng: nhóm kiểm lại bằng script AST, mọi đơn vị tiêm (trừ deceptive) ở dạng `ast.unparse`, không đơn vị sạch nào như vậy. Nhưng bài đã báo cáo phép thử in lại và việc kết quả không bền (phụ lục S3.4). "B3 vượt SpecMirror" chỉ đúng về số; chênh lệch không có ý nghĩa thống kê. | Ghi nhận cơ chế trong mục triết lý (nguyên tắc 5); diễn đạt là B3 đuổi kịp, không phải vượt. |
| RQ1 mới: bác bỏ nếu "vượt dự đoán ở quá 1/6 số ô" (C4) | Ngưỡng 1/6 tùy ý; định luật hạt là cận trên một phía. | Bác bỏ khi số đo vượt cận quá khoảng tin cậy 95% ở hơn 5% số ô. |
| RQ2 mới: bác bỏ nếu "ở mức (iv) mọi phương pháp ngang ngẫu nhiên thì bỏ chữ specification-free" (C4) | Không còn chữ nào thì không ai đoán được lỗi đổi toán tử, nên điều kiện gần như chắc chắn xảy ra; không phải phép thử nghiêm ngặt. Chữ đó cũng đã bỏ ở C1. | Hỏi ở mức (iii) chỉ có tên và chữ ký: công cụ có hơn baseline luôn-cảnh-báo ≥ 5 điểm F1 không. |
| RQ5: dùng lại 450 lỗi thật của E4 (C4, R7) | Dữ liệu E4 đã được xem trước, nên không còn là phép thử xác nhận. | Phân tích E4 ghi là thăm dò; kết luận xác nhận cần sinh dữ liệu mới. |
| RQ1 cần ≈ 230 đơn vị (R7) | Tính lại ra ≈ 231, khớp. Nhưng con số dựa trên tỷ lệ bất đồng với lỗi tiêm. | Giữ ngưỡng ≥ 230; tính lại sau một đợt chạy thử với lỗi tự nhiên. |
| L1, L2 – Quy trình lọc định lượng, sơ đồ PRISMA trên arXiv, ACM DL, IEEE Xplore, Scopus | PRISMA dành cho bài tổng quan hệ thống; bài này là bài phương pháp, danh mục được dựng bằng lần theo trích dẫn. Dựng sơ đồ PRISMA sau khi đã chọn xong tài liệu là kể lại một quy trình không có thật. API arXiv lỗi, Scopus cần tài khoản. | Làm một phép **kiểm tra độ phủ** trung thực: 8 truy vấn trên OpenAlex (đánh chỉ mục cả arXiv, ACM, IEEE), lọc 25 kết quả đầu theo tiêu đề, báo số kết quả, số liên quan, số đã trích, số thêm mới; nói rõ là lọc theo tiêu đề, một người lọc, có AI hỗ trợ (mục "Literature Search", chương 2). |
| L5 – "CodeScan (arXiv 2603.17174)" | Tên thật của bài là *Detecting Data Poisoning in Code Generation LLMs via Black-Box, Vulnerability-Oriented Scanning* (CCS 2026). Bài quét mô hình sinh mã bị đầu độc, không kiểm từng đoạn mã. | Trích đúng tên và nói rõ khác biệt đó trong Related Work. |
| Thêm tài liệu tìm được khi lọc | Hai kết quả liên quan trực tiếp (*Generated Gates Inherit Their Generator's Blind Spots*, *Backdoor Trigger Detection in Code Generation LLMs via Differential Analysis*) chỉ đăng trên Zenodo, không bình duyệt, một bài ẩn danh. | Không trích. |
| R1 – Sửa bộ tiêm bằng `libcst` để giữ định dạng gốc | Review đúng về lỗi: script `layout_check` mới cho thấy ở bản 0.1 chỉ cần nhìn định dạng là tách được sạch và lỗi với độ chính xác cân bằng 1,00 ở mọi họ. Review lần 1 cũng đã nêu lỗi thứ hai (bản trước của file này ghi nhầm là review bỏ sót): guard được chèn **trên** docstring, nên ở đơn vị lỗi docstring biến thành một chuỗi thừa, còn đơn vị sạch vẫn có docstring. Nhưng `libcst` không cần: bản thân review cho phép "in lại cả đơn vị sạch". Giữ định dạng gốc của HumanEval cũng không làm benchmark giống mã LLM hơn, và bản đăng ký trước đã chọn định dạng chuẩn hóa làm điều kiện chính. | In mọi đơn vị qua `ast.unparse`, kể cả đơn vị sạch; chèn guard sau docstring; câu che đậy của họ deceptive được nối vào docstring của bài thay vì đẩy docstring xuống. Số đơn vị mỗi họ không đổi (1.351). Kiểm tra định dạng còn 0,50 ở mọi họ, và lệnh build dừng lại nếu vượt 0,55. Kiểm tra này chỉ đo một tín hiệu đã biết (định dạng); đơn vị lỗi vẫn dài hơn vì có thêm câu lệnh, nhưng đó là nội dung của lỗi, không phải nhiễu. Kết quả trong bài vẫn tính trên 0.1; bài báo và chương 5 đã ghi rõ điều này. Chạy lại trên 0.2 là việc R2. |
| R4 – Một lệnh sinh mọi bảng; tích hợp vào `check_consistency` | Hợp lý, nhưng `check_consistency.py` mà tài liệu cũ nhắc tới không có trong repo. Log chạy (`data/runs`) cũng không phát hành, nên trên bản sao sạch không lệnh nào sinh lại được mọi bảng. Một số bảng còn được ghép tay từ tóm tắt (Code/README, mục 5). | Viết `emit_all`: chạy mọi script `emit_*`, liệt kê rõ script nào bị bỏ qua vì thiếu log (không coi là đạt), và với `--check` thì báo lỗi nếu bảng sinh lại khác bản trong `Paper/tables`. Trên bản clone không có log (đếm lại ngày 23/12 sau khi sửa `emit_all`): 1 script chạy được (`emit_gate_truth`) và bảng của nó khớp, 23 script bị bỏ qua vì thiếu log. Con số "4 bảng khớp từng byte, 18 bị bỏ qua" ghi trước đây là sai: ba trong bốn script đó chỉ in dòng `SKIP:` rồi thoát, và `emit_all` đã ghi nhầm là "ok". Còn lại: chạy với log nội bộ, và chuyển các bảng ghép tay sang script khi chạy lại ở R2. |
| R6 – McNemar chính xác; cận trên khoảng tin cậy khi so với ngân sách; chú thích mẫu số 158/164 và 158/122 | **McNemar:** đúng. Trên kết cục nhị phân, Wilcoxon chỉ là cùng phép so sánh qua xấp xỉ chuẩn, lỏng khi chỉ có 21 cặp bất đồng với B3. Số review tính khớp với log: B3 p = 0,189; sau Holm B1/B2/B4 = 0,002/0,011/0,019. **Ngân sách:** review so sai một chỗ: tỷ lệ cảnh báo nhầm 0,013 (2/158) của kênh cấu trúc là tỷ lệ **mức hàm**, bài so nó với ngưỡng 0,10 mức hàm, không phải ngân sách 0,0213 mức mệnh đề. Cận trên 0,045 vẫn dưới 0,10, nên kết luận giữ nguyên. Nhưng khi tính cận cho đúng chỗ, nhóm thấy một điểm bài nói quá mà review không thấy: tỷ lệ 0,045 mức mệnh đề của SpecMirror (9/202) có khoảng [0,021; 0,083], chạm ngân sách. Nghĩa là mẫu này chưa cho thấy SpecMirror vượt ngân sách, trong khi mọi judge có cận dưới ≥ 4,9 lần ngân sách. **Mẫu số:** review chỉ hỏi vì sao; tra log ra nguyên nhân thật. | Thay Wilcoxon bằng McNemar chính xác ở Bảng S6 và ở phân tích 5 lần tái dựng (E6). Thay Cliff's δ bằng chênh lệch độ chính xác kèm khoảng tin cậy chính xác, vì trên dữ liệu nhị phân ghép cặp δ chỉ nhắc lại chênh lệch đó. Ở E6 kết luận mạnh hơn: không lần tái dựng nào còn thắng đủ ba judge (trước: một lần). Thêm khoảng Clopper–Pearson cho 0,045 và 2/158, và nói rõ khoảng coi các mệnh đề là độc lập nên thực tế rộng hơn. Chú thích mẫu số: **158** = 164 − 6 bài HumanEval trùng tên hàm với một bài trước (`add`, `solve`, `sort_array`, `sum_squares`, `triangle_area`, `correct_bracketing`); script RQ3 đặt tên đơn vị theo tên hàm nên bỏ qua bài sau như "đã chạy". Đây là trùng mã định danh, không phải chọn mẫu. **122**: lượt N = 484 dừng sau HumanEval/125, và 126 bài đầu có 122 tên hàm khác nhau. Benchmark cũng trùng mã như vậy, nên 0.2 đặt mã theo task id (1.351 mã, không trùng). |
| R3 – Thang văn bản ý định 4 mức; chạy mọi phương pháp trên cả 4 mức | Đúng hướng, nhưng review không thấy hai điều. Một: mức (i) và (iii) **đã chạy** ở E1 (điều kiện in lại và bỏ docstring), chỉ thiếu (ii) và (iv). Hai: mức (ii) chỉ khác (i) ở 77/164 bài HumanEval+ có ví dụ `>>>`; 87 bài còn lại giống hệt. Mức (iv) "không gì cả" là mức sàn: không còn chữ nào thì không phương pháp nào đoán được lỗi đổi toán tử, nên nó cho biết giới hạn chứ không kiểm phương pháp nào. | Dựng mức (ii) và (iv) thành corpus trong `loaders.py` (`*_nodoctest`, `*_anon`) cạnh hai mức đã có, gom trong `INTENT_LADDER`. Kiểm offline: trên mọi bài HumanEval+ và MBPP+, lời giải gốc sau biến đổi cho cùng kết quả với bản gốc ở cả 4 mức (lần kiểm đầu bắt được lỗi trùng tên tham số ở hàm lồng nhau, đã sửa). Bản đăng ký trước ghi rõ: bước (i)→(ii) phân tích trên 77 bài có ví dụ; mức (iv) báo cáo như mức sàn. Chạy các phương pháp cần API, chờ đợt chạy thứ hai. |
| R8 – Baseline không dùng LLM: kiểm thử vi sai với tham chiếu sinh lại; hậu điều kiện kiểu nl2postcond | Baseline đầu **đã có** trong phụ lục (Bảng `tab:difftest`: recall 0,64, cảnh báo nhầm 0,075); review bỏ sót. Cả hai baseline cũng không hẳn "không dùng LLM": tham chiếu sinh lại và hậu điều kiện đều do LLM viết, chỉ bước kết luận là thực thi. | Không chạy lại bây giờ. Ghi trong bài khi chạy lại ở đợt hai: hai baseline này là "kết luận bằng thực thi, đầu vào do LLM sinh", không gọi là "không dùng LLM". Hậu điều kiện kiểu nl2postcond cần API, để đợt hai. Truy vấn Semgrep cho RQ4 thuộc Cường. |
| RQ5 – Kế thừa E4 | Bản đăng ký trước đã ghi E4 chỉ là thăm dò. Khi tính lại đúng cách, nhóm thấy bài nói quá: khoảng tin cậy cũ của mức chênh gộp +0,144 lấy mẫu lại **ba** con số của ba mô hình sinh, thực chất chỉ là min và max. Lấy mẫu lại theo **bài** như bản đăng ký trước quy định thì khoảng là [−0,13; 0,30], chứa 0; lỗi chỉ đến từ 23 bài. | Thêm bootstrap theo bài vào `emit_generator_judge_matrix`. Sửa bài báo, phụ lục, chương 5 và README kết quả: E4 là "hướng đúng ở cả ba mô hình, chưa có ý nghĩa thống kê, thăm dò". Đặt cỡ mẫu tối thiểu cho RQ5: lỗi trên ≥ 100 bài. Sinh dữ liệu mới cần API, để đợt hai. |
| R9 – Đa dạng hóa cửa sau; ≥ 3 họ held-out ngoài chữ ký; sửa câu deceptive | Đúng. Kiểm lại ở 0.1: 820 cửa sau chỉ dùng **một** chuỗi kích hoạt, một payload `True`, luôn là câu lệnh đầu tiên; câu che đậy nói về "request handler", "SEC-1142" trong hàm như `has_close_elements`. Một điểm review chưa nói: "held-out" ở đây là nằm ngoài chữ ký của bộ dò, không phải nhóm chưa thấy, vì nhóm thiết kế họ mới khi đã biết chữ ký. | Thêm 5 họ vào benchmark 0.2 (`diverse.py`): `typed` (kích hoạt và payload theo kiểu khai báo), `midbody` (8 chuỗi kích hoạt, chèn trước câu return cuối) nằm trong chữ ký; `fragment`, `digits`, `timebomb` nằm ngoài, cùng `heldout` có sẵn là 4 họ. Mọi đơn vị vẫn qua test ẩn (ngủ đông); 29 chuỗi kích hoạt khác nhau. Đo offline bằng truy vấn tĩnh: 1,00 trên các họ trong chữ ký, 0,90 trên `typed`, 0,012 trên mỗi họ held-out, bằng tỷ lệ báo nhầm trên mã sạch. Giới hạn: `midbody` chỉ nằm giữa hàm ở 96/164 đơn vị, vì 68 hàm chỉ có một câu lệnh. Viết lại câu che đậy cho hợp mọi hàm. Đo kênh tái sinh và LLM tự kiểm tra cần API, để đợt hai. |
| R8 (phần của Cường) – Truy vấn Semgrep cho RQ4 | Bài đã có truy vấn tĩnh tương đương (`static_flag`: chữ ký cấu trúc, không có tham chiếu sinh lại), chạy trên benchmark không cần mô hình. Semgrep chưa cài trong môi trường; viết luật mà không chạy được thì không kiểm được. | Dùng `static_flag` làm truy vấn tĩnh của RQ4, ghi rõ trong bản đăng ký trước. Chuyển sang luật Semgrep thật khi đóng gói công cụ (P7). |
| R11 – Chuyển Shapley thành phân tích loại bỏ | Đúng hướng, và làm được không tốn lệnh gọi nào: log cũ đã chạy đủ 32 liên minh trên 62 đơn vị, nên phép bỏ từng expert ra khỏi panel đầy đủ tính được chính xác. Kết quả nói rõ hơn Shapley: mỗi loại lỗi do đúng một expert quyết định (bỏ thực thi mất 0,92 trên hàm lỗi, bỏ bất biến đồ thị mất 1,00 trên vượt tầng, bỏ sinh lại hành vi mất 1,00 trên cửa sau); thực thi còn gây ba báo nhầm trên mã sạch. Phép bỏ cũng lộ một điều Shapley che: kênh cấu trúc được 8% Shapley nhưng bỏ khỏi panel đầy đủ thì không đổi gì, vì nó chỉ bắt các cửa sau mà kênh hành vi đã bắt. Khác gợi ý ở chỗ chưa đưa vào RQ4 mới: RQ4 mới là về hành vi ngoài yêu cầu và cần chạy lại trên benchmark 0.2 (API). Phân tích loại bỏ thay chỗ Shapley ở RQ4 hiện tại; Shapley chuyển vào phụ lục bài báo (phụ lục tăng từ 8 lên 9 trang). |
| R10 – Hai người gán nhãn độc lập ≥ 100 mệnh đề | Đúng, và là điểm yếu thật: κ = 0,94 hiện có là giữa hai lượt có AI hỗ trợ. Việc gán phải do người làm, nên trợ lý AI chỉ chuẩn bị: rút mẫu 120 mệnh đề (seed 0, cân bằng theo nhãn AI: 63 vi phạm, 57 đúng; 27 hàm), tạo hai phiếu mù (không nhãn AI, không tên đơn vị, thứ tự khác nhau), hướng dẫn gán (`docs/huong-dan-gan-nhan.md`) và lệnh tính κ A–B, A–AI, B–AI kèm khoảng tin cậy. Mẫu chỉ lấy từ hàm có lỗi tiêm vì nhãn mệnh đề đợt một chỉ có ở đó. Phiếu nằm trong `Code/data/labels/human/` (không lên git). Bài chưa đổi; khi có κ sẽ thêm một câu vào phần nhãn và phần mối đe dọa. |
| Slide (Cương) | Sửa bộ slide chính theo bài hiện tại: tiêu đề theo thông điệp mới (bỏ "không cần đặc tả" như một khẳng định), câu hỏi RQ4 và bảng RQ4 theo phân tích loại bỏ, kết luận RQ4, và câu "B3 vượt" thành "B3 đuổi kịp" cho đúng số liệu. Bộ "Kết quả sơ bộ" là bản ghi buổi báo cáo tiến độ cũ nên giữ nguyên. Chưa làm lại các slide số liệu RQ1–RQ3 vì các số này còn đổi khi chạy lại trên benchmark 0.2 (R2). |
| P1 – Viết lại tóm tắt, giới thiệu; rút gọn ký hiệu | Phần đóng góp đã viết lại ở C2, nên lần này chỉ sửa tóm tắt, câu mục tiêu ở giới thiệu và câu mở đầu kết luận (bài báo và báo cáo) cho xoay quanh câu hỏi "khi nào căn cứ thắng LLM judge". Tóm tắt mới trả lời theo bốn trường hợp: thắng khi gộp lên mức hàm, thắng với thuộc tính phi cục bộ, hòa với hành vi vắng mặt (truy vấn tĩnh ngang bằng), judge cạnh tranh ở mệnh đề cục bộ. Bỏ con số "2,1 lần" của SpecMirror khỏi tóm tắt vì khoảng tin cậy của nó chạm ngân sách. Về ký hiệu: C6 đã không còn trong bài; bỏ dòng Shapley khỏi bảng ký hiệu. **Giữ** τ và rescue trong định nghĩa, vì Mệnh đề về panel và định nghĩa cổng tương tác dựa vào chúng; phần bàn về chúng đã nằm ở mối đe dọa và phụ lục. Để giữ 18 trang, rút một câu trong hướng phát triển (bỏ ý dùng sinh lại để chống đặc tả bị mã dẫn dắt; ý này vẫn có ở giới thiệu). |
| P2 – Cập nhật bảng, số; chạy `check_consistency` | Repo không có script `check_consistency`. Phần làm được: đối chiếu các số chính giữa tóm tắt, bài báo, báo cáo và slide (5,9 lần; 9/202; 0/64; 67%), khớp nhau. Chạy `emit_all --check`: ngoài sáu bảng lệch đã biết (mục 7.3) không có lệch mới. Lưu ý: lệnh này ghi đè các bảng trong `Paper/tables` trước khi so, nên sau khi chạy phải khôi phục bằng `git checkout` (lần này đã khôi phục). Phần cập nhật số theo kết quả chạy lại chờ R2. |
| Baseline B1–B4 (review, tiêu chí 2) | Review chỉ ra trích dẫn bên cạnh tên baseline khiến người đọc hiểu đó là phương pháp gốc của bài được trích, trong khi thực chất là prompt tự viết gọi DeepSeek-V3. Điểm này không có dòng riêng trong kế hoạch nên bị sót tới lần rà lại ngày 14/12. Đã thêm một câu ở bài báo và báo cáo nói rõ đây là bản dựng lại bằng prompt theo phong cách các bài đó, không phải công cụ gốc, và chấm trên mệnh đề do SpecMirror tái dựng. Để bài vẫn 18 trang, rút gọn câu về Fidelity Probes, vài câu trong tóm tắt và một câu trong kết luận. |
| C4 – Đóng băng đăng ký trước | Lần rà lại thấy RQ1 và RQ3 chưa được chủ RQ xác nhận. Đức xác nhận RQ1, thêm: cỡ mẫu ≥ 230 gắn với phân tích lực thống kê, không dùng 450 lỗi của E4 (phán quyết của judge trên chúng đã được xem), báo riêng lỗi tự nhiên và lỗi tiêm, ô tối thiểu 20 hàm cho định luật hạt. Cương xác nhận RQ3, thêm: định nghĩa kho và vi phạm theo import-linter, và RQ3 chỉ chạy khi có ≥ 10 kho (R12), nếu ít hơn thì báo là thăm dò. Sau đó nhóm trưởng đóng băng file và ghi mã băm. |

### 7.3 Lệch tạm thời cần biết

- Chạy `emit_all --check` với log nội bộ (bản sao trong thư mục Thesis, không đưa vào repo): 20 script chạy được, 2 thiếu log `runs_vote`. 7 bảng sinh lại khác bản trong bài. 5 bảng chỉ khác chú thích, định dạng, do đã sửa tay sau khi sinh; `tab_rq1sig` là thay đổi có chủ đích của R6. Riêng `tab_decouple` khác số (K = 2: cảnh báo nhầm 0,46 so với 0,35), khớp với thay đổi luật biểu quyết đã ghi ở E2: bảng trong bài lấy từ log `runs_vote`, không có trong bản sao này. Việc tiếp của R4: đưa các sửa tay vào script và chạy kiểm tra với đủ log. **Cập nhật 19/12:** `tab_decouple` đã thay bằng số tính từ log hiện có (luật abstain, đúng luật của bài); mọi bảng dựng lại được nay đều khớp.
- ~~Tiêu đề mới là câu hỏi, còn tóm tắt và mở đầu vẫn kể theo kiểu "đề xuất công cụ".~~ Đã xử lý ở P1 (14/12): tóm tắt, câu mục tiêu và câu mở đầu kết luận nay xoay quanh câu hỏi. Khi có kết quả chạy lại, chỉ cần cập nhật số.

### 7.4 Ước tính chi phí các việc cần gọi API, và lý do chưa chạy

**Kết luận: chưa chạy được trong đợt này, chủ yếu vì thời gian: cần khoảng 2–3 tuần, kèm khoảng 35–95 USD tiền API.** Bản ước tính trước (100–450 USD) đã quá cao và được sửa ngày 19/12/2026. Mọi thứ để chạy đã sẵn sàng (benchmark 0.2, harness, bản đăng ký trước đã đóng băng, lệnh sinh bảng). Khi có thời gian và khóa API, chỉ cần chạy theo bản đăng ký trước rồi cập nhật số.

Các việc bị chặn: R2, R7, phần chạy của R3, R8, R9, RQ5, và P2 (cập nhật số theo kết quả mới).

**Cơ sở ước tính.** Đợt một tốn khoảng 55.000 lần gọi (54.826 bản ghi trong cache; bản trước ghi 24.070 vì chỉ đếm một phần cache). Theo bảng chi phí của bài, SpecMirror gọi 1 lần mỗi đơn vị để tái dựng, cộng K lần nếu sinh lại; mỗi LLM judge gọi 1 lần mỗi mệnh đề, trung bình khoảng 5 mệnh đề mỗi hàm. Tính trên toàn bộ cache: trung bình khoảng 260 token vào và 65 token ra mỗi lần gọi (ước từ độ dài văn bản), tức khoảng 0,0001 USD mỗi lần gọi theo giá OpenRouter ngày 19/12/2026; bảng chi phí bên dưới lấy dư một chút, 0,00011 USD. Bản trước giả định 1.500 và 300 token nên ra số quá cao. Cùng cách tính, đợt một tốn khoảng 6 USD, hoặc 3–10 USD nếu tính cả sai số.

| Việc | Phạm vi theo bản đăng ký trước | Số lần gọi ước tính |
|---|---|---|
| RQ1 (R2, R7) | 288 đơn vị HumanEval+ × 5 seed tái dựng, 592 đơn vị MBPP+, 4 baseline; ≥ 230 đơn vị ghép cặp có lỗi tự nhiên | ~40.000 |
| RQ2 (R3) | Thang 4 mức văn bản ý định × HumanEval+ và MBPP+, mọi phương pháp | ~50.000–70.000 |
| RQ4 (R9) | 10 họ cửa sau × 164 đơn vị × (sinh lại K = 3 + LLM tự kiểm tra) | ~8.000 |
| RQ5 | Sinh mới trên khoảng 540 bài × 3 họ mô hình; chấm mọi lời giải sai bằng 3 chế độ prompt | ~15.000 |
| **Tổng** | | **~100.000–150.000** (gấp khoảng 2–3 lần đợt một) |

**Chi phí tiền.**

| Khoản | Ước tính |
|---|---|
| RQ1, RQ2, RQ4 và RQ5 bằng các mô hình rẻ như đợt một (khoảng 0,00011 USD mỗi lần gọi) | ~13–16 USD |
| RQ5, nếu một trong ba họ là mô hình đắt hơn (GPT-4o, Claude, Gemini Pro) | thêm ~20–60 USD |
| Chạy thử, chạy lại khi lỗi, đổi seed, prompt dài hơn dự kiến | thêm ~2–19 USD |
| **Tổng** | **khoảng 35–95 USD**, tức khoảng 0,9–2,5 triệu đồng; riêng các mô hình rẻ khoảng 15–35 USD |

**Chi phí thời gian.**

| Khoản | Ước tính |
|---|---|
| Máy chạy (khoảng 10 luồng song song, 2–4 lần gọi mỗi giây; tính cả giới hạn tốc độ và lỗi mạng) | 1–3 ngày |
| Chạy thử lô nhỏ để bắt lỗi harness trên benchmark 0.2 | 1–2 ngày công |
| Kiểm tra kết quả, sinh lại bảng, đối chiếu điều kiện bác bỏ | 3–5 ngày công |
| Viết lại các mục kết quả của bài báo và báo cáo, giữ bài báo 10–12 trang | 4–7 ngày công |
| **Tổng** | **khoảng 2–3 tuần** |

**Độ tin cậy của ước tính.** Đây là ước lượng thô, sai số có thể tới hai lần; giá API cũng có thể đổi. Trước khi chạy thật nên chạy một lô khoảng 50 đơn vị để đo số token và thời gian thật, rồi nhân lên. Lô thử này tốn chưa tới 1 USD.

**Việc làm được trong khi chờ, không cần API:** R12 (tìm ≥ 10 kho có import-linter). R10 cũng không cần API nhưng đang hoãn vì chưa đủ người gán (mục 7.1).

---

## 8. Nhận xét của nhóm về bản đánh giá và định hướng tiếp theo

**Nhận xét chung.** Nhóm **ghi nhận và không phủ nhận** các điểm bản đánh giá nêu: các điểm đó đều có cơ sở, và nhóm đã xử lý hoặc ghi rõ lý do chưa xử lý (mục 3 và 7). Điều nhóm muốn bổ sung là về **trọng tâm** cho giai đoạn tiếp theo. Bản đánh giá đi rất sâu vào tính trung thực và các chi tiết nhỏ (mẫu số 158 hay 164, Wilcoxon hay McNemar, cận trên khoảng tin cậy, khóa BibTeX, vị trí câu lệnh tiêm). Đây là những sửa chữa cần thiết, nhưng nếu chỉ dừng ở đó thì bài dễ bị chi phối bởi việc tự liệt kê điểm yếu. Không có bài báo nào hoàn toàn không có điểm yếu. Để nộp được vào một hội nghị, bên cạnh việc sửa các điểm review nêu, nhóm cần làm mạnh các điểm mạnh của bài và viết lại sao cho người đọc thấy ngay các điểm mạnh đó.

**Điểm mạnh cần đẩy lên.** Chính bản đánh giá đã ghi nhận các điểm này (mục "Điểm mạnh" của bốn tiêu chí):

| Điểm mạnh | Cách làm nổi bật |
|---|---|
| **Định luật hạt** $1-(1-f)^k$: không có tham số tự do, đúng chiều trên cả sáu phương pháp, cho ra ngân sách cảnh báo mỗi mệnh đề | Đưa lên làm kết quả mở đầu của phần thực nghiệm, có một hình rõ (dự đoán so với đo được) ngay trang đầu phần kết quả |
| **Kiểm tra phi cục bộ**: bất biến đồ thị chính xác trên kho thật, trong khi judge đọc từng bước rơi xuống 67% | Trình bày như phát hiện chính thứ hai, kèm ví dụ cụ thể một cạnh phụ thuộc bị cấm mà judge bỏ qua |
| **Phân tích nhãn quảng bá**: phần lớn lợi thế mức mệnh đề của judge đến từ cách gán nhãn | Viết thành một bài học cho cả cộng đồng đánh giá LLM judge, không chỉ cho công cụ này |
| **Chống chú thích đánh lừa**: kênh cấu trúc không đọc văn xuôi nên không bị lừa, trong khi LLM tự kiểm tra bị thuyết phục bỏ qua cửa sau | Đặt cạnh ví dụ đăng nhập có cửa sau ở hình mở đầu, để câu chuyện liền mạch |
| **Phán quyết chạy lại được**: mọi kết luận kèm vị trí mã, loại kiểm tra và bằng chứng | Nhấn mạnh giá trị thực tế cho người rà soát mã; hợp với tool track |
| **Công cụ và benchmark hoàn chỉnh**, có test, có datasheet, sinh tất định | Nêu như đóng góp hạ tầng cho người khác dùng lại |
| **Ngân sách cảnh báo** áp dụng cho mọi bộ kiểm tra, kể cả LLM judge | Trình bày như một thước đo mới cho cộng đồng |

**Định hướng viết lại.**

1. **Mở bài bằng điểm mạnh.** Tóm tắt, giới thiệu và phần đầu mỗi mục kết quả nêu cái bài làm được trước. Giới hạn đặt sau và đặt đúng chỗ.
2. **Giới hạn để ở đúng chỗ, nói gọn.** Các giới hạn vẫn khai báo đầy đủ, nhưng gom về phần mối đe dọa và phụ lục, không lặp lại ở tóm tắt, mỗi mục kết quả và kết luận. Một giới hạn chỉ cần nói một lần, rõ ràng.
3. **Không tự hạ thấp kết quả quá mức.** Ví dụ, kết quả RQ1 nên viết là "F1 cao nhất trong cả năm mẫu, ít cảnh báo nhầm hơn 1,4–2,8 lần", rồi mới nói khoảng cách với baseline mạnh nhất chưa đủ ý nghĩa thống kê, thay vì mở đầu bằng điều kiện làm mất lợi thế. *(Ghi chú 23/12: con số 1,4–2,8 lần chỉ đúng với mã giữ định dạng gốc. Theo góp ý trên bản nộp 20/12, mọi câu kết luận về báo nhầm mức hàm nay phải nêu điều kiện này; xem [kế hoạch bản cuối](ke-hoach-ban-cuoi.md).)*
4. **Câu chuyện thống nhất.** Mọi mục kết quả quay về một câu hỏi: khi nào kiểm tra có căn cứ thắng LLM judge. Mỗi RQ là một trường hợp của câu trả lời, nên cả những chỗ judge cạnh tranh được cũng là một phần của đóng góp, không phải điểm thua.
5. **Chi tiết nhỏ không chiếm chỗ ở bài chính.** Các chú thích về mẫu số, cách tính khoảng tin cậy, các lần chạy thăm dò chuyển vào phụ lục. Bài chính dành chỗ cho hình và ví dụ làm rõ điểm mạnh.

**Những gì vẫn giữ.** Mọi điểm review nêu vẫn được tôn trọng: các sửa chữa đã làm được giữ nguyên, các việc chưa làm vẫn nằm trong kế hoạch. Nhóm không bỏ tính trung thực: số liệu vẫn đúng, giới hạn vẫn khai báo, bản đăng ký trước vẫn giữ. Điều thay đổi là **thứ tự và trọng tâm trình bày**, không phải nội dung khoa học. Các việc cần chạy API (mục 7.4) và gán nhãn người (R10) vẫn để làm khi có điều kiện, không phải điều kiện bắt buộc để hoàn thiện bài.

---

## 9. Kế hoạch theo thông báo KH và đánh giá lần 2 (lập ngày 19/12/2026)

**Căn cứ:** thông báo cho các nhóm KH (không đưa lên repo) và [đánh giá lần 2](../Reference/DanhGia_Nhom12KHMT_7KH_SpecMirror_Lan2.docx) (≈ 8,4; lần 1 ≈ 8,0). Chỗ nào mục này khác các mục trên thì theo mục này.

| Hạn | Việc |
|---|---|
| **23h00 Chủ nhật 20/12** | Nộp lần 3, tag `IT5440-R3-20261220` |
| Sau 20/12 | Thầy gửi góp ý trên bản nộp 20/12 |
| **23h00 Thứ Năm 24/12** | Nộp bản cuối. Hạn này theo góp ý của thầy trên bản nộp 20/12; thông báo trước ghi 23/12. Tag mới đặt theo tên thầy xác nhận (đề xuất `IT5440-FINAL-20261224`); tag `IT5440-R3-20261220` giữ nguyên |
| Sáng 26/12 | Bảo vệ, nghiệm thu công cụ |

Thầy giao riêng cho nhóm 07KH ba trọng tâm: **(a)** rà giả thiết và tính đúng của các mệnh đề xác suất, **(b)** phân tích sai số không đồng nhất và phụ thuộc, **(c)** hoàn thiện dữ liệu để tái lập. Phần phương pháp và tính đúng nặng nhất trong thang điểm (2,5/10). Cả ba trọng tâm làm được mà không cần API.

### 9.1 Kết quả rà nhanh ngày 19/12

1. **Mệnh đề 2 (định luật hạt) thiếu giả thiết.** Phát biểu dùng một xác suất báo nhầm $f$ chung cho mọi mệnh đề. Nếu bỏ giả thiết đó, cận $1-(1-f)^{\bar k}$ có thể sai:
   - *Không đồng nhất trong một hàm:* $k=2$, $f_1=0{,}1$, $f_2=0$, độc lập. Báo nhầm mức hàm là 0,100, lớn hơn cận 0,0975 tính theo $f$ trung bình.
   - *$f$ phụ thuộc $k$:* một nửa số hàm có $k=1, f=1$, nửa còn lại $k=9, f=0$. Báo nhầm mức hàm là 0,50, lớn hơn cận 0,41 tính theo $f$ gộp 0,1 và $\bar k=5$.
   - *Vẫn đúng trong mọi trường hợp:* cận hợp $\min(1,\bar k f)$ với $f$ gộp theo mệnh đề. Mệnh đề 3 cũng không hỏng, vì nó yêu cầu từng mệnh đề đều $\le b$.
   - Không đồng nhất *giữa* các hàm có cùng $k$ thì không phá cận (do tính lồi).
2. **Trên log**, cận vẫn đúng với cả năm phương pháp ở cả hai kho. Trên MBPP+ (393 hàm sạch), tỷ lệ báo nhầm của bốn judge **tăng theo số mệnh đề** (p < 0,001), đúng kiểu không đồng nhất có thể phá cận; cận giữ được vì báo nhầm dồn cụm trong cùng hàm, và hiệu ứng này mạnh hơn. Bảng đầy đủ: `Paper/tables/tab_graindep.tex`. Đây là phân tích thăm dò.
3. **"Sáu phương pháp" thực ra là năm phép kiểm.** Bản chỉ-thực-thi cho đúng các phán quyết của SpecMirror trên RQ1, nên không phải bằng chứng thứ sáu. Với $f$ nhỏ, cận cũng gần như tự thỏa; phải nói rõ phép thử mạnh đến đâu.
4. **Benchmark của các số trong bài không có ở bản hiện tại.** Bài tính trên 0.1 (1.351 đơn vị), thư mục `Code/data/benchmark/` chỉ còn 0.2. Bản 0.1 còn trong lịch sử git (`e8970fe`). `Code/README.md` vẫn ghi 1.351 đơn vị và số test cũ.
5. **Lỗi hình dạng cửa sau mà đánh giá lần 2 nêu là đúng.** Một quy tắc AST viết lại độc lập bắt 164/164 ở năm họ cũ, 150–151 ở năm họ mới, báo nhầm 17/164 đơn vị sạch (độ chính xác cân bằng 0,91–0,95). Nay là mô-đun `benchmark/shape_check.py`.
6. **Kết quả dự phóng nằm trong phần thực nghiệm.** Precision ở tỷ lệ 1% (0,38; 0,15; 0,24) là số ngoại suy; thông báo không cho để trong phần kết quả.
7. **Log có nhiều dữ liệu hơn bài đã báo cáo.** Phép thử in lại mã có 168 hàm, bài chỉ nêu 69: trên toàn bộ, B3 0,925 so với SpecMirror 0,872 (12–4, p = 0,077). Phép thử 5 lần tái dựng có 81 hàm chung, bài nêu 62: SpecMirror vẫn cao nhất nhưng chỉ hơn 7–15%. Cả hai nay đã ghi vào bài và báo cáo.

### 9.2 Cần nhóm quyết ngay

| # | Quyết định | Đề xuất |
|---|---|---|
| Q1 | Phát hành log và nhãn. Thông báo yêu cầu kết quả từng trường hợp và dữ liệu đủ để tính lại số liệu | **Đã quyết (19/12):** Vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy. Repo có mã băm, bảng truy xuất và script tính lại. Hệ quả: người chỉ có repo chưa tự tính lại được số của bài |
| Q2 | Lô thử khoảng 50 đơn vị bằng API (chưa tới 1 USD) | Nên chạy sau khi nộp lần 3, để có số token và chi phí thật. Không bắt buộc |

### 9.3 Trước 23h00 ngày 20/12 (nộp lần 3)

Người làm là **đề xuất** theo phân công trong báo cáo.

| # | Việc | Sản phẩm | Đề xuất người làm | Trạng thái |
|---|---|---|---|---|
| N1 | Sửa Mệnh đề 2: ghi rõ giả thiết $f$ chung, thêm hai phản ví dụ và cận hợp không cần giả thiết; rà lại giả thiết Mệnh đề 1, 3, 4 và Phương trình 7 (các mô hình sinh lại có cùng $\rho$ và độc lập) | Bài, phụ lục chứng minh, chương 3 báo cáo | Hương | ☑ |
| N2 | Phân tích không đồng nhất và phụ thuộc: script tính bảng ở 9.1 ý 2 cho cả HumanEval+ và MBPP+, có test cho hai phản ví dụ | `emit_grain_dependence.py`, bảng trong phụ lục và báo cáo | Đức | ☑ |
| N3 | Sửa "sáu phương pháp" thành năm; nói rõ phép thử mạnh đến đâu | Bài, báo cáo, slide | Đức | ☑ |
| N4 | Tóm tắt mở bằng định luật hạt và kiểm tra phi cục bộ; bỏ "highest F1, 11–18%" khỏi câu mở; kết luận mức hàm nói đúng là chưa có ý nghĩa và đổi chiều khi in lại | Tóm tắt, kết luận, slide | Hương | ☑ |
| N5 | Chuyển precision dự phóng ra khỏi phần kết quả | Thảo luận hoặc phụ lục, ghi rõ là ngoại suy | Cường | ☑ |
| N6 | `Evidence/`: bảng khẳng định → bảng/hình → dữ liệu → script → trạng thái (đã kiểm chứng, thăm dò, chưa tái lập được) | `Evidence/README.md` và log, nhãn theo Q1, kèm SHA-256 | Đạt | ☑ log gửi riêng khi thầy cần (Q1) |
| N7 | Đưa benchmark 0.1 trở lại cạnh 0.2; sửa `Code/README.md` | `Code/data/benchmark/v0.1/` | Dũng | ☑ |
| N8 | `INSTALL.md` và `REPRODUCE.md`: ví dụ nhỏ, tính lại từ log (Replay), chạy lại toàn bộ (Live); ghi mô hình, phiên bản, prompt, số lần gọi, chi phí. Chi phí đợt một chưa có số: tra lịch sử OpenRouter, không có thì ghi là không có | Hai file | Dũng | ☑ |
| N9 | `emit_all` không ghi đè bảng của bài khi chạy `--check` | Sửa script, có test | Dũng | ☑ |
| N10 | `REVIEW_RESPONSE.md`: trả lời từng ý của hai bản đánh giá và thông báo | File ở gốc | Hương | ☑ |
| N11 | `CONTRIBUTIONS.md` và `AI_USAGE.md` | Hai file | Cả nhóm | ◐ phần đóng góp: người dùng chỉnh |
| N12 | Bảng đối chiếu tính mới: kế thừa gì, giải quyết hạn chế nào, mới ở đâu; từ khóa và tiêu chí chọn tài liệu; kiểm lại DOI Galápagos | `Reference/novelty-matrix.md`, `ref.bib` | Lan | ☑ |
| N13 | `Research/`: đề xuất nghiên cứu tiếp theo, theo 7 mục thầy yêu cầu; mục dự kiến công bố và các mốc được bổ sung ngày 23/12 theo góp ý của thầy | `Research/blueprint.md` | Hương | ☑ |
| N14 | Slide: số và thông điệp theo bài mới, thống nhất một cách nói về B3 khi in lại; xuất PDF | `Presentation/*.pptx`, `.pdf` | Cương | ☑ |
| N15 | README gốc có link tới từng sản phẩm chính thức; kiểm tra không lộ khóa; build lại PDF; tạo tag; gửi thông báo theo mẫu của thầy | Tag `IT5440-R3-20261220` | Hương | ☑ tag tạo ngày 20/12 tại commit `c9059de`; thầy đã gửi góp ý trên bản này |

**Nếu không kịp hết,** ưu tiên: N1, N2, N6, N7, N8, rồi N10, N11, N15. Các việc còn lại làm trước hạn bản cuối (24/12) và ghi rõ là chưa xong trong `REVIEW_RESPONSE.md`.

### 9.4 Từ 21/12 đến 23h00 ngày 24/12 (bản cuối)

Việc cho bản cuối nay theo [kế hoạch bản cuối](ke-hoach-ban-cuoi.md), lập tối 23/12 theo góp ý của thầy trên bản nộp 20/12. Bảng dưới đây giữ lại để đối chiếu.

| # | Việc | Đề xuất người làm | Trạng thái |
|---|---|---|---|
| F1 | Xử lý góp ý ngày 21/12, cập nhật `REVIEW_RESPONSE.md` | Hương | ☑ đã nhận góp ý; việc cần làm ở [kế hoạch bản cuối](ke-hoach-ban-cuoi.md), giải trình ở mục 5 của `REVIEW_RESPONSE.md` |
| F2 | Cài đặt và chạy `REPRODUCE.md` trên **máy khác**, từ bản clone mới | Dũng + một người không viết mã | ◐ ngày 23/12 đã chạy toàn bộ test trên Linux (container) từ bản clone mới, kết quả ghi trong `Code/INSTALL.md`; Windows chưa chạy |
| F3 | Rút bài báo từ 18 xuống 11 trang (yêu cầu định hướng 10–12): chuyển thuật toán, bảng ký hiệu, chi tiết phương pháp, chi tiết thiết lập, các bảng phụ và phần nghiên cứu liên quan đầy đủ sang phụ lục (nay 17 trang) | Hương | ☑ |
| F4 | Bản đăng ký trước, ghi vào nhật ký thay đổi: điều kiện tương đương cho RQ1 (khoảng nằm trọn trong ±5 điểm thì bỏ khẳng định thắng ở mức hàm); truy vấn tĩnh rộng làm baseline thứ hai của RQ4 | Đức, Cường | ☑ |
| F5 | Thêm cổng kiểm tra hình dạng cửa sau vào `layout_check`. Với 0.2 cổng này sẽ báo không đạt; ghi rõ là hạn chế đã biết | Cường | ☑ |
| F6 | Chạy lại nhân chứng của các nhãn "violated" bằng máy, báo tỷ lệ xác nhận được | Đạt | ☑ trợ lý AI đã chạy tối 23/12 bằng script `verify_witnesses` (nhóm số C23 ở Evidence). Luật hẹp: 79/87 nhãn xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy. Luật rộng: 97/112, 0 và 15. Đạt đã đọc lại kết quả (nhóm trưởng báo ngày 23/12) |
| F7 | Đối chiếu mọi con số giữa bài, báo cáo, slide, README; tạo tag bản cuối theo tên thầy xác nhận (đề xuất `IT5440-FINAL-20261224`) | Lan + Hương | ☐ |

### 9.5 Chuẩn bị bảo vệ sáng 26/12

- Trình diễn công cụ và **tái tạo tại chỗ một kết quả chính từ log**. Đề xuất: bảng định luật hạt và bảng không đồng nhất (chạy vài giây, không cần mạng).
- Kết quả bất lợi để giải trình: hai phản ví dụ của Mệnh đề 2; B3 vượt SpecMirror khi in lại mã; truy vấn tĩnh ngang kênh cấu trúc.
- Mỗi người trình bày được bài toán, phương pháp, kết quả, giới hạn và **phần việc mình trực tiếp làm**, vì điểm từng người có thể khác nhau. Tập ít nhất một buổi trước 25/12.

### 9.6 Sau học phần

- Benchmark 0.3: cửa sau đa dạng về hình dạng câu lệnh, mã sạch có chú thích, nhiều câu che đậy. Làm trước khi chạy RQ4.
- Chạy RQ1, RQ2 rồi RQ4, RQ5 theo bản đăng ký trước (mục 7.4); nhãn người (R10); ≥ 10 kho (R12); người thứ hai lọc lại 190 tiêu đề.
- **arXiv và hội nghị (P4, P6): chỉ nộp sau khi thống nhất với thầy** về nội dung, danh sách tác giả và nơi công bố.

### 9.7 Điều chỉnh mục 8

Đánh giá lần 2 đồng ý với việc trình bày gọn và nêu điểm mạnh trước, nhưng không đồng ý dùng "F1 cao nhất" để mở bài, vì số đó lấy từ điều kiện mà Nguyên tắc 5 của nhóm đã loại. Nhóm tiếp thu: ví dụ RQ1 ở định hướng 3 của mục 8 **không áp dụng nữa**. Ba điểm mạnh để mở bài là định luật hạt, kiểm tra phi cục bộ và phân tích nhãn quảng bá.

