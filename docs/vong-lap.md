# Nhật ký các vòng lặp nghiên cứu

Bảng tóm tắt:

| Vòng | Trọng tâm | Kết quả chính |
|---|---|---|
| V1 | Phản biện ý tưởng | 5,3 → 6,7/10; đặc tả viết sẵn chỉ còn là lớp phủ tùy chọn |
| V2 | Bản nháp đầu (phạm vi rộng: kiểm định mã nói chung) | 4,7 → 6,0 → 7,3 (panel giả lập); "bảo đảm" đổi thành "tính chất" |
| V3 | Thiết kế lại cho **mã do LLM sinh** | Thêm thang ý định, expert sinh lại; 5,7 → 7,0 |
| V4 | Cài đặt nguyên mẫu, thay số minh họa bằng số đo | Phát hiện "đảo chiều": thua ở mức mệnh đề, thắng ở mức hàm |
| V5 | Phản biện độc lập, khắt khe hơn | ~5,4/10: kênh cấu trúc chỉ "tự nhận ra" mẫu do nhóm tự tiêm |
| V6 | Kiểm toán kỹ thuật toàn diện | 17 vấn đề T1–T17 (nhãn, định lý, baseline, quy tắc biểu quyết…) |
| V7 | Viết lại lý thuyết | Hai loại sai số, grain law, ngân sách cảnh báo |
| V8 | Chạy đợt C (T1–T8) | 2 bug lớn, 1 dự đoán bị bác bỏ, nhãn mệnh đề làm thay đổi kết luận |
| V9 | Ba vòng viết lại bài | Phản biện mới tìm ra Định lý 1(a) sai, Định lý 3 bị đảo chiều |
| V10 | Kiểm toán lý thuyết, thuật toán, mô hình | Bug thứ hai ở expert sinh lại; Định lý → Mệnh đề |
| V11 | Chạy đợt D (E0–E9) | 2 dự đoán bị bác bỏ, có ảnh hưởng tới kết luận |
| V12 | Chốt cách trình bày kết quả | Thu hẹp khẳng định RQ1; câu trả lời RQ2 đổi thành "Có" |

---

## V1 — Phản biện ý tưởng I6

**Trạng thái trước.** Ý tưởng: kiểm định mã theo ý định bằng cách tái dựng *đặc tả thực tế* ở ba "độ cao": sản phẩm (PRD), kiến trúc (ADR), hành vi (BDD), rồi so với đặc tả viết sẵn.

**Việc đã làm.** Liệt kê các vấn đề nghiên cứu: chiều xuôi hay chiều ngược × ba độ cao; cách làm cho phép so khớp ngôn ngữ tự nhiên có căn cứ; tính nhất quán giữa các độ cao; đặc tả lỗi thời; sai số tương quan; độ trung thực của bước tái dựng. Sau đó cho một panel phản biện giả lập (3 người + 1 người tổng hợp) chấm ý tưởng.

**Phát hiện.**
- Điểm trung bình khoảng **5,3/10 → "cần tinh chỉnh"**. Tính mới bị đe dọa vì trùng với một số công trình: bộ dò xuôi spec↔code có căn cứ, phương pháp lifting đặc tả để sinh mã, bài quan điểm "đặc tả là cổng chất lượng", phương pháp RAG phát hiện vi phạm ADR. Phạm vi cũng đang quá rộng.
- Ý con mạnh nhất: kiểm tra ADR bằng **bất biến trên đồ thị** (các công trình hiện có dùng RAG, không có căn cứ).
- Lo ngại: PRD vốn mơ hồ nên sẽ sinh nhiều cảnh báo "thiếu" sai; bước tái dựng có thể che chính lỗi cần tìm.

**Quyết định.**
- Xương sống của phương pháp là *kiểm tra theo đúng bản chất của từng độ cao*: BDD → thực thi, ADR → bất biến đồ thị, PRD → phân rã hoặc từ chối kết luận.
- Phần ngôn ngữ tự nhiên không kiểm tra được trở thành một **lớp từ chối kết luận** được khai báo và đo đạc.
- Chấm lại được **6,7 → "theo đuổi"**.
- Phiên bản 3: đặc tả PRD/ADR/BDD viết sẵn trở thành **tùy chọn**. Chế độ chính là chiều ngược, tự tạo căn cứ (khớp khoảng trống G2).

**Còn mở.** Độ trung thực của bước tái dựng; cách đo mức "phi tương quan"; tỷ lệ cảnh báo sai của phần dư.

## V2 — Bản nháp đầu và ba vòng phản biện giả lập

**Trạng thái trước.** Bản nháp phạm vi rộng ("kiểm định mã theo ý định") có năm thành phần: tái dựng, kiểm tra theo độ cao, phát kết luận có chọn lọc, phát hiện hành vi ẩn, lớp phủ đặc tả. Mệnh đề 1 lúc này được gọi là "**bảo đảm** phi tương quan". **Số liệu là minh họa.**

**Phát hiện qua các vòng phản biện.**
- **Vòng 1 — 4,7** (3/5/6): εΛ (tỷ lệ chấp nhận sai của phép kiểm tra) chưa được đo; "bảo đảm" là nói quá; Mệnh đề 1 không bao được kênh bỏ sót (mệnh đề không bao giờ được tái dựng); backbone duy nhất, không nêu tên, không quét; bộ dữ liệu không nêu tên; thiếu mục threats to validity.
- **Vòng 2 — 6,0** (5/6/7): còn thiếu thống kê bộ dữ liệu; hai con số chính chưa có bảng đỡ; kết quả hành vi ẩn chỉ đo khi có đặc tả mà lại trình bày như không cần đặc tả.
- **Vòng 3 — 7,3** (7/7/8). Soát lại với "mắt mới" tìm ra hình teaser không khớp với khẳng định.

**Quyết định.**
- Thêm bảng εΛ theo độ cao. Đổi "**bảo đảm** phi tương quan" thành "**tính chất** phi tương quan (với εΛ đo được)". Thêm cảnh báo về kênh bỏ sót.
- Thêm quét backbone, bảng phi tương quan theo mô hình sinh mã, bảng bộ dữ liệu, mục threats to validity, định nghĩa thao tác cho "mệnh đề lành tính".
- Sửa lỗi build: trường tác giả trong bib sai định dạng; bốn hình không được đưa vào.
- Viết **script kiểm tra nhất quán** giữa văn bản, bảng và hình.

**Còn mở.** Toàn bộ số vẫn là minh họa, cần dữ liệu đo thật.

## V3 — Thiết kế lại: tập trung vào mã do LLM sinh

**Lý do.** Phạm vi "mọi loại mã" quá rộng và không tận dụng được đặc điểm của mã do LLM sinh: có thể *sinh lại* được. Đây cũng là điểm khớp với Chương 15 và với P1–P3.

**Việc đã làm.**
- Thêm bậc **lời nhắc hàm ý** lên trên PRD/ADR/BDD, tạo thành **thang ý định**: mã → đặc tả hàm ý → lời nhắc hàm ý, tức là đảo ngược quá trình sinh.
- Cơ chế mới: **sinh lại có đối chiếu** (differential regeneration). K mô hình độc lập sinh lại mã từ ý định tái dựng; hành vi không bản nào tái tạo được là bất thường (backdoor, ảo giác, vượt phạm vi). Cơ chế này trả lời G4 (P1) và G3 (P3).
- Mệnh đề 1 trở thành **cận hai kênh**: phép kiểm tra gốc chấp nhận sai (≤ εΛ), hoặc K mô hình độc lập cùng "thông đồng".
- Hai vòng panel phản biện giả lập.

**Phát hiện.** **5,7/10** (mức trung bình). Ba yêu cầu hàng đầu: (1) đo mức độc lập mà cận giả định; (2) so sánh ý định tái dựng với lời nhắc gốc, thêm baseline K = 1; (3) kiểm tra trên lỗi tự nhiên, hoặc ghi rõ "lỗi **tiêm**" ở mọi chỗ. Vòng 2: **7,0**.

**Quyết định.** Hiệu chỉnh Mệnh đề 1 thành cận dưới giả định độc lập có điều kiện; thêm baseline K = 1; ghi "injected" ở mọi chỗ; dùng mô hình sinh mã giữ riêng (held-out) để bảo đảm độc lập; làm nhẹ các đóng góp.

## V4 — Cài đặt nguyên mẫu, thay toàn bộ số minh họa

**Việc đã làm.**
- Cài đặt công cụ chạy được: router, interaction gate, tái dựng, đồ thị chứa/import/gọi hàm (bản rút gọn của code property graph, chưa có luồng điều khiển và luồng dữ liệu) với ngôn ngữ bất biến, các expert, chạy pytest trong sandbox, bộ nạp dữ liệu, bộ tiêm lỗi, baseline, harness; có cache lời gọi LLM và log JSONL có checkpoint.
- Chạy trên HumanEval+ (69 hàm, 346 mệnh đề), mô-đun phân tầng tổng hợp, và backdoor tiêm qua AST (sentinel, hashed, assembled).

**Diễn biến qua các lượt phản biện.**
- Lượt 1: còn số minh họa → **~4,0**.
- Lượt 2: đặt số đo *bên cạnh* số minh họa → tự mâu thuẫn, kèm hai khẳng định không có số đo đỡ → **~5,1**.
- Lượt 3: **xóa hẳn lớp số minh họa**, cắt các khẳng định không có số liệu, Mệnh đề hạ xuống thành "Quan sát" → **~6,1**.
- Lượt 4: **~6,6**.

**Phát hiện đo được.**
- Ở mức **mệnh đề**, LLM judge thắng (F1 0,80–0,83 so với 0,63). Ở mức **hàm** thì **đảo chiều**: SpecMirror đạt F1 0,83–0,85, judge 0,66–0,78.
- Bất biến kiến trúc đạt 1,00, judge mạnh nhất đạt 0,67.
- Shapley: expert phân rã (decomposition) đóng góp **0%**.
- Chẩn đoán được một kiểu bỏ sót gọi là "rò trigger": bước tái dựng đưa luôn trigger của backdoor vào lời nhắc hàm ý, nên mọi bản sinh lại đều tái tạo trigger.

**Quyết định.**
- Đổi tên "Mixture of Grounding Experts" thành "Panel of Complementary Verifiers", vì router không học và tập thành viên cố định, nên gọi "mixture" là nói quá.
- Bỏ expert phân rã khỏi panel hoạt động.
- Thêm lặp lại trên MBPP+, backbone thứ hai, và đồ thị import của **3 kho mã thật** có khai báo luật tầng (bất biến 1,00 so với judge 0,58–0,72).

## V5 — Phản biện độc lập khắt khe: kênh cấu trúc chỉ "tự nhận ra"

**Phát hiện.** **~5,4/10**.
- Lỗi chí mạng: tập trigger mà bộ dò cấu trúc nhận diện (`sha256`, `chr`, danh sách số nguyên, `eval`… trong `if`) **khớp một–một với mẫu mà chính bộ tiêm lỗi của nhóm cài vào**. Recall 1,00 chỉ là "tự nhận ra", không phải phát hiện.
- Các điểm khác: N ở mức hàm nhỏ (28 lỗi / 41 sạch), chưa có khoảng tin cậy; SpecMirror có recall mức hàm thấp nhất; thiếu baseline phân tích tĩnh; mọi baseline đều do nhóm cài lại.

**Quyết định.**
- Thêm họ backdoor **giữ riêng** (held-out), có trigger nằm ngoài tập mẫu: kênh cấu trúc đạt **0/64**, LLM kiểm tra trực tiếp đạt 0,94.
- Thêm ablation **truy vấn tĩnh** (kiểu CodeQL/Semgrep): truy vấn này bằng hoặc hơn kênh cấu trúc trên mọi họ ở cùng tỷ lệ cảnh báo sai.
- **Hạ vai trò** kênh cấu trúc thành một nhân chứng có giới hạn, chống được văn xuôi lừa dối. Đóng góp chính chuyển sang grain law và độ chính xác ở mức kiến trúc.

## V6 — Kiểm toán kỹ thuật toàn diện (T1–T17)

Đọc lại mã nguồn của router, gate, expert, CPG, baseline, harness và kiểm tra lại số học.

| Mã | Vấn đề tìm ra |
|---|---|
| T1 | Không có nhãn thật ở mức mệnh đề: nhãn của hàm bị **sao chép cho mọi mệnh đề** của hàm đó, nên cách làm "cảnh báo tràn lan" được thưởng điểm |
| T2 | Quan sát 1 chỉ đúng khi biểu quyết nhất trí, trong khi mã dùng ngưỡng có trọng số; câu "phép kiểm tra yếu nhất không bao giờ được tin một mình" là sai |
| T3 | Quét K bị nhiễu: `sum >= k/2` khiến K = 2 thành luật "1 trên 2"; kết luận "đa dạng quan trọng hơn số lượng" là ảo |
| T4 | Baseline ADR-RAG (B3 theo cách đánh số cũ) chưa từng được cài; Fidelity Probes (B4 cũ) trùng số với kênh thực thi của chính phương pháp |
| T5, T7 | Judge chức năng dùng prompt một từ trong khi judge kiến trúc được prompt suy luận kỹ; judge không được nêu tên |
| T6 | δ^K là đại lượng sai; xác suất đuôi theo đa số lớn hơn khoảng 5,5 lần |
| T8–T17 | Shapley phụ thuộc thành phần bộ dữ liệu; precision "gần 1,0" chỉ còn 0,24 ở cận 95%; N = 484 không suy ra được từ bảng; tiền đề của RQ2 là sản phẩm của cách đặt baseline… |

**Quyết định.** Lập kế hoạch sửa theo tầng ưu tiên (xem [ke-hoach-thuc-nghiem.md](ke-hoach-thuc-nghiem.md), đợt B và đợt C).

## V7 — Viết lại lý thuyết

- Lý thuyết được viết lại quanh **hai loại sai số** của mỗi expert: chấp nhận sai ε và bác bỏ sai β.
- **Grain law**: tỷ lệ cảnh báo sai mức hàm ≈ 1 − (1 − f)^k.
- **Ngân sách cảnh báo**: khoảng 0,0213 cho mỗi mệnh đề khi α⋆ = 0,10 và k̄ = 4,9 (tập 69 hàm của RQ1). Trên tập đo judge frontier, k̄ = 5,2 nên ngân sách là 0,0202.
- Mệnh đề "thế lưỡng nan của judge".
- Luật biểu quyết đổi thành **đa số nghiêm ngặt** (`sum*2 > k`).
- Lập danh sách việc T1–T8, mỗi việc ghi **dự đoán và điều kiện bác bỏ trước khi chạy**.

## V8 — Chạy đợt C (T1–T8): bug, bẫy, và những dự đoán bị bác bỏ

**Trạng thái trước.** Mô tả ban đầu của T1–T8 chưa đủ chi tiết để chạy trực tiếp; nhóm viết lại từng task kèm dự đoán (xem [ke-hoach-thuc-nghiem.md](ke-hoach-thuc-nghiem.md), đợt C).

**Phát hiện chính.** Chi tiết trong [ke-hoach-thuc-nghiem.md](ke-hoach-thuc-nghiem.md).
- **T1:** không cấu hình judge nào đạt ngân sách; cấu hình tốt nhất vẫn vượt ngân sách 6,2 lần (5,2 lần ở cận dưới 95%), đo trên mã giữ định dạng gốc.
- **T2:** **hướng dự đoán ghi trong mô tả task bị bác bỏ**, nhưng dự đoán nhị thức không tham số (K = 2 > K = 1 > K = 3) thì khớp.
- **T3:** tìm ra bug pytest ERROR bị tính là bác bỏ (β_exec 0,073 → 0,057 sau khi sửa).
- **T5:** gán nhãn lại 144 mệnh đề theo nhân chứng thực thi (hai lượt độc lập có AI hỗ trợ, đồng thuận 140/144, κ = 0,94). Chỉ 40% (hẹp) / 22% (rộng) số mệnh đề của hàm lỗi thật sự bị vi phạm, nên phần lớn lợi thế của judge ở mức mệnh đề biến mất.
- **T6:** **bug định tuyến** làm φ_reg = −0,250; sau khi sửa, độ chính xác của toàn liên minh tăng 0,774 → 0,935.
- **T8:** **dự đoán bị bác bỏ theo chiều ngược**: recall của CPG là 0,993 nhưng precision chỉ 0,764–0,981.

**Quy tắc xử lý kết quả.** Kết quả *thay đổi* một khẳng định thì đưa vào bài; kết quả *xác nhận* thì đưa vào phụ lục; kết quả *mâu thuẫn* thì ghi vào mục hạn chế.

## V9 — Ba vòng viết lại bài

- **Vòng cấu trúc:** số hình/bảng giảm 37 → 15 trong bài chính, phần còn lại sang phụ lục; khoảng 22 500 → 16 600 từ; tóm tắt có cấu trúc.
- **Vòng lập luận:** gộp phần phương pháp trùng lặp (14 → 9 tiểu mục); related work từ 9 → 6 nhóm; gỡ một trích dẫn nói điều mà nguồn không nói.
- **Vòng phản biện "mắt mới"** (12 lỗi nghiêm trọng về kỹ thuật, 9 về lập luận):
  - **Định lý 1(a) sai** (giá trị max trên các tập không phải là cận của hợp các tập);
  - **Định lý 3 bị đảo** giữa điều kiện cần và đủ;
  - Thuật toán 1 không bao giờ cảnh báo được bất thường;
  - chính SpecMirror cũng vượt ngân sách (f = 0,045, gấp 2,1 lần).

  Tất cả đều được sửa, trừ 14 mục cần thêm dữ liệu được hoãn sang đợt D (E0–E9).

## V10 — Kiểm toán lý thuyết, thuật toán, mô hình

- **Lý thuyết:** ngân sách cảnh báo sai nếu không có giả thiết về phụ thuộc (có phản ví dụ k = 2, f = 0,0513) → thêm dạng không phụ thuộc b = α⋆/k̄. Bốn "Định lý" đổi thành **Mệnh đề**. α⋆ = 0,10 được neo vào ngưỡng cảnh báo sai hiệu dụng 10% của phân tích tĩnh trong công nghiệp.
- **Thuật toán:** **bug thứ hai**: bản sinh lại bị lỗi hoặc quá thời gian vẫn bỏ phiếu "không tái tạo" → sửa thành từ chối bỏ phiếu. Trạng thái RESCUE thôi được tính là đáng tin.
- **Mô hình:** docstring vẫn còn trong mã được kiểm định (tức đề bài nằm ngay trong mã); thiếu trích dẫn một phương pháp "differential prompting" có trước.
- **Quyết định của nhóm:** Fidelity Probes (B4 cũ) trở thành biến thể ablation exec-only; ADR-RAG (B3 cũ) bị bỏ; báo cáo họ backdoor held-out; **bỏ mục tiêu tin cậy ε ≤ 0,10** (không kết luận nào thay đổi). Lập kế hoạch E0–E9 với quy trình "dự đoán trước, đo sau".

## V11 — Chạy đợt D (E0–E9)

- E0 tái lập được mọi con số đã báo cáo trong bài chính.
- E2: sửa luật biểu quyết gần như không đổi điểm vận hành.
- E3: nhãn mệnh đề làm **RQ2 mạnh hơn**.
- **E1 bác bỏ dự đoán:** bỏ docstring thì lợi thế có ý nghĩa thống kê của RQ1 biến mất.
- **E5 bác bỏ dự đoán:** không ước lượng được δ riêng cho phần cài cắm.
- E6: chênh lệch ở RQ1 lớn hơn nhiễu của bước tái dựng.
- E4 cho bằng chứng đầu tiên rằng judge cùng họ với mô hình sinh mã dễ chấp nhận vi phạm của nó hơn.
- E7 chưa chạy.

## V12 — Chốt cách trình bày

- **RQ1 thu hẹp:** qua 5 mẫu tái dựng, SpecMirror có F1 mức hàm cao nhất ở từng mẫu, cao hơn trung bình của các judge 11–18%, ít cảnh báo sai hơn 1,4–2,8 lần (trên mã giữ định dạng gốc). Khẳng định ý nghĩa thống kê theo cặp bị gỡ bỏ. Thứ hạng chỉ đúng với mã gốc: in lại mã bằng ast.unparse thì B3 đạt F1 0,931, cao hơn SpecMirror 0,877 (supp_results.tex, mục "Source formatting and docstrings").
- δ̂ được diễn giải lại là tỷ lệ tái tạo hành vi *có chủ đích* (0,620 → 0,662).
- Câu trả lời RQ2 đổi từ "có, nhưng ít" thành **"Có"** (rủi ro chọn lọc thấp hơn 57% / 44% với nhãn mệnh đề).
- Các kết quả âm (docstring, ý nghĩa thống kê theo từng mẫu) được đưa vào phụ lục của bài báo (supplement) thay vì bỏ đi.

## Những kết quả âm được giữ lại

- Recall mức hàm của SpecMirror thấp nhất trong các phương pháp.
- Expert phân rã không đóng góp; trạng thái RESCUE không bao giờ xảy ra.
- Kênh cấu trúc đạt 0/64 trên họ held-out; truy vấn tĩnh là đủ với các mẫu đã biết.
- f của SpecMirror bằng 2,1 lần ngân sách.
- Lợi thế ở RQ1 không bền khi bỏ docstring (phụ lục của bài báo; báo cáo mục 6.3).
- Precision của CPG trên mã thật mâu thuẫn với ε_arch ≈ 0.
