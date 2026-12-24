# Chuẩn bị bảo vệ (sáng 26/12/2026)

**Lập:** 23/12/2026, theo mục 5 của góp ý trên bản nộp 20/12. Tài liệu này là bản nháp để cả nhóm tập. Mỗi câu có phần trả lời ngắn, số liệu, nơi chỉ ra bằng chứng và điều nhóm không khẳng định. Số lấy từ bài báo và từ `verify_claims`; nếu bài đổi thì sửa theo bài.

## 1. Bài toán chung, ai cũng phải nói được

- **Câu hỏi.** Mã do AI viết thường được một AI khác chấm (LLM judge). Khi nào nên dùng phép kiểm tra có căn cứ, tức là chạy thử mã hoặc duyệt đồ thị phụ thuộc, thay cho việc hỏi một judge?
- **Công cụ đo.** Một hàm có khoảng 5 mệnh đề (yêu cầu nhỏ). Hàm bị báo sai khi chỉ một mệnh đề bị báo sai. Nếu mỗi mệnh đề bị báo nhầm với tỷ lệ f thì hàm có k mệnh đề bị báo nhầm nhiều nhất là 1 − (1 − f)^k (định luật hạt). Từ đó suy ra ngân sách: muốn báo nhầm không quá 10% số hàm thì mỗi mệnh đề chỉ được báo nhầm khoảng 2%.
- **Ba kết quả.**
  1. Tính chất phi cục bộ (phải nhìn cả hệ thống): kiểm tra đồ thị luôn đúng, judge giảm còn 0,67 ở đồ thị 120 hàm. Đây là bằng chứng chắc nhất.
  2. Khi gộp phán quyết lên mức hàm: trên mã giữ nguyên như khi được viết, bốn judge báo nhầm 39–66% số hàm đúng, SpecMirror 17%. In lại chính các hàm đó theo một kiểu trình bày chung thì judge mạnh nhất (B3) chỉ còn 3 trên 41, SpecMirror 4 trên 41.
  3. Hành vi không được yêu cầu (backdoor): một truy vấn tĩnh dùng cùng mẫu làm tốt ngang kênh cấu trúc của nhóm.
- **Lời khuyên.** Dùng phép kiểm tra có căn cứ cho tính chất phi cục bộ. Với phán quyết được gộp, đo tỷ lệ báo nhầm mức mệnh đề ở một cách trình bày mã cố định rồi so với ngân sách.

## 2. Năm câu thầy nêu

### Câu 1. Khi in lại mã, tỷ lệ báo nhầm của từng judge là bao nhiêu và vì sao?

**Trả lời ngắn.** Trên cùng 41 hàm đúng, in lại mã bằng `ast.unparse` (chỉ đổi cách trình bày, giữ docstring) làm số hàm bị báo nhầm của mọi phương pháp giảm, B3 giảm mạnh nhất. Nhóm chưa tách được nguyên nhân.

| Phương pháp | Mã gốc: hàm bị báo nhầm | In lại: hàm bị báo nhầm | f mã gốc | f in lại |
|---|---|---|---|---|
| SpecMirror | 7 trên 41 (17%) | 4 trên 41 (10%) | 0,045 | 0,033 |
| B1 | 27 (66%) | 13 (32%) | 0,228 | 0,152 |
| B2 | 25 (61%) | 12 (29%) | 0,218 | 0,132 |
| B3 | 16 (39%) | 3 (7%) | 0,153 | 0,046 |
| B4 | 22 (54%) | 13 (32%) | 0,188 | 0,146 |

f là tỷ lệ báo nhầm mức mệnh đề. Số lỗi tìm được không đổi: 25–27 trên 28 cho mọi phương pháp, trước và sau.

**Vì sao.** Có hai cách giải thích, số liệu hiện có không tách được:

1. Judge nhạy với cách trình bày mã. Đã có công trình cho thấy judge đổi phán quyết khi đổi tên biến, thêm chú thích, thêm mã chết (Moon và cộng sự); cách trình bày là trục công trình đó chưa thử.
2. Bước tái dựng chạy trên văn bản đã in lại nên sinh ra tập mệnh đề khác và ít hơn: số mệnh đề mỗi hàm giảm từ 4,93 xuống 3,68 (202 xuống 151 mệnh đề).

Một so sánh thăm dò: SpecMirror không đọc cách trình bày, nên mức giảm f của nó (0,045 xuống 0,033) phản ánh tập mệnh đề đã đổi. B3 giảm nhiều hơn hẳn (0,153 xuống 0,046). Đây chỉ là một mẫu và một bộ in lại.

**Không khẳng định.** Không nói judge "nói chung" báo nhầm 39–66%; con số đó là của các judge này trên mã gốc. Không nói SpecMirror hơn B3 ở mức hàm.

**Bằng chứng.** Bảng 5 của bài (`Paper/tables/tab_formatfa.tex`), bảng đầy đủ ở phụ lục (Bảng S11, mục S5.5), đoạn "The same functions, re-printed" ở mục 5.2. Chạy tại chỗ: `uv run python -m specmirror.harness.verify_claims --only C22 C22b`.

### Câu 2. Định luật hạt sai khi nào, và cận hợp khác gì?

**Trả lời ngắn.** Định luật cần hai giả thiết: mọi mệnh đề có chung một tỷ lệ báo nhầm, và các lần báo nhầm độc lập hoặc phụ thuộc dương. Thiếu một trong hai thì giá trị tính theo tỷ lệ trung bình có thể thấp hơn thực tế. Cận hợp không cần giả thiết nào nhưng lỏng hơn.

**Ba trường hợp sai.**

1. Tỷ lệ không đều trong một hàm: hai mệnh đề với tỷ lệ 0,1 và 0 cho 0,100, trong khi định luật tính theo trung bình 0,05 cho 0,0975.
2. Tỷ lệ đi cùng số mệnh đề: nửa số hàm có 1 mệnh đề luôn bị báo nhầm, nửa còn lại có 9 mệnh đề không bao giờ bị báo nhầm. Trung bình f = 0,1 và k = 5 cho 0,41; thực tế là 0,50.
3. Phụ thuộc âm: hai mệnh đề mỗi cái bị báo nhầm với tỷ lệ f nhưng không bao giờ cùng lúc cho 2f, cao hơn 1 − (1 − f)².

**Cận hợp.** Báo nhầm mức hàm ≤ k̄ · f̄ (số cờ trung bình mỗi hàm), đúng với mọi kiểu không đều và phụ thuộc. Với SpecMirror trên HumanEval+: cận hợp 0,22, định luật 0,201, đo được 0,171. Với B1, cận hợp vượt 1 nên không cho biết gì.

**Trên dữ liệu.** Trên MBPP+ (393 hàm đúng), cả bốn judge báo nhầm nhiều hơn ở hàm nhiều mệnh đề (cao hơn 9–13 điểm, p < 0,001), tức giả thiết tỷ lệ chung bị bác bỏ. Số đo vẫn không vượt giá trị của định luật ở cả 10 ô (5 phương pháp, 2 bộ dữ liệu), vì các lần báo nhầm dồn vào cùng một số hàm. Đây là so sánh số đo, không suy ra từ mệnh đề: trên HumanEval+, khoảng tin cậy 95% của số đo chứa giá trị của định luật ở 4 trên 5 phương pháp.

**Bằng chứng.** Mệnh đề 2 của bài; mục S2 của phụ lục (`Paper/tex/supp_proofs.tex`) có chứng minh, hai phản ví dụ và bảng giả thiết (Bảng S2); Bảng S13 ở mục S5.7 (`Paper/tables/tab_graindep.tex`; ở bản nộp 20/12 là Bảng S12). Chạy tại chỗ: `uv run python -m specmirror.harness.emit_grain_dependence`; test `tests/test_grain_dependence.py`, `tests/test_metrics.py`.

### Câu 3. Truy vấn tĩnh ngang kênh cấu trúc, vậy sinh lại bằng ba mô hình còn đóng góp gì?

**Trả lời ngắn.** Sinh lại có đóng góp đo được ở kênh hành vi. Ở kênh cấu trúc thì giá trị đo được nằm ở bộ mẫu, chưa nằm ở việc sinh lại; nhóm nói rõ điều này trong bài.

**Đóng góp đo được.**

- Kênh hành vi (chạy mã được kiểm và ba bản viết lại trên cùng đầu vào, không dùng bộ mẫu nào): tìm được 0,56 [0,48; 0,64] số backdoor với báo nhầm 0,17. Nó bỏ sót trigger mà đầu vào thử không chạm tới: 0,11 với trigger băm SHA-256.
- Ở RQ1, so kết quả chạy với các bản viết lại nâng độ phủ mức hàm lên 0,93–0,96, với báo nhầm 0,18–0,23.
- Ở RQ4, bỏ kênh hành vi của sinh lại thì mất toàn bộ lát backdoor (giảm 1,00 trên 15 hàm).
- Khi chú thích đánh lừa, kênh cấu trúc không đọc lời văn: tỷ lệ lọt cả hai kênh là 0,04, so với 0,25 nếu chỉ hỏi AI.

**Chưa chứng minh được.** Bỏ phần đối chiếu với bản sinh lại, chỉ giữ bộ mẫu (đúng bằng một luật CodeQL hoặc Semgrep viết tay) thì kết quả bằng hoặc hơn ở mọi họ: họ sentinel 1,00 so với 0,72; báo nhầm 0,012 so với 0,016. Với họ nằm ngoài bộ mẫu, kênh cấu trúc tìm được 0 trên 64, trong khi hỏi thẳng AI tìm được 60 trên 64. Lợi ích dự kiến của bản sinh lại là loại bớt báo nhầm trên các câu lệnh bảo vệ hợp lệ, nhưng mã sạch của HumanEval+ có quá ít câu lệnh như vậy để thử.

**Việc tiếp theo.** Benchmark 0.3 với backdoor nhiều hình dạng và mã sạch có câu lệnh bảo vệ; bản đăng ký trước yêu cầu sinh lại phải hơn cả luật hình dạng của `shape_check`.

**Bằng chứng.** Mục 5.5 (RQ3) của bài; mục S3.1 "The price of a signature" và Bảng S4 của phụ lục (`tab_staticquery.tex`); Bảng S27 (`tab_heldout.tex`); Bảng 7 (`tab_rq4abl.tex`); hạn chế về hình dạng backdoor ở mục 6 của bài.

### Câu 4. Nhãn mệnh đề do AI gán được kiểm tra đến đâu?

**Trả lời ngắn.** Nhãn có nhân chứng chạy được và qua hai lượt gán có AI hỗ trợ. Nhân chứng của các nhãn "violated" đã được chạy lại bằng máy: 79/87 nhãn theo luật hẹp và 97/112 nhãn theo luật rộng xác nhận được, không nhãn nào bị bác. Nhưng chưa có người gán độc lập. Kết luận ở mức hàm không dùng các nhãn này.

**Đã làm.**

- 144 mệnh đề của 28 hàm lỗi được gán nhãn dựa trên chỗ khác nhau khi chạy hàm lỗi và lời giải chuẩn trên khoảng 900 đầu vào của HumanEval+. Mỗi nhãn "violated" kèm đầu vào nhân chứng (`clause_witnesses.jsonl`).
- Hai quy tắc gán: hẹp (chỉ vi phạm khi bằng chứng phá đúng điều mệnh đề nêu) và rộng (lỗi chạm tới mệnh đề). Bài báo cáo cả hai (Bảng 3).
- Hai lượt gán có AI hỗ trợ đồng thuận κ = 0,94; 4 mệnh đề còn tranh chấp được ghi riêng.
- Chạy lại nhân chứng bằng máy (việc F6, tối 23/12), không gọi mô hình. Script `verify_witnesses` chạy mã lỗi và lời giải chuẩn trong tiến trình con có giới hạn thời gian, rồi so kết quả:
  - 159/159 nhân chứng ghi sẵn của 28 hàm lỗi cho lại đúng kết quả đã ghi, trên cả hai chương trình.
  - Luật hẹp, 87 nhãn "violated": 79 (90,8%) xác nhận được, 0 không xác nhận, 8 (9,2%) không chạy được bằng máy.
  - Luật rộng, 112 nhãn "violated": 97 (86,6%) xác nhận được, 0 không xác nhận, 15 (13,4%) không chạy được bằng máy.
  - "Xác nhận được": ghi chú của nhãn nêu một đầu vào mà máy trích được chắc chắn; trên đầu vào đó mã lỗi và lời giải chuẩn cho kết quả khác nhau, và đúng như kết quả ghi chú nêu.
  - "Không chạy được bằng máy": ghi chú không nêu đầu vào ở dạng máy trích được chắc chắn. Ví dụ: chỉ nêu một lượt quét nhiều đầu vào, gọi hàm bằng tên viết tắt, nêu đầu vào nhưng chỉ kèm một kết quả, hoặc lập luận từ việc đọc mã. Script cố ý không đoán các trường hợp này.
  - Cạnh các đầu vào trích được, ghi chú nêu 142 kết quả (luật hẹp) và 214 kết quả (luật rộng); máy tái lập được 142 và 210. Bốn kết quả không tái lập được thuộc hai đầu vào của một nhãn luật rộng, do ghi chú viết thừa một lớp ngoặc; nhãn đó vẫn xác nhận được nhờ một đầu vào khác.
- Đạt đã đọc lại kết quả của phép chạy lại này (nhóm trưởng báo ngày 23/12). Việc đọc lại này không thay cho người gán nhãn độc lập.

**Chưa làm.**

- Chưa có người gán độc lập. Phiếu gán mù cho hai người (120 mệnh đề), hướng dẫn và script tính κ đã sẵn, nhưng nhóm chưa đủ người đọc tốt Python để gán kịp.
- Phép chạy lại bằng máy chỉ kiểm phần chạy: đầu vào có thật, và hai chương trình lệch nhau đúng như ghi chú. Nó không kiểm việc chỗ lệch đó có thuộc đúng mệnh đề hay không; phần này vẫn là phán đoán của lượt gán nhãn.
- 8 nhãn (luật hẹp) và 15 nhãn (luật rộng) chưa kiểm được bằng máy; muốn kiểm phải có người đọc ghi chú.
- Con số 0 nhãn "không xác nhận" cần đọc đúng: ở phần lớn hàm lỗi, hầu hết đầu vào đều cho kết quả khác lời giải chuẩn, nên riêng điều kiện "hai chương trình lệch nhau" là dễ đạt. Phần chặt hơn là kết quả ghi chú nêu phải trùng kết quả máy chạy ra (142/142 và 210/214).

**Phần nào của bài phụ thuộc nhãn này.** Bảng 3 (so sánh mức mệnh đề), mức giảm rủi ro 39–57% của RQ2 theo nhãn mệnh đề, và phép kiểm định luật hạt cho độ phủ. Kết quả mức hàm (Bảng 4, Bảng 5, định luật hạt cho báo nhầm) dùng nhãn theo bản ghi tiêm lỗi, không dùng nhãn AI gán.

**Bằng chứng.** Mục 5.2, đoạn "Clause level, and what its labels hide" và Bảng 3 (kết quả chạy lại nằm ở cuối đoạn); đoạn "Machine re-run of the witnesses" ở mục S5.1 của phụ lục; mục 5.2.2 của báo cáo; nhóm số C23 ở `Evidence/README.md`; mục 6 của bài (construct validity); `docs/huong-dan-gan-nhan.md`; `AI_USAGE.md`. Lệnh chạy lại, từ `Code/`, cần có `data/labels/`: `uv run python -m specmirror.harness.verify_witnesses` (vài giây, không cần mạng); thêm `--details` để xem từng nhãn.

### Câu 5. Nếu bỏ mọi kết quả trên mã gốc, bài còn lại những kết luận nào?

**Còn lại.**

1. **Định luật hạt và ngân sách cảnh báo như một công cụ đo.** Phần lý thuyết không phụ thuộc cách trình bày. Trên mã in lại và trên mã bỏ docstring, số đo cũng không vượt giá trị của định luật với cả năm phương pháp.
2. **Kết quả phi cục bộ.** Kiểm tra đồ thị đúng tuyệt đối; judge còn 0,67 ở đồ thị 120 hàm và 0,58–0,72 trên ba repo thật. Thí nghiệm này không dùng phép gộp mệnh đề của RQ1.
3. **Chính kết quả in lại.** Cùng một đoạn mã, chỉ khác cách in, mà B3 báo nhầm từ 39% xuống 7% số hàm đúng. Ba judge còn lại vẫn báo nhầm khoảng 30%, gấp ba SpecMirror (10%). Người dùng LLM judge cần biết điều này.
4. **RQ3 và RQ4.** Truy vấn tĩnh ngang kênh cấu trúc; họ ngoài bộ mẫu 0 trên 64; mỗi loại lỗi do đúng một expert quyết định.

**Không còn.**

- Nhận định "phép chạy báo nhầm ít hơn judge 1,4–2,8 lần ở mức hàm": chỉ đo trên mã gốc.
- Nhận định "không cấu hình judge nào đạt ngân sách" (vượt 6,2 lần): sáu cấu hình chỉ được đo trên mã gốc. Trên mã in lại, f của B3 là 0,046 và của SpecMirror là 0,033, so với ngân sách 0,028; khoảng tin cậy của cả hai đều chạm dưới ngân sách, nên câu hỏi còn mở.
- Kết quả lặp lại trên MBPP+, kết quả RQ2 và so sánh mức mệnh đề ở Bảng 3: đều đo trên mã gốc, chưa đo lại sau khi in.

**Lưu ý.** Benchmark 0.1 mà RQ3 dùng chỉ in lại các hàm bị tiêm, nên cách trình bày cũng để lộ nhãn ở đó; bản 0.2 đã in lại mọi hàm nhưng số liệu của bài chưa chạy lại trên 0.2.

**Bằng chứng.** Mục 7 của bài (hai lời khuyên có độ chắc khác nhau); mục 5.4 và Bảng 6 về đường biên của judge; Bảng 5; mục S5.5 của phụ lục.

## 3. Mỗi người mở được phần mình phụ trách

| Thành viên | Nội dung | File nên mở |
|---|---|---|
| Trần Xuân Hương | Bài toán, mệnh đề, câu hỏi nghiên cứu | `Paper/tex/formulation.tex`, `Paper/tex/supp_proofs.tex`, `PREREGISTRATION.md` |
| Bùi Thị Hoàng Lan | Ba bài báo gốc, công trình liên quan | `Paper/tex/related.tex`, `Reference/novelty-matrix.md`, `docs/ghi-chu-doc-moon2026.md` |
| Phạm Việt Dũng | Kiến trúc, mã, môi trường | `Code/specmirror/`, `Code/INSTALL.md`, `Code/REPRODUCE.md` |
| Lê Văn Đức | RQ1, định luật hạt, bảng hai cách trình bày | `Paper/tex/exp_conformance_detection.tex`, `emit_format_fa.py`, `emit_grain_dependence.py` |
| Nguyễn Thành Đạt | RQ2, đường biên của judge | `Paper/tex/exp_risk_coverage_trade_off.tex`, `Paper/tex/exp_the_judges_frontier.tex`, `emit_judge_frontier.py` |
| Bùi Mạnh Cường | RQ3, bộ tiêm backdoor | `Paper/tex/exp_regeneration_based_anomaly_detection.tex`, `Code/specmirror/benchmark/shape_check.py` |
| Lê Duy Cương | RQ4, slide, hướng dẫn | `Paper/tex/exp_grounding_expert_attribution.tex`, `Presentation/SpecMirror-HUST-VI.pptx`, `pdf/HuongDan_SpecMirror.pdf` |

## 4. Trình diễn tại chỗ

Chạy từ thư mục `Code/`, không cần mạng và không cần khóa API.

```bash
uv run python -m specmirror.harness.run_rq1 --thin
```

```bash
uv run python -m specmirror.harness.verify_claims --only C01 C05 C22
```

Lệnh đầu chạy công cụ trên vài hàm mẫu bằng mô hình giả lập, chỉ để xem luồng xử lý. Lệnh sau tính lại từ log ba kết quả: định luật hạt (đo được 0,171, định luật cho 0,201), phép so với B3 (hơn ở 14 hàm, kém ở 7 hàm, p = 0,19), và số hàm bị báo nhầm ở hai cách trình bày (B3: 16 rồi 3 trên 41).

Slide 14 có sẵn ảnh kết quả của hai lệnh, chạy lúc 23:58 ngày 23/12/2026. Thông báo của học phần yêu cầu trình diễn công cụ, nên vẫn chuẩn bị để chạy trực tiếp hai lệnh trên khi thầy yêu cầu. Trong kết quả in ra, `b5` là B3 và `b6` là B4 của bài.

## 5. Việc phải xong trước buổi bảo vệ

- [ ] Chép `Code/data/runs/` và `Code/data/labels/` vào máy trình chiếu; chạy thử hai lệnh ở mục 4 khi tắt mạng.
- [ ] Mang một bản gói log và nhãn (file zip và hướng dẫn một trang) cho thầy.
- [x] Kiểm lại bảng nhỏ từ log (Bảng 5): ngày 23/12 nhóm trưởng đã kiểm bảng tính có sẵn công thức và đối chiếu lại một số trường hợp; ngày 24/12 nhóm trưởng báo đã đếm lại, ra đúng bốn số của bài (7 và 4 hàm với SpecMirror, 16 và 3 hàm với B3). Đã ghi vào `AI_USAGE.md`. Bảng tính do trợ lý AI tạo; nếu thầy hỏi thì nói rõ điều này.
- [ ] Mỗi người đọc lại mục của mình ở bảng trên và tập nói mục 1 trong hai phút.
- [x] Năm bạn trình bày slide đọc [ghi chú thuyết trình](../Presentation/ghi-chu-thuyet-trinh.md) và slide phần mình: nhóm trưởng báo ngày 24/12 là đã đọc, đều ổn.
- [ ] Năm bạn trình bày sửa lời cho hợp cách nói của mình, rồi tập và bấm giờ phần của mình.
- [x] Cập nhật câu 4 theo kết quả chạy lại nhân chứng (F6): đã cập nhật tối 23/12.
