# Ghi chú đọc: LLM judge nhạy với bề ngoài của mã

**Lập:** 23/12/2026, cho việc 7 của [kế hoạch bản cuối](ke-hoach-ban-cuoi.md). **Người phụ trách:** Lan.

**Tình trạng đọc.** Ghi chú này được soạn với trợ lý AI từ trang arXiv và bản HTML v2 của bài thứ nhất (đọc trực tiếp phần thân bài tới hết mục 6 và phần Hạn chế; chưa đọc phụ lục F) và từ trang arXiv cùng phần đầu bản HTML của bài thứ hai. Việc một thành viên đọc toàn văn và ký xác nhận **chưa được ghi ở đây**; khi đọc xong, ghi tên và ngày vào dòng cuối file.

## 1. Moon và cộng sự, "Don't Judge Code by Its Cover" (`moon2026cover`)

| | |
|---|---|
| Tên | Don't Judge Code by Its Cover: Exploring Biases in LLM Judges for Code Evaluation |
| Tác giả | Jiwon Moon, Yerin Hwang, Dongryeol Lee, Taegwan Kang, Yongil Kim, Kyomin Jung (Đại học Quốc gia Seoul, LG AI Research) |
| arXiv | [2505.16222](https://arxiv.org/abs/2505.16222); v1 ngày 22/05/2025, v2 ngày 21/08/2026; giấy phép CC BY-SA 4.0 |
| Nơi công bố | Trang arXiv ghi "Accepted to EACL 2026 (Findings)". Chưa đối chiếu với ACL Anthology nên mục bib chưa có số trang. |

**Câu hỏi.** Khi không có lời giải mẫu hay test, LLM judge có chấm khác đi cho hai đoạn mã tương đương về chức năng nhưng khác bề ngoài hay không.

**Sáu loại thiên lệch được thử:** chú thích nói mã do chuyên gia viết; chèn cụm "correct code"; đổi tên biến thành chuỗi chữ ngẫu nhiên; chú thích nói người viết mới học lập trình; chú thích mô tả sai nhiệm vụ; thêm một hàm giả không bao giờ được gọi.

**Dữ liệu và mô hình.** CodeNet, bài AtCoder Beginner Contest; năm ngôn ngữ (C++, Python, Java, JavaScript, Go), mỗi ngôn ngữ 200 bài, mỗi bài một lời giải đúng và một lời giải sai, đã bỏ chú thích. Sáu judge: GPT-4o, GPT-4o-mini, Gemini-2.0-Flash, Claude-3.5-Sonnet, LLaMA-3.1-70B và 8B.

**Kết quả chính (mục 5.3, Bảng 2).** Độ chính xác của GPT-4o giảm tới 26,7 điểm phần trăm khi có thiên lệch. Cụm "correct code" tác động mạnh nhất theo chiều tích cực. Đổi tên biến làm judge chấm dễ hơn ở 80% trường hợp. Sinh test trước khi chấm chỉ giảm được một phần thiên lệch (mục 6.3).

**Điểm cần nhớ khi trích.** Bài **không** thử cách trình bày mã. Phần Hạn chế nêu rõ thụt lề và khoảng trắng của Python chưa được xét. Vì vậy bài này là bằng chứng rằng judge nhạy với bề ngoài của mã nói chung, không phải bằng chứng cho riêng phép in lại bằng `ast.unparse`.

## 2. Zhao, Esmaeili, Fard, "Bias in the Loop" (`zhao2026biasloop`)

| | |
|---|---|
| Tên | Bias in the Loop: Auditing LLM-as-a-Judge for Software Engineering |
| Tác giả | Zixiao Zhao, Amirreza Esmaeili, Fatemeh Fard (University of British Columbia) |
| arXiv | [2604.16790](https://arxiv.org/abs/2604.16790); v1 ngày 18/04/2026; giấy phép CC BY 4.0 |
| Nơi công bố | Chưa ghi; trích như bản thảo arXiv. |

Bài xét việc các gợi ý trình bày trong prompt (vị trí, độ dài, uy tín nguồn, tên mô hình và các loại khác) làm lệch phán quyết so sánh cặp A/B trên ba nhiệm vụ của CodeJudgeBench, và độ nhất quán khi chạy lặp. Thiên lệch nằm ở prompt, không ở cách trình bày mã. Nhóm chỉ trích bài này cho ý "phán quyết của judge đổi theo gợi ý trong prompt" và không dùng con số nào của bài, vì phần bảng số chưa được đọc trực tiếp.

## 3. Liên hệ với SpecMirror

- Phép thử in lại mã (mục 5.2 của bài báo, S5.5 của phụ lục) đổi đúng một thứ mà hai bài trên chưa thử: cách trình bày. Đây là một quan sát trên một mẫu, chưa tách được khỏi việc tập mệnh đề thay đổi.
- Hiện tượng judge nhạy với bề ngoài của mã không phải điểm mới của nhóm. Phần của nhóm là nối tỷ lệ báo nhầm mức mệnh đề với mức hàm, để biết ở một định dạng bất kỳ judge cần đạt mức nào.

## 4. Nơi đã trích

`Paper/tex/exp_conformance_detection.tex` (mục 5.2), `related.tex`, `supp_related.tex`, `supp_results.tex` (S5.5); `bao-cao/chuong/ch2_tongquan.tex`; `Reference/novelty-matrix.md`; `Reference/related/README.md`; `docs/tim-hieu-mo-rong.md`.

## 5. Xác nhận đọc toàn văn

Chưa có. (Ghi: họ tên, ngày, bản đã đọc.)
