# Bằng chứng: từ khẳng định đến dữ liệu

Mỗi khẳng định chính của bài báo được nối với bảng hoặc hình, log nguồn, script và trạng thái kiểm chứng. Lệnh kiểm tất cả, chạy từ `Code/`:

```bash
uv run python -m specmirror.harness.verify_claims --hashes
```

**Tình trạng dữ liệu:** vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy. [`SHA256SUMS`](SHA256SUMS) ghi mã băm của từng file, tính ngày 19/12/2026, để đối chiếu với bản nhận được. Không có log thì chỉ C17 và C20 chạy được.

**Trạng thái:** ✅ tính lại từ log, khớp · 🔶 khớp nhưng có giới hạn cần đọc kèm · ⚪ lý thuyết hoặc mô hình, không phải phép đo · ❌ không tính lại được.

## Bảng truy xuất

Đường dẫn log tính từ `Code/data/`; tên script là mô-đun trong `specmirror.harness`.

| Mã | Khẳng định | Bảng, hình | Log nguồn | Script sinh bảng | Trạng thái |
|---|---|---|---|---|---|
| C01 | Báo nhầm mức hàm đo được không vượt giá trị định luật hạt dự đoán, HumanEval+ (cả 5 phương pháp; khoảng tin cậy 95% của số đo chứa giá trị dự đoán ở 4 trên 5) | Hình 3; bảng không đồng nhất (phụ lục) | `runs/rq1_full` | `emit_grain_dependence` | ✅ số đo trên mã giữ định dạng gốc; ở mã in lại xem C22 |
| C02 | Như trên, MBPP+, dù giả thiết tỷ lệ chung bị bác bỏ với judge (khoảng tin cậy của bốn judge nằm hẳn dưới giá trị dự đoán) | Bảng không đồng nhất (phụ lục) | `runs/rq1_full_mbpp_plus` | `emit_grain_dependence` | 🔶 phân tích thăm dò |
| C03 | F1 và báo nhầm mức hàm, HumanEval+ | Bảng 4 | `runs/rq1_full` | tổng hợp tay từ log | 🔶 chỉ với mã giữ nguyên định dạng gốc; báo nhầm 0,39–0,66 của judge không còn đúng khi in lại mã (C22) |
| C04 | Như trên, MBPP+ | `tab_unit_mbpp` | `runs/rq1_full_mbpp_plus` | `emit_unit_tables` | 🔶 chưa thử in lại mã |
| C05 | Chênh lệch với B3 **không** có ý nghĩa (14–7, p = 0,19) | `tab_rq1sig` | `runs/rq1_full` | `emit_rq1_significance` | ✅ |
| C06 | 5 lần tái dựng: F1 hơn 11–18%, báo nhầm ít hơn 1,4–2,8 lần | Mục 5.2 | `runs/rq1_full_t0.2_s*` | `emit_e6_seeds` | 🔶 62 hàm thuộc mẫu đã báo cáo; cả 5 lần đều chấm mã giữ định dạng gốc |
| C06b | Như trên, trên cả 81 hàm chung: 7–15%, 1,3–2,8 lần | Phụ lục | `runs/rq1_full_t0.2_s*` | `verify_claims` | ✅ |
| C07 | In lại mã: B3 0,931, SpecMirror 0,877 | Mục 5.2 | `runs/rq1_full_*_reparsed`, `_nodoc` | `emit_e1_nodoc` | ✅ bất lợi |
| C07b | Như trên, trên cả 168 hàm: 0,925 và 0,872, p = 0,077; SpecMirror chỉ còn hơn B1 có ý nghĩa (p = 0,045 sau hiệu chỉnh) | Phụ lục | như trên | `verify_claims` | ✅ bất lợi |
| C08 | Kiểm tra đồ thị chính xác, judge còn 0,67 ở 120 hàm | Hình 4 | `runs/rq1_arch` | `emit_rq1_arch` | ✅ đồ thị tổng hợp |
| C09 | Ba kho thật: 1,00 so với 0,58–0,72 | Mục 5.2 | `runs/rq1_realarch` | `run_rq1_realarch` | 🔶 vi phạm do tiêm |
| C10 | Nhãn từng mệnh đề đảo chiều so sánh | Bảng 3 | `runs/rq1_full`, `labels/clause_gt*` | `emit_clause_gt` | 🔶 nhãn có AI hỗ trợ, chưa có người kiểm; nhân chứng đã chạy lại bằng máy (C23) |
| C11 | Không cấu hình judge nào đạt ngân sách (gần nhất vượt 6,2 lần; ngân sách 0,0202 tính theo số mệnh đề mỗi hàm của chính tập đo, là 5,2) | Bảng 6 | `runs/judge_frontier` | `emit_judge_frontier` | 🔶 đo trên mã sạch giữ định dạng gốc; chưa đo ở mã in lại |
| C12 | Kênh hành vi: recall 0,56, báo nhầm 0,17 | Mục 5.5 | `runs/rq3_seeds_nostatic` | `emit_ksweep` | ✅ |
| C13 | Kênh cấu trúc theo họ cửa sau | Hình S1 (phụ lục) | `runs/rq3_structural` | `emit_rq3_channels` | 🔶 chữ ký trùng với họ được tiêm |
| C14 | Ngoài chữ ký: kênh cấu trúc 0/64, LLM 60/64 | `tab_heldout` | `runs/rq3_heldout` | `run_rq3_heldout` | ✅ bất lợi |
| C15 | Chú thích đánh lừa: LLM còn 0,75, kênh cấu trúc 0,89 | Mục 5.5 | `runs/rq3_deceptive` | `run_rq3_deceptive` | 🔶 một kiểu tấn công |
| C16 | Hội đồng hai tầng, 362 + 122 hàm | `tab_prevalence` | `runs/rq3_hybrid` | `run_rq3_hybrid` | ✅ |
| C17 | Truy vấn tĩnh ngang hoặc hơn kênh cấu trúc | `tab_staticquery` | `benchmark/v0.1` (có trong repo) | `run_rq3_staticquery` | ✅ bất lợi |
| C18 | RQ2: rủi ro giảm 13–18% (nhãn hàm), 39–57% (nhãn mệnh đề) | Mục 5.3 | `runs/rq2_riskcov`, `labels/*` | `emit_rq2_clause_labels` | 🔶 phần 39–57% dựa trên nhãn AI |
| C19 | RQ4: mỗi lát cắt lỗi do một chuyên gia quyết định | Bảng 7 | `runs/rq4_shapley` | `emit_rq4_ablation` | 🔶 lát cắt do nhóm thiết kế |
| C20 | Một quy tắc AST tìm được mọi họ cửa sau (0,91–0,95) | Mục 6 | `benchmark/` (có trong repo) | `benchmark.shape_check` | ✅ bất lợi |
| C21 | Judge cùng họ chấp nhận nhầm lỗi của họ mình nhiều hơn | `tab_genjudge` | `runs/generator_judge_matrix` | `emit_generator_judge_matrix` | 🔶 thăm dò; khoảng tin cậy chứa 0 |
| C22 | Báo nhầm mức hàm ở hai định dạng, cùng 69 hàm (41 hàm đúng). Mã gốc: SpecMirror 7, B1 27, B2 25, B3 16, B4 22. In lại: 4, 13, 12, 3, 13. Số lỗi tìm được không đổi | Bảng 5; bảng đầy đủ ở phụ lục S5.5 | `runs/rq1_full`, `runs/rq1_full_humaneval_plus_reparsed` | `emit_format_fa` | ✅ bất lợi; chưa tách được judge nhạy định dạng hay tập mệnh đề đổi (4,93 còn 3,68 mệnh đề mỗi hàm) |
| C22b | Như trên, trên cả 168 hàm in lại (97 hàm đúng): SpecMirror 13, B1 33, B2 30, B3 8, B4 29 | Phụ lục S5.5 | như trên | `emit_format_fa` | ✅ bất lợi |
| C23 | Chạy lại bằng máy nhân chứng của các nhãn "violated", không gọi mô hình. 159/159 nhân chứng ghi sẵn của 28 hàm lỗi cho lại đúng kết quả trên cả mã lỗi và lời giải chuẩn. Luật hẹp, 87 nhãn: 79 xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy. Luật rộng, 112 nhãn: 97, 0 và 15 | Mục 5.2; phụ lục S5.1 | `labels/clause_gt*`, `labels/clause_witnesses`; lời giải chuẩn lấy từ `benchmark/v0.1` (có trong repo) | `verify_witnesses` | 🔶 chỉ kiểm phần chạy: đầu vào mà ghi chú của nhãn nêu là có thật, và hai chương trình cho kết quả lệch nhau đúng như ghi chú. Không kiểm việc chỗ lệch có thuộc mệnh đề hay không. 8 và 15 nhãn còn lại không nêu đầu vào ở dạng máy trích được chắc chắn. Chưa có người gán nhãn độc lập |
| T1 | Mệnh đề 1–3, định luật hạt và ngân sách | Phụ lục S2 | chứng minh | `tests/test_grain_dependence.py` (phản ví dụ) | ⚪ giả thiết liệt kê ở Bảng S2 |
| T2 | Mệnh đề 4, thế lưỡng nan của judge | Phụ lục S2 | chứng minh | | ⚪ chỉ đúng trong mô hình một điểm số |
| X1 | So sánh hai luật biểu quyết, cột *vote* | `tab_rulefix` | log `runs_vote` không còn | `emit_rule_delta` | ❌ chỉ còn bản tóm tắt; không dùng cho kết luận nào |
| X2 | Precision ở tỷ lệ 1% | Mục 6, phụ lục | ngoại suy bằng công thức Bayes | | ⚪ không phải kết quả đo |

## Thiết kế thống kê

| Mục | Nội dung |
|---|---|
| Đơn vị độc lập | Hàm (RQ1, RQ3), không phải mệnh đề. Đơn vị sạch và đơn vị lỗi của cùng một bài vẫn liên quan với nhau |
| Cỡ mẫu | RQ1: 69 hàm (28 lỗi, 41 sạch), 346 mệnh đề; MBPP+: 592 hàm (199 lỗi, 393 sạch); RQ3: 158 cặp; hội đồng: 484 hàm |
| Phát triển, hiệu chỉnh, kiểm tra | **Không tách tập riêng.** Trọng số chuyên gia đo trên chính kho này; trong đánh giá chính mỗi mệnh đề chỉ có một chuyên gia quyết định nên trọng số không đổi kết quả. MBPP+ chạy không chỉnh lại gì, đóng vai trò lặp lại |
| Nhãn | Mức hàm: kết quả test ẩn, độc lập với công cụ. Mức mệnh đề: suy từ mức hàm, hoặc do AI gán kèm nhân chứng chạy được; nhân chứng của nhãn "violated" đã chạy lại bằng máy (C23); chưa có người gán độc lập |
| Trường hợp thiếu | 7/69 hàm không tái dựng được ở ít nhất một trong 5 lần nên bị loại khỏi C06; RQ3 thiếu 6 bài do trùng tên hàm; một lần chạy RQ3 dừng sau bài 125 |
| Khoảng tin cậy | Bootstrap 95%, 10.000 lần lấy mẫu; khoảng Clopper–Pearson cho tỷ lệ gần 0 |
| Kiểm định | McNemar chính xác hai phía, hiệu chỉnh Holm trên bốn judge; hoán vị 10.000 lần cho phân tích hạt (mức phân giải 0,0001, chưa hiệu chỉnh) |
| Lực kiểm định | RQ1 với 69 hàm là thiếu; cần khoảng 230 hàm ghép cặp để đạt 80% |
