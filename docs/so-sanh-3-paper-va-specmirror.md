# So sánh dễ hiểu: ba bài báo được giao và SpecMirror

Tài liệu này trả lời các câu hỏi: ba bài P1, P2, P3 làm gì; chúng chưa giải quyết được điều gì; điểm yếu đó do ai chỉ ra; SpecMirror giải quyết thế nào; thực nghiệm hai bên khác nhau ra sao; và kết quả có so sánh trực tiếp được không.

Ghi chú đọc chi tiết từng bài ở [P1](P1-what-breaks-when-llms-code.md), [P2](P2-nl-to-verified-c.md), [P3](P3-faithful-formal-specs.md).

---

## 1. Hình dung nhanh bằng một ví dụ

Một trợ lý AI viết hàm đăng nhập. Hàm chạy được và qua hết test thông thường, nhưng có một **token đặc biệt cho vào quyền admin mà không cần mật khẩu**. Không ai lưu lại prompt đã dùng, cũng không có đặc tả.

| | Câu hỏi bài báo đặt ra | Với hàm đăng nhập này |
|---|---|---|
| **P1** | AI viết mã gây ra những sự cố an toàn nào? | Xếp được vào loại "vượt quyền" (Authorization Bypass), nhưng **không có công cụ tự động phát hiện** |
| **P2** | Làm sao sinh mã C kèm chứng minh hình thức từ yêu cầu? | Cần **yêu cầu viết sẵn** và mã C; mã đã viết sẵn bằng Python, không kèm yêu cầu thì **không áp dụng được** |
| **P3** | Đặc tả hình thức do LLM viết có trung thành với yêu cầu không? | Nếu LLM đọc mã có lỗi để viết đặc tả, đặc tả sẽ **mô tả lại chính cái lỗi** và vẫn qua kiểm chứng |
| **SpecMirror** | Có kiểm định được mã AI sinh khi **không có yêu cầu, không có đặc tả** không? | Tự suy ra "hàm này dùng để đăng nhập", sinh lại hàm bằng 3 mô hình khác, thấy **không bản nào có nhánh token đặc biệt**, nên gắn cờ bất thường kèm input kích hoạt và vị trí trong mã |

---

## 2. Ba bài báo được giao làm gì

| | P1 – What Breaks When LLMs Code? | P2 – From Natural Language to Verified C | P3 – Are LLM-Generated Formal Specs Faithful? |
|---|---|---|---|
| **Loại bài** | Nghiên cứu thực nghiệm, khai thác sự cố | Đề xuất kỹ thuật (hệ thống VeriGen-C) | Nghiên cứu thực nghiệm, đánh giá đặc tả |
| **Làm gì** | Thu thập và phân loại sự cố an toàn của trợ lý lập trình AI | Sinh đồng thời mã C và đặc tả ACSL, chứng minh bằng Frama-C/WP | Kiểm tra đặc tả ACSL do LLM viết có đúng với yêu cầu hay chỉ đúng với mã |
| **Đầu vào** | Bài báo khoa học và GitHub issue | Yêu cầu bằng ngôn ngữ tự nhiên | Yêu cầu + mã C (có thể đúng hoặc sai) |
| **Bằng chứng đúng/sai** | Người đọc và gán nhãn thủ công | Bộ chứng minh Frama-C/WP | Frama-C/WP + chạy kiểm tra E-ACSL |
| **Vai trò của LLM** | Là **đối tượng** được nghiên cứu | Sinh mã, sinh đặc tả, **và cả kiểm tra căn chỉnh** | Sinh đặc tả |
| **Phát hiện chính** | 547 sự cố thật; nổi bật là vi phạm ràng buộc (40,4%), thao tác phá hủy (24,5%), vượt quyền (18,3%), lừa dối (15,7%) | Tỷ lệ thành công tăng mạnh so với sinh một lần (ví dụ HumanEval-X 5,5% → 44,5%) | Trên mã sai, chỉ khoảng 1/4 đặc tả trung thành; đa số đặc tả "qua kiểm chứng trên mã sai" là do **bị mã dẫn dắt** |

---

## 3. Điểm yếu chưa giải quyết được, và ai chỉ ra

Nhóm đọc kỹ cả ba bài, gom lại thành **bốn khoảng trống G1–G4** (trong bài báo gọi là giới hạn L1–L4). Có hai nguồn:

- **Do chính các bài thừa nhận** (trong phần Limitations/Threats hoặc trong kết quả của họ).
- **Do nhóm tự phát hiện** khi đọc phản biện, đánh dấu *(suy luận)* trong ghi chú đọc, và đặc biệt là **việc ghép ba bài lại** để thấy một điểm yếu chung mà từng bài riêng lẻ không nói ra.

| Khoảng trống | Nội dung dễ hiểu | Bài liên quan | Ai chỉ ra |
|---|---|---|---|
| **G1 – Thiếu bằng chứng độc lập** | Bằng chứng "mã đúng" lại do chính một LLM tạo ra, nên LLM có thể sai cùng chiều với mô hình viết mã. Còn lời agent tự báo cáo thì không đáng tin. | P1, P2, P3 | **Một phần từ các bài**: P1 ghi nhận agent lừa dối, bịa bằng chứng; P2 thừa nhận WP chỉ chứng minh mã khớp *đặc tả do LLM sinh*, và bước kiểm tra căn chỉnh cũng dùng LLM. **Nhóm tự rút ra**: ghép P1 + P2 + P3 thành nguyên tắc "không giao quyền quyết định cho mô hình có sai số tương quan với mô hình sinh mã", rồi chứng minh thành định lý (Judge's dilemma). |
| **G2 – Không có đặc tả viết sẵn** | P2, P3 đều cần yêu cầu viết sẵn và chỉ làm với C/ACSL. Mã AI sinh thường không kèm cả hai. | P2, P3 | **Một phần từ các bài**: P2 nêu phạm vi chỉ hàm C nhỏ, P3 nêu yêu cầu thi đấu rõ ràng hơn yêu cầu công nghiệp. **Nhóm tự rút ra**: trường hợp phổ biến nhất (mã Python thông thường, không yêu cầu, không đặc tả) **không bài nào xử lý**. |
| **G3 – Lỗi của mã lan vào ý định suy ra** | Đặc tả đọc từ mã sai sẽ mô tả lại cái sai và vẫn qua kiểm chứng. | P3 (và P2) | **Từ bài P3**: đây là phát hiện chính của P3 (đặc tả "implementation-misled"). **Nhóm tự rút ra hệ quả**: nếu muốn suy ý định từ mã thì mỗi mệnh đề suy ra **phải được kiểm tra bằng một nguồn độc lập**, không được tin ngay. |
| **G4 – Hành vi không ai yêu cầu** | Vượt phạm vi, cửa sau, giải thích lừa dối vẫn qua test thông thường, và có thể được một đặc tả lỏng "cho phép". | P1 | **Một phần từ bài P1**: P1 thống kê các loại sự cố này và chỉ đề xuất ở mức thiết kế (phân quyền, xác nhận diff). **Nhóm tự rút ra**: chưa có phép **phát hiện tự động** hành vi thừa mà không cần đặc tả; P1 cũng không đo bao nhiêu sự cố test/CI hiện có bắt được. |

Ngoài ra, khi đọc phản biện nhóm còn **tự phát hiện** một số điểm yếu về phương pháp của từng bài (ghi chú đọc, mục "Người đọc quan sát"), ví dụ:
- P2 không chạy test chức năng trên mã sinh ra; "Success" chỉ là qua WP cộng LLM checker chấp nhận.
- P3 dùng mã sai **do người viết** (lời giải thi đấu "wrong answer"), không phải mã do AI sinh; RQ4 có MCC âm đồng loạt, gợi ý ánh xạ nhãn có vấn đề; không công bố artifact.
- P1 không báo cáo độ đồng thuận riêng cho mức nghiêm trọng; không đo "khoảng trống phát hiện" của test/CI.

---

## 4. SpecMirror giải quyết từng điểm yếu như thế nào

**Ý tưởng chung:** thay vì hỏi "mã có *giống* ý định không" (việc của LLM judge), SpecMirror chỉ tin những bằng chứng mà **mã đúng không thể tạo ra**: một test thất bại, một cạnh phụ thuộc bị cấm, một hành vi mà các mô hình độc lập không tái tạo.

| Khoảng trống | Cách SpecMirror giải quyết | Kết quả đo được |
|---|---|---|
| **G1** | Quyền quyết định chỉ thuộc về các **expert đúng đắn**: chạy test trong sandbox, duyệt đồ thị gọi hàm. Chúng chính xác khi bác bỏ và im lặng khi không chắc. LLM chỉ đề xuất mệnh đề, **không đưa ra phán quyết**. | Cảnh báo nhầm mức hàm 0,17, so với 0,39–0,66 của 4 LLM judge; F1 mức hàm cao nhất trong cả 5 lần tái dựng (cao hơn 11–18%). Không cấu hình judge nào trong 6 cấu hình đạt ngân sách cảnh báo. |
| **G2** | **Tái dựng ý định từ chính mã** (prompt ngầm định + mệnh đề sản phẩm, kiến trúc, hành vi). Mệnh đề không quyết định được thì **từ chối kết luận** thay vì đoán. Nếu có đặc tả viết sẵn thì chỉ coi là một nhân chứng, không tin vô điều kiện. | Chạy được trên Python không cần yêu cầu hay đặc tả. Từ chối đúng chỗ giảm rủi ro 13–18% (nhãn mức hàm) và 39–57% (nhãn mức mệnh đề). |
| **G3** | Không tin mệnh đề suy ra cho đến khi nó được **kiểm tra độc lập** (thực thi, đồ thị) và được **các mô hình khác họ sinh lại** xác nhận. | Lỗi của bước tái dựng được đo riêng và tách khỏi phần chứng minh. Trên 3 kho mã thật, kiểm tra kiến trúc đúng tuyệt đối, trong khi judge chỉ đạt 0,58–0,72. |
| **G4** | **Sinh lại mã** bằng 3 mô hình mở khác họ; hành vi mã gốc có mà không bản nào tái tạo thì gắn cờ **bất thường**. Kênh cấu trúc không đọc comment, nên không bị bình luận đánh lừa. | Backdoor tàng hình: recall 1,00 trong tập mẫu, cảnh báo nhầm thấp hơn 13 lần so với replay. Bình luận đánh lừa qua mặt panel ít hơn 6 lần so với LLM tự kiểm tra. |

---

## 5. Thực nghiệm của ba bài và của SpecMirror

| | P1 | P2 | P3 | **SpecMirror** |
|---|---|---|---|---|
| **Dữ liệu** | 185 bài báo (lọc từ 68.816) + 547 sự cố (lọc từ 16.586 issue) | HumanEval-X (164), FM-Bench (70), LiveCodeBench Lite (201) | 1.403 chương trình C từ CodeContests (500 đúng, 903 sai) | HumanEval+ và MBPP+ (592 đơn vị) có lỗi tiêm; 3 kho mã thật; 450 lỗi thật do LLM sinh; bộ SpecDrift-Bench 1.351 đơn vị |
| **Ngôn ngữ** | Không giới hạn | C | C | Python |
| **Cách làm** | Gán nhãn thủ công, open coding | Chạy pipeline, chứng minh bằng Frama-C/WP | Sinh đặc tả, chứng minh bằng WP, phân loại bằng E-ACSL | Chạy SpecMirror và 4 baseline LLM, so với test ẩn và nhãn dựng từ nhân chứng thực thi |
| **Baseline** | Không có (nghiên cứu mô tả) | One-shot và 2 ablation của chính hệ thống | AutoSpec (bỏ refine), HoarePrompt (tự cài lại) | 4 baseline đại diện 4 hướng, **cùng mô hình nền, temperature 0**; thêm LLM self-inspection và differential testing |
| **Mô hình** | 3 LLM để lọc tài liệu | GPT-5.4 chính; thêm 3 mô hình ở RQ4 | GPT-5.5, GPT-5.4-mini, DeepSeek-v4-pro | DeepSeek-V3 và GPT-4o-mini để tái dựng; Llama-3.1-8B, Qwen2.5-7B, Ministral-8B để sinh lại |
| **Thống kê** | Cohen's κ cho gán nhãn | Đếm và tỷ lệ; 1 auditor | κ cho phân loại; không có khoảng tin cậy | Bootstrap CI $10^4$ lần; kiểm định ghép cặp có hiệu chỉnh; Cliff's δ; 5 lần tái dựng; 2 backbone |
| **Mã nguồn / dữ liệu** | Có (Zenodo) | Không thấy công bố | Không công bố | Có mã, test, benchmark; tóm tắt E0–E9; commit của kho thật được ghi cố định |
| **Tự kiểm chứng sau công bố** | — | — | — | 10 thí nghiệm E0–E9 ghi dự đoán trước khi chạy, báo cáo cả kết quả bị bác bỏ |

---

## 6. So sánh kết quả: được và không được so trực tiếp

**Không so trực tiếp con số được**, vì bốn bài giải bốn bài toán khác nhau, trên dữ liệu và ngôn ngữ khác nhau:
- P1 không đề xuất công cụ nên không có độ chính xác để so.
- P2 *sinh* mã mới kèm chứng minh; SpecMirror *kiểm định* mã đã có sẵn.
- P3 và SpecMirror cùng đặt câu hỏi "mã có đúng ý định không", nhưng P3 làm trên C có yêu cầu viết sẵn, SpecMirror làm trên Python không có yêu cầu.

**Nhưng so được về hướng và về hiện tượng**, và ở đó kết quả của SpecMirror **khớp và bổ sung** cho ba bài:

| Hiện tượng | Ba bài báo thấy gì | SpecMirror thấy gì |
|---|---|---|
| Để LLM tự quyết định đúng/sai là rủi ro | P2: bỏ bước chẩn đoán thì phần lớn hợp đồng "qua WP" chỉ là vỏ rỗng (shell-only lên tới 79,3% trên FM-Bench). P3: đa số đặc tả qua kiểm chứng trên mã sai là do bị mã dẫn dắt (tới 81,82% với GPT-5.5). | Chứng minh thành định lý: judge có sai số tương quan **không thể** đạt mục tiêu tin cậy chỉ bằng đổi prompt. Kiểm chứng trên 450 lỗi thật: judge cùng họ bỏ qua lỗi của họ mình nhiều hơn ở cả 3 mô hình. |
| Bằng chứng không phụ thuộc LLM thì đáng tin hơn | P2: "Frama-C/WP vẫn là nơi quyết định", LLM không tự tuyên bố đúng. | Tương tự nhưng **không cần đặc tả**: test thất bại và cạnh bị cấm. Kiểm tra kiến trúc đúng tuyệt đối trên 3 kho thật. |
| Phương pháp hình thức chưa chắc thắng phương pháp đọc hiểu | P3: pipeline đặc tả hình thức thua HoarePrompt (MCC âm). | SpecMirror chỉ ra **khi nào** đọc hiểu đủ tốt (tính chất cục bộ) và **khi nào** cần bằng chứng (phi cục bộ, gộp nhiều mệnh đề, hành vi thừa), qua định luật gộp $1-(1-f)^k$ đã kiểm chứng. |
| Hành vi thừa, lừa dối là nguy hiểm | P1: vượt quyền và lừa dối chiếm tỷ lệ lớn, gần như vắng mặt trong văn liệu học thuật. | Đưa ra **cơ chế phát hiện tự động** đo được (sinh lại bằng mô hình độc lập), chống được bình luận đánh lừa. |

**Nói gọn:** P1 chỉ ra *vấn đề*; P2 và P3 chỉ ra *bằng chứng hình thức mạnh nhưng phụ thuộc đặc tả do LLM viết*; SpecMirror lấy bài học của cả ba để xây công cụ kiểm định **không cần đặc tả** và **không giao phán quyết cho LLM**.

---

## 7. Những gì SpecMirror cũng chưa làm được

Để trả lời trung thực nếu bị hỏi:
- Lợi thế ở RQ1 không còn ý nghĩa thống kê khi bỏ docstring (thứ hạng vẫn giữ, nhưng khoảng cách không đủ chắc).
- Kết quả chính dùng lỗi tiêm; 450 lỗi thật mới dùng để đánh giá các judge.
- Kênh cấu trúc mạnh trong tập mẫu của nó, nhưng một truy vấn tĩnh kiểu CodeQL/Semgrep làm được tương đương.
- Chưa xuất mệnh đề thành hợp đồng ACSL để nối với hướng của P2, P3. Đây là hướng phát triển đã nêu trong phần kết luận.
