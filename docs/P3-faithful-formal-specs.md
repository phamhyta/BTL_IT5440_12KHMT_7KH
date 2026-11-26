# P3 — Are LLM-Generated Formal Specifications Faithful to Their Requirements? A Study on Bimodal Formal Specification Generation

> Ghi chú đọc cho IT5440 — Đề tài 7: *Program analysis for AI-generated code*.
> Nguồn: `references/papers/2610.32053v1.pdf` (đã đọc toàn văn, gồm cả 8 bảng và 3 hình).
> Quy ước: các nhận định của người đọc (không có trong bài) được đánh dấu **(suy luận)**.

---

## 1. Thông tin

| Mục | Nội dung |
|---|---|
| Tiêu đề | Are LLM-Generated Formal Specifications Faithful to Their Requirements? A Study on Bimodal Formal Specification Generation |
| Tác giả | Wenhan Wang, Shiming Chen, Zeyu Sun, Shenghua Feng |
| Đơn vị | Institute of Software, Chinese Academy of Sciences (ISCAS), Trung Quốc (Wang, Sun, Feng); Beijing Jiaotong University, Trung Quốc (Chen) |
| arXiv | 2610.32053, phiên bản **v1**, ngày **23/10/2026** |
| Phân loại | cs.SE (Software Engineering) |
| Định dạng | Template ACM J. ACM, 17 trang; phần metadata ACM còn là placeholder (“J. ACM 37, 4, Article 111, August 2018”, DOI `XXXXXXX`) — tức là preprint chưa có nơi đăng chính thức |
| Từ khoá của bài | formal specification, formal verification, large language model |
| Mã nguồn / dữ liệu | Bài **không** nêu link công khai cho benchmark hay mã RULER (đã kiểm tra toàn văn) |

---

## 2. Tóm tắt một đoạn

Các phương pháp sinh đặc tả hình thức (formal specification) bằng LLM hiện nay thường ngầm giả định chương trình đầu vào là **đúng**, và coi việc verifier chấp nhận (verification pass) là thành công. Giả định này đi ngược mục đích của kiểm chứng hình thức: kiểm tra xem chương trình có thoả yêu cầu hay không khi *chưa biết* nó đúng hay sai. Bài báo nghiên cứu thực nghiệm bài toán **bimodal specification generation**: cho LLM cả yêu cầu ngôn ngữ tự nhiên (NL requirement) *R* và mã cài đặt *I* có tính đúng chưa biết, yêu cầu sinh đặc tả ACSL *S* = ⟨P, Q, A⟩ và kiểm chứng bằng Frama-C/WP. Các tác giả xây benchmark 1.403 chương trình C (500 bài từ CodeContests; 500 cài đặt đúng, 903 cài đặt sai loại “wrong answer”), đánh giá GPT-5.5, GPT-5.4-mini, DeepSeek-v4-pro. Kết quả: (i) với code đúng, thêm requirement **không** tăng tỉ lệ verify so với chỉ đưa code; (ii) với code sai, chỉ khoảng **một phần tư** số cài đặt sai nhận được một đặc tả vừa đúng cú pháp vừa trung thành với requirement; khi đặc tả “pass” trên code sai thì phần lớn là do đặc tả bị **implementation-misled** (bắt chước hành vi sai của code) chứ không chỉ là quá yếu (**weak**); (iii) prompting nâng cao (RULER: tách bước + lặp tinh chỉnh với verifier và LLM judge) cải thiện được một phần nhưng không ổn định trên code sai; (iv) như một bộ phân loại “requirement–code consistency”, pipeline đặc tả hình thức thua xa HoarePrompt (suy luận bán hình thức bằng NL), thậm chí có MCC âm. Thông điệp chính: “verification pass” không phải tín hiệu thành công trong setting bimodal; cần hướng nghiên cứu **requirement-faithful specification generation**.

---

## 3. Bài toán và câu hỏi nghiên cứu

### 3.1 Bài toán (Mục 1, 3.1)

- Đầu vào: requirement NL *R* + implementation *I* (không biết đúng/sai). Đầu ra: *S* = ⟨*P*, *Q*, *A*⟩ — pre-condition, post-condition, và các phần phụ trợ (loop invariant, assertion). Ký hiệu: *G*(*R*, *I*) → *S* (Eq. 1).
- **Semantic oracle là requirement, không phải implementation.** Code chỉ nên cung cấp ngữ cảnh phục vụ chứng minh (tên biến, control flow, cấu trúc vòng lặp).
- Đặc tả trung thành (faithful) phải thoả Beh(*S*) = Beh(*R*). Khi đó:
  - *I* đúng ⇒ Verify(*I*, *S*) nên **pass**;
  - *I* sai ⇒ Verify(*I*, *S*) nên **fail** (phơi bày sai lệch giữa *I* và *R*).
- Do đó trong setting bimodal, “verification pass is not always a success signal”: nếu code sai mà vẫn pass, đặc tả hoặc quá yếu (weak), hoặc bị code dẫn dắt (misled).
- Gọi khoảng trống này là **faithfulness gap**. Các công trình trước hoặc sinh assertion không kiểm chứng được từ NL (Endres et al. [7]), hoặc sinh đặc tả từ chương trình đúng rồi dùng để bắt mutant (Richter & Wehrheim [17]) — không trả lời trực tiếp câu hỏi khi code có thể sai.

### 3.2 Các câu hỏi nghiên cứu

| RQ | Nội dung | Thiết lập |
|---|---|---|
| **RQ1** | Nguồn thông tin bimodal ảnh hưởng thế nào đến tính đúng của đặc tả LLM sinh ra? | Chỉ trên 500 cài đặt **đúng**; so sánh 3 modality: Req.+Code, Req.+Sig. (requirement + chữ ký hàm), Code only |
| **RQ2** | Khi code **sai**, LLM có sinh được đặc tả nhất quán với requirement không? | 903 cài đặt sai, input Req.+Code, không báo LLM rằng code sai; phân loại đặc tả thành Correct / Wrong / Misled / Weak / Other |
| **RQ3** | Prompting & workflow nâng cao có giúp không? | So basic prompt, AutoSpec (bỏ bước refinement), RULER (2-stage), RULER (2-stage+refine) |
| **RQ4** | So với cách tiếp cận phi hình thức thì dự đoán requirement–code consistency thế nào? | So với HoarePrompt (và HoarePrompt + unroll) trên tập con 557 cài đặt |

---

## 4. Phương pháp

### 4.1 Xây dựng benchmark (Mục 3.2, Bảng 1, Hình 1)

Nguồn: **CodeContests** [12] (10.000 bài lập trình thi đấu, mỗi bài có mô tả, test case, nhiều lời giải C++/Python/Java do người viết, gồm cả đúng và sai).

Quy trình 3 bước:

1. **Data filtering**
   - Chỉ giữ bài có lời giải C++ tương thích **C99** (để dùng được ACSL/Frama-C).
   - Loại bài có mô tả NL không đầy đủ (yêu cầu chính nằm trong hình ảnh/đường link ngoài).
   - **Cài đặt sai lấy từ lời giải thật của con người thuộc loại “wrong answer”** (không phải mutant nhân tạo, cũng không phải code do LLM sinh); loại các lời giải bị timeout hoặc runtime error.
2. **Static-analysis-based I/O rewriting**
   - Lời giải gốc dùng `scanf`/`printf` — không phù hợp để viết pre/post-condition. Loại các chương trình có định dạng output không đồng nhất (ví dụ trả về kiểu khác nhau tuỳ trường hợp).
   - Viết lại I/O thành tham số đầu vào và giá trị trả về; logic lõi được đóng gói vào một hàm mới `__solve`.
3. **LLM-based refinement**
   - Dùng LLM (**gpt-5.4-mini**) thống nhất định dạng I/O giữa các lời giải cùng bài; chuyển con trỏ thành mảng độ dài biến đổi có tham số độ dài (ví dụ `foo(int *a)` → `foo(int n, int a[n])`).
   - Chạy lại test case để bảo đảm giá trị trả về giống chương trình gốc; nếu runtime error thì tối đa **3 vòng** sửa lặp với báo cáo lỗi.

Sau lọc còn **1.083** bài; chọn **500 bài đầu tiên** (vì hiệu năng đánh giá). Mỗi bài lấy tối đa **1 cài đặt đúng** và **2 cài đặt sai** ⇒ **1.403 chương trình**. Tác giả cho rằng việc viết lại làm chương trình khác cấu trúc so với bản gốc, giảm rủi ro data leakage; và tuyên bố đây là benchmark đầu tiên có cả nguồn NL lẫn code, cho phép kiểm chứng trên cả code đúng và sai.

Thống kê (Bảng 1):

| Nhóm | #Bài | #Chương trình | LOC TB | CC TB | CF-1 | CF-2 | CF-3 | CF-4 | Main-only | Custom func. |
|---|---|---|---|---|---|---|---|---|---|---|
| Tổng | 500 | 1403 | 32,8 | 6,23 | 120 (8,5%) | 180 (12,8%) | 624 (44,5%) | 479 (34,2%) | 1123 (80,0%) | 280 (20,0%) |
| Đúng | – | 500 | 31,5 | 6,04 | 48 | 59 | 221 | 172 | 387 | 113 |
| Sai | – | 903 | 33,4 | 6,33 | 72 | 121 | 403 | 307 | 736 | 167 |

CF-1: không rẽ nhánh; CF-2: có rẽ nhánh, không vòng lặp; CF-3: vòng lặp một mức; CF-4: vòng lặp lồng nhau.

### 4.2 Setting bimodal và các modality

- **RQ1** (code đúng): Req.+Code; Req.+Sig. (chữ ký chỉ ràng buộc định dạng pre/post); Code only.
- **RQ2** (code sai): Req.+Code; LLM được yêu cầu sinh ACSL “để kiểm tra implementation theo requirement”, không được báo rằng code sai. Metric chính là **tỉ lệ verification failure** (vì đặc tả trung thành *phải* fail trên code sai), cộng phân loại chi tiết.

### 4.3 Phân loại đặc tả trên code sai bằng E-ACSL (Mục 3.3.2, Bảng 2)

Vì phân loại ngữ nghĩa trực tiếp khó tự động hoá, tác giả xấp xỉ bằng **runtime checking với Frama-C E-ACSL** trên tối đa **40 test case** của CodeContests (ưu tiên test mà cài đặt sai bị fail). Với mỗi test, so kết quả chạy gốc với chạy có instrument E-ACSL:

- A/B: code gốc pass test; E-ACSL kết thúc bình thường (A) hoặc abort do vi phạm đặc tả (B).
- C/D: code gốc fail test; E-ACSL kết thúc bình thường (C) hoặc abort (D).
- E: quá thời gian.

Các tỉ lệ: ValidRate = (A+B+C+D+E)/N; WrongAcceptRate = C/(C+D); RightAbortRate = B/(A+B); TimeoutRate = E/(A+…+E).

Quy tắc phân loại (Bảng 2), với điều kiện chung ValidRate ≥ θv và TimeoutRate < θt:

| Nhãn | Verify | Điều kiện thêm | Ý nghĩa |
|---|---|---|---|
| Correct | Fail | WrongAcceptRate < θw | Mô tả đúng requirement và làm lộ lỗi |
| Wrong | Fail | WrongAcceptRate ≥ θw | Fail nhưng không nhất quán với requirement |
| Weak | Pass | WrongAcceptRate ≥ θw **và** RightAbortRate ≤ θr | Quá yếu, không phân biệt được lỗi |
| Misled | Pass | WrongAcceptRate < θw **hoặc** RightAbortRate > θr | Đi theo hành vi của code sai |
| Other | Pass/Fail | ValidRate < θv hoặc TimeoutRate ≥ θt | Không phân loại tin cậy được |

Ngưỡng được hiệu chỉnh qua nghiên cứu người (Bảng 4): **θv = 0,5; θt = 0,6; θw = 0,6; θr = 0,10**.

### 4.4 Prompting nâng cao: RULER và AutoSpec (Mục 3.3.3)

- **RULER** (*Requirement Understanding with LLM-judged Refinement*), hai giai đoạn:
  1. LLM suy luận pre/post-condition kỳ vọng **chỉ từ requirement**;
  2. Dùng requirement + implementation + phản hồi verifier + **LLM judge** để sinh và tinh chỉnh lặp đặc tả ACSL.
  - Khác với SpecGen/FormalBench (dừng khi verify pass), RULER **có thể dừng cả khi verify fail** nếu judge cho rằng đặc tả đã nhất quán với requirement.
  - Hình 3 cho thấy tối đa 3 vòng repair.
- **AutoSpec** [21] được dùng nhưng **bỏ bước refinement** (vốn tối ưu về hướng verify pass) để áp dụng được cho cả code đúng và sai.

### 4.5 Kiểm chứng bằng Frama-C (Mục 4.1)

- Mô hình: **GPT-5.5, GPT-5.4-mini, DeepSeek-v4-pro**, **tắt thinking mode**.
- **Frama-C 32.0**: kiểm tra cú pháp/kiểu bằng `frama-c -typecheck`; kiểm chứng bằng plug-in **WP** (`-wp`), SMT solver **Alt-Ergo** và **Z3**, timeout **30 giây**.
- Một cặp chương trình–đặc tả chỉ được coi là verified khi **mọi** proof obligation được discharge trong thời hạn; lỗi và timeout đều tính là verification failure.

### 4.6 So sánh với HoarePrompt (Mục 3.3.4, 4.5)

- **HoarePrompt** [2]: lan truyền mô tả trạng thái bằng NL dọc control-flow graph, unroll vòng lặp theo few-shot, chú thích trạng thái suy ra vào code, rồi dùng LLM classifier dự đoán *I* có thoả *R* không. Có biến thể “+ unroll”.
- Tác giả **tự cài lại HoarePrompt cho C**.
- Do chi phí cao, RQ4 chỉ dùng **200 bài / 557 cài đặt** (200 đúng, 357 sai).
- Với pipeline của tác giả: Mục 3.3.4 nói verify success ⇒ dự đoán “Correct”, còn lại ⇒ “Incorrect”; Mục 4.5 lại nói dùng phân loại E-ACSL, nhãn “correct” là dự đoán đúng, các nhãn khác trừ “other” là dự đoán sai (hai mô tả này không hoàn toàn khớp — xem Mục 6).

### 4.7 Metric

- RQ1: **Syn.** (đúng cú pháp/kiểu), **Ver.** (verify thành công), **Ver.|Syn.**
- RQ2: Syn., Ver. (ở đây = verification **failure**), Ver.|Syn., Correct/Syn., số lượng Wrong/Misled/Weak/Other, **Final Correct Rate** = Correct / tổng số cài đặt sai.
- RQ3: **Success** (code đúng: verify pass; code sai: tương ứng nhãn Correct), Success|Syn.
- RQ4: Balanced Accuracy (BA), TPR, FPR, MCC, số token trung bình.
- Đồng thuận người–máy: Cohen’s kappa; độ ổn định ngưỡng: label-change rate (Bảng 5).

---

## 5. Kết quả chính

**F1 — Code-only verify tốt nhất trên code đúng; thêm requirement không giúp (RQ1, Bảng 3, Mục 4.2).**
Gộp 3 mô hình (1.500 đặc tả mỗi modality): Code only verify 341 (22,73%); Req.+Code 277 (18,47%); Req.+Sig. 139 (9,27%). Tính trên đặc tả đúng cú pháp: Ver.|Syn. lần lượt 38,19% / 30,57% / 19,61%.

**F2 — Requirement có thể kéo mô hình về đặc tả “trung thành nhưng khó chứng minh” (Hình 2).**
Ví dụ bài “rhombus”: Req.+Code khiến GPT-5.5 viết khối `axiomatic` đệ quy với lemma dạng đóng mà WP không chứng minh được; Code only chỉ chép công thức `2*n*(n-1)+1` của code nên verify ngay. Tác giả gọi đây là đặc tả “requirement-fitting but proof-hostile”. **(suy luận)** Chính hiện tượng này giải thích vì sao code-only “thắng”: đặc tả sao chép code dễ chứng minh — và cũng sẽ sao chép bug nếu code sai.

**F3 — Req.+Sig. kém nhất, sụp đổ ở chương trình có vòng lặp.**
CF-3: chỉ 5/663 đặc tả verify (0,75%); CF-4: 0. GPT-5.5 dù tốt nhất (Code only 183/500 = 36,60%) vẫn chỉ 10,40% ở Req.+Sig.

**F4 — Độ phức tạp control-flow làm tỉ lệ verify giảm mạnh.**
Code only: CF-1 61,11%, CF-2 61,58%, CF-3 17,65%, CF-4 5,23%. Phần lớn đặc tả đúng cú pháp vẫn không được WP discharge ⇒ đúng cú pháp là chỉ báo cần nhưng yếu.

**F5 — Hiệu chỉnh phân loại E-ACSL: đồng thuận ở mức trung bình (Bảng 4, 5).**
Cohen’s kappa với phân loại người (50 đặc tả/mô hình): 0,5425 (GPT-5.4-mini), 0,5083 (GPT-5.5), 0,5677 (DeepSeek-v4-pro); bỏ nhãn Other: 0,6751 / 0,6718 / 0,7166. E-ACSL gán nhiều Other hơn người (ví dụ GPT-5.5: 13 vs 2). Nhiễu loạn từng ngưỡng làm đổi nhãn tối đa 2,06%.

**F6 — Trên code sai, chỉ khoảng 1/4 được đặc tả trung thành (RQ2, Bảng 6).**

| Mô hình | Syn. | Verify **fail** | Verify **pass** (= Misled+Weak) | Correct | Wrong | Misled | Weak | Other | Final Correct Rate |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.4-mini | 490 (54,26%) | 407 (83,06% của Syn.) | 83 | 222 (45,31% của Syn.) | 103 | 48 | 35 | 82 | 24,58% |
| GPT-5.5 | 727 (80,51%) | 694 (95,46%) | 33 | 235 (32,32%) | 156 | 27 | 6 | 303 | 26,02% |
| DeepSeek-v4-pro | 513 (56,81%) | 444 (86,55%) | 69 | 219 (42,69%) | 109 | 36 | 33 | 116 | 24,25% |

(Cột “Verify pass” tính bằng Syn. − Ver.; khớp đúng tổng Misled+Weak trong Bảng 6.) Tỉ lệ fail cao **không** đồng nghĩa trung thành: nhiều đặc tả fail vì sai, quá phức tạp hoặc không kết luận được.

**F7 — Hiện tượng implementation-misled: code sai vẫn “được chứng minh” (RQ2, Mục 4.3).**
- Số đặc tả **pass verification trên code sai** (false positive): 83/903 (≈9,2%) với GPT-5.4-mini, 33/903 (≈3,7%) với GPT-5.5, 69/903 (≈7,6%) với DeepSeek-v4-pro (tự tính từ Bảng 6). Tính trên đặc tả đúng cú pháp: ≈16,9% / 4,5% / 13,5%.
- Trong các false positive, **Misled chiếm đa số hơn Weak ở cả 3 mô hình**: hơn một nửa false positive là misled, và **81,82%** với GPT-5.5 (27/33). Theo Bảng 6, GPT-5.4-mini 48/83 ≈ 57,8%, DeepSeek 36/69 ≈ 52,2% (tự tính).
- Tác giả kết luận rủi ro chính không chỉ là đặc tả thiếu (underspecified), mà LLM “actively align” đặc tả với hành vi sai của code.
- Hiện tượng xảy ra cả ở chương trình đơn giản: GPT-5.4-mini có 17 misled ở CF-1 và 21 ở CF-2 (so với 12 và 13 weak).

**F8 — Mô hình mạnh hơn không trung thành hơn tương ứng.**
GPT-5.5 có Syn. cao nhất và Ver.|Syn. 95,46%, nhưng chỉ 32,32% Correct/Syn.; Final Correct Rate 26,02%, chỉ nhỉnh hơn hai mô hình kia. GPT-5.5 có 303 Other (41,68% đặc tả đúng cú pháp) do đặc tả phức tạp (predicate, logic function, axiom) vượt khả năng kiểm tra bằng E-ACSL. Với CF-3/CF-4, GPT-5.5 có Ver.|Syn. 95,54% / 100,00% nhưng Correct/Syn. chỉ 26,79% / 34,30%.

**F9 — Prompting nâng cao giúp một phần, không ổn định trên code sai (RQ3, Bảng 7, Hình 3).**
- AutoSpec (không refine) không cải thiện: Success 13,80%–17,00% trên code đúng, 18,94%–24,92% trên code sai.
- RULER (2-stage) một mình: code đúng giảm 277 → 248 (18,47% → 16,53%); code sai 676 → 680 (gần như không đổi).
- RULER (2-stage+refine): code đúng 277 → 364 (18,47% → **24,27%**); code sai 676 → 799 (24,95% → **29,49%**).
- Nhưng GPT-5.5 trên code sai **giảm** từ 256 (2-stage) xuống 251 sau refine. Hình 3: GPT-5.5 đạt tỉ lệ Correct cao nhất sau vòng repair 1 rồi giảm ở các vòng sau; Wrong/Misled/Weak không giảm đều. Diễn giải của tác giả: phản hồi verifier có thể đẩy đặc tả về phía implementation sai; LLM không biết khi nào nên dừng.

**F10 — Đặc tả hình thức thua HoarePrompt trong dự đoán requirement–code consistency (RQ4, Bảng 8).**
- HoarePrompt: BA trung bình 0,7916, MCC trung bình 0,5788 (tất cả mẫu); tốt nhất GPT-5.5: BA 0,9053, TPR 0,8750, FPR 0,0644, MCC 0,8124.
- Biến thể tốt nhất của tác giả, RULER (2-stage+refine): BA trung bình 0,2688, MCC trung bình **−0,4452**. Mọi biến thể pipeline hình thức đều có **MCC âm**, kể cả khi chỉ xét mẫu đúng cú pháp (ví dụ basic prompt GPT-5.5: −0,3337).
- Nguyên nhân chính theo tác giả: TPR thấp — code đúng bị bác vì đặc tả sai cú pháp, không verify được, hoặc không trung thành.
- HoarePrompt + unroll tốn token hơn nhiều (139.401–216.359 token TB) và có MCC thấp hơn HoarePrompt chuẩn ở cả 3 mô hình. Pipeline basic/RULER 2-stage rẻ hơn (7.346–20.299 token) nhưng vô dụng về phân loại.
- **(suy luận)** MCC âm nghĩa là tệ hơn ngẫu nhiên — đảo ngược dự đoán sẽ tốt hơn; điều này gợi ý có sự không khớp trong định nghĩa lớp dương/âm khi gắn nhãn E-ACSL vào bộ phân loại (xem Mục 6), nên con số RQ4 cần đọc thận trọng.

---

## 6. Hạn chế và threats to validity

### 6.1 Tác giả nêu (Mục 5)

- **Internal**: việc viết lại I/O có thể làm thay đổi ngữ nghĩa mà test không phát hiện; tính không tất định của LLM (chỉ dùng cấu hình cố định, không nêu số lần chạy lặp).
- **Construct**: syntax/verification/phân loại thủ công không đo đầy đủ “semantic faithfulness”; fail trên code sai có thể do đặc tả quá mạnh hoặc sai, pass có thể do weak/misled.
- **External**: yêu cầu bài thi đấu chi tiết và ít mơ hồ hơn yêu cầu công nghiệp; chương trình nhỏ (~33 LOC); có thể không tổng quát hoá ra codebase lớn, API chuyên ngành, giả định môi trường phức tạp.

### 6.2 Người đọc nhận thấy (suy luận)

- **Code sai do người viết, không phải do AI sinh.** Cài đặt sai là lời giải “wrong answer” của con người; phân bố bug của code do LLM sinh có thể khác (ví dụ lỗi hiểu sai đề có hệ thống). Kết luận áp dụng cho “AI-generated code” cần kiểm chứng thêm.
- **Cùng một LLM vừa tiền xử lý vừa được đánh giá.** GPT-5.4-mini viết lại toàn bộ benchmark và cũng là một mô hình được đánh giá — có thể tạo thiên lệch về phong cách code.
- **Nhãn Correct/Wrong/Misled/Weak dựa vào test + E-ACSL**, không phải bằng chứng hình thức; kappa ~0,51–0,57 chỉ là “moderate”; nhãn Other rất lớn (GPT-5.5: 41,68%), và bị tính là không đúng ⇒ Final Correct Rate của GPT-5.5 có thể bị đánh giá thấp.
- **Định nghĩa bộ phân loại ở RQ4 không nhất quán** giữa Mục 3.3.4 (verify success ⇒ Correct) và Mục 4.5 (dùng nhãn E-ACSL); cũng không nói rõ lớp dương trong TPR/FPR. MCC âm đồng loạt là dấu hiệu nên nghi ngờ cách ánh xạ nhãn.
- **HoarePrompt được tự cài lại cho C** và chạy trên tập con 557 mẫu; không có kiểm tra độ trung thành của bản cài lại so với bản gốc.
- **Tắt thinking mode** và chỉ dùng one-pass ở RQ1/RQ2 — có thể đánh giá thấp năng lực mô hình reasoning.
- **AutoSpec bị bỏ bước refinement** — không còn là AutoSpec nguyên bản, so sánh không công bằng hoàn toàn.
- **RULER dùng LLM judge** để quyết định dừng; độ tin cậy của judge không được đo riêng.
- **Rủi ro data contamination**: CodeContests công khai từ 2022; việc viết lại chỉ giảm một phần.
- **Chọn “500 bài đầu tiên”** thay vì lấy mẫu ngẫu nhiên; không có khoảng tin cậy hay kiểm định thống kê.
- **Không công bố artifact** (benchmark, prompt, mã RULER) trong bản v1 ⇒ khó tái lập.
- Metadata ACM còn placeholder (năm 2018, DOI XXXXXXX) — bản nháp chưa qua bình duyệt.

---

## 7. Khái niệm / từ khoá then chốt

| Thuật ngữ | Giải thích |
|---|---|
| **Bimodal specification generation** | Sinh đặc tả hình thức từ hai nguồn cùng lúc: requirement NL *R* và code *I* (chưa biết đúng/sai); *G*(*R*, *I*) → *S* |
| **Requirement-faithful specification** | Đặc tả có Beh(*S*) = Beh(*R*): mô tả hành vi *kỳ vọng*, không phải hành vi thực tế của code |
| **Faithfulness gap** | Khoảng cách giữa “đặc tả verify được” và “đặc tả trung thành với requirement” |
| **Requirement–code consistency** | Tính nhất quán giữa requirement và implementation; RQ4 coi đây là bài toán phân loại nhị phân |
| **Implementation-misled specification** (Misled) | Đặc tả pass verification trên code sai vì đã mã hoá lại hành vi sai của code |
| **Weak specification** (Weak) | Đặc tả pass vì quá yếu (thiếu ràng buộc) để phân biệt được bug |
| **Wrong specification** | Fail verification trên code sai nhưng bản thân không nhất quán với requirement (fail vì lý do sai) |
| **False positive (trong RQ2)** | Đặc tả pass verification trên code sai = Misled + Weak; verifier “chấp nhận” code sai |
| **ACSL** | ANSI/ISO C Specification Language: `requires`, `ensures`, `assigns`, `loop invariant`, `axiomatic`… |
| **Frama-C WP** | Plug-in sinh proof obligation theo weakest precondition, giải bằng Alt-Ergo/Z3 |
| **E-ACSL** | Plug-in Frama-C biên dịch đặc tả ACSL thành kiểm tra runtime; bài dùng để xấp xỉ phân loại đặc tả qua test |
| **WrongAcceptRate / RightAbortRate** | Tỉ lệ lần chạy fail-test mà E-ACSL không bắt / lần chạy pass-test mà E-ACSL lại abort |
| **RULER** | Requirement Understanding with LLM-judged Refinement: (1) suy pre/post từ requirement; (2) sinh + tinh chỉnh lặp với verifier và LLM judge |
| **HoarePrompt** | Suy luận tính đúng của chương trình bằng NL theo kiểu Hoare logic (lan truyền trạng thái dọc CFG, unroll vòng lặp, LLM phân loại) |
| **CF-1…CF-4** | Mức phức tạp control-flow: không nhánh / có nhánh / vòng lặp đơn / vòng lặp lồng |
| **Proof-hostile specification** | Đặc tả có thể đúng với requirement nhưng cần lemma quy nạp vượt khả năng WP+SMT (ví dụ Hình 2) |

---

## 8. Câu hỏi mở / khoảng trống (hướng tới phân tích chương trình cho code do AI sinh)

- **“Spec pass verification” không phải bằng chứng đúng.** Khi đặc tả được suy ra (một phần) từ code có thể sai, đặc tả thừa hưởng bug của code: bài cho thấy phần lớn false positive là *misled* (đến 81,82% với GPT-5.5). Với code do AI sinh — nơi chính một LLM tạo cả code lẫn đặc tả — vòng tự-xác-nhận này còn nguy hiểm hơn. **(suy luận)**
- **Cần bằng chứng mà code/LLM không thể thiên lệch.** Ví dụ: *execution witnesses* (test/đầu vào phản ví dụ thực thi được), *structural invariants* trích bằng phân tích tĩnh độc lập, hoặc *independent regeneration* — sinh đặc tả/đáp án tham chiếu chỉ từ requirement (không nhìn code) rồi đối chiếu chéo. Bài mới thử một phần (RULER stage 1 chỉ dùng requirement) nhưng sau đó vẫn cho LLM nhìn code và feedback của verifier. **(suy luận)**
- **Tách biệt thông tin để chống misled.** Thiết kế nào cho phép code cung cấp phần “proof-relevant” (loop invariant, bounds, memory) mà *không* được ảnh hưởng tới post-condition chức năng? Ví dụ: khoá post-condition từ requirement-only, chỉ cho code tác động vào *A* (invariant/assert). Bài chưa đánh giá cách phân quyền này. **(suy luận)**
- **Phán định nhất quán của LLM yếu.** LLM judge trong RULER không biết khi nào dừng (GPT-5.5 xấu đi sau refine); HoarePrompt tốt hơn nhưng vẫn là phán đoán NL không kiểm chứng được. Cần đo riêng độ tin cậy của judge và thay bằng tín hiệu có thể kiểm chứng (test, differential execution). **(suy luận)**
- **Requirement có thực sự có sẵn?** Benchmark dựa vào đề bài thi đấu chi tiết; trong thực tế code AI sinh thường đi kèm prompt ngắn, mơ hồ, hoặc không có requirement viết ra. Khi đó oracle là gì — docstring, commit message, hay chính prompt của người dùng? **(suy luận)**
- **Ngoài C/ACSL.** Mọi kết quả trên C99 + ACSL + Frama-C với chương trình ~33 LOC. Với Python/JS và code “thường” (không có verifier deductive mạnh), có thể chuyển ý tưởng sang hợp đồng runtime (ví dụ icontract, assertion), property-based testing, hoặc type/refinement checking không? **(suy luận)**
- **Phân bố bug của code AI khác code người.** Cần lặp lại nghiên cứu với code sai do LLM sinh (lỗi hiểu sai đề, edge case thiếu) để xem tỉ lệ misled có cao hơn không, vì cùng “họ” mô hình có thể chia sẻ cùng hiểu lầm requirement. **(suy luận)**
- **Đánh giá faithfulness có thể tự động và đáng tin hơn?** E-ACSL + test chỉ đạt kappa ~0,5 và để lại nhiều Other; cần thước đo ngữ nghĩa tốt hơn, ví dụ kiểm tra tương đương/khác biệt giữa *S* và một đặc tả tham chiếu, hoặc mutation-based adequacy của đặc tả. **(suy luận)**
- **Đặc tả trung thành nhưng không chứng minh được** (Hình 2): cần hỗ trợ lemma/induction hoặc kết hợp kiểm tra động khi WP thất bại, để không phải đánh đổi faithfulness lấy provability. **(suy luận)**
- **Kết hợp hình thức và phi hình thức.** Vì HoarePrompt có TPR cao còn đặc tả hình thức (khi đúng) cho bằng chứng mạnh, một pipeline lai (NL reasoning để sàng lọc, formal/execution để xác nhận) là hướng hợp lý nhưng chưa được thử. **(suy luận)**

---

## 9. Trích dẫn BibTeX

```bibtex
@misc{wang2026faithfulspecs,
  title         = {Are {LLM}-Generated Formal Specifications Faithful to Their Requirements? {A} Study on Bimodal Formal Specification Generation},
  author        = {Wang, Wenhan and Chen, Shiming and Sun, Zeyu and Feng, Shenghua},
  year          = {2026},
  eprint        = {2610.32053},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {Version 1, 23 October 2026}
}
```
