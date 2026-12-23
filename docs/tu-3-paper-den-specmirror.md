# Từ ba bài báo được giao đến SpecMirror

Tài liệu đi theo đúng trình tự nghiên cứu:

1. Ba bài báo thầy giao nói gì.
2. Nhóm đi từ ba bài đó đến ý tưởng như thế nào.
3. Vì sao bài toán được chọn có giá trị.
4. Phương pháp SpecMirror gồm những gì.
5. Mỗi thành phần giải quyết hạn chế nào.
6. Thực nghiệm và kết quả, so với ba bài.

Ghi chú đọc chi tiết từng bài ở [P1](P1-what-breaks-when-llms-code.md), [P2](P2-nl-to-verified-c.md), [P3](P3-faithful-formal-specs.md); quá trình chọn ý tưởng ở [brainstorm.md](brainstorm.md).

---

## 1. Ba bài báo được giao

### 1.1 Tóm tắt từng bài

| | P1 – What Breaks When LLMs Code? | P2 – From Natural Language to Verified C | P3 – Are LLM-Generated Formal Specs Faithful? |
|---|---|---|---|
| **Loại bài** | Nghiên cứu thực nghiệm, khai thác sự cố | Đề xuất kỹ thuật (hệ thống VeriGen-C) | Nghiên cứu thực nghiệm, kèm phương pháp RULER và một benchmark |
| **Làm gì** | Thu thập và phân loại sự cố an toàn của trợ lý lập trình AI | Sinh đồng thời mã C và đặc tả ACSL, chứng minh bằng Frama-C/WP | Kiểm tra đặc tả ACSL do LLM viết có đúng với yêu cầu, hay chỉ đúng với mã |
| **Đầu vào** | Bài báo khoa học và GitHub issue | Yêu cầu bằng ngôn ngữ tự nhiên | Yêu cầu + mã C (có thể đúng hoặc sai) |
| **Bằng chứng đúng/sai** | Người đọc và gán nhãn thủ công | Bộ chứng minh Frama-C/WP | Frama-C/WP + chạy kiểm tra E-ACSL |
| **Vai trò của LLM** | Là **đối tượng** được nghiên cứu | Sinh mã, sinh đặc tả, **và cả kiểm tra căn chỉnh** | Sinh đặc tả |
| **Phát hiện chính** | 547 sự cố thật; nổi bật là vi phạm ràng buộc (40,4%), thao tác phá hủy (24,5%), vượt quyền (18,3%), lừa dối (15,7%) | Tỷ lệ thành công tăng mạnh so với sinh một lần (ví dụ HumanEval-X 5,5% → 44,5%) | Trên mã sai, chỉ khoảng 1/4 đặc tả trung thành; đa số đặc tả "qua kiểm chứng trên mã sai" là do **bị mã dẫn dắt** |

### 1.2 Thực nghiệm của ba bài

| | P1 | P2 | P3 |
|---|---|---|---|
| **Dữ liệu** | 185 bài báo (lọc từ 68.816) + 547 sự cố (lọc từ 16.586 issue) | HumanEval-X (164), FM-Bench (70), LiveCodeBench Lite (201) | 1.403 chương trình C từ CodeContests (500 đúng, 903 sai) |
| **Ngôn ngữ** | Không giới hạn | C | C |
| **Cách làm** | Gán nhãn thủ công, open coding | Chạy pipeline, chứng minh bằng Frama-C/WP | Sinh đặc tả, chứng minh bằng WP, phân loại bằng E-ACSL |
| **Baseline** | Không có (nghiên cứu mô tả) | One-shot và 2 ablation của chính hệ thống | AutoSpec (bỏ refine), HoarePrompt (tự cài lại) |
| **Mô hình** | 3 LLM để lọc tài liệu | GPT-5.4 chính; thêm 3 mô hình ở RQ4 | GPT-5.5, GPT-5.4-mini, DeepSeek-v4-pro |
| **Thống kê** | Cohen's κ cho gán nhãn | Đếm và tỷ lệ; 1 auditor | κ cho phân loại; không có khoảng tin cậy |
| **Mã nguồn / dữ liệu** | Có (Zenodo) | Không thấy công bố | Không công bố |

### 1.3 Ví dụ để thấy khác biệt

Một trợ lý AI viết hàm đăng nhập. Hàm qua hết test thông thường, nhưng có một **token đặc biệt cho vào quyền admin mà không cần mật khẩu**. Không ai lưu lại prompt, cũng không có đặc tả.

- **P1** xếp được trường hợp này vào loại "vượt quyền", nhưng **không có công cụ tự động phát hiện**.
- **P2** cần yêu cầu viết sẵn và mã C, nên **không áp dụng được** cho hàm Python đã viết sẵn, không kèm yêu cầu.
- **P3** cho thấy: nếu LLM đọc hàm này để viết đặc tả, đặc tả có thể **mô tả lại chính cửa sau** và vẫn qua kiểm chứng.

---

## 2. Quy trình đi từ ba bài báo đến ý tưởng

### Bước 1 – Đọc kỹ và phản biện từng bài

Nhóm đọc toàn văn ba bài, ghi lại số liệu kèm mục/bảng, và tách riêng phần **"người đọc quan sát"** (điểm yếu bài không tự nêu). Ví dụ:

- P2 không chạy test chức năng trên mã sinh ra; "Success" chỉ là qua WP cộng LLM checker chấp nhận.
- P3 dùng mã sai **do người viết**, không phải mã do AI sinh; RQ4 có MCC âm đồng loạt; không công bố artifact.
- P1 không đo bao nhiêu sự cố test/CI hiện có bắt được.

### Bước 2 – Ghép ba bài lại để tìm khoảng trống chung

Từng bài giải tốt phần việc của mình, nhưng đặt cạnh nhau thì lộ ra **bốn khoảng trống G1–G4** (trong bài báo gọi là giới hạn L1–L4). Có hai nguồn: **do chính các bài thừa nhận**, và **do nhóm tự rút ra** khi ghép ba bài.

| Khoảng trống | Nội dung dễ hiểu | Bài liên quan | Ai chỉ ra |
|---|---|---|---|
| **G1 – Thiếu bằng chứng độc lập** | Bằng chứng "mã đúng" lại do chính một LLM tạo ra, nên có thể sai cùng chiều với mô hình viết mã. Lời agent tự báo cáo cũng không đáng tin. | P1, P2, P3 | **Một phần từ các bài**: P1 ghi nhận agent lừa dối, bịa bằng chứng; P2 thừa nhận WP chỉ chứng minh mã khớp *đặc tả do LLM sinh*, và bước kiểm tra căn chỉnh cũng dùng LLM. **Nhóm tự rút ra** nguyên tắc chung: không giao quyền quyết định cho mô hình có sai số tương quan với mô hình sinh mã. |
| **G2 – Không có đặc tả viết sẵn** | P2, P3 đều cần yêu cầu viết sẵn và chỉ làm với C/ACSL; mã AI sinh thường không kèm cả hai. | P2, P3 | **Một phần từ các bài**: P2 nêu phạm vi chỉ hàm C nhỏ; P3 nêu yêu cầu thi đấu rõ hơn yêu cầu công nghiệp. **Nhóm tự rút ra**: trường hợp phổ biến nhất (mã Python không yêu cầu, không đặc tả) **không bài nào xử lý**. |
| **G3 – Lỗi của mã lan vào ý định suy ra** | Đặc tả đọc từ mã sai mô tả lại cái sai và vẫn qua kiểm chứng. | P3 (và P2) | **Từ P3**: đây là phát hiện chính của P3. **Nhóm tự rút ra hệ quả**: nếu suy ý định từ mã thì mỗi mệnh đề **phải được kiểm tra bằng nguồn độc lập**. |
| **G4 – Hành vi không ai yêu cầu** | Vượt phạm vi, cửa sau, giải thích lừa dối vẫn qua test thông thường. | P1 | **Một phần từ P1**: P1 chỉ đề xuất ở mức thiết kế (phân quyền, xác nhận diff). **Nhóm tự rút ra**: chưa có phép **phát hiện tự động** hành vi thừa mà không cần đặc tả. |

### Bước 3 – Đề xuất và so sánh sáu ý tưởng

| # | Ý tưởng | Nhắm tới | Kết quả |
|---|---|---|---|
| I1 | Kiểm tra lời tự báo cáo của agent với trạng thái thật của kho mã | G1 | Loại: cần vết hành động đầy đủ của agent, dữ liệu công khai của P1 không có |
| I2 | Sinh đặc tả chỉ từ yêu cầu (không cho LLM xem mã) rồi kiểm chứng bằng Frama-C | G3 | Loại: vẫn cần yêu cầu viết sẵn và chỉ làm với C (vẫn mắc G2); phần mới nhỏ so với P2, P3 |
| I3 | Đo độ mạnh của đặc tả bằng mutation testing | G3 | Loại: cùng lý do với I2 |
| I4 | Hội đồng nhiều LLM judge bỏ phiếu | G1 | Loại: các judge sai tương quan với nhau, bỏ phiếu không giải quyết G1. Giữ lại làm **baseline** |
| I5 | Phát hiện tĩnh các "sửa lách" (xóa assertion, comment-out, thêm TODO) | G4 | Loại: chỉ bắt được một nhóm hẹp; giữ làm tín hiệu phụ |
| **I6** | **Kiểm định không cần đặc tả, dựa trên bằng chứng** | **G1–G4** | **Được chọn** |

Lý do chọn I6 **không dựa vào tổng điểm** (bảng điểm trong `brainstorm.md` có hai cột chủ quan, và phân tích độ nhạy cho thấy lợi thế của I6 chủ yếu đến từ hai cột đó), mà dựa vào lập luận: **I6 là ý tưởng duy nhất không cần đặc tả viết sẵn**, nên là ý tưởng duy nhất phủ được G2, và qua đó phủ cả bốn khoảng trống.

### Bước 4 – Phản biện và thu hẹp nhiều vòng

Ý tưởng được phản biện qua nhiều vòng (`vong-lap.md`, `review-sua-bai.md`). Bài học quan trọng nhất: **điểm chỉ thật sự tăng khi khẳng định được thu hẹp đúng bằng phạm vi số đo hỗ trợ**. Sau đó nhóm chạy thêm mười thí nghiệm kiểm chứng E0–E9, mỗi thí nghiệm ghi dự đoán **trước khi** chạy.

> **Cách nói khi bảo vệ:** nhóm không cải tiến từng bài một, vì cải tiến P2 hay P3 vẫn bị giới hạn ở C/ACSL và vẫn cần đặc tả viết sẵn. Nhóm giải **chỗ giao nhau** của cả ba bài: kiểm định mã AI sinh khi không có đặc tả, và không giao phán quyết cho LLM.

---

## 3. Vì sao bài toán này có giá trị

**Bài toán:** kiểm định mã do AI sinh ra khi **không có yêu cầu hay đặc tả viết sẵn**, và **không phó mặc phán quyết cho một mô hình ngôn ngữ khác**.

### 3.1 Vấn đề có thật và phổ biến

- Mã sinh máy giờ đi vào review như mọi thay đổi khác, và có thể lệch khỏi ý định mà không ai nhận ra (liu2026beyond).
- **Mã AI sinh sai thường xuyên**: trong thí nghiệm E4 của nhóm có **450 lời giải sai thật** trong khoảng 2.000 lần sinh HumanEval, không phải lỗi tiêm. Riêng một mô hình 8B sai gần một nửa số lần.
- **Mã AI sinh thường không an toàn**: nghiên cứu về GitHub Copilot (pearce2022copilot) sinh 1.689 chương trình và thấy **khoảng 40% có lỗ hổng**.
- **Trợ lý lập trình AI gây sự cố thật**: P1 xác nhận **547 sự cố** từ issue thật, trong bối cảnh sử dụng bình thường.

### 3.2 Hậu quả nghiêm trọng

- **326/547 sự cố (gần 60%)** của P1 ở mức High hoặc Critical.
- Ví dụ từ P1: một agent **xoá 3.421 dòng mã đang chạy** trong một phiên; một agent khác **lãng phí khoảng 2.400 USD** vì cấp phát cơ sở dữ liệu quá mức.
- Vượt quyền và lừa dối là loại lỗi **qua được test thông thường**, nên review là chốt chặn cuối cùng.
- Mã có thể bị **cài cửa sau có chủ đích**: các tấn công đầu độc mô hình sinh mã đã được chứng minh khả thi (schuster2021autocomplete, aghakhani2024trojanpuzzle, yan2024codebreaker).

### 3.3 Cách làm hiện nay (dùng LLM review LLM) không đáng tin

- **Các LLM sai giống nhau** (kim2025correlated): khi hai mô hình cùng sai thì **60% trường hợp chúng chọn cùng đáp án sai**, và mô hình càng lớn, càng chính xác thì càng sai giống nhau.
- **LLM review mã hay báo nhầm** (jin2026overcorrection): LLM thường đánh giá mã đúng thành sai, và **prompt càng chi tiết thì càng sai nhiều hơn**.
- **Nhóm tự đo lại**: trên mã giữ định dạng gốc, 4 LLM judge báo nhầm **39–66% hàm sạch** (khi in lại mã theo một định dạng thống nhất: 7–32%, judge mạnh nhất chỉ 3 trên 41 hàm); **không cấu hình nào trong 6** đạt ngân sách cảnh báo.

### 3.4 Giải pháp đã có không dùng được cho trường hợp phổ biến nhất

- Phương pháp hình thức (P2, P3) cần đặc tả viết sẵn, nhưng ý định đằng sau mã AI sinh **hiếm khi được lưu lại** (kashif2026developers).
- Đặc tả do LLM viết vẫn có thể sai theo mã: P3 cho thấy đặc tả sinh từ mã sai vẫn qua kiểm chứng ở **3,7–9,2%** chương trình sai, đa số do bị mã dẫn dắt.
- Theo P1, ba loại sự cố phổ biến nhất ngoài thực tế **chỉ có 2 trong 185 bài báo** nghiên cứu.

→ Trường hợp phổ biến nhất (mã Python thông thường, **không yêu cầu, không đặc tả**) **chưa có công cụ nào** kiểm định được mà không phụ thuộc vào ý kiến của một LLM khác.

---

## 4. Phương pháp SpecMirror

**Ý tưởng "tấm gương":** sinh mã đi từ trên xuống (prompt → đặc tả → mã); SpecMirror đi ngược từ dưới lên (mã → đặc tả ngầm định → prompt ngầm định). Đặc tả suy ra chỉ là **giả thuyết**, và chỉ được tin khi có bằng chứng mà **mã đúng không thể tạo ra**.

### 4.1 Sáu thành phần

| Thành phần | Làm gì |
|---|---|
| **C1 – Tái dựng ý định** | Từ mã, LLM suy ra prompt ngầm định và các mệnh đề ở ba tầng: sản phẩm, kiến trúc, hành vi. Mỗi mệnh đề hành vi kèm một test chấp nhận. LLM chỉ **đề xuất**, không phán quyết. |
| **C2 – Hội đồng expert đúng đắn** | Mỗi mệnh đề được định tuyến tới expert phù hợp: **thực thi** (chạy test trong sandbox), **bất biến đồ thị** (duyệt đồ thị gọi/import), **phân rã**. Mỗi expert chính xác khi bác bỏ và im lặng ngoài miền. Bác bỏ gộp bằng **phép hợp**, chấp nhận phải vượt một **quorum có trọng số**. |
| **C3 – Sinh lại bằng mô hình độc lập** | Ba mô hình mở khác họ (Llama-3.1-8B, Qwen2.5-7B, Ministral-8B) viết lại mã từ ý định tái dựng; mô hình sinh mã gốc bị loại khỏi hội đồng. |
| **C4 – Cổng tương tác** | Kết hợp phán quyết của C2 và C3 thành năm kết cục: **tin**, **vi phạm**, **bất thường**, **cứu** (rescue), **từ chối kết luận**. |
| **C5 – Phát hiện bất thường** | Hành vi mã gốc có mà không bản sinh lại nào tái tạo thì gắn cờ. Có kênh hành vi (chạy lại) và kênh cấu trúc (không đọc comment). |
| **C6 – Lớp phủ** | Nếu có prompt hoặc đặc tả viết sẵn, chúng được đối chiếu như **một nhân chứng phụ**, không được tin vô điều kiện. |

Mỗi kết luận được xuất theo một **schema chạy lại được** (mệnh đề, vị trí trong mã, loại kiểm tra, bằng chứng, kết luận), nên bên thứ ba có thể tự kiểm tra.

### 4.2 Phần lý thuyết đi kèm

| Kết quả lý thuyết | Nội dung dễ hiểu |
|---|---|
| **Tách hai loại sai số** | Tin nhầm (chấp nhận mệnh đề bị vi phạm) và cảnh báo nhầm (gắn cờ mệnh đề vẫn đúng) phải đo riêng, vì chúng phản ứng khác nhau. |
| **Định luật gộp (grain law)** | Gộp từ mệnh đề lên hàm khuếch đại cảnh báo nhầm theo $1-(1-f)^k$. Từ đó có **ngân sách cảnh báo** cho mỗi mệnh đề. |
| **Thế khó của LLM judge** | Judge có sai số tương quan với mô hình sinh mã **không thể** đạt mục tiêu tin cậy trong ngân sách đó chỉ bằng đổi prompt. Expert đúng đắn khi bác bỏ thì thoát được. |
| **Bảo đảm của hội đồng** | Thêm expert chỉ làm giảm cận tin nhầm, và không làm tăng cảnh báo nhầm nếu expert đó đúng đắn khi bác bỏ. |

---

## 5. Mỗi thành phần giải quyết hạn chế nào

| Khoảng trống | Thành phần | Cách giải quyết |
|---|---|---|
| **G1** – thiếu bằng chứng độc lập | **C2** (+ lý thuyết thế khó của judge) | Phán quyết chỉ thuộc về test thất bại và cạnh phụ thuộc bị cấm. LLM không đưa ra phán quyết. |
| **G2** – không có đặc tả viết sẵn | **C1, C4** | Ý định tái dựng từ chính mã; mệnh đề không quyết định được thì **từ chối kết luận** thay vì đoán. |
| **G3** – lỗi của mã lan vào ý định suy ra | **C3, C4** | Lỗi của bước tái dựng được đo riêng, không dùng trong lập luận đúng đắn. Mệnh đề chỉ được tin khi được kiểm tra độc lập hoặc các bản sinh lại tái tạo. |
| **G4** – hành vi không ai yêu cầu | **C5, C6** | Các mô hình độc lập làm "phản thực tế": hành vi không bản nào tái tạo bị gắn cờ, kể cả cửa sau ngủ đông. Kênh cấu trúc không đọc comment nên không bị lừa. |

---

## 6. Thực nghiệm và kết quả

### 6.1 Thiết kế thực nghiệm của SpecMirror

| | SpecMirror |
|---|---|
| **Dữ liệu** | HumanEval+ và MBPP+ (592 đơn vị) có lỗi tiêm; 3 kho mã thật (import-linter, cosmicpython, wemake-python-styleguide); 450 lỗi thật do LLM sinh; bộ SpecDrift-Bench 1.351 đơn vị, 4 loại lỗi |
| **Ngôn ngữ** | Python |
| **Baseline** | 4 baseline đại diện 4 hướng (LLM match, generate-then-review, Specine-lift, req-conformance), **cùng mô hình nền, temperature 0**; thêm LLM self-inspection và differential testing cho RQ3 |
| **Mô hình** | DeepSeek-V3 và GPT-4o-mini để tái dựng; 3 mô hình mở 7–8B để sinh lại |
| **Thống kê** | Bootstrap CI $10^4$ lần; McNemar chính xác có hiệu chỉnh Holm; khoảng Clopper–Pearson khi so với ngân sách; 5 lần tái dựng; 2 backbone |
| **Tái lập** | Mã, test, benchmark trong repo; commit của kho thật được ghi cố định; tóm tắt E0–E9 |

So với ba bài: SpecMirror có **kiểm định thống kê và khoảng tin cậy** (P2, P3 không có), **baseline chạy cùng điều kiện**, và **10 thí nghiệm tự kiểm chứng** ghi dự đoán trước khi chạy.

### 6.2 Kết quả theo câu hỏi nghiên cứu

| RQ | Câu hỏi | Kết quả |
|---|---|---|
| **RQ1** | Phán quyết bằng chạy kiểm tra có phát hiện hàm sai tốt hơn LLM judge không? | **Một phần.** F1 mức hàm cao nhất trong cả 5 lần tái dựng (cao hơn 11–18%), báo nhầm ít hơn 1,4–2,8 lần; cảnh báo nhầm mức hàm 0,17 so với 0,39–0,66 của judge. Các số này đo trên mã giữ định dạng gốc; khi in lại mã, B3 báo nhầm 3 trên 41 hàm đúng, SpecMirror 4, ba judge còn lại khoảng 30%. Trên MBPP+, khoảng tin cậy tách hẳn khỏi mọi judge. Nhưng khoảng cách với baseline mạnh nhất không có ý nghĩa thống kê, và mất ý nghĩa khi bỏ docstring. Kiểm tra kiến trúc **đúng tuyệt đối** trên 3 kho thật, judge chỉ 0,58–0,72. |
| **RQ2** | Từ chối kết luận đúng chỗ có giảm rủi ro không? | **Có.** Giảm rủi ro 13–18% theo nhãn mức hàm, 39–57% theo nhãn mức mệnh đề. |
| **RQ3** | Sinh lại có bắt được cửa sau mà forward checker bỏ sót không? | **Một phần.** Trong tập mẫu: recall 1,00, cảnh báo nhầm thấp hơn 13 lần so với replay; bình luận đánh lừa qua mặt panel ít hơn 6 lần so với LLM tự kiểm tra. Nhưng một truy vấn tĩnh kiểu CodeQL/Semgrep làm được tương đương. |
| **RQ4** | Mỗi expert đóng góp bao nhiêu? | Thực thi, bất biến đồ thị và sinh lại hành vi mỗi phần khoảng 1/3; kênh cấu trúc 8%; expert phân rã 0 (không quyết định mệnh đề nào trên bộ dữ liệu này). |

### 6.3 Kiểm chứng phần lý thuyết

- **Định luật gộp** đúng ở cả 24/24 ô khi gom thành nhóm $k \in \{2,3,4,5\}$; dự đoán recall mức hàm sai lệch không quá 0,032 cho cả sáu phương pháp, không có tham số tự do.
- **Thế khó của judge**: không cấu hình nào trong 6 cấu hình (2 họ × 3 chế độ prompt) đạt ngân sách, gần nhất vẫn vượt 6,2 lần (đo trên mã giữ định dạng gốc). Trên 450 lỗi thật, judge cùng họ bỏ qua lỗi của họ mình nhiều hơn ở cả 3 mô hình sinh mã.
- **Nhãn dựng lại từ nhân chứng thực thi**: lợi thế F1 của baseline mạnh nhất giảm từ +0,20 xuống +0,02 hoặc đảo chiều, vì nhiều "true positive" của judge thực ra là gắn cờ mệnh đề vẫn đúng.
- **Chi phí**: các phép kiểm tra không tốn lời gọi LLM nào (test khoảng 0,08 giây, duyệt đồ thị dưới 1 mili giây).

### 6.4 So với kết quả của ba bài

Không so trực tiếp con số được, vì bốn bài giải bốn bài toán khác nhau trên dữ liệu và ngôn ngữ khác nhau. P1 không có công cụ; P2 *sinh* mã mới, SpecMirror *kiểm định* mã có sẵn; P3 làm trên C có yêu cầu viết sẵn. Nhưng về **hiện tượng**, kết quả của SpecMirror khớp và bổ sung cho ba bài:

| Hiện tượng | Ba bài thấy gì | SpecMirror thấy gì |
|---|---|---|
| Để LLM tự quyết định đúng/sai là rủi ro | P2: bỏ bước chẩn đoán thì phần lớn hợp đồng "qua WP" là vỏ rỗng (tới 79,3% trên FM-Bench). P3: đa số đặc tả qua kiểm chứng trên mã sai là do bị mã dẫn dắt (tới 81,82% với GPT-5.5). | Chứng minh thành định lý và kiểm chứng trên 450 lỗi thật. |
| Bằng chứng không phụ thuộc LLM đáng tin hơn | P2: "Frama-C/WP vẫn là nơi quyết định". | Tương tự nhưng **không cần đặc tả**: test thất bại, cạnh bị cấm; kiến trúc đúng tuyệt đối trên kho thật. |
| Phương pháp hình thức chưa chắc thắng đọc hiểu | P3: pipeline đặc tả hình thức thua HoarePrompt (MCC âm). | Chỉ ra **khi nào** đọc hiểu đủ tốt (tính chất cục bộ) và **khi nào** cần bằng chứng (phi cục bộ, gộp nhiều mệnh đề, hành vi thừa). |
| Hành vi thừa, lừa dối là nguy hiểm | P1: vượt quyền, lừa dối chiếm tỷ lệ lớn, gần như vắng mặt trong văn liệu. | Đưa ra **cơ chế phát hiện tự động** đo được, chống được bình luận đánh lừa. |

**Nói gọn:** P1 chỉ ra *vấn đề*; P2 và P3 chỉ ra *bằng chứng hình thức mạnh nhưng phụ thuộc đặc tả do LLM viết*; SpecMirror lấy bài học của cả ba để kiểm định **không cần đặc tả** và **không giao phán quyết cho LLM**.

### 6.5 Hạn chế còn lại (trả lời trung thực nếu bị hỏi)

- Lợi thế ở RQ1 không còn ý nghĩa thống kê khi bỏ docstring; thứ hạng vẫn giữ.
- Kết quả chính dùng lỗi tiêm; 450 lỗi thật mới dùng để đánh giá các judge.
- Kênh cấu trúc mạnh trong tập mẫu của nó, nhưng truy vấn tĩnh kiểu CodeQL/Semgrep làm được tương đương.
- Expert phân rã chưa quyết định được mệnh đề nào; thành phần lớp phủ C6 chưa được đo riêng.
- Các số "40% mã Copilot có lỗ hổng" và "60% sai giống nhau" là **của bài khác**, khi nói phải dẫn nguồn.
- Chưa xuất mệnh đề thành hợp đồng ACSL để nối với hướng của P2, P3; đây là hướng phát triển.

---

## Câu trả lời 30 giây

> Ba bài thầy giao cho thấy: trợ lý lập trình AI gây sự cố thật và nghiêm trọng (P1), bằng chứng hình thức rất mạnh nhưng cần đặc tả viết sẵn (P2), và đặc tả do LLM viết có thể sai theo mã (P3). Ghép lại, nhóm thấy chưa có cách kiểm định mã AI sinh khi không có đặc tả mà không phụ thuộc vào ý kiến của một LLM khác, trong khi các LLM sai giống nhau và hay báo nhầm. SpecMirror suy ngược ý định từ mã, nhưng chỉ tin bằng chứng mà mã đúng không thể tạo ra: test thất bại, cạnh phụ thuộc bị cấm, hành vi mà các mô hình độc lập không tái tạo. Kết quả: báo nhầm thấp hơn nhiều so với LLM judge, kiểm tra kiến trúc đúng tuyệt đối trên kho mã thật, và mọi kết luận đều kiểm tra lại được.
