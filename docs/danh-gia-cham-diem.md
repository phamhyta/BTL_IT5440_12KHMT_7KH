# Đánh giá và chấm điểm tiểu luận theo Thông báo lần 2 (IT5440, kỳ 2026.1)

**Đối tượng chấm:** Đề tài 7KH – *SpecMirror: Specification-Free, Explainable Auditing of LLM-Generated Code* (nhóm 12KHMT).
**Căn cứ:** [`Reference/ThongbaoLan2.IT5440.20261.pdf`](../Reference/ThongbaoLan2.IT5440.20261.pdf), mục I.1 (5 nội dung), mục I.2 (cấu trúc repo) và phần "Nhắc lại cách đánh giá tiểu luận – Hướng nghiên cứu khoa học".
**Phiên bản repo:** `main` @ `47c71dc` (đã đồng bộ với `origin/main` ngày 27/11/2026).
**Tài liệu đã đọc:** `Paper/tex/*` (abstract, intro, experiments, threats, discussion, conclusion), `Paper/tables/*`, `pdf/SpecMirror_paper.pdf` (17 trang) + supplement (8 trang), `bao-cao/main.pdf` (96 trang), `docs/de-bai.md`, `docs/rq-dong-gop.md`, `docs/review-sua-bai.md`, `docs/kiem-toan-ma-va-so-lieu.md`, `README.md`, `Reference/`.

> Đây là đánh giá tự kiểm (mock grading) để nhóm chuẩn bị, không phải điểm chính thức của giảng viên.

---

# CHẤM LẠI LẦN 2

**Căn cứ bổ sung:** kết quả các thí nghiệm kiểm chứng E0–E9 ([`Code/results/`](../Code/results/)), phụ lục bài báo (`supp_results.tex`), cùng các sửa đổi sau lần 1: README, bảng trạng thái của tài liệu kiểm toán, 20 PDF tài liệu tham khảo trong `Reference/related/`, và commit của các kho mã thật được ghi cố định trong bài, báo cáo và README.

## L2.1 Kết luận

| | Lần 1 | Lần 2 |
|---|---|---|
| **Mức điểm dự kiến** | A cận dưới: 8,5 – 8,8 | **A: 9,2 – 9,5** |

**Góc chấm của lần 2:** lần 1 chấm theo chuẩn phản biện hội nghị/tạp chí, nên khắt khe hơn mức cần thiết cho một tiểu luận môn học. Lần 2 chấm đúng theo thang của Thông báo: mức A yêu cầu "bài báo hoàn thành, đủ điều kiện để công bố/nộp vào arXiv", không yêu cầu kết quả phải thắng tuyệt đối hay vượt qua phản biện hội nghị.

Theo thang này, tiểu luận vượt rõ yêu cầu mức A:
- Đủ cả 5 nội dung của mục I.1, và repo đúng cấu trúc của mục I.2.
- Bài báo 17 trang + phụ lục 8 trang, biên dịch sạch, đủ hình thức nộp arXiv.
- Có cả lý thuyết (định lý có chứng minh) lẫn thực nghiệm thật trên 2 benchmark và 3 kho mã thật.
- Mười thí nghiệm kiểm chứng E0–E9 ghi dự đoán trước khi chạy và báo cáo cả kết quả bị bác bỏ. Đây là mức chặt chẽ hiếm thấy ở tiểu luận cao học.

Các hạn chế còn lại (lợi thế RQ1 mất khi bỏ docstring, kênh cấu trúc không hơn truy vấn tĩnh) đều **đã được đo và báo cáo trung thực**. Trong tiểu luận môn học, việc tự phát hiện và báo cáo giới hạn của chính mình là điểm cộng, không phải điểm trừ.

## L2.2 Đối chiếu lại từng điểm yếu của lần 1

| Điểm yếu (lần 1) | Bằng chứng | Trạng thái lần 2 |
|---|---|---|
| RQ1 không có ý nghĩa thống kê so với B3 | **E6**: qua 5 lần tái dựng, F1 = 0,872 ± 0,011; khoảng cách với các judge lớn gấp 9,6–19,7 lần độ lệch chuẩn. Kiểm định ghép cặp và Cliff's δ có trong phụ lục. | **Đã đo, giảm mức độ**: thứ hạng bền vững, chỉ có ý nghĩa thống kê là không ổn định. Đã báo cáo trung thực. |
| Lợi thế mất khi bỏ docstring; nhạy với `ast.unparse` | **E1**: dự đoán bị bác bỏ, đã báo cáo ở phụ lục (`sec:supp-nodoc`); không có đảo chiều nào có ý nghĩa. | **Đã đo, kết quả bất lợi** và được báo cáo trung thực. Đây vẫn là giới hạn thật của phạm vi "specification-free". |
| Chỉ dùng lỗi tiêm | **E4**: 450 lỗi thật do chính mô hình sinh mã tạo ra, dùng để kiểm định Định lý 3(a); đã có trong bài (mục judge frontier). | **Một phần**: có bộ lỗi thật, nhưng bộ này mới dùng để đánh giá các judge, chưa chạy toàn bộ SpecMirror trên đó. |
| Kênh cấu trúc không hơn truy vấn tĩnh | Bảng held-out và static-query trong phụ lục. Thêm: corpus mã lành tính nhiều guard cho **0/16** cảnh báo nhầm. | **Đã đo, kết quả bất lợi** và báo cáo trung thực. Kết quả 0/16 chưa được đưa vào bài (mẫu nhỏ). |
| Ba cơ chế chưa được đo (quorum, rescue, decomposition) | **E8**: quorum được kích hoạt trên 361/1.572 mệnh đề, các cận đúng (đã có ở phụ lục). **E9d**: *rescue* không thể xảy ra do cấu trúc. Decomposition: 0/246 mệnh đề có kết luận (đã có trong bài). | **Đã giải quyết.** Câu tương ứng trong `threats.tex` (bài báo) và mục 6 của báo cáo đã được viết lại cho khớp E8 và E9d; chỉ còn expert phân rã là chưa đo. |
| Mẫu RQ1 nhỏ (69 đơn vị) | Nhân bản trên MBPP+ (592 đơn vị), khoảng tin cậy tách khỏi mọi judge; dùng thêm backbone thứ hai. | **Đã giải quyết.** |
| Regenerator có thể không độc lập | Đã nêu trong Threats. | Giữ nguyên (thấp). |
| Không so sánh với Fidelity Probes | Đã nêu trong Threats. | Giữ nguyên (thấp). |
| Commit kho thật không được ghi | Lấy được từ bản clone gốc; đã ghi cố định trong bài, báo cáo, `Code/README.md`. | **Đã sửa.** |
| `Reference/` chỉ có 3 PDF | Thêm 20 PDF arXiv + bảng tra cứu; 35 mục còn lại là bài ACM/IEEE/Springer/sách. | **Đã sửa.** |
| README sai hoa/thường đường dẫn; câu về tài liệu hướng dẫn | Đã sửa. Tài liệu hướng dẫn của môn không có quy định cấm đưa Thông báo lên repo, nên giữ file. | **Đã sửa.** |
| Tài liệu kiểm toán mô tả trạng thái cũ | Đã thêm bảng trạng thái T1–T17 (15 mục đã sửa hoặc đã ghi nhận, 2 mục còn mở: T11, T13). | **Đã sửa.** |
| E7 chưa chạy | Đã ghi rõ lý do bị chặn trong `Code/results/`. | Đã ghi nhận. |
| Nhãn mệnh đề không phân phối | Nhóm giữ lại có chủ đích vì bài sẽ nộp đăng. | Giữ nguyên (lựa chọn của nhóm). |
| `Presentation/` chỉ có 2 file | Không tìm thấy slide tiến độ khác. | **Còn mở.** |

## L2.3 Điểm thành phần

| Nội dung (mục I.1) | Lần 1 | Lần 2 | Nhận xét |
|---|---|---|---|
| 1. Tài liệu, từ khóa | 9,0 | **9,5** | Ba bài giao được phân tích sâu, 58 tài liệu tham khảo, `Reference/` đủ theo mục I.2 |
| 2. RQ, quy trình | 9,0 | **9,5** | 4 RQ (yêu cầu ≥ 3), mỗi RQ có nguồn gốc và dự đoán có thể bị bác bỏ |
| 3. Cấu trúc theo RQ, thử nghiệm | 8,5 | **9,0** | Trình bày bám đúng RQ1→RQ4; công cụ chạy được, có test, có dữ liệu benchmark |
| 4. Đóng góp, triết lý, đo lường | 8,5 | **9,5** | Triết lý phản chứng Popper được thực hành thật qua E0–E9, không chỉ tuyên bố |
| 5. Bài báo arXiv | 8,0 | **9,0** | Đủ điều kiện nộp arXiv; thứ hạng RQ1 vượt nhiễu (E6), cơ chế quorum đã được đo (E8), tái lập tốt nhờ ghi commit |
| **Trung bình có trọng số** (mục 5 ×2) | ≈ 8,5 | **≈ 9,25** | |

## L2.4 Gợi ý thêm (không bắt buộc cho môn học)

Các mục dưới đây chỉ cần nếu nhóm muốn đem bài đi nộp hội nghị/tạp chí, không ảnh hưởng đến điểm tiểu luận:

1. Chạy SpecMirror trên 450 lỗi thật của E4, để gỡ giới hạn "chỉ dùng lỗi tiêm". Cần khóa API.
2. Nêu giới hạn T13 (kênh cấu trúc chỉ xét `ast.If`) trong Threats; thêm baseline judge có chọn lọc cho RQ2 (T11).
3. Bổ sung slide tiến độ các tuần vào `Presentation/` nếu còn lưu.

---

# CHẤM LẦN 1 (giữ nguyên để đối chiếu)

## 1. Kết luận nhanh

| | |
|---|---|
| **Hướng** | Nghiên cứu khoa học (KH) – không yêu cầu doanh nghiệp Z |
| **Mức điểm dự kiến** | **A, cận dưới: 8,5 – 8,8 / 10** |
| **Lý do chính** | Đủ cả 5 nội dung của mục I.1; bài báo hoàn chỉnh, có lý thuyết + thực nghiệm thật + phân tích hạn chế trung thực, đủ hình thức nộp arXiv. |
| **Lý do chưa lên cao hơn** | Kết quả chính (RQ1) không có ý nghĩa thống kê so với baseline mạnh nhất và mất lợi thế khi bỏ docstring; chỉ dùng lỗi tiêm; kênh cấu trúc (RQ3) không hơn một truy vấn tĩnh kiểu CodeQL/Semgrep; một số cơ chế của phương pháp chưa được thực nghiệm kiểm chứng. |

Nhóm đã ở mức "giữa mục 4 và 5" hoặc qua mục 5, tức là vượt mặt bằng chung mà thông báo nêu ("giữa mục 3 và 4").

---

## 2. Chấm theo 5 nội dung của mục I.1

Thang: **Đạt tốt / Đạt / Đạt một phần / Chưa đạt**. Nội dung nhắc tới "công ty Z" ở mục 2 và 5 được hiểu theo hướng KH là "bối cảnh áp dụng / thực nghiệm".

| # | Nội dung (mục I.1) | Bằng chứng trong repo | Mức | Điểm thành phần (/10) |
|---|---|---|---|---|
| 1 | Nghiên cứu tài liệu, xác định từ khóa, tìm thêm tài liệu liên quan | 3 bài giao (P1–P3) được đọc sâu (`docs/P1-…`, `P2-…`, `P3-…`, `doc-paper.md`, `so-sanh-va-tu-khoa.md`, `tim-hieu-mo-rong.md`); 58 mục trong `ref.bib`; bảng so sánh related work (`tab_related`); khoảng trống G1–G4 | Đạt tốt | 9,0 |
| 2 | ≥ 3 RQ, tài liệu liên quan, làm rõ cách thực hiện, thành quy trình | 4 RQ, mỗi RQ có nguồn gốc (G1–G4) và **dự đoán có thể bị bác bỏ** (`rq-dong-gop.md`); quy trình tái dựng ý định → định tuyến mệnh đề → expert → cổng tương tác được mô tả bằng thuật toán và mã chạy được | Đạt tốt | 9,0 |
| 3 | Trình bày theo cấu trúc hợp lý của các RQ; thử nghiệm với công cụ thông thạo | Mục Experiments đi đúng thứ tự RQ1→RQ4, mỗi RQ có hộp tóm tắt; công cụ Python, 53 file test, HumanEval+/MBPP+, 3 kho mã thật, bootstrap CI, 5 mẫu tái dựng, 2 backbone | Đạt tốt | 8,5 |
| 4 | Đóng góp khoa học; triết lý khoa học; phương pháp đo lường | 4 đóng góp C1–C4 (2 lý thuyết, 1 công cụ, 1 thực nghiệm); triết lý phản chứng Popper (báo cáo mục 1.7, `rq-dong-gop.md`); chỉ số TF, VC, P/R/F1, AURC, false alarm mức hàm, Shapley | Đạt tốt | 8,5 |
| 5 | Báo cáo/bài báo đủ công bố trên arXiv | Bài báo 17 trang + supplement 8 trang, LaTeX biên dịch sạch, có định lý + chứng minh, threats to validity, reproducibility; báo cáo đầy đủ 96 trang | Đạt (cận arXiv-ready) | 8,0 |

**Trung bình có trọng số** (mục 5 – sản phẩm cuối – trọng số gấp đôi): (9,0 + 9,0 + 8,5 + 8,5 + 2×8,0) / 6 ≈ **8,5**.

---

## 3. Đối chiếu tiêu chí xếp loại (Hướng nghiên cứu khoa học)

| Mức | Tiêu chí trong thông báo | Nhận xét |
|---|---|---|
| **A (8,5–10)** | Bài báo hoàn thành, đủ điều kiện công bố/nộp arXiv hoặc hội nghị/tạp chí phù hợp | **Đạt điều kiện arXiv.** Với hội nghị SE hạng tốt (ICSE/FSE/ASE) còn thiếu: đánh giá trên lỗi tự nhiên và hiệu quả thống kê rõ rệt ở RQ1. Phù hợp hơn với workshop hoặc arXiv preprint. |
| B (7–8,4) | Hoàn thành cơ bản, chưa đủ độ khoa học, mọi khâu xong | Đã vượt mức này. |
| C/D | Còn ≥ 1 nội dung chưa xong | Không áp dụng. |

---

## 4. Điểm mạnh

1. **Trung thực khoa học cao.** Bài tự báo cáo các chỗ thua: RQ1 chỉ "Partly", khoảng cách với B3 không có ý nghĩa ($p_{adj}=0{,}13$), lợi thế mất khi bỏ docstring, expert phân rã có Shapley 0, kênh cấu trúc mù trên họ backdoor held-out (0/64) và bị một truy vấn tĩnh đơn giản bằng hoặc vượt. Đây là điểm cộng lớn với người chấm theo triết lý Popper mà nhóm tuyên bố.
2. **Đóng góp lý thuyết có thể chuyển giao.** Định luật gộp $FA_{unit}=1-(1-f)^k$ và "nửa-đời cảnh báo nhầm" $k^\star$ được **kiểm chứng, không khớp dữ liệu** (24/24 ô), cho ra quy tắc thiết kế rõ: tối ưu precision mức mệnh đề cho bộ kiểm định chọn lọc.
3. **Kết quả kiến trúc chắc chắn.** Bất biến đồ thị đúng tuyệt đối trên 3 kho mã thật, trong khi judge suy luận từng bước chỉ đạt 0,58–0,72.
4. **Tái lập tốt.** Seed, cache, CI bootstrap $10^4$ lần, nhân bản trên MBPP+ (592 đơn vị) và trên backbone thứ hai (GPT-4o-mini).
5. **Liên kết chặt với 3 bài giao.** P1 → động cơ (sự cố an toàn), P2 → hướng xuất ACSL, P3 → đặc tả bị "implementation-misled"; các giới hạn L1–L4 bám đúng khoảng trống.
6. **Hồ sơ quá trình đầy đủ.** `docs/` ghi nhật ký, các vòng phản biện (V1–V10), ý tưởng bị loại, prompt AI — đáp ứng tốt câu hỏi thi về "quá trình thực hiện và đóng góp".

## 5. Điểm yếu và rủi ro bị trừ điểm

### 5.1 Về nội dung khoa học (ảnh hưởng điểm A cao)

| Mức | Vấn đề | Vị trí |
|---|---|---|
| Cao | Kết quả chính RQ1 không có ý nghĩa thống kê so với B3, và lợi thế có ý nghĩa biến mất khi bỏ docstring → luận điểm "specification-free" yếu đi vì docstring thực chất là một dạng đặc tả. | `exp_conformance_detection.tex`, supplement |
| Cao | Chỉ đánh giá trên **lỗi tiêm** (operator swap, backdoor tổng hợp); chưa có lỗi tự nhiên (Defects4J, mã Copilot không an toàn, sự cố kiểu P1). | `threats.tex` |
| TB | B3 vượt SpecMirror (0,931 vs 0,877) khi mã được in lại qua `ast.unparse` → kết quả nhạy với định dạng mã. | `exp_conformance_detection.tex` |
| TB | Kênh cấu trúc RQ3 không hơn truy vấn tĩnh CodeQL/Semgrep; giá trị của "regeneration null" chưa được chứng minh. | `discussion.tex` |
| TB | Ba cơ chế (ngưỡng quorum, kết cục *rescue*, expert phân rã) chỉ được chứng minh, chưa được đo. | `threats.tex` |
| TB | Mẫu RQ1 nhỏ (69 đơn vị, 28 lỗi, 40 task đầu HumanEval+). | `exp_setup.tex` |
| Thấp | Bộ regenerator 7–8B có thể không độc lập thực sự (chung dữ liệu huấn luyện) → công thức bỏ sót lạc quan. | `threats.tex` |
| Thấp | Không so sánh với Fidelity Probes dùng docstring làm đặc tả — reviewer sẽ hỏi. | `exp_setup.tex` |

### 5.2 Về tái lập và hình thức (dễ sửa trước hạn)

- **Commit của 3 kho mã thật không được ghi lại**; nhãn mệnh đề (`Code/data/labels/`) không phân phối và không dựng lại được → giảm tính tái lập mà bài tự nhận là điểm mạnh.
- **Thư mục `Reference/` chỉ có 3 PDF bài giao**, trong khi mục I.2 yêu cầu lưu *các TLTK nhóm đã lấy về và sử dụng* (bib có 58 mục). Nên bổ sung PDF các bài chính (ít nhất các bài dùng làm baseline và các bài 2026).
- **`Presentation/` chỉ có 2 file**, trong khi I.2 mô tả "các file trình bày qua các tuần".
- `README.md` dùng `cd paper`, `cd code` trong khi thư mục thực là `Paper/`, `Code/` → lỗi trên Linux (phân biệt hoa thường).
- `README.md` ghi "tài liệu hướng dẫn tiểu luận không kèm trong repo công khai", nhưng `Reference/ThongbaoLan2.IT5440.20261.pdf` lại được commit (có email giảng viên). Cần thống nhất: hoặc gỡ file, hoặc sửa câu trong README; kiểm tra repo đang public hay private.
- `docs/kiem-toan-ma-va-so-lieu.md` mô tả trạng thái cũ (ví dụ "B3 chưa được cài đặt"), mâu thuẫn với bài hiện tại (B3 = Specine-lift có số liệu đầy đủ). Nên ghi chú "đã khắc phục" cho từng mục T1–T6 để người chấm không hiểu nhầm.
- Abstract dài và dày ký hiệu; đoạn mở đầu nên nói rõ một câu "bài toán là gì" trước khi vào chi tiết.
- Thí nghiệm E7 (bộ dữ liệu chống nhiễm) chưa chạy — nên ghi rõ là ngoài phạm vi, tránh để dở trong danh sách thí nghiệm.

### 5.3 Việc bắt buộc theo hạn của Thông báo

- [ ] Chia sẻ repo GitHub cho `thanghq567@gmail.com` và `thanghq@soict.hust.edu.vn`.
- [ ] Nhóm trưởng gửi email báo hoàn thành, CC cả nhóm — **hạn 23h00 thứ Bảy 28/11/2026**.

(Không kiểm tra được từ repo; nhóm tự xác nhận.)

---

## 6. Khuyến nghị để chắc mức A (ưu tiên theo chi phí/lợi ích)

1. **(1–2 giờ)** Sửa README (đường dẫn, câu về tài liệu hướng dẫn), cập nhật trạng thái trong `kiem-toan-ma-va-so-lieu.md`, bổ sung PDF TLTK chính vào `Reference/`, đặt slide tiến độ các tuần vào `Presentation/`.
2. **(nửa ngày)** Ghi lại commit hash của 3 kho thật (clone lại, ghi hash đang dùng) và công bố nhãn mệnh đề hoặc script dựng lại.
3. **(nửa ngày)** Viết lại câu khẳng định chính ở abstract/intro thành "*đáng tin cậy hơn về false alarm*" thay vì "*F1 cao nhất*", vì phần chắc chắn nhất là FA thấp hơn 1,4–2,8× và định luật gộp, không phải F1. *(Ghi chú 23/12: con số 1,4–2,8× chỉ đúng với mã giữ định dạng gốc; khi in lại mã, B3 báo nhầm ít hàm đúng hơn SpecMirror.)*
4. **(1–2 ngày, tuỳ chọn)** Một thí nghiệm nhỏ trên lỗi tự nhiên (ví dụ 30–50 lời giải sai thật do LLM sinh cho HumanEval+, không tiêm) — đây là điểm reviewer arXiv/hội nghị sẽ hỏi đầu tiên.
5. **(chuẩn bị thi)** Mỗi thành viên nắm: định luật gộp và $k^\star$; vì sao judge tương quan với generator không đạt ngân sách; lý do RQ1 chỉ "Partly"; vai trò cá nhân theo `bao-cao/chuong/phancong.tex`; và một câu trả lời về đạo đức/trách nhiệm dùng AI tại Việt Nam liên hệ với việc dùng AI trong chính tiểu luận (Phụ lục C, `docs/prompts.md`).

---

## 7. Bảng điểm tổng hợp

| Hạng mục | Điểm |
|---|---|
| Nội dung 1 – Tài liệu, từ khóa | 9,0 |
| Nội dung 2 – RQ, quy trình | 9,0 |
| Nội dung 3 – Cấu trúc trình bày, thử nghiệm | 8,5 |
| Nội dung 4 – Đóng góp, triết lý, đo lường | 8,5 |
| Nội dung 5 – Bài báo arXiv | 8,0 |
| **Điểm tiểu luận dự kiến** | **8,5 – 8,8 (A)** |
| Nếu làm xong khuyến nghị 1–3 | ~8,8 – 9,0 |
| Nếu làm thêm khuyến nghị 4 | ~9,0 – 9,3 |

*Lưu ý:* theo mục II.1, điểm giữa kỳ của mỗi học viên = điểm tiểu luận + đánh giá mức đóng góp cá nhân, nên điểm từng người có thể khác mức trên.
