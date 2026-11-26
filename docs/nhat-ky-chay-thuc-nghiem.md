# Nhật ký chạy thực nghiệm

## Phần A — Cách tạo bốn tài liệu

### `01-danh-sach-thi-nghiem.md`

Tạo bằng trợ lý AI đóng vai ba người phản biện, trọng tâm phương pháp và thực nghiệm, trên bài trong `paper/tex`. Trợ lý sinh ba bản phản biện có căn cứ; các điểm yếu trả lời được bằng thí nghiệm được chuyển thành work order gồm phần Setup, Task 1–8 (mỗi task có dự đoán ghi trước, lệnh chạy, đầu ra, tiêu chí chấp nhận), bảng ưu tiên và quy tắc báo cáo.

### `02-kiem-toan-ma-va-so-lieu.md`

Tạo bằng ba lượt kiểm toán bằng trợ lý AI: mô hình, lý thuyết, thuật toán, chạy trên bài (`paper/tex`, bảng, hình) và mã tham chiếu (`code/specmirror`). Kết quả là báo cáo trạng thái và kiểm toán kỹ thuật: tóm tắt, dòng thời gian dựng từ lịch sử git, các lỗi T1–T17 có nhãn và witness, cách sửa, và kế hoạch theo tier A–D.

### `03-ke-hoach-chay-lai.md`

Tạo trong phiên 3 ở Phần B, từ prompt:

> Follow bản mới mà check và chạy thêm experiments nếu cần nhé. Plan nằm ở: 01-danh-sach-thi-nghiem.md
>
> Làm trực tiếp trên main, không tách nhánh mới.
> Kiểm tra chi tiết plan, sau đó lên plan chi tiết để làm cho tôi

### `04-ke-hoach-cap-nhat-ket-qua.md`

Tạo từ ba báo cáo kiểm toán `theory-audit.md`, `algorithm-audit.md`, `model-audit.md` (sinh từ ba lượt kiểm toán trên) cùng `03-ke-hoach-chay-lai.md`. Tài liệu chỉ gồm các việc còn mở, viết để trợ lý AI chạy được từ đầu đến cuối: §0 giao thức, sổ kết quả `results/<ID>.json`, các task E0–E9 với các trường cố định (Why, Claim tested, Prediction, Code to write, Commands, Outputs, Acceptance, Fill-in, Report rule) và phần đối soát số liệu.

## Phần B — Các phiên chạy thực nghiệm

### Phiên 1. Kiểm chứng file kiểm toán và áp dụng kế hoạch sửa

**Prompt 1** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> check thử file 02-kiem-toan-ma-va-so-lieu.md xem sơ mấy cái này  có đúng ko.
> Kiểm tra kỹ trước khi cho tôi kết quả

*AI đã làm:* Trợ lý AI tìm file trong repo (cả thư mục mã và thư mục paper, bỏ qua .venv/.git), xem git log nhưng không thấy file kiểm toán trong repo, nên hỏi lại người dùng muốn kiểm chứng file nào, hoặc đề nghị dán nội dung vào để đối chiếu.

**Prompt 2** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> check lại, tôi vừa pull về

*AI đã làm:* Trợ lý AI tìm thấy file kiểm toán (623 dòng), đọc hết rồi đối chiếu từng claim với code, .tex, git history và tính lại số học (Clopper–Pearson, đuôi nhị thức, Shapley). Kết luận: 14/14 phát hiện kỹ thuật kiểm được (T1–T17) đều đúng; chạy lại check_consistency.py được 181/181 OK, PDF 48 trang. Chỉ ra hai lỗi thực tế: thư mục data/runs không hề thiếu (có 41 file) nên lượt kiểm toán đã bỏ qua bước tái tạo số từ log gốc; và một file nguồn được trích ở §2.2 không tồn tại trong repo. Ba chỗ nói quá: T2 chỉ vỡ khi τ ≤ 0.43 trong khi cấu hình là τ = 0.5; 10 định lý Lean chỉ là `by decide` trên số nhỏ; T1 một phần đã được paper thừa nhận.

**Prompt 3** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> Lên plan sửa những cái đúng cho tôi, verify lại 1 lượt nếu cần

*AI đã làm:* Trợ lý AI chạy một quy trình kiểm tra 4 pha: tái tạo mọi bảng từ data/runs (41 file, 24.070 entry cache), xác định phạm vi từng bản sửa, kiểm chứng đối kháng rồi tổng hợp thành kế hoạch 9 tier (983 dòng, 53 ô checklist). Kế hoạch được ghi thành một file trong repo và dựng thành trang HTML. Việc tái tạo số làm lộ ra các điểm mới: γ chỉ nhận {0,1} vì cả 346 clause đều route tới đúng một expert (218/66/62); judge halo 3.3–5.5×; 3/94 clause mã hoá chính lỗi tiêm thành intent; run_rq1_full.py dùng RunConfig() trần nên eps là giá trị placeholder; lift thực là 18,5× thay vì 7,6×. Pass đối kháng bác 36 đề xuất. Tier 1–8 ước tính ~45 giờ, $0 API. Trợ lý cũng đính chính: honest/candid xuất hiện 11 lần, không phải 12.

**Prompt 4** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> Làm cho tôi

*AI đã làm:* Trợ lý AI chạy quy trình vá 16 lỗ hổng của kế hoạch và áp Tier 1 (A1–A4): ghi rõ tên judge DeepSeek-V3, sửa quy sai judge trong tab_arch, xoá B3, trình bày B4 như negative control, dựng pool N=484, sửa cột pred bị cắt số. Kết quả: gate 181 → 203 OK, PDF 50 trang, 0 overfull/undefined, 194 test pass; 17 file thay đổi (+264/−50), chưa commit. Trợ lý tự sửa thêm hai câu sai do Tier 1 đưa vào ('not nested' → 'not disjoint' vì rq3_realistic ⊂ rq3_hybrid; câu 'two experts, not three' trong tab_methods và emitter) và thay check W.pool sums vốn là tautology. Kế hoạch tăng từ 983 lên ~1490 dòng và trang HTML được cập nhật lại. Cuối lượt gặp lỗi mất kết nối API.

**Prompt 5** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> Try again

*AI đã làm:* Trợ lý AI kiểm tra lại trạng thái branch và gate, đọc đặc tả Tier 2 rồi chạy quy trình áp A5: rút claim judge thắng ở F1 cấp clause vì nhãn clause được suy từ một verdict cấp unit. Các ô cấp clause được đánh dấu †, thêm bảng mới tab_clauselabel.tex và nêu số không phụ thuộc nhãn (judge flag 119–126/144 clause của unit lỗi so với 71 của SpecMirror; φ ≥ 0.46). Kết quả: gate 216/216, 53 trang, 0 overfull/undefined, chưa commit. Sau đó trợ lý bắt đầu kiểm cách chia unit của tab_unit_mbpp từ log thì gặp lỗi chia cho 0 trong script, và lượt bị cắt ngang bởi yêu cầu mới trước khi có câu trả lời tổng kết.

### Phiên 2. Kiểm chứng danh sách thí nghiệm và chạy các khối việc sạch (T1, T2, T4, T5, T6)

**Prompt 6** · liên quan `01-danh-sach-thi-nghiem.md`

> KIểm tra 01-danh-sach-thi-nghiem.md xem có những gì?

*AI đã làm:* Trợ lý AI tìm và đọc toàn bộ 01-danh-sach-thi-nghiem.md (17.5 KB), tóm tắt cấu trúc: mục 0 Setup (uv sync, 198 test, check_consistency.py 248 invariant, build PDF 40 trang, cần OPENROUTER_API_KEY), cảnh báo data/ bị git-ignore và đang rỗng, thay đổi regen_majority sang strict majority (sum*2 > k) làm vô hiệu số cũ. Lập bảng 8 task T1–T8 kèm theorem được kiểm, công ước tính và trạng thái; thứ tự ưu tiên T2 → T1 → T3 → … → T8; 7 quy tắc báo cáo (ghi prediction trước, Clopper–Pearson cho zero count, không tune cho khớp…). Lưu ý ba task T1, T3, T4 có falsifier tường minh. Không sửa file nào.

**Prompt 7** · liên quan `01-danh-sach-thi-nghiem.md`

> lên plan thực hiện cho tôi

*AI đã làm:* Trợ lý AI kiểm tra repo thật trước khi lập plan (ls data/runs, git status, đọc config.py, router.py, regeneration.py, run_judge_frontier.py, run_rq3_seeds.py, cache.py) và phát hiện danh sách thí nghiệm lệch repo ở 7 chỗ: data/runs/ có 43 file và cache 24.070 response (98 MB) chứ không rỗng; build_backbone đã có key=; K=4/5 sẽ bị bịa vì chỉ có 3 regenerator; --k là type=int nên chỉ chạy K cuối; T1 crash TypeError ở run_judge_frontier.py:121; measure_eps.py không có CLI; rq4_shapley.jsonl thiếu field slice. Ghi plan 6 phase vào EXECUTION-PLAN.md, chỉ ra T2 ở K≤3 hoàn toàn cache-hit, và đề nghị chốt phương án K=4/5 (khuyên giới hạn K=1,2,3).

**Prompt 8** · liên quan `01-danh-sach-thi-nghiem.md`

> Tạo plan làm những việc không sai lệch cho tôi

*AI đã làm:* Trợ lý AI chạy một lượt kiểm toán cho từng task T3–T8 kèm lượt phản biện; kết quả 0/8 task sạch như mô tả. Xác minh thêm matplotlib không chặn (script hình dùng PEP 723). Viết PLAN-UNBLOCKED-WORK.md gồm 4 khối làm được ngay: A — T6 per-slice Shapley (992 record, đáp án đối chiếu exec +0.296, arch +0.250, reg +1.000; mixture 43/35/22), B — lõi grain sweep T4 chỉ k=2–5 within-unit vì k=8,12 bất khả thi, C — exporter text clause cho T5, D — backup/baseline và bỏ mục §0. Ghi các task không nên động vào (T3, T5, T7, T8) và đính chính: 9/124 = 0.0726 chỉ là cận trên của β_exec, chưa bác bỏ tiên đoán β = 0.

**Prompt 9** · liên quan `01-danh-sach-thi-nghiem.md`

> làm cho tôi

*AI đã làm:* Trợ lý AI làm khối D: backup data/ (119 MB), ghi data/MANIFEST.sha256 23 dòng, baseline 198 test pass, gate OK 253 invariant (không phải 248). Sau đó triển khai song song A, B, C rồi tự chạy lại: A (emit_rq4_shapley.py --per-slice) trúng 14 target, phát hiện φ_reg = −0.250 trên layered và player reg bị confound với structural sub-channel, ghi ra data/runs/tab_shapley_slices.tex; B (gen_grainsweep.py) khớp tab_aggregation tại k̄=4.927, 20/20 điểm nằm ở hoặc dưới đường 1−(1−f)^k; C (export_clause_text.py) khôi phục 144/144 clause, 0 cache miss, 0 call API. Vá thêm 5 điểm robustness (assert → raise, exit 1 khi có điểm trên đường, tách counter misses), chạy lại test và gate đều xanh, gửi hình fig_grainsweep.png.

**Prompt 10** · liên quan `01-danh-sach-thi-nghiem.md`

> Đã xong những cái nào, kết quả như nào.
> Còn những gì cần quyết, ghi cụ thể

*AI đã làm:* Trợ lý AI viết DECISIONS-NEEDED.md và tổng hợp: phần đã xong (khối D, A với bảng Shapley theo slice, B với 20/20 điểm dưới đường dự đoán, C với 144/144 clause) và 14 quyết định D1–D14 cần nhóm chốt, ví dụ D1 định nghĩa clean unit của T3 (β_exec 7/120 = 0.058 hay 9/124 = 0.0726, ảnh hưởng số .045 đã reported), D8 phạm vi Theorem grain(b) (lệch 31.5 điểm tại m=1), D9–D11 chặn T8 (79.95% cạnh CALLS kết thúc ở stub ext:, build_cpg single-module, ε_arch hardcode 0.10). Đề xuất hai việc làm được ngay không cần quyết: sửa bug T1 và chạy T2 ở K≤3 gần như không tốn API.

**Prompt 11** · liên quan `01-danh-sach-thi-nghiem.md`

> Làm tiếp tất cả cho tôi

*AI đã làm:* Trợ lý AI sửa 6 bug nền (map model_key trong run_judge_frontier, resume filter chết, report() crash khi store rỗng, bootstrap_ci trả 3-tuple, regeneration raise khi K vượt số generator, --k thành action="append"). Xác định hai luật majority chỉ khác ở K chẵn nên chỉ bỏ 328 dòng K=2 và chặn _migrate_seed0 tiêm lại K chẵn. Thêm --emit-delta/--redo-delta, tự phát hiện và sửa bug dump lặp δ do chính mình gây ra. K-sweep strict xong 15/15 cell: recall K=1 0.649, K=2 0.691, K=3 0.563 — ngược dự đoán của danh sách, và bác bỏ Eq. regenmiss dạng ⌈K/2⌉ trong method.tex; dạng strict ⌊K/2⌋+1 khớp thứ tự ở cả 5 seed. T1 chạy dở (deepseek: không regime nào admissible), chạy lại với --limit 86 (155 unit cho cả hai model). Viết RESULTS-T1-T2.md; δ đo lại và T1 vẫn đang chạy nền khi phiên dừng.

### Phiên 3. Kiểm tra kế hoạch, lập kế hoạch chạy lại và chạy thực nghiệm

Tài liệu được tạo trong phiên: `03-ke-hoach-chay-lai.md`

**Prompt 12** · liên quan `03-ke-hoach-chay-lai.md`

> Follow bản mới mà check và chạy thêm experiments nếu cần nhé. Plan nằm ở: 01-danh-sach-thi-nghiem.md
>
> Làm trực tiếp trên main, không tách nhánh mới.
> Kiểm tra chi tiết plan, sau đó lên plan chi tiết để làm cho tôi

*AI đã làm:* Trợ lý AI chạy test, gate check_consistency.py và mở một lượt kiểm toán từng claim của 8 task. Kết luận: 0/8 task chạy được đúng như tài liệu; phần lớn T1/T2/T6 đã chạy nhưng code bị mất, cứu lại từ bytecode trong __pycache__ (dựng lại emit_judge_frontier.py, emit_rq4_shapley.py --per-slice, emit_ksweep.py). Chỉ ra 4 bẫy sinh số sai im lặng (generators[:K], --k type=int, _migrate_seed0, emitter ghi đè file viết tay) và vá. Sửa build LaTeX (bibtex dùng sai style; chạy pdflatex→bibtex→pdflatex ×3) → gate xanh 268/268. Sửa 2 bug chặn T1, thêm --workers, chạy xong T1 (9.213 bản ghi, không regime nào có β ≤ 0.0213). Sửa lỗi refutation trong bdd.py kèm test, viết emit_rq1_significance.py và emit_grain_sweep.py (T4). Sửa Eq. (regenmiss) sang đa số tuyệt đối. Viết kế hoạch chi tiết 03-ke-hoach-chay-lai.md với các quyết định D1–D7; 209 test pass, 4 commit.

**Prompt 13** · liên quan `03-ke-hoach-chay-lai.md`

> ok, giữ 56%

*AI đã làm:* Trợ lý AI chuyển tab_sensitivity sang arm free-form (recall 0.649/0.691/0.563, false alarm 0.330/0.451/0.180 cho K=1/2/3) và sửa phần văn xuôi trong experiments.tex (recall không phẳng qua K, false alarm đỉnh ở K=2, K=3 được chọn vì precision 0.76). Đo lại dòng K=2 free-form trong tab_decouple (recall 0.50→0.69, FA 0.15→0.46). Phát hiện dữ liệu K=2 luật cũ quay lại store hai lần; thêm dấu luật (rule) cho từng dòng và để _load loại mọi dòng K chẵn không có dấu. Khởi chạy nền đo lại arm +static K=2 (~4 giờ, có checkpoint). Gate 268/268, 209 test pass, 6 commit.

**Prompt 14** · liên quan `03-ke-hoach-chay-lai.md`

> Còn chờ bạn quyết
>
> D3–D7 trong 03-ke-hoach-chay-lai.md. Đòn bẩy lớn nhất là D4 — luật phân xử cho T5, quyết định kết quả trải từ "judge hơn 0.11 F1" đến "SpecMirror thắng 0.84 vs 0.57". Nó cũng cần hai người gán nhãn (~2 ngày công); 144 clause đã xuất sẵn ở data/labels/, chỉ chờ luật.
>
> Cái này là sao? bạn k tự làm được à

*AI đã làm:* Trợ lý AI thừa nhận đã chép nguyên khung "2 người gán nhãn, ~2 ngày công" mà không đánh giá lại. Viết export_clause_witnesses.py chạy song song code lỗi và lời giải chuẩn để lấy nhân chứng thực thi (input làm code lỗi sai), ví dụ is_prime_bug chỉ sai tại n=1 nên 3/5 mệnh đề thực ra đúng. Viết emit_clause_gt.py in P/R/F1 theo nhãn cũ và nhãn mới cạnh nhau. Khởi chạy 3 lượt gán nhãn độc lập trên 144 mệnh đề (2 lượt luật hẹp, 1 lượt luật rộng), mỗi nhãn phải trích nhân chứng; nói rõ không thể thay hai người gán nhãn độc lập và đề xuất spot-check ~30 mệnh đề nếu cần κ người-với-người.

**Prompt 15** · liên quan `03-ke-hoach-chay-lai.md`

> ok, cứ làm đi xem hướng nào tốt hơn

*AI đã làm:* Trợ lý AI viết merge_clause_labels.py và emit_recall_law.py, chờ 3 lượt gán nhãn xong. Kết quả: 58/144 mệnh đề (40%) bị nhãn cũ gán nhầm là vi phạm. Hai lượt hẹp độc lập đồng thuận 0.972, Cohen's κ = 0.943 (4/144 tranh chấp), ghi rõ không phải κ liên-người. F1: nhãn cũ judge B5 dẫn +0.199; luật rộng judge chỉ dẫn +0.022; luật hẹp SpecMirror dẫn 0.814 vs 0.667. T7: m̄ đo được = 3.35 (không phải 1), dạng per-unit của Theorem 2(b) khớp trong 0.032. Đổi .gitignore thành data/* để version nhãn và nhân chứng. Job +static K=2 đạt 1001/1580. 215 test pass, 9 commit; chưa sửa tab_conform trong bài.

**Prompt 16** · liên quan `03-ke-hoach-chay-lai.md`

> còn những việc gì nữa?

*AI đã làm:* Trợ lý AI kiểm lại và liệt kê việc còn lại theo nhóm: job +static K=2 đang chạy (1178/1580); 9 bảng đã đo nhưng chưa vào bài (tab_frontier, tab_ksweep, tab_shapley_slices, tab_grainsweep, tab_rq1_significance, tab_clause_gt, tab_recall_law…, thuộc D7); 6 lỗi chưa sửa (trọng số router trong bài khác types.py, ngưỡng 0.24 mâu thuẫn tab_prevalence, gate ghim công thức m=1, 4 bảng bị comment mà gate vẫn pass, phạm vi Theorem 1 bị gỡ, LIMITATIONS.md lập luận theo quy định cũ); T8 (CPG fidelity) chưa làm; MANIFEST.sha256 sai 3 checksum. Đề xuất làm theo 4 nhóm, nhóm 1–2 không cần quyết định.

**Prompt 17** · liên quan `03-ke-hoach-chay-lai.md`

> làm lần lượt cho tôi

*AI đã làm:* Trợ lý AI làm cả bốn nhóm. Nhóm 1: sửa experiments.tex/method.tex về trọng số router (thực tế hardcode 0.03/0.07/0.10, vô hại vì mỗi mệnh đề chỉ có một native expert, 346/346), thêm cột P@1% vào tab_prevalence giải thích ngưỡng 0.24, sửa gate bỏ công thức m=1. Nhóm 2: gate bỏ comment LaTeX trước khi kiểm, lộ 4 float ma, thêm C2b đăng ký float đã cắt. Nhóm 3: đưa tab:clausegt, tab:rq1sig, tab:frontier vào bài; kết quả âm T6 vào LIMITATIONS.md. Nhóm 4: viết measure_cpg_fidelity.py và test, vét cạn 5.340 call site: recall 0.993, precision [0.764, 0.981]. Gate 272/272, 222 test pass, 28 trang, 14 commit.

**Prompt 18**

> còn những vấn đề gì

*AI đã làm:* Trợ lý AI phát hiện mục C5 (phạm vi Theorem 1) đã bỏ sót; sửa abstract.tex và method.tex để tuyên bố chỉ áp dụng cho bước check. Thêm invariant E9 vào gate (mất ba phiên bản mới đúng, hai bản đầu rỗng). Regenerate MANIFEST trên 27 store kèm MANIFEST.md. Liệt kê vấn đề còn lại: hai lỗi code (pipeline.py:71 áp regeneration cho mọi mệnh đề; run_rq4_shapley.py:102 gộp hai can thiệp vào player reg), D7, gate chưa kiểm số của ba bảng mới, δ không đồng nhất giữa regenerator, reproduction không tất định (130/260 key tự mâu thuẫn), nguyên nhân lần thứ hai dữ liệu luật cũ quay lại store chưa truy được. Gate 273/273, 222 test pass, 15 commit.

**Prompt 19**

> còn những vấn đề gì

*AI đã làm:* Trợ lý AI tìm ra lỗi do chính mình gây ra: đưa tab:clausegt vào bài nhưng đoạn grain law vẫn dùng f từ nhãn cũ. Đo lại theo nhãn thật: f của B1 0.228→0.359, B5 0.153→0.290, SpecMirror gần như không đổi (0.045→0.046); k* của judge tụt về 1.6–2.0. Sửa experiments.tex: cận trên Theorem 2(a) vẫn đúng, nhưng mức vượt nới ra 34–108% với judge theo nhãn thật; nêu rõ chế độ nhãn. Thêm invariant E10. Kiểm tra không thấy undefined reference, overfull box hay số cũ khác. Danh sách còn lại không đổi. Gate 274/274, 222 test pass, 16 commit.

**Prompt 20** · liên quan `03-ke-hoach-chay-lai.md`

> còn những vấn đề gì, giải quyết hết cho tôi

*AI đã làm:* Trợ lý AI sửa pipeline.py để kênh regeneration có domain() và truyền sigma_R=None ngoài domain; tách player reg/struct và chạy lại Shapley 5-player (32 coalition): φ exec 0.169, arch 0.161, reg 0.161, struct 0.040, v(grand) 0.935; φ_reg trên layered từ −0.250 về 0. Thêm guard A6, A5 đọc φ từ bài, fig_shapley đọc store. Lượng hoá Poisson-binomial (lệch +0.043 ở K=3, thứ tự K=2>K=1>K=3 giữ). Lượt sweep phát hiện bài mô tả gate nhị phân; sửa eq:decide thêm ⊥, tab_gate 3 cột, Algorithm 1, thêm E11. Chạy lại RQ3 free-form: 0/4740 dòng đổi, vì 79/79 clause không test có σ_N = unverifiable. D7 chốt theo nguyên tắc. Gate 317/317, 228 test pass, 23 commit.

**Prompt 21** · liên quan `02-kiem-toan-ma-va-so-lieu.md`

> xong hết chưa

*AI đã làm:* Trợ lý AI trả lời gần xong: cả 8 task và D1–D7 đã chốt, 25/25 phát hiện thuộc nhóm nghiêm trọng nhất (chặn hoàn thiện bài, số sai) từ sweep đã đóng; gate tăng từ 268 lên 320 invariant với 6 content guard đã mutation-test; 228 test pass, 24 commit, không job nào chạy. Chưa xong: ~35 mục cosmetic (cố ý giữ nguyên 02-kiem-toan-ma-va-so-lieu.md và 01-danh-sach-thi-nghiem.md làm bản ghi). Ba việc chờ quyết: tab_eps thiếu dòng E_reg, v(∅)=0.403 không có trong bài, A5 chưa đối chiếu store. Nhắc lại ba lần đã phát biểu sai do suy luận thay vì đo.

**Prompt 22** · liên quan `01-danh-sach-thi-nghiem.md`

> Xong hết các exp phải làm chưa? 
> Tất cả mọi thứ làm đều phải đo chứ k được suy luận

*AI đã làm:* Trợ lý AI viết verify_experiments.py mở store ra đếm và đối chiếu với tiêu chí nghiệm thu trong work order. Kết quả: T1 tối thiểu 291 unit/cell (≥150); T2 15 cell × 316 unit, 5 seed, δ = 0.6201 [0.5708, 0.6690]; T3 β_exec = 7/122; T4 0 điểm vượt cận; T5 144/144 nhân chứng, κ = 0.943; T6 1.984 cell; T7 sai lệch ≤ 0.032, m̄ = 3.35; T8 recall 0.993. 26 PASS, 0 FAIL, 4 mục không kiểm máy được (nêu tên). Bộ kiểm tra bắt được parser T7 crash (đã sửa) và nhãn 1.526 vs 905 (905+621, bài không lệch). Gate 320/320, 228 test pass, 25 commit.

**Prompt 23**

> 3 việc còn lại là gi?
> Giải thích dễ hiểu cho người none tech

*AI đã làm:* Trợ lý AI kiểm lại và giải thích không thuật ngữ ba việc: (1) bảng tỉ lệ sai của hội đồng 4 giám định viên chỉ có 3 dòng, thiếu kênh regeneration — khuyên thêm dòng; (2) con số 94% không có mốc so sánh, mốc đo được là 40.3% khi không có giám định viên, các phần 32/30/30/8 chia khoảng 54 điểm — khuyên thêm cụm "từ 0,40 lên 0,94"; (3) gate chỉ kiểm bài tự nhất quán, không đối chiếu dữ liệu gốc (>100 MB, không kèm repo), đưa ba lựa chọn A/B/C và khuyên B. Không sửa file nào.

**Prompt 24**

> Làm việc 1 + 2
> Việc 3 k cần
> Sau đó Kiểm tra lại tất cả các bảng, các chart,... đê đảm bảo đều là số đo mới

*AI đã làm:* Trợ lý AI sửa harness để đo E_reg trên đúng 346 mệnh đề: ε = 0.86 [0.79–0.93], β = 0.11 [0.06–0.16], im lặng 37%; thêm dòng vào tab_eps kèm giải thích trong caption. Thêm mốc "từ 0,40 lên 0,94" ở ba chỗ. Chạy lại mọi emitter và so byte với bài: 7 bảng khớp; phát hiện emit_rq1_tables ghi đè tab_main/tab_conform gây bảng lồng bảng, 2 lỗi LaTeX và nhãn trùng mà gate vẫn báo xanh; thêm G0 đọc log trình biên dịch (mutation-test đỏ đúng); sửa emitter in AURC hai chữ số. Gate 322/322, 228 test pass, 27 commit; còn 25 bảng/hình giữ tay chưa soi.

**Prompt 25**

> Soi từng cái đảm bảo 100% cho tôi

*AI đã làm:* Trợ lý AI kiểm tab_gate khớp gate.py cả 9 ô, phát hiện guard đầu tiên rỗng (import lỗi rơi vào nhánh bỏ qua) và dựng lại chuỗi kiểm chứng ba mắt xích; gate 334/334. Mở lượt sweep truy từng số trong các bảng/hình giữ tay: thực tế 48 artifact (không phải 25), và 2 emitter hỏng. Sửa tab_unit_mbpp đếm theo tên file thay vì injected == "subtle_bug" (219/373 → 199/393; recall SpecMirror 0.82→0.87, F1 0.75→0.76); viết emit_unit_tables.py; sửa emit_rq1_methods (TypeError) và emit_rq3_decouple (đọc store cũ). Nói thẳng 100% chưa đạt: còn 18 artifact có số cũ/mâu thuẫn, gồm fig_overview thiếu ⊥, ba đại lượng in hai giá trị, tab_cases và tab_related cần xác nhận. 229 test pass, 30 commit.

**Prompt 26**

> build paper và preview lên cho tôi xem

*AI đã làm:* Trợ lý AI build bài bằng trình tự pdflatex → bibtex → pdflatex ×3 (không dùng latexmk), gửi PDF cho người dùng. Build sạch: 0 lỗi LaTeX, 0 tham chiếu chưa giải, 0 nhãn trùng, 0 overfull box, bibliography dùng đúng style, 28 trang, 56 tài liệu tham khảo, gate 334/334. Tóm tắt các bảng mới (so sánh ba chế độ nhãn, kiểm định ghép cặp, biên ε/β của judge) và bảng đã sửa (MBPP+ 199/393, tab_eps thêm E_reg, tab_gate 3 cột). Nhắc lại chưa đạt 100%: fig_overview chưa có ⊥, ba đại lượng in hai giá trị, tab_cases và tab_related cần xác nhận.

**Prompt 27**

> Chỉnh sửa lại bố cục cho hợp lý, tránh khoảng trắng

*AI đã làm:* Trợ lý AI sửa gen_measured_figs.py: chuyển cả 5 legend lên phía trên trục và đổi figsize sang 4.4×2.0 (5.2×2.3 cho waterfall), đo được tỉ lệ 2.0–2.3:1. Đo khoảng trắng bằng pymupdf; phép đo đầu sai vì không tính ảnh, đo lại thì thấy trang 2 có gap 140pt. Nguyên nhân: tham số float chưa từng cấu hình; nới các tham số trong main_specmirror.tex và nạp stfloats. Kết quả: gap lớn nhất 35.8pt (khối tiêu đề), hết gap 66pt, 27 → 26 trang. Build 0 lỗi, 0 tham chiếu hỏng, 0 overfull; gate 334/334, 229 test pass; commit và gửi PDF mới.

### Phiên 4. Kiểm tra tiến độ thí nghiệm

**Prompt 28** · liên quan `01-danh-sach-thi-nghiem.md`

> Kiểm tra 01-danh-sach-thi-nghiem.md => xem thí nghiệm đã chạy xong hết chưa

*AI đã làm:* Trợ lý AI đọc 01-danh-sach-thi-nghiem.md, 02-kiem-toan-ma-va-so-lieu.md, 03-ke-hoach-chay-lai.md, rồi chạy trình kiểm chứng của repo (python -m specmirror.harness.verify_experiments) thay vì tin tài liệu. Kết quả: 8/8 nhiệm vụ xong, 26 PASS, 0 FAIL, 4 mục không kiểm bằng máy được (ví dụ κ=0.943 là hai lượt của cùng một họ model, không phải hai người gán nhãn). Số đo chính: T1 6 ô, không regime nào lọt vùng admissible; T2 15 ô × 316 unit, δ=0.6201; T3 β_exec=7/122; T4 0 điểm vượt cận Thm 2(a); T5 144/144; T8 recall 0.993. Cột Status trong file 01 sai cả 8 dòng, file 03 đã thay thế nó. Gate check_consistency.py xanh 334 invariant, build paper sạch 26 trang. Các lỗi lớn của bản kiểm toán đã đóng; còn mở: MANIFEST.sha256 lệch 1 dòng (measure_stats.jsonl), thiếu mục Threat model, RQ2 thiếu baseline judge biết từ chối, 4 tiểu mục Discussion đang bị comment.

### Phiên 5. Chỉnh sửa hình minh họa Hình 1 và Hình 2

**Prompt 29**

> kiểm tra xem ảnh motivation có vấn đè gì không

*AI đã làm:* Trợ lý AI so ảnh motivation vẽ tay mới mà người dùng gửi với bản fig_teaser.png trong repo, caption trong fig_teaser.tex và đoạn case study backdoor trong experiments.tex. Trợ lý chỉ ra các lỗi nội dung: điều kiện code dùng phép gán `=` thay vì `==`; panel 2 có ô token hiển thị nên mất ý "hidden" và không thể hiện "no password"; thiếu dòng "No original prompt or specification"; panel 1 vừa có icon ❌ vừa có ✓. Lỗi trình bày gồm chữ hoa không nhất quán, một vết đỏ lạc do AI tạo ảnh, icon Model C khác phong cách, chữ sát viền và font thiếu trang trọng. Trợ lý cũng lưu ý hình mô tả cơ chế phát hiện là replay input, còn text nói không bản tái tạo nào sinh lại nhánh sentinel, và cách gọi "model families" với "models" chưa thống nhất.

**Prompt 30**

> No original prompt or specification thêm vào đâu

*AI đã làm:* Trợ lý AI đề xuất đặt dòng "No original prompt or specification" ở panel 3, ngay trên ô "Inferred task: password-based login", vì ghi chú này giải thích lý do SpecMirror phải suy ra task. Phương án thay thế là đặt dòng này làm phụ đề dưới tiêu đề chính, nhưng như vậy ghi chú bị tách khỏi bước suy ra task. Vì panel 3 đã chật, trợ lý gợi ý rút gọn dòng "Reimplement with independent models" và soạn sẵn một prompt tiếng Anh để sửa ảnh theo phương án thứ nhất, giữ nguyên các phần còn lại.

**Prompt 31**

> như này thôi được không

*AI đã làm:* Trợ lý AI xác nhận bản mới tốt hơn: đã dùng `==`, cả hai dòng ở panel 1 đều có ✓ xanh, icon ba model cùng phong cách, và việc bỏ dòng "No original prompt" chấp nhận được vì caption đã nói ý này. Trợ lý chỉ ra các lỗi còn lại: dấu `;` sau `if` khiến thân lệnh rỗng; panel 2 chỉ có một ô trống nên không thể hiện được "no password"; nhãn "Replay input" đặt sai trên mũi tên sinh code của Model B; vết đỏ lạc vẫn còn; panel 3 vẫn sát viền. Trợ lý soạn một prompt gộp để sửa cả năm lỗi.

**Prompt 32**

> Tôi đã download ảnh về specmirror.png ở download
> Ngoài ra có cả bản pdf 
> Thay vào paper và thêm cả 2 ảnh vào

*AI đã làm:* Trợ lý AI kiểm tra specmirror.png và specmirror.pdf, xác nhận bản PDF có chữ dạng vector. Trợ lý đưa cả hai vào repo dưới tên fig_teaser.png và fig_teaser.pdf, cập nhật fig_teaser.tex để dùng bản PDF, chuyển PNG cũ cùng các file prompt vẽ hình của nó vào figures/archive. Paper build được, Hình 1 hiển thị đủ chiều rộng ở trang 2, và check_consistency.py báo đạt toàn bộ invariant. Trợ lý lưu ý câu case study trong experiments.tex vẫn chưa khớp với cách hình mô tả việc replay input.

**Prompt 33**

> check xem ảnh fig2 này thay vào paper được không

*AI đã làm:* Trợ lý AI so ảnh Hình 2 với method.tex và caption trong fig_overview.tex, rồi kết luận có thể thay vào paper. Các phần khớp gồm ba native expert của C2, quy tắc weighted quorum, định nghĩa strict majority của C3, năm outcome trong bảng gate và đường gạch đứt "if supplied" của C6. Các điểm cần sửa: lỗi chính tả "Re-runable"; ô Anomaly ghi "none reproduce" mạnh hơn định nghĩa; cụm "(only input)" mâu thuẫn với C6; chữ sát viền ở nhiều khung. Hai gợi ý không bắt buộc là sửa nhãn ô Abstain và thống nhất cách gọi "model families".

**Prompt 34**

> K model families nên sửa thành gì

*AI đã làm:* Trợ lý AI tìm trong các file tex cách bài gọi các model dùng để tái tạo, rồi đề xuất đổi thành "K independent models" hoặc "K = 3 independent models". Lý do: abstract, intro, method.tex và exp_setup.tex đều dùng "independent models"; exp_setup.tex gọi ba model Llama, Qwen và Ministral là các "lineages" khác nhau; phần threats to validity cũng thừa nhận chúng dùng chung dữ liệu pretraining, nên chữ "families" ngầm hứa mức độc lập cao hơn thực tế.

**Prompt 35**

> thay fig_overview.pdf vào paper cho tôi

*AI đã làm:* Trợ lý AI sửa fig_overview.tex để dùng bản PDF và giữ fig_overview.png làm bản raster; các bản overview cũ được chuyển vào figures/archive. Trợ lý đổi "model families" thành "independent models" trong caption Hình 2 và trong method.tex. Paper build thành công, Hình 2 hiển thị đúng ở trang 4, và check_consistency.py báo đạt toàn bộ invariant.

### Phiên 6. Kiểm tra và thực thi kế hoạch cập nhật kết quả thí nghiệm

**Prompt 36** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> check 04-ke-hoach-cap-nhat-ket-qua.md, sau đó lên plan update lại experiment results

*AI đã làm:* Trợ lý AI đọc 04-ke-hoach-cap-nhat-ket-qua.md, khảo sát repo và chạy song song hai lượt kiểm toán (phía mã/store và phía paper). Phát hiện chính: kế hoạch cho rằng data/runs/ rỗng, nhưng thực tế có 74 mục, gồm đủ 27 store, và `shasum -c MANIFEST.sha256` cho 27/27 OK; cache LLM còn nguyên (154 MB, 38.239 mục). Vì vậy E0 không cần chạy lại toàn bộ có trả phí, chỉ cần phát lại emitter và so sánh. Trợ lý cũng ghi nhận verify_experiments.py là công cụ dùng lại được, rồi đặt câu hỏi cho người dùng về cách làm E0 (đề xuất xác minh bằng replay, 0 chi phí API). Lượt bị người dùng ngắt trước khi chốt plan.

**Prompt 37** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> LÀm toàn bộ plan này cho tôi

*AI đã làm:* Trợ lý AI thực thi kế hoạch theo thứ tự. Baseline: 232 test pass, paper 15/7 trang, gate 391/391. E0: snapshot store sang data/runs_prefix/, phát lại 16 emitter, mọi con số tái tạo đúng (Δ=0), các diff chỉ là caption nên được khôi phục. E3: viết emit_rq2_clause_labels.py cùng test; risk RQ2 0.207 → 0.039/0.081. E2: gắn nhãn luật vote, sửa lỗi crash trong run_measure_stats, dọn bản sao xung đột đồng bộ trong .venv, phát hiện sandbox thiếu pytest làm mọi lần regeneration bị abstain, rồi chạy song song 5 seed. E9a/b/c/e: sửa caption MBPP+ (149+50), ghi rõ corpus frontier, giải thích lệch 1/69. E5 bị bác bỏ (0/570 clause chứa implant), E8 đo xong, E7 bị chặn. Có 5 commit; E1, E2, E4 còn đang chạy.

**Prompt 38** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> còn những việc gì

*AI đã làm:* Trợ lý AI kiểm tra lại trạng thái trước khi trả lời và phát hiện hai vấn đề làm so sánh E1/E2 mất hiệu lực. Vấn đề thứ nhất: hàng tab_eps đã in được đo ở `--limit 40` (69 unit), còn lần đo lại dùng 164 nên store cũ chỉ là tập con. Trợ lý bắt đầu sửa emitter để chỉ so trên các clause chung. Phiên bị gián đoạn trước khi có câu trả lời tổng kết, và các job nền dừng theo.

**Prompt 39** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> còn những việc gì

*AI đã làm:* Trợ lý AI khởi động lại các job nền (dữ liệu có checkpoint nên không mất gì). Liệt kê việc còn lại: E2 ở 3.252/4.740 dòng; E1 đang chạy; E4 đã sinh xong 1.968 lời giải với 450 vi phạm thật; E6 chưa chạy; nhánh +static của E2 chưa chạy; còn phải ghi E1/E2/E4/E8.json và đóng E9d. Kết quả trên 346 clause chung của tab_eps: ε_reg giữ 0.862, β_reg 0.105 → 0.090, silent 0.370 → 0.376. Trợ lý cảnh báo E1 cũng cần tập unit chung vì ba corpus có số unit khác nhau.

**Prompt 40** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> chạyy xong hết chưa

*AI đã làm:* Trợ lý AI đính chính kết luận trước đó về E1. Trên 69 unit chung, F1 của SpecMirror là original 0.833, reparsed 0.877, nodoc 0.724, nhưng không đảo chiều nào có khoảng bootstrap loại trừ 0. Riêng việc định dạng lại mã đã nâng judge tốt nhất từ 0.761 lên 0.931. Trợ lý dừng lại và không sửa paper (claim_affected), viết bản nháp đề xuất. E4 về: tương phản cùng họ là +0.180 dưới explain và −0.032 dưới oneword. Trợ lý chạy lại để thu hồi các lời giải lỗi của llama.

**Prompt 41** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> chạy tiếp đi

*AI đã làm:* Trợ lý AI hoàn tất thêm phần lớn nhiệm vụ: 8/10 đã ghi nhận. E2 chỉ thay đổi rất nhỏ ở K=3 (recall −0.001, FA −0.008); E4 cho tương phản +0.144 dưới explain với cả 3 generator; E8 xác nhận; E9 a–e đóng; E1, E5 bị bác bỏ (claim_affected). Sửa paper ở mức tối thiểu: tab_eps β_reg .11→.09, silent 37%→38%, thêm mục sec:supp-rulefix cùng tab_rulefix vào supplement. Gate 393/393, 12.687 từ. Trợ lý ghi Round 5 vào sổ vòng sửa, tạo các commit tương ứng, còn E6 đang đo.

**Prompt 42** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> xong hết chưa?

*AI đã làm:* Trợ lý AI báo E6 đã xong: F1 của SpecMirror qua 5 seed tái dựng ở nhiệt độ 0.2 là 0.872 ± 0.011, và trợ lý mô tả các khoảng cách đã in là rộng 9.6–19.7 sd. Kiểm định cặp theo từng seed thì mong manh: chỉ 1/5 seed tái tạo được kết quả 'ba baseline'. Trợ lý phát hiện danh sách lệnh E0 trong kế hoạch ghi `--limit 164`, trong khi store RQ1 đã báo cáo dùng `--limit 40` (69 unit). Còn hai store chạy nền là rq3_nostatic và rq4_shapley. Có commit E6.

**Prompt 43** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> chạy xong 2 cái còn lại rồi re-emit table đi

*AI đã làm:* Trợ lý AI ghi lại các giá trị đã in để đối chiếu (tab:channels: behavioural .53/.50/.11/.19; tab:rq4: +0.169/+0.161/+0.161/+0.040). Trợ lý nêu quy trình re-emit an toàn: lấy số từ stdout, dùng git diff, rồi git checkout bỏ phần emitter ghi đè lên các stub đã bị thay thế, tránh trùng \label. Nếu số đổi thì sửa tay float thật, sau đó build và chạy gate. Trợ lý đặt bộ theo dõi nền và chờ hai store xong.

**Prompt 44** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> chạy xong chưa, còn những gì thì làm nốt đi

*AI đã làm:* Trợ lý AI đưa E6 vào supplement thành mục sec:supp-reconseeds (vì kết quả là xác nhận) và cố ý không áp câu Fill-in vào exp_setup để tránh hiểu nhầm. Kết quả: 261 test pass, paper 15/7 trang, 12.686 từ, gate 393/393. Hai store vẫn đang chạy (rq3_nostatic 643/948, rq4_shapley 1.523/1.984). Trợ lý ghi chú 3 lỗi FAIL của T6 trong verify_experiments chỉ do store đang dở. Các bước còn lại được liệt kê: re-emit, so sánh, sửa float, ký lại MANIFEST, rồi commit.

**Prompt 45** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> làm nốt đi

*AI đã làm:* Trợ lý AI phát hiện các dòng K=2 trong store rq3_nostatic cũ không có nhãn luật (thuộc luật trước strict-majority). Trợ lý khôi phục hai store nhánh +static, cập nhật tab_sensitivity theo số K-sweep mới (thứ tự K=2 0.667 > K=1 0.634 > K=3 0.562 vẫn giữ) cùng khoảng δ̂ mới, và ghi rõ luật vote cho tab_decouple, rồi commit. Khi tiến độ chững lại, trợ lý chẩn đoán được rằng một thí nghiệm khác của người dùng (repair-r2, 6 job) đang chiếm khoảng 6/10 lõi. Trợ lý không tự tắt job đó mà hỏi người dùng, đồng thời giải thích việc iCloud đồng bộ .venv và cache. Sau đó repair-r2 chạy lại, nên trợ lý đưa ra hai lựa chọn để người dùng quyết.

**Prompt 46** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> chạy tiếp đi, tôi dừng rồi

*AI đã làm:* Trợ lý AI xác nhận job kia đã dừng (0 tiến trình) và tiến độ tăng trở lại: rq4_shapley đạt 1.802/1.984 (91%), rq3_nostatic đạt 790/948 (83%). Trợ lý đặt bộ theo dõi và chuẩn bị sẵn script re-emit gồm ba bước an toàn: lấy số từ stdout, git diff, rồi git checkout bỏ phần ghi đè stub. Trợ lý dự đoán tab_channels gần như chắc chắn không đổi, còn tab_rq4 là ẩn số thật.

**Prompt 47** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> xong thì re-emit và commit luôn đi

*AI đã làm:* Trợ lý AI chuẩn bị ba script: reemit_compare.sh; resign_manifest.sh, giữ lại attestation cũ rồi ký lại đúng các runs/*.jsonl thô; và bước build, gate, verify_experiments rồi commit. Trợ lý liệt kê 9 store mới sẽ được thêm vào manifest (27 → 36): nodoc và reparsed của E1, 5 seed của E6, ma trận E4, và overlap_routing của E8. Lúc đó hai store còn khoảng 117 dòng mỗi cái, nên trợ lý chờ để chạy tiếp.

**Prompt 48** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> xong chưa

*AI đã làm:* Cả hai store đã xong (948/948 và 1.984/1.984). rq4_shapley tái tạo đúng y nguyên (+0.169/32%, +0.161/30%, +0.161/30%, +0.040/8%), nên tab_rq4 không cần sửa. rq3_nostatic chỉ làm đổi một con số: FA hành vi 0.19 → 0.184. Trợ lý AI vì vậy sửa float thật 0.19→0.18, sửa tỉ lệ 15×→14× trong bài, và chỉnh câu ở supplement cho khớp. Sau đó ký lại manifest 36/36; verify_experiments cho 26 PASS, 0 FAIL. Trợ lý cập nhật E2.json và commit; cây làm việc sạch. Việc còn chờ người dùng là các quyết định framing cho E1/E5.

**Prompt 49** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> * Record the K-sweep numbers in a results file. §5.8 and Tab. 11 now print δ̂ = 0.662 [0.613, 0.710], lineage rates 0.611–0.722 and the K=3 prediction 0.734 → 0.769. Those come from `data/runs/tab_ksweep.tex`, not from `results/*.json`, which breaks rule §0.4. Add them to `E2.json` under `measured.ksweep_after`.
> * `E1_proposed.tex` was never committed, although `E1.json` and `RESULTS.md` refer to it. The team has decided the framing (D5), so it is no longer needed. Remove the reference.
> * E0's command list says `--limit 164`, but the reported RQ1 store uses `--limit 40` (69 units). Fix the plan's E0 commands so a fresh run reproduces the reported store.
> * E6's "9.6–19.7 sd" statistic is not used. It divided temperature-0 gaps by SpecMirror's seed s.d. alone; the paper compares seed means instead (SpecMirror 0.872 vs judges 0.739–0.786).
> * Per-seed unit false alarms are not recorded (only mean ± s.d.). The paper therefore says "fewer false alarms" on the means only. Add the per-seed values to `E6.json` if a per-seed claim is ever wanted.
>
>
>
> Kiểm tra xem các review sau có đúng hay không

*AI đã làm:* Trợ lý AI kiểm chứng từng điểm và kết luận cả 5 điểm đều đúng, rồi sửa. Ghi các số K-sweep vào E2.json và bỏ tham chiếu treo tới E1_proposed.tex. Sửa lệnh E0 trong 04-ke-hoach-cap-nhat-ket-qua.md, phát hiện thêm rằng run_rq2_riskcov và run_measure_stats cũng dùng `--limit 40` (tổng 3 lệnh sai). Thống kê '9.6–19.7 sd' bị xác định là sai phương pháp: dùng sd gộp thì chỉ còn 3.3–5.8 sd. Ghi FA theo từng seed vào E6.json. Trợ lý tự đính chính: ban đầu kết luận sai về D5 vì đọc trạng thái cũ, trong khi nhóm đã commit việc reframe RQ1 trong lúc trợ lý đang kiểm tra. Kết quả: gate 395/395, đã commit.

**Prompt 50** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> kiểm tra lại một lần nữa feedback xem ok chưa, check lại đảm bảo tất cả các chỗ cần uodate số liệu đều đungs

*AI đã làm:* Trợ lý AI tính lại từ store và xác nhận các chỗ đã sửa đều khớp: tab_eps 3/3, tab_sensitivity 9/9 ô, tab_rq3pair 4/4, tab_rq4 5/5, và mục sec:supp-nodoc đúng 8 số cùng 2 khẳng định. Trợ lý liệt kê mọi con số bài in để tra ngược và tìm thêm 2 lỗ hổng §0.4. Thứ nhất, caption tab_rq4 in v(∅)=0.40 và v(grand)=0.94 nhưng chưa ghi ở đâu cả. Thứ hai, số in đã làm tròn nên trợ lý thêm khoá as_printed_in_the_paper. Kết quả: 103 giá trị in, 0 giá trị không truy được nguồn; gate 395/395; đã commit.

### Phiên 7. Kiểm tra tiến độ kế hoạch cập nhật kết quả

**Prompt 51** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> Kiểm tra xem  04-ke-hoach-cap-nhat-ket-qua.md đã xong hết chưa

*AI đã làm:* Trợ lý AI chỉ đọc: xem git log, đọc toàn bộ 04-ke-hoach-cap-nhat-ket-qua.md (271 dòng), results/RESULTS.md, các file E*.json và các store trong data/runs. Kết luận: chưa xong. E0, E3, E5, E7 (optional, chỉ có bản nháp E7_proposed.tex), E8 đã xong; E9 xong 4/5 (E9d chờ store của E2). E1 mới chạy HumanEval+ nodoc và một control reparsed, chưa chạy mbpp_plus_nodoc và run_rq3_hybrid nodoc, E1.json chưa commit; lợi thế của SpecMirror mất ý nghĩa thống kê. E2 đã có rule_delta.json và tab_rulefix.tex (β_reg 0.105 → 0.090) nhưng chưa có E2.json. E4 đã có corpus 3 × 656 bản sinh và ma trận ε/β 3×3 nhưng chưa có E4.json. E6 chưa chạy. RESULTS.md còn thiếu nhiều task, rounds.md chưa có dòng nào. Đề xuất làm tiếp E2 trước.

**Prompt 52** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> check lại xem giờ thfi đếm đâu roi

*AI đã làm:* Trợ lý AI kiểm tra lại git log, RESULTS.md, data/runs và tiến trình đang chạy (ps aux). Có các commit mới cho E1, E4, E2/E9d, E6 analysis và Round 5. 9/10 task đã có file kết quả. E9 xong cả 5 mục (gate_outcomes.json). E4 confirmed: 1.968 bản sinh, 450 vi phạm thật, contrast có ý nghĩa ở regime explain, không ở one-word. E1 đã ghi kết quả (refuted, claim_affected) nhưng MBPP+ nodoc và RQ3 nodoc vẫn chưa chạy. E2 partial: chờ store rq3_nostatic và rq4_shapley đang chạy nền; tab_rulefix đã vào supp_results.tex. E6 đang chạy 5 seed, mới khoảng 10–11/69 unit mỗi seed, e6_seeds.json ở trạng thái NOT REPORTABLE. Đề xuất theo dõi tiến trình rồi viết E6.json và cập nhật E2.

**Prompt 53** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> check lại xem giờ mức độ hoàn thiện paper đến đâu rồi

*AI đã làm:* Trợ lý AI chạy build.sh, count_words.py và check_consistency.py trong thư mục paper, quét TODO/??/<measured>. Kết quả: bài chính 15 trang, supplement 7 trang, không lỗi, không ref/cite undefined; 12.686/15.000 từ; gate 393/393 invariant OK; không còn chỗ treo. 10/10 task đã có file kết quả; E6 xong (dao động giữa seed khoảng 0.011, khoảng cách RQ1 rộng 9.6–19.7 sd, không cần sửa RQ1). E2 vẫn partial vì run_rq3_scale và run_rq4_shapley còn chạy. Liệt kê các quyết định còn chờ nhóm: E1 (D5, chạm claim chính), E5 (viết lại câu δ̂ = 0.620), E3, E4, E6 có bản nháp *_proposed.tex, và D4.

**Prompt 54** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> check lại xem giờ mức độ hoàn thiện đến đâu rồi

*AI đã làm:* Trợ lý AI kiểm tra git log, tiến trình nền, RESULTS.md, chạy lại build, đếm từ và gate. Hai run nền đã xong, không còn tiến trình. E2 đã đóng (commit "Close E2"): rq4_shapley tái lập chính xác cả 4 giá trị φ, recall ở K=3 không đổi (0.563), chỉ đổi 2 số trong paper: false alarm sạch kênh behavioural 0.19 → 0.18 và claim "15× lower false alarm" thành 14×; manifest ký lại, 36/36 store OK. Verdict E2 vẫn ghi partial vì dự đoán chỉ đúng một phần. E6 đã vào supplement, tab_sensitivity và tab_decouple cập nhật theo rule mới. Build sạch, 12.686/15.000 từ, gate 393/393 OK. Phần còn lại là quyết định của nhóm (E1, E5, các bản nháp, D4).

**Prompt 55** · liên quan `04-ke-hoach-cap-nhat-ket-qua.md`

> tôi chỉ cần biết plan đã chạy xong chưa thôi

*AI đã làm:* Trợ lý AI trả lời ngắn, không chạy thêm lệnh: gần như xong. Tất cả task bắt buộc trong kế hoạch đã chạy và có file kết quả. Chỉ còn hai chỗ chưa chạy: E1 chưa chạy MBPP+ nodoc và RQ3 nodoc, vì task dừng sau phần HumanEval+ theo report rule khi kết quả làm thay đổi claim và phải chờ nhóm quyết định; E7 chưa chạy vì là task optional và bị chặn do configs/models.yaml không ghi ngày cut-off của model nào.
