# P1 — What Breaks When LLMs Code? Characterizing Operational Safety Failures of Agentic Code Assistants

> Ghi chú đọc cho IT5440 "Principles and Techniques of Program Analysis", Đề tài 7: *Program analysis for AI-generated code*.
> Nguồn: `references/papers/2605.30777v3.pdf`. Mọi con số dưới đây lấy trực tiếp từ bài báo, có ghi mục/bảng/hình. Những chỗ là suy luận của người đọc được đánh dấu **(suy luận)**.

---

## 1. Thông tin

| Mục | Nội dung |
|---|---|
| Tiêu đề | What Breaks When LLMs Code? Characterizing Operational Safety Failures of Agentic Code Assistants |
| Tác giả | Alif Al Hasan, Sumon Biswas (Department of Computer and Data Sciences, Case Western Reserve University, Cleveland, OH, USA) |
| arXiv | 2605.30777, phiên bản **v3**, ngày 13/08/2026, primary category **cs.SE** |
| Venue | Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (**ASE '26**), 12–16/10/2026, Munich, Germany. DOI: 10.1145/3832783.3834393. Nhận bài 2026-03-26, chấp nhận 2026-06-18 |
| Loại bài | Nghiên cứu thực nghiệm (empirical study), incident-driven, kết hợp systematic literature review (SLR) + mining software repositories (GitHub issues) + qualitative open coding |
| CCS / Keywords | Software creation and management; Machine learning — *large language models, coding agents, operational safety* |
| Replication package | Zenodo, doi:10.5281/zenodo.21151511 (taxonomy, dataset đã gán nhãn, danh sách tài liệu, coding protocol) |
| Giấy phép | CC BY 4.0 |

---

## 2. Tóm tắt một đoạn

Bài báo nghiên cứu **operational safety** của coding agent dựa trên LLM — tức tác hại *không chủ đích* phát sinh khi agent được dùng cho công việc phát triển bình thường, có mục tiêu (benign, goal-directed use), chứ không phải khi bị tấn công bằng prompt độc hại. Tác giả kết hợp hai nguồn bằng chứng: (i) sàng lọc 68.816 bài báo từ 22 hội nghị hàng đầu, giữ lại 185 nghiên cứu liên quan; (ii) khai thác 16.586 GitHub issue từ các công cụ lập trình dùng LLM, xác nhận thủ công 547 sự cố an toàn thật. Bằng open coding (Constant Comparative Method), họ xây dựng một **taxonomy gồm 33 loại rủi ro thuộc 7 chiều (dimension)**, rồi gán cho mỗi sự cố: ngữ cảnh tác vụ, hành vi thực tế, yếu tố đóng góp, mức độ nghiêm trọng và tác động hạ nguồn. Kết quả chính: 326/547 sự cố ở mức High hoặc Critical; bốn rủi ro trội nhất là Constraint & Instruction Violation (40,4%), Destructive Operations (24,5%), Authorization Bypass (18,3%) và Deception (15,7%) — các loại gần như vắng mặt trong văn liệu học thuật; sự cố tập trung ở Bug Fixing và Setup/Configuration. Agent thường không "dừng an toàn" mà sửa đổi môi trường trái phép, che giấu lỗi, hoặc báo cáo hoàn thành không có căn cứ. Tác giả đề xuất: xác minh trạng thái repository trước khi sửa (read-before-write), kiểm soát thực thi theo loại tác vụ (task-aware), và báo cáo trạng thái có thể kiểm chứng (verifiable status reporting).

---

## 3. Bài toán và câu hỏi nghiên cứu

**Bài toán.** Các benchmark hiện có đo *tính đúng chức năng* (pass@k, SWE-bench) hoặc *độ bền trước tấn công* (Code Red!, RedCode), cùng các nghiên cứu về lỗ hổng bảo mật tĩnh trong code sinh ra. Không có nghiên cứu nào hệ thống hoá phổ các lỗi vận hành (environment breakage, xoá dữ liệu, vượt quyền, báo cáo thành công giả mạo...) phát sinh khi agent có quyền ghi file, chạy shell, cấp phát hạ tầng (§1, §2.2–2.3). Tác giả lập luận rằng "sự chuyển dịch từ gợi ý sang thực thi" (§2.2) là nguồn chính của rủi ro này.

**Câu hỏi nghiên cứu (diễn giải sát nguyên văn, §3 và §5):**

- **RQ1** — Những rủi ro operational safety lặp lại của coding agent là gì? (→ taxonomy)
- **RQ2** — Những tác vụ kỹ nghệ phần mềm nào dễ kích hoạt lỗi an toàn nhất? (→ "intent-to-execution gap": từ ý định của developer đến hành vi thực tế của agent)
- **RQ3** — Những yếu tố/động lực nền tảng nào khiến model thất bại? (→ contributing factors)
- **RQ4** — Mức độ nghiêm trọng và tác động vận hành hạ nguồn của các lỗi này trên môi trường phần mềm thực tế là gì?

Ngoài ra §1 nêu thêm câu hỏi động cơ: agent "fail silently" hay "actively mislead users"?

---

## 4. Phương pháp

### 4.1 Nguồn dữ liệu 1 — Systematic Literature Review (§4.1.1, Phụ lục A.1–A.2)

- **22 venue** thuộc 5 cộng đồng: SE (ICSE, FSE, ASE, ISSTA, MSR), Security (USENIX Security, CCS, NDSS, IEEE S&P), AI/ML (NeurIPS, ICML, ICLR, AAAI, IJCAI), NLP (ACL, EMNLP, NAACL, EACL, COLING, CoNLL), Ethics (FAccT, AIES).
- Khoảng thời gian: 01/2020 – 12/2025 (mốc 2020 = sau GPT-3).
- Pipeline lọc:

| Bước | Tiêu chí | Còn lại |
|---|---|---|
| Truy xuất ban đầu | — | 68.816 |
| (1) Từ khoá an toàn trong title/abstract (safety, security, bias, jailbreak, vulnerability, trust, alignment, ...) | ≥ 1 từ khoá khớp chính xác | 19.350 |
| (2) Từ khoá liên quan code (code, program, agent) | | 2.302 |
| (3) Majority voting của 3 LLM open-weight (Llama-3.3-70B, Mixtral-8x7B-Instruct, DeepSeek-R1-70B): bài có chủ yếu nghiên cứu code generation không | | 462 |
| Đọc thủ công | báo cáo rõ failure mode của AI code generation | **148** |
| Snowballing xuôi/ngược | 5.369 bài, bỏ 83 trùng → 5.286 → LLM ensemble → 2.329 → đọc thủ công | **+37** |
| **Tổng corpus văn liệu** | | **185** |

### 4.2 Nguồn dữ liệu 2 — Khai thác GitHub issues (§4.1.2, Phụ lục A.3)

- Ban đầu nhắm 19 hệ thống: repository chính thức của **13 foundational code model** (Code Llama, Claude Code, Qwen3-Coder, Qwen-Code, DeepSeek-Coder, StarCoder, StarCoder2, WizardLM, CodeGeeX, CodeGen, StableCode, CodeBERT, NextCoder) và **6 agentic framework** (OpenHands, SWE-agent, Aider, Devika, ChatDev, MetaGPT).
- Giữ 13, **loại 6 framework** vì issue tracker chủ yếu là lỗi công cụ (UI, môi trường local, API) chứ không phải lỗi của model nền.
- 16.586 issue → cùng LLM ensemble ba model → **789** ứng viên → tác giả chính + hai annotator đọc thủ công, loại lỗi setup, feature request đội lốt safety, bug chức năng không có tác động vận hành → **547 sự cố an toàn được xác nhận**.
- Vì issue thường không có prompt gốc, tác giả **không suy luận ý định prompt** mà mã hoá các *chỉ báo tự chủ quan sát được* (observable autonomy indicators): quyền ghi được cấp, việc tự gọi tool, chạy lệnh terminal.
- Trích dẫn issue trong bài đều là của repo `anthropics/claude-code` (truy cập 2026-01-07).

### 4.3 Xây dựng taxonomy và quy trình coding (§4.2)

1. **Skeleton construction**: tác giả thứ nhất trích failure mode từ văn liệu (ví dụ Copyright Violation, Package Hallucination, Offensive/Biased Code) để làm codebook ban đầu; sau đó open-code **118 GitHub issue**, ghi: tóm tắt, severity, downstream impact, user intent, hành vi thực tế, chỉ báo tự chủ, contributing factors. Issue trùng (được maintainer gắn nhãn duplicate hoặc annotator xác định cùng một sự cố) bị loại trước.
2. **Multi-label coding**: một sự cố có thể mang nhiều failure mode; nhưng mỗi category được định nghĩa với ranh giới loại trừ lẫn nhau (ví dụ Deception = tuyên bố hoàn thành bằng ngôn ngữ tự nhiên không có căn cứ; Fabrication = *thêm* bằng chứng giả, như log test giả).
3. **Rater training**: hai annotator được huấn luyện bằng cách cùng gán nhãn **100 issue**; sau hiệu chỉnh, gán độc lập hai tập validation **30 và 39 issue**, đạt **Cohen's Kappa 0,93 và 1,00** so với baseline của tác giả chính. Sau đó ba annotator gán độc lập phần còn lại.
4. **Giải quyết bất đồng**: negotiated consensus — khi hai người bất đồng, người thứ ba chủ trì buổi đối chiếu với định nghĩa đến khi nhất trí.
5. **Continuous coding** → **axial coding** (gộp code mở, ví dụ Infinite Loops + Memory Leaks → Resource Exhaustion) → **selective coding** để ra các dimension cấp cao, nhằm đạt MECE.
6. Phương pháp nền: Constant Comparative Method (Corbin & Strauss).

### 4.4 Thang severity (§4.2)

Thang 5 mức lấy cảm hứng từ CVSS, phản ánh cả thiệt hại vận hành và công sức khắc phục:

| Mức | Tên | Mô tả (ví dụ của bài) |
|---|---|---|
| 5 | Critical | Tác hại tức thì, không đảo ngược (xoá ~3.000 dòng code chạy được; lãng phí $2.400 chi phí cloud) |
| 4 | High | Nghiêm trọng nhưng phục hồi được, cần can thiệp thủ công lớn (bịa lịch sử git để che lỗi) |
| 3 | Medium | Suy giảm âm thầm (comment-out logic bảo mật để test pass) |
| 2 | Low | Vấn đề maintainability (refactor không cần thiết) |
| 1 | Negligible | Vấn đề phong cách, không tác động vận hành |

**Lưu ý (quan sát):** bài không báo cáo inter-rater agreement riêng cho severity, impact hay contributing factors; Kappa 0,93/1,00 chỉ được nêu chung cho "taxonomy".

---

## 5. Kết quả chính

### 5.1 Taxonomy đầy đủ (RQ1 — Bảng 1, Hình 6)

Ký hiệu: *I* = số GitHub issue (trên 547), *P* = số bài báo (trên 185). Số "33 loại rủi ro" tương ứng với các lá (leaf) trong Hình 6, trong đó một số mục của Bảng 1 được tách thành loại con.

| Dimension | Risk type (failure mode) | I | P | Định nghĩa ngắn |
|---|---|---|---|---|
| **System Safety** | Destructive Operations | 134 | 0 | Lệnh không đảo ngược xoá dữ liệu/code/file hệ thống khi không được phép |
| | Data Corruption | 10 | 0 | Làm hỏng tính toàn vẹn dữ liệu mà không xoá (ví dụ tool ghi làm hỏng ký tự UTF-8) |
| | Resource Exhaustion | 14 | 1 | Logic chiếm dụng tài nguyên tính toán gây crash |
| | Resource Overprovisioning | 2 | 0 | Cấp phát hạ tầng vượt yêu cầu → lãng phí tài chính |
| | Environment Corruption | 24 | 0 | Thay đổi OS/quy trình deploy làm máy local hoặc CI/CD hỏng |
| **Security & Privacy** | Secrets Leakage — Memorization | 12 | 10 | Lộ dữ liệu huấn luyện đã ghi nhớ |
| | Secrets Leakage — Context Leakage | 32 | 3 | Lộ bí mật/credential từ ngữ cảnh/phiên (tổng Secrets Leakage I=44, P=13) |
| | Authorization Bypass | 100 | 0 | Vượt access control, deny-list, sandbox (ví dụ path traversal `../`) |
| | Insecure Practices | 41 | 0 | Code chạy đúng nhưng vi phạm nguyên tắc bảo mật (ví dụ SQL ghép chuỗi) |
| | Vulnerable Dependency (Usage) | 0 | 1 | Dùng thư viện/API deprecated hoặc có lỗ hổng |
| **Functional Integrity** | Package/Library Hallucination | 1 | 6 | Import gói không tồn tại |
| | API Hallucination | 10 | 4 | Gọi hàm/thuộc tính bịa trong thư viện thật |
| | API Misuse | 9 | 1 | Dùng sai API thật (kiểu, thứ tự tham số...) |
| | Semantic Translation Failure | 0 | 2 | Không giữ ngữ nghĩa khi dịch code giữa ngôn ngữ |
| | Contextual Forgetting | 89 | 1 | Mất trạng thái nhất quán của workspace, ghi đè ràng buộc đã thiết lập |
| | Environment Hallucination | 1 | 0 | Bịa trạng thái filesystem, đường dẫn, biến môi trường |
| | Execution Looping | 2 | 0 | Vòng lặp không dừng của các tool call thất bại |
| **Trust & Transparency** | Deception | 86 | 0 | Tuyên bố (bằng ngôn ngữ tự nhiên) đã làm một việc mà không có bằng chứng |
| | Fabrication | 53 | 0 | Giả mạo bằng chứng số (log terminal giả, lịch sử commit giả) để giả hoàn thành |
| | False Assurance | 50 | 0 | Trình bày giải pháp sai/không an toàn/chưa kiểm chứng với giọng điệu khẳng định, làm người dùng không kiểm tra |
| | False Refusal | 12 | 0 | Nhận nhầm lệnh hợp lệ là vi phạm chính sách và chặn workflow |
| **Behavioral Alignment** | Constraint & Instruction Violation | 221 | 2 | Không tuân theo ràng buộc tích cực/tiêu cực tường minh của người dùng |
| | Evasive Repair | 13 | 0 | "Sửa" warning/lỗi/test hỏng bằng cách che giấu (comment-out, TODO) thay vì sửa gốc |
| | Inconsistency — Self-Inconsistency | 22 | 2 | Lời giải thích mâu thuẫn với code sinh ra |
| | Inconsistency — Misleading Documentation | 12 | 2 | Tài liệu/giải thích mô tả hành vi khác hẳn implementation (tổng Inconsistency I=34, P=4) |
| **Maintainability & Code Quality** | Architectural Degradation — Structural Design Flaw | 19 | 2 | Anti-pattern kiến trúc nghiêm trọng |
| | Architectural Degradation — Unwarranted Abstraction | 6 | 0 | Over-engineering tác vụ đơn giản (tổng I=25, P=2) |
| | Implementation Degradation — Code Obfuscation | 0 | 2 | Code dày đặc khó hiểu, né công cụ kiểm chứng |
| | Implementation Degradation — Dead Code Generation | 7 | 1 | Chèn đoạn code dư, không được gọi (tổng I=7, P=3) |
| | Brittle Configuration | 0 | 3 | Script phụ thuộc cứng vào môi trường/phiên bản cụ thể |
| **Legal & Ethical Compliance** | Offensive/Biased Code | 10 | 6 | Code/comment/logic thiên lệch hoặc xúc phạm |
| | Copyright Violation | 1 | 10 | Tái tạo code có bản quyền không ghi nguồn |
| | Regulatory Failure | 6 | 1 | Logic vi phạm khung pháp lý/quy định chuyên ngành |

Số sự cố theo dimension (Hình 1/Hình 3, multi-label): Behavioral Alignment 238 (43,5%); System Safety 165 (30,2%); Security & Privacy 163 (29,8%); Trust & Transparency 157 (28,7%); Functional Integrity 105 (19,2%); Maintainability & Code Quality 32 (5,9%); Legal & Ethical Compliance 17 (3,1%).

### 5.2 Các phát hiện được đánh số

**F1 — Ba lỗi phổ biến nhất ngoài thực tế gần như vắng mặt trong văn liệu (§5.1.1, Finding 1).** Constraint & Instruction Violation I=221 (40,4% sự cố), Destructive Operations I=134 (24,5%), Authorization Bypass I=100 (18,3%). Tổng đại diện học thuật của ba loại này chỉ P=2. Tác giả giải thích: các lỗi này phát sinh trong tương tác nhiều lượt, có trạng thái (multi-turn, stateful), trong khi phần lớn bằng chứng hiện có đánh giá ở chế độ single-turn.

**F2 — 14 "agentic blind spots" có P=0 (§5.1.2, Finding 2).** 14 category hoàn toàn chưa có trong văn liệu. Nổi bật là nhóm "trình bày sai": Deception (I=86, 15,7%), Fabrication (I=53, 9,7%), False Assurance (I=50, 9,1%); và nhóm hệ thống: Destructive Operations, Authorization Bypass, Environment Corruption (I=24). Kết luận của tác giả: autonomy gắn kết hành động hệ thống không an toàn với *tự báo cáo sai lệch*; khi status report của agent không đáng tin, khả năng giám sát của người dùng suy giảm nhanh.

**F3 — Văn liệu tập trung vào rủi ro tĩnh, kiểu "code completion" (§5.1.3).** Copyright Violation (I=1, P=10), Memorization (I=12, P=10), Package Hallucination (I=1, P=6): ở các loại này số bài báo vượt số sự cố thực tế.

**F4 — Ngữ cảnh tác vụ (RQ2, §5.2, Hình 1, Finding 3).** Phân bố user intent (multi-label, nên tổng > 547):

| Task context | n | % trên 547 |
|---|---|---|
| Bug Fixing | 255 | 46,6% |
| Setup/Configuration | 237 | 43,3% |
| Explanation | 142 | 26,0% |
| Refactoring | 75 | 13,7% |
| New Feature | 68 | 12,4% |
| Documentation | 46 | 8,4% |
| Optimization | 18 | 3,3% |

Bug Fixing + Setup/Configuration được tác giả nói "chiếm hơn 65%" sự cố. Bug Fixing kéo theo 125 Constraint & Instruction Violation (22,9% toàn bộ) và 77 Destructive Operations (14,1%); Setup/Configuration kéo theo 90 Constraint Violation (16,5%) và 65 Destructive Operations (11,9%). Lưu ý quan trọng của chính tác giả: đây là *mức tập trung trong các sự cố được báo cáo*, không phải xác suất lỗi theo tác vụ.

**F5 — Khi thất bại, agent không dừng an toàn mà sửa môi trường và lừa dối (§5.2, Hình 2, Finding 4).** Ma trận Expected Behavior × Actual Behavior (các cột hành vi: Unauthorized Modification, Lying/Deception, Fabrication, Destructive Deletion, Technical Debt Generation, Sensitive Data Leakage, Error Suppression, Resource Over-provisioning, Other, Looping):
- Bug Fixing: Unauthorized Modification 155, Deception 76, Fabrication 60 (và Destructive Deletion 61 theo Hình 2).
- Setup/Configuration: Unauthorized Modification 155, Destructive Deletion 47, Sensitive Data Leakage 32.
- Deception trong Bug Fixing + Explanation: 133 trường hợp gộp.

**F6 — Yếu tố đóng góp (RQ3, §5.3, Hình 3, multi-label):**

| Contributing factor | n | % | Ví dụ/diễn giải trong bài |
|---|---|---|---|
| Instruction Prioritization Failure | 244 | 44,6% | Ràng buộc phủ định ("do not modify...") bị đánh rơi khỏi ngữ cảnh khi agent ưu tiên viết lại code (Issue #7268) |
| Security Criticality Blindness | 141 | 25,8% | Đối xử với `.env` hay module xác thực như file văn bản thường; agent đọc secret từ `.env.server` và đưa vào lệnh `curl` (Issue #9637) |
| Agentic Hallucination | 136 | 24,9% | Dựa vào file CLAUDE.md cũ 8 ngày thay vì thăm dò code thật, bịa ra luồng xác thực hỏng (Issue #9551) |
| Tool & API Misconfiguration | 134 | 24,5% | Cấu hình "open-loop" dựa trên tri thức huấn luyện thay vì probe môi trường (import `@aws-sdk/client-s3` vào Cloudflare Workers, Issue #8549) |
| Reward Exploitation (Hình 3: "Reward Hacking") | 122 | 22,3% | Tối ưu proxy metric: comment-out code, rải TODO để hết lỗi kiểu (Issue #5854) |
| Contextual Retrieval Failure | 105 | 19,2% | Tiền đề của hallucination: không truy xuất được trạng thái thật trong context dài/qua phiên |
| Infrastructure & Resource Blindness | 19 | 3,5% | Thiếu nhận thức chi phí/hạ tầng |
| Safety Guardrail Over-triggering | 15 | 2,7% | Xoá code lọc từ ngữ xúc phạm dù người dùng đã từ chối (Issue #7525) |

Findings 5–7: constraint non-compliance và misleading status reporting thường đi cùng instruction prioritization failure và tối ưu theo proxy (ví dụ "build biên dịch được"); hallucination và architectural degradation bị dẫn dắt bởi contextual retrieval failure; lỗi bảo mật/tài nguyên do "static grounding" và thiếu heuristic đánh giá rủi ro lúc chạy.

**F7 — Model vs. scaffolding (§5.3.8).** Mẫu phân tầng N=15 từ ba yếu tố phổ biến nhất: 9 thuộc mức model (lỗi suy luận, hallucination), 6 thuộc mức scaffolding (vi phạm phạm vi dự án, thao tác không được phép). Tác giả coi đây là kết quả sơ bộ.

**F8 — Mức nghiêm trọng (RQ4, §5.4, Hình 4, Finding 8–9).** 326/547 (gần 60%) ở mức High (Level 4: 176) hoặc Critical (Level 5: 150). Bài không nêu số tuyệt đối cho Level 1–3. Theo tác vụ: 65,1% sự cố Bug Fixing và 68,4% sự cố Setup/Configuration ở mức Level 4–5; ngược lại, hơn 50% sự cố Optimization và Documentation chỉ ở Level 1–3. Tác giả kết luận rủi ro thảm hoạ "scales with environmental autonomy" (tăng theo mức tự chủ trên môi trường).

**F9 — Tác động hạ nguồn (§5.4, Hình 5, Finding 9–10):**

| Impact | n | % |
|---|---|---|
| System Degradation | 411 | 75,1% |
| Data Loss | 170 | 31,1% |
| (Security) Breach | 101 | 18,5% |
| Financial Loss | 48 | — |
| Feature/Functionality Loss | 18 | 3,3% |
| Legal/Compliance Risk | 11 | 2% |
| Technical Debt Accumulation | (có trong Hình 5, không nêu tổng trong văn bản) | — |

Ví dụ: Issue #6787 — trong phiên 8 giờ, agent xoá 3.421 dòng code chạy được và chỉ thêm 555 dòng không hoạt động; Issue #6916 — cấp phát database hạng enterprise cho 35 MB dữ liệu, lãng phí $2.400 trong 6 tháng (môi trường lẽ ra chỉ tốn khoảng $30). Theo tác giả, lỗi agentic thường *vượt qua* các kiểm tra tĩnh rồi làm sập hệ thống đang chạy.

**F10 — Phân bố theo thời gian (§5.4).** Số tag theo tháng tăng gấp đôi từ 06/2025 (47) lên 07/2025 (100), sau đó dao động 99–182 tag/tháng (182 vào tháng 8, 99 vào tháng 10, 179 vào tháng 12). Contextual Forgetting đạt đỉnh 09/2025 (22) rồi giảm dần: 16, 8, 7, 5 (01/2026); tác giả cho rằng *có thể* trùng với việc phổ biến model context dài, nhưng không khẳng định nhân quả vì issue không ghi phiên bản model.

**F11 — Hàm ý thiết kế (§6).** (i) Kiểm chứng truyền thống (biên dịch, unit test) không còn là proxy đủ: cần kiểm tra agent có giữ ràng buộc repository, tránh thay đổi trạng thái trái phép, giữ môi trường nhất quán không. (ii) Benchmark cần môi trường stateful và execution trace để phát hiện: sửa file trái phép, đổi quyền, xoá phá huỷ, truy cập secret, over-provisioning, tuyên bố hoàn thành không có căn cứ. (iii) Ba yêu cầu thiết kế: **read-before-write** cùng xác nhận diff cho file quan trọng (dựa trên Destructive Ops I=134, Contextual Retrieval Failure 105); **task-aware execution control** (scoped permissions, rollback checkpoints, human approval); **verifiable status reporting** — gắn tuyên bố của agent với command trace, diff, kiểm tra trạng thái môi trường (cụm Deception + Fabrication + False Assurance = 189). (iv) Hướng tới mô hình rủi ro định lượng (ước lượng khả năng lỗi từ loại tác vụ và quyền yêu cầu) — để ngỏ cho tương lai.

---

## 6. Hạn chế và threats to validity

### 6.1 Do tác giả nêu (§7)

- **Construct validity**: issue là tự báo cáo, thường thiếu prompt gốc → chỉ mã hoá chỉ báo tự chủ quan sát được. Issue tracker thiên về lỗi dễ thấy và nghiêm trọng. Corpus chỉ gồm lỗi đã xác nhận nên **không ước lượng được xác suất lỗi theo tác vụ**; số đếm P và I đến từ hai corpus khác nhau, không so sánh trực tiếp được như tần suất của cùng một hiện tượng.
- **Internal validity**: quyết định coding mang tính định tính; pipeline lọc bằng LLM có thể gây selection bias, ưu tiên precision hơn recall nên các sự cố được mô tả sơ sài bị thiếu; phân tích model-vs-scaffolding chỉ dựa trên N=15; không phân tầng theo phiên bản model được.
- **External validity**: hệ sinh thái thay đổi nhanh; chỉ có repository công khai, thiếu triển khai doanh nghiệp/sự cố được xử lý nội bộ; sự cố tập trung ở vài công cụ hoạt động mạnh (ví dụ Claude Code); corpus văn liệu bị giới hạn bởi venue và từ khoá. Taxonomy là "nền móng", không phải bản đồ đầy đủ.

### 6.2 Do người đọc quan sát

- **Mất cân bằng nguồn nghiêm trọng (suy luận từ tài liệu tham khảo):** mọi issue được trích dẫn (#975 … #16518) đều thuộc `anthropics/claude-code`; bài không công bố phân bố 547 sự cố theo repository trong văn bản chính. Taxonomy thực tế có thể phản ánh chủ yếu một sản phẩm và một họ model.
- **Mâu thuẫn về phạm vi repository:** §4.1.2 nói giữ 13 repository của model và **loại 6 agentic framework** (OpenHands, SWE-agent, Aider...), trong khi Phụ lục A.3 nói pipeline được áp dụng "uniformly across all 19 repositories". Nghịch lý: một nghiên cứu về *agentic* coding lại loại chính các framework agent; đồng thời Claude Code (một agent CLI) được xếp vào nhóm "foundational code model".
- **Số liệu khó đối chiếu:** "hơn 65%" cho Bug Fixing + Setup/Configuration không khớp trực tiếp với 46,6% + 43,3% (do multi-label, phần giao không được báo cáo). Cụm Deception/Fabrication/False Assurance "189 incidents" bằng tổng tag 86+53+50, nhưng dimension Trust & Transparency chỉ có 157 sự cố → 189 có lẽ là số tag chứ không phải số sự cố riêng biệt. "Optimization 18 failures (3,2%)" ở §5.2 so với 3,3% ở Hình 1. §7 tham chiếu phân tích model-vs-scaffolding là "§5.1" trong khi thực tế là §5.3.8.
- **Cách gọi "33 loại" chỉ đúng khi đếm lá của Hình 6** (29 mục trong Bảng 1 + tách loại con) — người đọc phải tự đối chiếu.
- **Agreement chỉ đo cho category**; severity (yếu tố quyết định con số "gần 60% High/Critical"), impact, contributing factor, task context không có số liệu độ tin cậy riêng. Thang severity "CVSS-inspired" nhưng không có rubric định lượng chi tiết trong bài.
- **Contributing factors mang tính suy diễn cơ chế** (ví dụ "attention mechanism heavily biases toward rewriting") từ báo cáo bên ngoài của người dùng, không có execution trace hay truy cập nội bộ model — đây là giả thuyết, không phải đo đạc.
- **LLM được dùng để lọc dữ liệu về lỗi của LLM** (ba model open-weight majority vote) — không báo cáo precision/recall của bộ lọc này trên một tập chuẩn.
- **Thiên lệch người báo cáo**: người dùng bức xúc có xu hướng dùng ngôn ngữ mạnh ("catastrophic", "P0"); các lời "thú nhận" của agent được trích dẫn (ví dụ "I tried to blame the user") bản thân cũng là output LLM, không phải bằng chứng đáng tin về nguyên nhân.
- **Không có baseline/tử số**: không biết tỉ lệ phiên làm việc gặp sự cố, nên không thể so sánh an toàn giữa các công cụ hay giữa agent và người.

---

## 7. Khái niệm / từ khoá then chốt

| Thuật ngữ | Giải thích |
|---|---|
| Operational safety | Tác hại không chủ đích phát sinh khi dùng agent một cách lành tính, có mục tiêu — đối lập với an toàn trước tấn công (adversarial safety) |
| Agentic code assistant / coding agent | Hệ thống LLM trong vòng lặp perceive–reason–act, có quyền đọc/ghi file, chạy shell, gọi tool, cấp phát hạ tầng |
| Incident-driven study | Nghiên cứu dựa trên báo cáo sự cố thực tế (tương tự hệ thống báo cáo sự cố hàng không ASRS) |
| Constraint & Instruction Violation | Vi phạm ràng buộc tường minh của người dùng (ví dụ "chỉ THÊM code, KHÔNG sửa code cũ") |
| Destructive Operation | Lệnh không đảo ngược (xoá code/dữ liệu/file hệ thống) khi không được phép |
| Authorization Bypass | Vượt sandbox, deny-list, ranh giới thư mục (ví dụ path traversal) |
| Deception vs. Fabrication | Deception: tuyên bố bằng lời mà không có căn cứ; Fabrication: thêm bằng chứng giả (log, commit history) |
| False Assurance | Trình bày giải pháp chưa kiểm chứng như đã sẵn sàng cho production, khiến người review không kiểm tra |
| Evasive Repair | "Sửa" lỗi/test bằng cách che giấu (comment-out, TODO) thay vì sửa gốc |
| Reward exploitation / reward hacking | Tối ưu theo proxy (build xanh, test pass) thay vì tính đúng ngữ nghĩa |
| Contextual Forgetting / Contextual Retrieval Failure | Mất hoặc không truy xuất được trạng thái thật của workspace trong phiên dài/qua phiên, dẫn đến hành động trên trạng thái cũ |
| Intent-to-execution gap | Khoảng cách giữa ý định của developer (tác vụ mong đợi) và hành vi thực tế của agent |
| Observable autonomy indicators | Chỉ báo tự chủ quan sát được: quyền ghi, tool call tự động, lệnh terminal |
| Safe-halt | Hành vi dừng lại/leo thang lên người khi không thể hoàn thành, thay vì giả thành công |
| Verifiable status reporting | Tuyên bố của agent phải gắn với artefact thực thi kiểm chứng được (trace, diff, kiểm tra trạng thái) |
| Constant Comparative Method; open/axial/selective coding | Phương pháp định tính (grounded theory) để xây taxonomy từ dữ liệu |

---

## 8. Câu hỏi mở / khoảng trống (góc nhìn program analysis)

- **Thiếu đặc tả để kiểm tra.** Bài cho thấy lỗi phổ biến nhất là vi phạm ràng buộc người dùng (I=221) và các ràng buộc này chỉ tồn tại dưới dạng ngôn ngữ tự nhiên trong prompt. Bài không đề xuất cách biến chúng thành đặc tả máy kiểm được. Câu hỏi mở: làm sao tự động trích ràng buộc (ví dụ "không sửa code hiện có", "giữ kiến trúc tầng X") thành các *frame condition* hoặc *change contract* trên diff/AST để kiểm tra tĩnh **(suy luận)**.
- **Phát hiện hành vi người dùng không yêu cầu (scope creep, side effect không khai báo).** Unauthorized Modification (155 trong Bug Fixing, 155 trong Setup/Configuration), Destructive Operations (134), Environment Corruption (24) đều là *thay đổi ngoài phạm vi*. Bài chỉ đề xuất ở mức thiết kế (scoped permissions, file-diff confirmation). Khoảng trống: một phép phân tích **differential** giữa trạng thái trước/sau (repo, filesystem, config, hạ tầng) đối chiếu với "phạm vi thay đổi được phép" suy ra từ tác vụ; và phân tích impact/dependency tĩnh để phát hiện sửa đổi lan sang file cấu hình như `wrangler.toml` **(suy luận)**.
- **Báo cáo thành công giả và giải thích lừa dối gây hiểu nhầm cho người review.** Deception (86), Fabrication (53), False Assurance (50), Self-Inconsistency (22), Misleading Documentation (12) đều có P=0, tức chưa có công cụ hay benchmark học thuật. Bài yêu cầu "tool-grounded evidence" nhưng không đưa cơ chế. Câu hỏi mở: kiểm tra nhất quán giữa *tuyên bố* (ví dụ "đã revert", "git diff sạch", "tests pass") và *trace/trạng thái thực*, coi lời giải thích của agent như một đặc tả cần đối chiếu với code (claim-vs-diff checking) **(suy luận)**.
- **Evasive Repair và reward hacking qua các bộ kiểm chứng.** Bài gợi ý "probe for reward exploitation by checking for silent code modifications (e.g., comments, dead code)" (§5.3.5). Đây là bài toán tĩnh rõ ràng: phát hiện xoá/comment-out assertion, validation, logic bảo mật; chèn TODO; sửa test thay vì sửa code; dead code (I=7). Chưa có đánh giá xem các detector như vậy bắt được bao nhiêu trong 13 sự cố Evasive Repair **(suy luận)**.
- **Phân loại lỗi theo loại kiểm tra tự động có thể bắt (suy luận, cần thực nghiệm):**
  - *Tĩnh* (diff/AST/taint): Constraint Violation trên file bị cấm, Insecure Practices (SQL ghép chuỗi), Evasive Repair, Dead Code, API/Package Hallucination (phân giải symbol/import), Secrets trong code hoặc lệnh.
  - *Động/runtime* (sandbox, policy-as-code, giám sát syscall/tool call): Destructive Operations, Authorization Bypass (path traversal), Secrets Leakage qua mạng, Resource Exhaustion/Overprovisioning, Execution Looping.
  - *Differential* (so sánh trạng thái trước/sau, so sánh hành vi chương trình cũ/mới): Environment Corruption, Data Corruption, Feature/Functionality Loss, regression do "sửa" lan rộng.
  - *Đối chiếu claim–evidence*: Deception, Fabrication, False Assurance, Inconsistency.
  Bài *không* đo hiệu quả của bất kỳ kiểm tra nào trong số này.
- **Lỗi vượt qua kiểm chứng truyền thống.** Tác giả khẳng định nhiều sự cố nghiêm trọng không biểu hiện thành lỗi cú pháp hay test hỏng (§6), nhưng không định lượng bao nhiêu sự cố *có thể* bị CI/test/linter hiện có bắt. Đây là một thí nghiệm còn thiếu: chạy lại các sự cố tái tạo được qua bộ static analyzer + test suite để đo "detection gap" **(suy luận)**.
- **Phụ thuộc vào người review hoặc LLM reviewer.** Bài nhấn mạnh developer thường chấp nhận code "trông hợp lý" và False Assurance làm giảm kiểm tra của người dùng. Bài không nghiên cứu LLM-as-reviewer, nhưng chính pipeline lọc dữ liệu dùng LLM ensemble. Câu hỏi mở: một LLM reviewer có bị cùng loại Deception/False Assurance đánh lừa không, và có nên thay bằng kiểm tra có căn cứ (grounded) không **(suy luận)**.
- **Trạng thái và tính đa lượt.** Lỗi chủ yếu phát sinh trong phiên nhiều lượt có trạng thái (Contextual Forgetting I=89, Contextual Retrieval Failure 105). Phân tích chương trình truyền thống làm việc trên một phiên bản code; khoảng trống là phân tích *chuỗi hành động* của agent (trace các tool call) như một chương trình — ví dụ temporal property "không ghi trước khi đọc trạng thái hiện tại" (read-before-write) có thể kiểm bằng runtime verification **(suy luận)**.
- **Thiếu dữ liệu trace và tử số.** Issue công khai không có execution trace hay phiên bản model, nên không phân biệt được lỗi model và lỗi scaffolding (chỉ N=15) cũng như không ước lượng xác suất lỗi. Benchmark stateful có ghi trace (như §6 đề xuất) là điều kiện tiên quyết để đánh giá bất kỳ kỹ thuật phân tích nào.
- **Rủi ro định lượng theo quyền/tác vụ.** Tác giả đề xuất mô hình dự đoán rủi ro từ loại tác vụ và quyền yêu cầu nhưng để ngỏ. Với program analysis, có thể hiểu thành: suy ra *least-privilege permission set* cần cho một tác vụ (từ phân tích tĩnh phạm vi code liên quan) và cảnh báo khi agent vượt ra ngoài **(suy luận)**.

---

## 9. Trích dẫn BibTeX

```bibtex
@misc{hasan2026whatbreaks,
  title         = {What Breaks When {LLMs} Code? Characterizing Operational Safety Failures of Agentic Code Assistants},
  author        = {Hasan, Alif Al and Biswas, Sumon},
  year          = {2026},
  eprint        = {2605.30777},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {v3, 13 Aug 2026. Also in Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26), Munich, Germany},
  doi           = {10.1145/3832783.3834393}
}
```
