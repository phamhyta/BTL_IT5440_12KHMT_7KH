# P2 — From Natural Language to Verified C: Verification-Guided Generation with ACSL Specifications

> Ghi chú đọc cho IT5440 "Principles and Techniques of Program Analysis", Đề tài 7: *Program analysis for AI-generated code*.
> Nguồn: arXiv:2610.30725v1. Mọi con số dưới đây lấy trực tiếp từ bài báo (ghi rõ bảng/mục). Các nhận định riêng của người đọc được đánh dấu **(suy luận)**.

---

## 1. Thông tin

| Mục | Nội dung |
|---|---|
| Tiêu đề | From Natural Language to Verified C: Verification-Guided Generation with ACSL Specifications |
| Tác giả | Zian Wang, Qin Li, Weisong Sun, Haibin Cai |
| Đơn vị | East China Normal University, Shanghai (Wang, Li, Cai); Nanyang Technological University, Singapore (Sun) |
| arXiv | 2610.30725, phiên bản v1, ngày 22/10/2026 |
| Phân loại | cs.SE (Software Engineering) |
| Index terms | LLMs, Formal Verification, Verified Code Generation, ACSL, Frama-C |
| Tên hệ thống | **VeriGen-C** |
| Artifact công khai | Không thấy link mã nguồn/dữ liệu trong bản v1 (chỉ nói kết quả trung gian được lưu lại "for audit") |

## 2. Tóm tắt một đoạn

Bài báo coi bài toán "từ yêu cầu ngôn ngữ tự nhiên (NL) sang C đã được kiểm chứng" là bài toán **sinh đồng thời (joint generation) code C và đặc tả ACSL**, chứ không phải sinh code rồi chú thích sau. Tác giả chỉ ra ba kiểu thất bại khi LLM sinh code và spec tách rời: (i) thiếu *proof anchor* (trạng thái chương trình có tên mà cả invariant lẫn contract có thể tham chiếu), (ii) cấu trúc chương trình "thù địch" với suy luận tự động (con trỏ, early return, gọi thư viện lặp lại, `break` nhiều), (iii) mâu thuẫn giữa trạng thái ở mức code và sự kiện ở mức spec. Ngoài ra, ngay cả khi WP chứng minh thành công, spec có thể quá yếu (chỉ có an toàn bộ nhớ/khung). VeriGen-C gồm ba thành phần: (1) xây dựng đồng thời có hướng dẫn bởi tri thức kiểm chứng (verification knowledge), (2) vòng sửa lỗi định tuyến theo chẩn đoán (diagnosis-routed repair) dựa trên kết quả Frama-C/WP, chọn giữa sửa chỉ-spec và sửa cả code+spec, (3) bộ kiểm tra căn chỉnh yêu cầu (requirement-alignment check) loại bỏ contract "shell-only", mâu thuẫn hoặc không rõ. Trên HumanEval-X, FM-Bench và LiveCodeBench Lite, tỉ lệ thành công "WP-verified + requirement-aligned" tăng từ 5.5%→44.5%, 44.3%→80.0% và 6.5%→58.7% so với baseline one-shot cùng mô hình GPT-5.4.

## 3. Bài toán và câu hỏi nghiên cứu

### 3.1 Phát biểu bài toán (Mục II-B)

- Đầu vào: yêu cầu NL `r`.
- Đầu ra cuối: `O = (c, s, v, m)` — `c` là code C, `s` là spec ACSL, `v` là kết quả WP trên cặp `(c, s)`, `m` là báo cáo căn chỉnh yêu cầu (so `r` với `s`).
- Tiêu chí thành công (công thức (2)): `WP(c, s) = PASS ∧ Accept(ReqAlign(r, s))`.
- Toàn bộ quy trình tự động, có ngân sách sửa lỗi giới hạn, **không có can thiệp thủ công** vào artifact.
- Điểm nhấn: chứng minh WP là *specification-relative* — WP chỉ chứng minh code thoả spec sinh ra, không chứng minh spec phản ánh đúng yêu cầu NL.

### 3.2 Câu hỏi nghiên cứu (Mục IV)

| RQ | Nội dung |
|---|---|
| RQ1 — Overall effectiveness | VeriGen-C sinh artifact C+ACSL vừa qua WP vừa căn chỉnh yêu cầu hiệu quả đến đâu trên các benchmark? |
| RQ2 — Verification knowledge guidance | Hướng dẫn theo tri thức kiểm chứng đóng góp bao nhiêu vào thành công kiểm chứng và chất lượng căn chỉnh? |
| RQ3 — Diagnosis and routed repair | Chẩn đoán dựa trên verifier, phân loại lỗi và sửa định tuyến quan trọng thế nào cho tinh chỉnh lặp? |
| RQ4 — Model sensitivity and cost | VeriGen-C nhạy cảm thế nào với mô hình ngôn ngữ nền, và chi phí runtime/token ra sao? |

## 4. Phương pháp

### 4.1 Ý tưởng cốt lõi: proof anchor

- **Proof anchor** (Mục II-A): một trạng thái chương trình có tên, quan sát được — bound, counter, flag, witness, buffer hoặc result — mà cả loop invariant và function contract đều tham chiếu được.
- Ví dụ 1 (bài toán "chỉ số đầu tiên có `a[k] == x`, hoặc -1"), ba biến thể:
  - (A) Duyệt bằng con trỏ `p`, `end` + `return` sớm → WP **timeout** (`Fail_10_19`): prefix đã xử lý bị che sau `p - a`, không có anchor ổn định ở mức vòng lặp.
  - (B) Vòng lặp theo chỉ số + postcondition giàu ngữ nghĩa nhưng **thiếu bridge invariant** `res ≥ 0 ⇒ ∀k < res. a[k] ≠ x` → `Fail_21_22`.
  - (C) Code và spec được tái cấu trúc cùng nhau quanh anchor `i` (prefix đã xử lý) và `res` (witness) → `Pass_24_24`.
- Kết luận của ví dụ: code phải lộ ra trạng thái liên quan đến chứng minh; spec phải cung cấp tính chất "bắc cầu"; hai bên phải được thiết kế chung quanh cùng anchor.

### 4.2 Kiến trúc pipeline (Mục III, Hình 1)

VeriGen-C được mô hình như một **bounded state machine**. Tại vòng `i`, artifact là `x_i = (c_i, s_i)`; trạng thái tác vụ `σ_i` gồm yêu cầu, artifact hiện tại, kết quả WP, thông tin chẩn đoán, chiến lược sửa, báo cáo căn chỉnh (nếu có) và ngân sách còn lại.

Phân tách giữa bước sinh (LLM) và điều khiển tất định:

| Giai đoạn | Lời gọi LLM | Phần tất định |
|---|---|---|
| Xây dựng | 3 lời gọi: code C, loop annotations, function contract | Extraction, preflight, ACSL normalization |
| Mỗi vòng sửa | 1 lời gọi chẩn đoán + 1 lời gọi sửa | Parse lỗi, route selection |
| Căn chỉnh yêu cầu | 1 lời gọi phân rã mệnh đề (clause decomposition) | Prescreen, bucket mapping |

"Frama-C/WP remains the proof authority" — LLM không bao giờ tự quyết định một artifact là đúng.

### 4.3 Thành phần 1 — Xây dựng đồng thời có hướng dẫn tri thức kiểm chứng (III-A)

1. **Verifier-aware implementation guidance**: `c0 = G_code(r)`. Chính sách ưu tiên: bound tường minh, counter/witness có tên, flag tường minh biểu diễn trạng thái thuật toán, vòng lặp đơn điệu đơn giản, cập nhật bộ nhớ ít aliasing, trạng thái đầu ra tham chiếu được từ ACSL. Tránh: cập nhật nặng con trỏ, nhiều điểm thoát, gọi thư viện lặp lại, biểu thức nén.
2. **Proof-oriented specification guidance**: `s0 = G_spec(r, c0)`. Loop-level ACSL phải cung cấp hỗ trợ quy nạp trên các anchor (bound, frame facts, variants, counter đơn điệu, quan hệ flag–state, bridge invariant trên prefix đã xử lý). Function contract chỉ nói về hành vi quan sát được qua tham số, biến toàn cục, `\result`, buffer đầu ra; tránh dạng ACSL không hỗ trợ hoặc dễ gãy.
3. **ACSL normalization**: bỏ Markdown fence, thêm header chuẩn, chuẩn hoá `\result` và `\old`, sắp xếp mệnh đề, kiểm tra vị trí annotation, đẩy helper definition không hỗ trợ sang bước sửa.

Lưu ý: spec được sinh **sau và có điều kiện trên code** (`G_spec(r, c0)`), nhưng cả hai bị ràng buộc bởi cùng một bộ chính sách anchor — đó là nghĩa của "co-generation" ở đây.

### 4.4 Thành phần 2 — Vòng sửa định tuyến theo chẩn đoán (III-B, Algorithm 1)

- Preflight ACSL tất định → chạy Frama-C/WP → chuẩn hoá kết quả thành `Pass_m_n`, `Fail_m_n`, `INVALID`, `UNKNOWN` (m/n = số goal chứng minh được / tổng số goal).
- Chẩn đoán: `D(r, x_i, v_i, ρ_i, σ_i) ↦ (f_i, a_i, e_i)` — loại lỗi, hành động khuyến nghị, bằng chứng; `ρ_i` là báo cáo WP đã lọc.
- Định tuyến `Route ∈ {SPEC, JOINT, STOP}`:
  - `INVALID` → sửa spec (cú pháp, scope, thứ tự mệnh đề, vị trí annotation, frame, variant, construct không hỗ trợ).
  - Obligation chưa chứng minh được → mặc định sửa chỉ-spec (điều chỉnh loop facts, frame, postcondition, mệnh đề nặng lượng từ; "reshape" mệnh đề quá mạnh quanh anchor mà vẫn giữ nội dung yêu cầu).
  - **JOINT** (`R_joint`) chỉ đủ điều kiện sau số lần sửa chỉ-spec tối thiểu và khi có bằng chứng dai dẳng rằng hình dạng code cản trở chứng minh: witness bị ẩn, obligation thư viện chuỗi lặp lại, buffer không thấy được từ contract, variant hằng/ternary, control flow nhiều `break`. Không bao giờ kích hoạt bởi `INVALID`. Sửa code chỉ được phép để lộ anchor hoặc gỡ cấu trúc proof-hostile.
- "Deterministic failure categories and routing guards remain authoritative" — LLM chẩn đoán chỉ gợi ý.
- Ngân sách (IV-A): tối đa **5** lần sửa chỉ-spec, sau đó tối đa **3** lần sửa joint; joint đủ điều kiện sau **2** lần sửa chỉ-spec và khi chẩn đoán cho thấy bằng chứng code-shape.

### 4.5 Thành phần 3 — Requirement-alignment check (III-C)

- Lý do: WP có thể chứng minh contract hợp lệ nhưng quá yếu (chỉ safety, frame, nullability, range, return-shape).
- `ReqAlign(r, s*) = ⟨o, C, M, E⟩`: bucket kết quả, bằng chứng bao phủ theo mệnh đề, tập mismatch, giải thích.
- Bucket chấp nhận `B_acc = {slice, core, full}` (slice: ít nhất một nhánh/hướng; core: quan hệ input–output chính; full: mọi tính chất đặc thù của tác vụ). Bucket loại `B_rej = {shell-only, inconsistent, unclear}`.
- Ba bước: (1) prescreen tất định loại contract không có `ensures` chức năng hoặc chỉ có safety/frame; (2) LLM phân rã yêu cầu thành mệnh đề, trả về covered/missing/contradictory/ambiguous kèm đoạn ACSL tương ứng; (3) luật tất định ánh xạ sang bucket.
- Artifact bị loại **không** quay lại vòng sửa.

### 4.6 Ba failure mode mục tiêu (Abstract, I)

| Failure mode | Biểu hiện | Cơ chế xử lý |
|---|---|---|
| Thiếu / ẩn proof anchor | Spec phải tái dựng quan hệ từ biểu thức con trỏ, gọi thư viện; thiếu bridge invariant | Chính sách sinh code lộ anchor + loop-level ACSL hỗ trợ quy nạp |
| Cấu trúc thù địch với kiểm chứng | Con trỏ, early exit, `break` nhiều, thư viện chuỗi lặp lại → timeout/obligation thừa | Policy code + JOINT repair có giới hạn |
| Không nhất quán code/spec | Sinh/sửa riêng rẽ làm mất anchor chung | Co-design quanh anchor; repair phải bảo toàn quan hệ |
| (bổ sung) Spec quá yếu sau khi qua WP | Contract shell-only | Requirement-alignment check |

### 4.7 Cấu hình công cụ và mô hình (IV-A)

- Frama-C/WP với prover **Alt-Ergo** và **Z3**, memory model **Typed+real**, timeout **8 giây / proof obligation**. Qua WP chỉ khi *mọi* obligation được discharge.
- Mô hình chính: **GPT-5.4**, temperature 0.0, dùng chung cho VeriGen-C, one-shot và các ablation.
- RQ4: GPT-4.1, GPT-5.4, Gemini 3.1 Pro Preview, DeepSeek V4 Pro.
- Bài báo không nói rõ mô hình nào thực hiện lời gọi clause-decomposition của checker **(quan sát)**.

## 5. Thực nghiệm và kết quả chính

### 5.1 Benchmark (Bảng II, IV-B)

| Dataset | Số tác vụ | Cách xây dựng |
|---|---|---|
| HumanEval-X | 164 | Toàn bộ prompt C++, chuẩn hoá về giao diện C/ACSL chung |
| LiveCodeBench Lite | 201 / 342 | Giữ các bài khớp giao diện hàm đơn C/ACSL tất định; bỏ batch I/O, sai số số học, graph/tree, đầu ra constructive/không duy nhất; viết lại với tham số tường minh, buffer đầu ra do caller cấp, không stdin/stdout |
| FM-Bench | 70 / 90 | 90 bản ghi mức hàm trong 3,965 bản ghi của test split; loại 20 có Lean type/proof object, metaprogramming, generic/dependent type |

Bộ lọc giao diện được cố định trước khi chạy mô hình.

### 5.2 Baseline / ablation

- **One-shot**: cùng mô hình sinh trọn artifact C+ACSL trong một lời gọi, kiểm chứng một lần.
- **No-KG**: giữ workflow nhiều giai đoạn, ngân sách sửa, giao diện; thay tri thức kiểm chứng bằng chỉ dẫn chung.
- **No-diagnose**: giữ bước sinh ban đầu; tắt chẩn đoán, mọi kết quả non-pass đi thẳng vào joint repair.

### 5.3 Metric (IV-C)

- **WP pass rate**: tỉ lệ tác vụ có kết quả WP cuối là `Pass_*` (proof reachability).
- **Success** (metric chính): tỉ lệ *trên tổng số tác vụ* vừa qua WP vừa thuộc `B_acc`. Tác giả nhấn mạnh đây là "verified non-vacuous requirement content", **không** phải formalization đầy đủ.
- **ReqAlign Δ** = Success Rate − WP Rate (số âm = mất do lọc căn chỉnh).
- **Shell-only WP**: phần artifact qua WP bị loại vì chỉ có thuộc tính shell.
- Phụ: Invalid / Fail / Unknown; số lời gọi, vòng lặp, token.

### 5.4 Các phát hiện chính

1. **RQ1 — Hiệu quả end-to-end (Bảng IV).** Success: HumanEval-X 9/164 → 73/164 (5.5% → 44.5%, +39.0 pp); FM-Bench 31/70 → 56/70 (44.3% → 80.0%, +35.7 pp); LCB Lite 13/201 → 118/201 (6.5% → 58.7%, +52.2 pp). WP pass: 13→95, 31→61, 21→142 (tăng 50.0 / 42.9 / 60.2 pp).
2. **One-shot thất bại chủ yếu ở front-end (IV-E.1).** Số kết quả invalid cuối của one-shot: 142/164 (HumanEval-X), 33/70 (FM-Bench), 132/201 (LCB Lite). Ngược lại VeriGen-C có 53, 13, 89 WP pass đạt được *sau sửa*.
3. **WP pass đếm thừa (IV-E.1, IV-D).** HumanEval-X: 95 qua WP nhưng chỉ 73 được chấp nhận; LCB Lite: 142 → 118. Trong 298 artifact qua WP của lượt chạy chính, 51 bị checker loại.
4. **FM-Bench dễ nhất** vì mô tả nguồn đã nêu tên hàm, mô hình dữ liệu và hành vi nhánh; HumanEval-X và LCB Lite cần tái dựng hành vi ngầm từ ví dụ/câu chuyện (IV-E.1, diễn giải của tác giả).
5. **RQ2 — Tri thức kiểm chứng (Bảng V).** VeriGen-C hơn No-KG 31.1 / 35.7 / 33.8 pp Success (HumanEval-X 44.5% vs 13.4%; FM-Bench 80.0% vs 44.3%; LCB Lite 58.7% vs 24.9%). WP pass của No-KG: 37/42/104 so với 95/61/142.
6. **No-KG tăng WP nhưng không tăng Success (Bảng V).** FM-Bench: No-KG 42 WP pass nhưng 31 Success — bằng One-shot. LCB Lite: 54/104 artifact WP-pass của No-KG bị lọc. Tỉ lệ shell-only WP tăng khi bỏ KG: 9.5%→37.8% (HumanEval-X), 0.0%→19.0% (FM-Bench), 5.6%→27.9% (LCB Lite).
7. **Chi phí No-KG vs VeriGen-C (IV-E.2).** Số lời gọi 10.84/8.06/9.56 (No-KG) vs 10.21/6.29/9.50; số vòng 4.42/3.03/3.78 vs 4.10/2.14/3.75. Token trên HumanEval-X: 26.7K (No-KG) vs 51.0K (VeriGen-C).
8. **RQ3 — Chẩn đoán và định tuyến (Bảng VI).** WP rate chênh không nhiều (HumanEval-X 57.9% vs 48.8%; FM-Bench 87.1% vs 82.9%; LCB Lite 70.6% vs 63.7%), nhưng Success chênh 20.7 / 67.1 / 31.8 pp. No-diagnose đẩy shell-only WP lên 45.0% (36/80), 79.3% (46/58), 45.3% (58/128). Trường hợp rõ nhất: FM-Bench No-diagnose có 58 WP pass nhưng chỉ 9 Success (12.9%, ReqAlign Δ = −70.0 pp). Tức là "sửa rộng" code+spec giúp qua verifier bằng cách **làm yếu contract**.
9. **RQ4 — Độ nhạy mô hình (Bảng VII, HumanEval-X).**

   | Model | WP | WP Rate | Success | Success Rate | Shell-only WP | Avg. Tok./task |
   |---|---|---|---|---|---|---|
   | GPT-4.1 | 77 | 47.0% | 53 | 32.3% | 24/77 (31.2%) | 50.3K |
   | GPT-5.4 | 95 | 57.9% | 73 | 44.5% | 9/95 (9.5%) | 51.0K |
   | Gemini 3.1 Pro Preview | 124 | 75.6% | 77 | 47.0% | 47/124 (37.9%) | 74.9K |
   | DeepSeek V4 Pro | 93 | 56.7% | 60 | 36.6% | 32/93 (34.4%) | 91.3K |

   Gemini có WP rate và số Success cao nhất nhưng tỉ lệ shell-only 37.9% (ReqAlign Δ −28.6 pp); DeepSeek tốn token nhất. Ngay cả GPT-4.1 + VeriGen-C (32.3%) vẫn vượt xa GPT-5.4 one-shot (5.5%).
10. **Kiểm định checker (Bảng III, IV-D).** 298/298 artifact WP-pass có báo cáo clause-coverage. Một auditor (có kinh nghiệm C/ACSL, Frama-C/WP) gán nhãn mù: đồng thuận nhãn đa lớp 289/298 (97.0%, κ = 0.96), nhãn accept/reject 290/298 (97.3%, κ = 0.91). Bất đồng: 4 contract mâu thuẫn bị checker chấp nhận, 4 contract slice bị loại, 1 full bị gán slice.

## 6. Hạn chế và threats to validity

### 6.1 Tác giả nêu (V)

- **Phạm vi verifier**: kết quả bị chặn bởi những gì Frama-C/WP chứng minh tự động được; phụ thuộc hình dạng contract, loop annotation, memory/arithmetic model, cấu trúc lượng từ, ngân sách prover.
- **Phạm vi benchmark**: chỉ mức hàm (scalar, mảng, chuỗi, độ dài tường minh, buffer đầu ra, struct nhỏ); không nói được gì về hệ C lớn, concurrency, floating-point, code heap phức tạp, I/O tương tác.
- **Internal validity**: chi tiết hiện thực (normalization, extraction, preflight, parse lỗi) có thể ảnh hưởng số đếm chính xác; giảm thiểu bằng lưu toàn bộ artifact và báo cáo.
- **Construct validity**: chấp nhận căn chỉnh **không phải** tương đương được chứng minh cơ học giữa NL và ACSL; checker có thể bỏ sót thiếu sót tinh vi, phạt contract bảo thủ; audit chỉ do **một** auditor.
- **External validity**: dữ liệu được chuẩn hoá thành tác vụ C mức hàm; không xếp hạng so với các công cụ có giao diện khác (sinh spec cho code có sẵn, temporal logic, proof repair ngôn ngữ khác).
- **Model/reproducibility**: một mô hình mặc định; cập nhật phía nhà cung cấp có thể thay đổi kết quả; VeriGen-C nên xem là framework offline.

### 6.2 Người đọc quan sát thêm

- **Không có kiểm thử chức năng**: không thấy bài báo chạy test của HumanEval-X/LCB trên code sinh ra. "Success" = qua WP + checker LLM chấp nhận; không có bằng chứng thực thi rằng code đúng với test gốc **(quan sát)**.
- **Bucket `slice` được tính là thành công**: một contract chỉ phủ một nhánh/một chiều vẫn được đếm; bài báo không báo cáo phân bố slice/core/full trong các bảng chính, nên không biết bao nhiêu trong 73/56/118 Success là formalization đầy đủ **(quan sát)**.
- **Checker cũng là LLM**: bước phân rã mệnh đề dùng LLM; không nêu rõ có cùng họ với generator hay không → nguy cơ lỗi tương quan giữa generator và judge **(suy luận)**.
- **Bất đồng của audit thiên về phía nguy hiểm**: 4 contract *mâu thuẫn* với yêu cầu đã bị checker chấp nhận — tức là có false accept, đúng loại lỗi mà checker được thiết kế để chặn **(quan sát)**.
- **Lọc dữ liệu thuận lợi**: 141/342 bài LCB và 20/90 bài FM-Bench bị loại vì không khớp giao diện; phần bị loại có thể là phần khó kiểm chứng nhất **(suy luận)**.
- **Baseline yếu**: one-shot thất bại phần lớn vì ACSL invalid (142/164 trên HumanEval-X); không so với các hệ như AutoSpec/SpecGen hay một baseline "sinh code rồi AutoSpec" (tác giả lập luận là khác task boundary) **(quan sát)**.
- **Ngân sách và chi phí**: chỉ báo token trung bình; không báo thời gian wall-clock của WP dù RQ4 đề cập "runtime" **(quan sát)**.
- **Không có artifact công khai** trong v1 → khó tái lập **(quan sát)**.

## 7. Khái niệm / từ khoá then chốt

| Thuật ngữ | Giải thích ngắn |
|---|---|
| ACSL (ANSI/ISO C Specification Language) | Ngôn ngữ đặc tả hành vi cho C, viết trong comment `/*@ ... */`: contract hàm, loop invariant, frame, variant, assertion |
| Frama-C | Nền tảng phân tích mã C dạng plugin; WP là plugin kiểm chứng suy diễn |
| WP (Weakest Precondition) | Phép tính tiền điều kiện yếu nhất; Frama-C/WP sinh verification condition từ code + ACSL rồi gửi cho prover |
| Proof obligation / verification condition (goal) | Công thức logic phải chứng minh để kết luận code thoả spec; `Pass_m_n` = m/n goal được discharge |
| SMT prover (Alt-Ergo, Z3) | Bộ giải tự động dùng để discharge obligation; ở đây timeout 8 s/goal |
| Function contract (`requires`/`ensures`/`assigns`) | Tiền điều kiện, hậu điều kiện, frame condition của hàm; nhìn thấy được từ phía caller |
| Loop invariant | Tính chất đúng trước vòng lặp và được bảo toàn qua mỗi lần lặp; cần để WP suy luận qua vòng lặp |
| Bridge invariant | Invariant "bắc cầu" nối trạng thái vòng lặp với postcondition (ví dụ `res ≥ 0 ⇒ ∀k<res. a[k]≠x`) |
| Loop variant (termination metric) | Biểu thức nguyên không âm giảm nghiêm ngặt mỗi vòng → chứng minh dừng |
| Frame condition (`assigns`) | Khai báo vùng nhớ hàm/vòng lặp được phép sửa |
| Proof anchor | Trạng thái chương trình có tên (bound, counter, flag, witness, buffer, result) mà cả invariant và contract cùng tham chiếu |
| Verification-hostile structure | Cấu trúc code làm khó suy luận tự động: số học con trỏ, early return, `break` nhiều, gọi thư viện lặp lại |
| Specification-relative proof | Chứng minh chỉ đúng *so với* spec; spec sai/yếu thì "verified" vẫn có thể sai ý định |
| Shell-only contract | Contract chỉ có safety/frame/nullability/range/shape, không có `ensures` chức năng đặc thù tác vụ |
| Requirement alignment (slice/core/full) | Mức độ spec đã chứng minh phản ánh yêu cầu NL; slice = một nhánh, core = quan hệ I/O chính, full = mọi tính chất |
| Diagnosis-routed repair | Vòng sửa trong đó lỗi verifier được phân loại rồi định tuyến sang SPEC / JOINT / STOP |
| Typed+real memory model | Mô hình bộ nhớ của WP: theo kiểu, số thực toán học cho số thực |

## 8. Câu hỏi mở / khoảng trống (góc nhìn phân tích chương trình cho code do AI sinh)

- **Điều kiện tiên quyết mạnh**: cách tiếp cận cần (a) một yêu cầu NL rõ ràng mức hàm và (b) một ngôn ngữ đặc tả hình thức có verifier tự động (ACSL + Frama-C/WP). Phần lớn code AI sinh trong thực tế không có cả hai → kết quả không chuyển trực tiếp được **(suy luận)**.
- **"Verified ≠ intended" khi spec do cùng mô hình sinh**: code và spec đều do GPT-5.4 tạo, thậm chí spec được điều kiện hoá trên code (`G_spec(r, c0)`). Nếu mô hình hiểu sai yêu cầu, lỗi hiểu sai có thể xuất hiện **tương quan** ở cả code lẫn spec và WP vẫn PASS; checker LLM chỉ là lớp lọc thứ hai, cũng có thể chia sẻ cùng hiểu sai (4 contract mâu thuẫn bị chấp nhận trong audit là dấu hiệu) **(suy luận)**.
- **Không có oracle độc lập**: không có kiểm thử chức năng hay so sánh differential với lời giải tham chiếu; một tín hiệu độc lập với spec (test, property-based testing, đối chiếu đa mô hình) sẽ đo được khoảng cách "verified vs. correct" **(suy luận)**.
- **Phạm vi C/ACSL và code "verification-amenable"**: chính sách sinh code chủ động *né* cấu trúc khó (con trỏ, early return, thư viện). Điều này đổi tính idiomatic/hiệu năng lấy khả năng chứng minh, và không giúp gì khi phân tích code đã được sinh sẵn theo phong cách tự nhiên **(suy luận)**.
- **Code Python thông thường không spec, không prompt**: trường hợp phổ biến nhất — code AI sinh được ship không kèm yêu cầu gốc hay đặc tả — nằm ngoài bài toán của bài. Cần kỹ thuật suy ra spec/ý định *từ chính code* (spec mining, invariant inference kiểu Daikon, đối chiếu docstring/tên hàm với hành vi) và verifier/analyzer cho ngôn ngữ động **(suy luận)**.
- **Chi phí kiểm chứng**: ~51K token/tác vụ (GPT-5.4) đến 91.3K (DeepSeek) cho các hàm nhỏ, cộng nhiều lượt WP với timeout 8 s/goal; chưa có số liệu wall-clock và chưa rõ khả năng mở rộng lên mô-đun/hệ thống **(suy luận)**.
- **Metric thành công lỏng ở đáy**: bucket `slice` được tính là thành công; cần báo cáo tách slice/core/full và đo độ mạnh spec (ví dụ mutation-based spec strength: spec có giết được mutant của code không) **(suy luận)**.
- **Mức hàm đơn, không compositional**: chưa xử lý gọi hàm lẫn nhau, spec của callee, heap phức tạp, concurrency — những nơi phân tích tĩnh cổ điển (abstract interpretation, separation logic) có thể bổ trợ **(suy luận)**.
- **Phụ thuộc mô hình và tái lập**: Gemini có WP cao nhất nhưng 37.9% shell-only → "WP pass rate" một mình là metric gây hiểu lầm; benchmark cho verified code generation nên chuẩn hoá báo cáo ba trục (proof, alignment, cost) như tác giả đề xuất **(suy luận)**.
- **Hướng cho đề tài**: lớp kiểm tra "spec có phản ánh ý định không" là phần yếu nhất của pipeline; một cơ chế đối chiếu độc lập (ví dụ phản chiếu spec ngược lại thành NL/test và so với yêu cầu, hoặc dùng mô hình khác làm judge) là khoảng trống tự nhiên để khai thác **(suy luận)**.

## 9. Trích dẫn BibTeX

```bibtex
@misc{wang2026nl2verifiedc,
  title         = {From Natural Language to Verified C: Verification-Guided Generation with ACSL Specifications},
  author        = {Wang, Zian and Li, Qin and Sun, Weisong and Cai, Haibin},
  year          = {2026},
  eprint        = {2610.30725},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {Version 1, 22 October 2026}
}
```
