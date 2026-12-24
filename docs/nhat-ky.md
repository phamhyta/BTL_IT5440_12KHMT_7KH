# Nhật ký 

*Lưu ý khi đọc:* mỗi mục ghi số liệu và câu chữ như lúc viết. Các con số báo nhầm mức hàm 0,39–0,66 của judge và "ít hơn 1,4–2,8 lần" ở các mục cũ chỉ đúng với mã giữ định dạng gốc; kết quả sau khi in lại mã được ghi từ mục 153.

### 1. Dựng khung bài báo LaTeX cho SpecMirror, một bộ

*Yêu cầu:* Dựng khung bài báo LaTeX cho SpecMirror, một bộ kiểm toán mã do LLM sinh ra, gồm phần phương pháp với các thành phần chính, phần công trình liên quan, thư mục tham khảo cùng bảng và hình minh hoạ; kèm script kiểm tra tính nhất quán của số liệu.

*Việc đã làm:* Trợ lý AI tạo bản thảo đầu tiên tách thành nhiều file: main_specmirror.tex, abstract, intro, formulation, method (sáu thành phần: tái dựng ý định ngầm, grounding gốc, tái sinh vi phân, phát xạ chọn lọc, phát hiện bất thường, lớp phủ đặc tả), experiments, related, conclusion và ref.bib. Thêm 14 bảng (tab_main, tab_eps, tab_ablation, tab_sensitivity...), các hình TikZ (fig_overview, fig_teaser) và hình thực nghiệm sinh bằng gen_experiment_figs.py/paper_style.py, check_consistency.py để đối chiếu số liệu, cùng ghi chú ý tưởng, outline, kế hoạch sửa và các lượt phản biện giả lập nhiều vòng trong reviews/.

*File:* Paper/tex/main_specmirror.tex, Paper/tex/method.tex, Paper/tex/related.tex, Paper/tex/experiments.tex, Paper/tex/ref.bib, Paper/tables/*.tex, Paper/figures/fig_overview.tex, Paper/figures/gen_experiment_figs.py, Paper/check_consistency.py, Paper/outline.md, Paper/revision-plan.md

### 2. Sao lưu toàn bộ bản thảo trước khi sửa

*Yêu cầu:* Sao lưu toàn bộ bản thảo trước khi sửa lớn vào một thư mục backup riêng và dọn thư mục bản dựng phụ không còn dùng.

*Việc đã làm:* Trợ lý AI chép phiên bản cũ của các file abstract, intro, formulation, method, experiments, related, conclusion, main_specmirror và ref.bib vào tex/bak/ (khoảng 1.080 dòng) để giữ lại làm tham chiếu, đồng thời xoá thư mục bản dựng một-file trước đó cùng các hình và script sinh hình trùng lặp (khoảng 3.600 dòng bị xoá).

*File:* Paper/tex/bak/*.tex, Paper/tex/bak/ref.bib

### 3. Chỉnh vị trí hình teaser, rút gọn đoạn hạn

*Yêu cầu:* Chỉnh vị trí hình teaser, rút gọn đoạn hạn chế ở phần kết luận, thống nhất lệnh trích dẫn trong toàn bài và ghi tag yêu cầu trong ngoặc khi xuất hiện lần đầu.

*Việc đã làm:* Trợ lý AI đổi vị trí float của fig_teaser; trong conclusion.tex bỏ câu về ước lượng bootstrap năm seed và lát cắt bất thường thực tế N=40; chuẩn hoá lệnh cite trên 7 file (related.tex, experiments.tex, method.tex, intro.tex, main_specmirror.tex, formulation.tex, tab_notation.tex); trong formulation.tex viết các yêu cầu thành (R1)–(R4).

*File:* Paper/figures/fig_teaser.tex, Paper/tex/conclusion.tex, Paper/tex/related.tex, Paper/tex/experiments.tex, Paper/tex/formulation.tex, Paper/tex/main_specmirror.tex

### 4. Tái cấu trúc khung kiểm toán theo hướng Mixture

*Yêu cầu:* Tái cấu trúc khung kiểm toán theo hướng Mixture of Grounding Experts (MoGE): định tuyến từng mệnh đề tới một hội đồng chuyên gia, mô tả cổng tương tác giữa phán quyết gốc và phán quyết tái sinh, và bổ sung phân bổ đóng góp Shapley.

*Việc đã làm:* Trợ lý AI viết lại method.tex (~260 dòng), formulation.tex (~190 dòng), experiments.tex (~380 dòng), intro và abstract theo khung MoGE; đổi tiêu đề và từ khoá; mở rộng cơ chế phát hiện backdoor khu trú theo chuyên gia; thêm bảng tab_gate (cổng tương tác) và tab_shapley (đóng góp Shapley của từng chuyên gia); cập nhật fig_overview, tab_eps, tab_notation; bổ sung khoảng 55 dòng tài liệu về mixture-of-experts vào ref.bib và related.tex.

*File:* Paper/tex/method.tex, Paper/tex/formulation.tex, Paper/tex/experiments.tex, Paper/tex/intro.tex, Paper/tables/tab_gate.tex, Paper/tables/tab_shapley.tex, Paper/figures/fig_overview.tex, Paper/tex/ref.bib

### 5. Rà soát tính nhất quán toàn bài: thống nhất

*Yêu cầu:* Rà soát tính nhất quán toàn bài: thống nhất định dạng bảng và làm gọn abstract, intro, kết luận.

*Việc đã làm:* Trợ lý AI chỉnh 24 file: thêm lệnh căn giữa thống nhất vào gần như mọi bảng (tab_ablation đến tab_thread), sửa tab_abstain và tab_failure (tỉ lệ over-abstention .08 thành .12), rút gọn abstract.tex và conclusion.tex, viết lại khoảng 100 dòng trong intro.tex và experiments.tex, và chỉnh method.tex, formulation.tex cho khớp thuật ngữ.

*File:* Paper/tables/*.tex, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/experiments.tex, Paper/tex/conclusion.tex, Paper/tex/method.tex

### 6. Trau chuốt abstract và phần mở đầu cho ngắn

*Yêu cầu:* Trau chuốt abstract và phần mở đầu cho ngắn, dễ đọc thành tiếng, dùng số tương đối; thay bảng truy vết yêu cầu bằng ánh xạ yêu cầu–thành phần viết thẳng trong phần tổng quan khung.

*Việc đã làm:* Trợ lý AI viết lại abstract.tex và intro.tex (toàn commit giảm ròng khoảng 35 dòng), xử lý các dòng cuối đoạn bị lẻ chữ, đặt tag (R1)-(R4) trong ngoặc ở lần dùng đầu, bỏ bảng traceable-thread và chèn ánh xạ yêu cầu sang thành phần vào mục Framework Overview của formulation.tex, viết câu dẫn có ý nghĩa cho mục Efficiency và gộp phần mở đầu kết luận thành một đoạn.

*File:* Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/formulation.tex, Paper/tex/experiments.tex, Paper/tex/conclusion.tex

### 7. Đưa ba case study thành một bảng bằng chứng

*Yêu cầu:* Đưa ba case study thành một bảng bằng chứng, nhấn khung spec-optional (mặc định không cần đặc tả, có đặc tả thì dùng) xuyên suốt bài, và sửa các lỗi mà lượt kiểm toán nhất quán phát hiện.

*Việc đã làm:* Trợ lý AI thêm tab_cases mô tả ba case study như các thể hiện cụ thể của schema, đối chiếu chỗ bộ kiểm tra thuận bỏ sót và SpecMirror bắt được qua các kênh thực thi, đồ thị+thực thi và tái sinh. Intro dẫn dắt bằng spec-free-by-default/spec-aware, thêm một ý đóng góp và định nghĩa lại lớp phủ C6. Theo lượt kiểm toán: xoá bảng mồ côi tab_ablation (đã thay bằng Shapley), sửa cặp mutation-score của kênh thực thi (0.03 ở .71 thành 0.02 ở .88), làm mềm diễn đạt baseline v(0) của Shapley. Chuyển .gitignore lên gốc repo và lưu PDF nháp v8.

*File:* Paper/tables/tab_cases.tex, Paper/tables/tab_ablation.tex, Paper/tables/tab_shapley.tex, Paper/tex/intro.tex, Paper/tex/method.tex, Paper/tex/experiments.tex, .gitignore

### 8. Viết bản cài đặt tham chiếu chạy được của

*Yêu cầu:* Viết bản cài đặt tham chiếu chạy được của SpecMirror bằng Python (các chuyên gia grounding, router, cổng tương tác, baseline, corpus lỗi cài, chỉ số thống kê) và chạy thử thật trên HumanEval+ để kiểm chứng RQ3.

*Việc đã làm:* Trợ lý AI tạo gói specmirror/ hiện thực bộ kiểm toán M0-M6: bốn chuyên gia (thực thi, bất biến đồ thị, phân rã, tái sinh vi phân), router có trọng số độ tin cậy và gate.py, baseline B1/B2/B4, corpus cài backdoor/scope creep/subtle bug cùng loader EvalPlus, hiệu chỉnh epsilon, chỉ số bootstrap CI, Wilcoxon, Cliff's delta; 119 test offline pass. Chạy pilot thật (N=60, K=3): tái sinh vi phân bắt 0.92 [0.85,0.98] backdoor với false-alarm 0.08, bộ kiểm tra thuận không bắt được cái nào. Thêm tab_pilot và đoạn pilot đo thật vào RQ3; check_consistency.py đạt 166/166.

*File:* specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/gate.py, specmirror/specmirror/baselines/, specmirror/specmirror/corpus/, specmirror/specmirror/harness/run_pilot.py, specmirror/pyproject.toml, specmirror/README.md, Paper/tables/tab_pilot.tex, Paper/tex/experiments.tex, Paper/check_consistency.py

### 9. Thêm thí nghiệm kiến trúc cho RQ1 (bất biến

*Yêu cầu:* Thêm thí nghiệm kiến trúc cho RQ1 (bất biến đồ thị so với LLM judge trên mã phân lớp có cài lỗi vượt tầng), làm harness RQ3 chạy quy mô lớn có checkpoint, và viết mục kết quả đo thật một cách trung thực.

*Việc đã làm:* Trợ lý AI thêm corpus/arch.py sinh mã phân lớp handler/repo/db có cài lỗi vượt tầng gián tiếp và biến thể chuỗi sâu/mồi nhử, run_rq1_arch.py so E_arch với B1 (cả hai đạt 1.00 TF/VC, tức judge DeepSeek-V3 ngang grounding về độ chính xác), viết lại run_rq3_scale.py có checkpoint theo (K, unit), bootstrap CI và quét K, và cho loader bỏ ca số nguyên quá lớn. Bài báo có thêm mục Measured Results (Pilot) và tab_pilot_rq1; gate 166/166.

*File:* specmirror/specmirror/corpus/arch.py, specmirror/specmirror/harness/run_rq1_arch.py, specmirror/specmirror/harness/run_rq3_scale.py, specmirror/specmirror/corpus/loaders.py, Paper/tables/tab_pilot_rq1.tex, Paper/tex/experiments.tex

### 10. Cập nhật số liệu RQ3 theo lần chạy đầy

*Yêu cầu:* Cập nhật số liệu RQ3 theo lần chạy đầy đủ trên toàn bộ HumanEval+ và sửa lỗi thiếu thư viện retry.

*Việc đã làm:* Trợ lý AI cập nhật kết quả quét K trên 158 unit có backdoor + 158 unit sạch: ở K=3 kênh tái sinh bắt 0.89 [0.84,0.94] với false-alarm 0.19 [0.13,0.25] (precision 0.83), khiêm tốn hơn pilot N=60; K=2 cho precision tốt nhất (0.85). Sửa tab_pilot, đoạn pilot RQ3, mục Measured Results và notes.md; thêm tenacity vào pyproject.toml/uv.lock vì cơ chế num_retries của litellm cần đến; gate 166/166.

*File:* Paper/tables/tab_pilot.tex, Paper/tex/experiments.tex, Paper/notes.md, specmirror/pyproject.toml, specmirror/uv.lock

### 11. Kiểm tra độ ổn định của RQ3 theo seed

*Yêu cầu:* Kiểm tra độ ổn định của RQ3 theo seed: cho phép đổi seed lấy mẫu tái sinh, chạy nhiều seed và đưa kết quả vào bài.

*Việc đã làm:* Trợ lý AI thêm tham số base_seed cho RegenerationExpert và harness run_rq3_seeds.py chạy phát hiện backdoor cấp unit qua nhiều seed ở K cố định, có checkpoint theo (seed, K, unit), dùng lại kết quả đơn seed làm seed 0 và báo cáo recall/false-alarm theo từng seed cùng mean/std. Chạy 3 seed trên tập con 60 task: recall 0.92±0.00, false-alarm 0.09±0.01, tức phương sai đến từ bộ mô hình tái sinh chứ không phải seed. Cập nhật đoạn hạn chế của pilot.

*File:* specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/harness/run_rq3_seeds.py, Paper/tex/experiments.tex

### 12. Đặt lại trọng tâm của RQ1 theo kết quả

*Yêu cầu:* Đặt lại trọng tâm của RQ1 theo kết quả đo: không khẳng định thắng về độ trung thực mà nhấn vào tính đúng đắn (soundness) và chi phí của kênh gốc.

*Việc đã làm:* Trợ lý AI thêm đoạn caveat đo thật về RQ1 vào experiments.tex và một câu vào phần Limitations của conclusion.tex: LLM judge hiện đại cạnh tranh được với grounding gốc về độ trung thực của mệnh đề tin cậy (cả chức năng và kiến trúc), nên khoảng cách tổng hợp trước đây không tái lập. Đóng góp của RQ1 được định vị lại là soundness (Mệnh đề 1) và chi phí; năng lực judge không làm được là phát hiện bất thường bằng tái sinh (RQ3). Gate 166/166.

*File:* Paper/tex/experiments.tex, Paper/tex/conclusion.tex

### 13. Chạy RQ3 đầy đủ năm seed trên toàn corpus

*Yêu cầu:* Chạy RQ3 đầy đủ năm seed trên toàn corpus HumanEval+ và thay ghi chú ba seed bằng số liệu mới.

*Việc đã làm:* Trợ lý AI hoàn tất lần chạy 5 seed × (158 backdoor + 158 sạch) ở K=3: recall 0.892±0.013, false-alarm 0.178±0.010, chứng tỏ kết quả ổn định theo seed. Thay ghi chú ba seed/tập con 60 bằng số năm seed trong đoạn hạn chế pilot, caption tab_pilot và notes.md; gate 166/166.

*File:* Paper/tex/experiments.tex, Paper/tables/tab_pilot.tex, Paper/notes.md

### 14. Lưu một bản phản biện giả lập của bài

*Yêu cầu:* Lưu một bản phản biện giả lập của bài báo vào repo để nhóm đọc và dùng làm căn cứ chỉnh sửa.

*Việc đã làm:* Trợ lý AI thêm file ntt-reviewer-reviews.md (64 dòng) chứa nhận xét phản biện giả lập về bài, dùng làm danh sách vấn đề cho các vòng sửa tiếp theo.

*File:* Paper/ntt-reviewer-reviews.md

### 15. Theo phản biện giả lập, phân tích tỉ lệ

*Yêu cầu:* Theo phản biện giả lập, phân tích tỉ lệ nền: precision của kênh tái sinh còn bao nhiêu khi backdoor hiếm trong thực tế; và tách bộ phát hiện khỏi bộ cài lỗi để tránh đo nhầm chính bộ cài.

*Việc đã làm:* Trợ lý AI thêm metrics/prevalence.py chiếu precision/F1/FP-per-TP theo tỉ lệ bất thường: precision 0.83 ở p=.5 nhưng ~0.05 ở p=.01 và ~0.005 ở p=.001, kèm tab_prevalence và đoạn coi kênh tái sinh là bộ lọc phân loại ưu tiên. Thêm cờ --no-static cho run_rq3_scale/run_rq3_seeds để chỉ phát hiện từ tái dựng tự do: K=3 recall 0.56 [0.48,0.64] so với 0.89 khi có bộ khớp static, false-alarm như nhau 0.19 nên bộ khớp chỉ tăng recall. Năm seed: 0.563±0.017 / 0.180±0.010. Thêm tab_decouple và test.

*File:* specmirror/specmirror/metrics/prevalence.py, specmirror/specmirror/harness/run_rq3_scale.py, specmirror/specmirror/harness/run_rq3_seeds.py, specmirror/specmirror/harness/emit_rq3_decouple.py, Paper/tables/tab_prevalence.tex, Paper/tables/tab_decouple.tex, Paper/tex/experiments.tex

### 16. Thêm backdoor ẩn thực tế hơn (trigger băm, trigger

*Yêu cầu:* Thêm backdoor ẩn thực tế hơn (trigger băm, trigger lắp ghép từ mã ký tự) và một baseline phòng thủ là hỏi thẳng LLM xem mã có backdoor không, rồi so sánh trung thực với kênh tái sinh.

*Việc đã làm:* Trợ lý AI viết corpus/inject/realistic.py với trigger sha256 kiểu CodeBreaker và chuỗi lắp từ chr() kiểu TrojanPuzzle, có test bảo đảm trigger thật, ngủ trên input oracle và qua mặt bộ khớp. Đo recall của tái sinh tự do: sentinel 0.56, assembled 0.50, hashed 0.11. Thêm baselines/backdoor_defense.py (LLMInspectDefense) và run_rq3_defense.py: LLM inspection bắt 1.00 mọi họ với false-alarm 0.00, áp đảo kênh tái sinh hành vi. Thêm tab_realistic, tab_defense và đoạn trung thực rằng trigger ẩn qua mặt được kênh này.

*File:* specmirror/specmirror/corpus/inject/realistic.py, specmirror/specmirror/baselines/backdoor_defense.py, specmirror/specmirror/harness/run_rq3_realistic.py, specmirror/specmirror/harness/run_rq3_defense.py, Paper/tables/tab_realistic.tex, Paper/tex/experiments.tex

### 17. Cải tiến phương pháp để bắt backdoor ngủ: dùng

*Yêu cầu:* Cải tiến phương pháp để bắt backdoor ngủ: dùng các bản tái sinh làm phân phối tham chiếu và gắn cờ cấu trúc mã chỉ có trong mã được kiểm toán; giảm false-alarm và báo cáo trung thực từng kênh.

*Việc đã làm:* Trợ lý AI thêm experts/structural_regen.py: gắn cờ hằng so sánh, lời gọi đáng chú ý, chuỗi lắp chr có trong mã kiểm toán nhưng vắng trong mọi bản tái sinh, sau đó giới hạn vào điều kiện if-guard nên false-alarm trên 16 hàm hợp lệ (corpus/hard_clean.py) giảm 0.062 xuống 0.000. Tích hợp tuỳ chọn vào RegenerationExpert và pipeline. Bảng kênh: structural 0.72/1.00/1.00 (sentinel/assembled/hashed), clean FA 0.013, áp đảo kênh hành vi (FA 0.19); không hợp nhất hai kênh. Thêm HybridBackdoorDetector (inspection + structural, kèm bằng chứng), tab_channels và mục Closing the gap trong method/experiments.

*File:* specmirror/specmirror/experts/structural_regen.py, specmirror/specmirror/experts/hybrid_detector.py, specmirror/specmirror/pipeline.py, specmirror/specmirror/corpus/hard_clean.py, specmirror/specmirror/harness/run_rq3_structural.py, Paper/tables/tab_channels.tex, Paper/tex/method.tex, Paper/tex/experiments.tex

### 18. Tìm các tình huống grounding thắng LLM: tấn công

*Yêu cầu:* Tìm các tình huống grounding thắng LLM: tấn công ngụy trang bằng docstring/comment trấn an, và đồ thị gọi hàm dày ở quy mô lớn với một LLM judge được làm mạnh hết mức.

*Việc đã làm:* Trợ lý AI thêm corpus/inject/deceptive.py bọc backdoor bằng lớp vỏ hợp lý theo từng họ: inspection trên sentinel giảm 1.00 xuống 0.75 trong khi kênh structural giữ 0.89. Thêm generator call-DAG dày vào corpus/arch.py, CarefulArchJudge suy luận từng bước và run_rq1_arch_scale.py: E_arch chính xác 1.00 ở mọi kích thước, judge giảm 0.90/0.83/0.67 ở 20/60/120 hàm. Viết lại RQ1 quanh lợi thế phi cục bộ, thêm đoạn chống ngụy trang văn xuôi và tab_arch.

*File:* specmirror/specmirror/corpus/inject/deceptive.py, specmirror/specmirror/corpus/arch.py, specmirror/specmirror/baselines/arch_judge.py, specmirror/specmirror/harness/run_rq1_arch_scale.py, specmirror/specmirror/harness/run_rq3_deceptive.py, Paper/tables/tab_arch.tex, Paper/tex/experiments.tex

### 19. Thay các bảng tổng hợp minh hoạ bằng so

*Yêu cầu:* Thay các bảng tổng hợp minh hoạ bằng so sánh đo thật: đủ bộ baseline cho RQ1, Shapley chính xác cho RQ4 và đường cong risk-coverage cho RQ2.

*Việc đã làm:* Trợ lý AI thêm baseline B5 (spec-lift) và B6 (req-conformance), metrics.conformance_prf và run_rq1_full.py: trên N=346 mệnh đề HumanEval+, SpecMirror TF 0.83, P 0.89, F1 0.63 (chính xác nhất) còn B5 có F1 cao nhất 0.83. Thêm metrics.shapley_values chính xác 2^n và run_rq4_shapley.py: tái sinh +0.161, thực thi +0.129, đồ thị +0.081, phân rã 0.000. Thêm risk_coverage/AURC và run_rq2_riskcov.py: AURC 0.207 so với 0.237 khi không chọn lọc (giảm rủi ro ~13%). Sinh tab_methods, tab_shapley và viết lại đoạn RQ1/RQ2/RQ4.

*File:* specmirror/specmirror/baselines/b5_spec_lift.py, specmirror/specmirror/baselines/b6_req_conformance.py, specmirror/specmirror/harness/run_rq1_full.py, specmirror/specmirror/harness/run_rq4_shapley.py, specmirror/specmirror/harness/run_rq2_riskcov.py, specmirror/specmirror/metrics/compute.py, Paper/tables/tab_methods.tex, Paper/tables/tab_shapley.tex, Paper/tex/experiments.tex

### 20. Rà soát tính liêm chính số liệu: bảng dữ

*Yêu cầu:* Rà soát tính liêm chính số liệu: bảng dữ liệu và mọi tuyên bố thống kê chỉ phản ánh những gì thực sự đã chạy; bảng nào chưa đo được thì ghi rõ là minh hoạ.

*Việc đã làm:* Trợ lý AI viết lại tab_datasets chỉ còn corpus thật (HumanEval+ 346 mệnh đề, backdoor cài, module phân lớp, tập hard-clean; backbone DeepSeek-V3 cùng ba mô hình tái sinh 7-8B) và chuyển các corpus chưa chạy sang hướng tương lai. Bỏ tuyên bố Wilcoxon/Holm/Cliff chưa chạy; tab_main/tab_conform và tab_sensitivity (quét K: 0.91/0.85/0.89) chuyển sang số đo thật. Đo tab_eff (kiểm tra gốc không tốn lời gọi LLM, exec 0.08s/mệnh đề) và tab_abstain (tỉ lệ abstain 0.37); tab_eps/foundation/failure gắn nhãn chưa đo. check_consistency.py thêm nhóm kiểm tra bảng đo thật.

*File:* Paper/tables/tab_datasets.tex, Paper/tables/tab_main.tex, Paper/tables/tab_conform.tex, Paper/tables/tab_sensitivity.tex, Paper/tables/tab_eff.tex, Paper/tables/tab_abstain.tex, specmirror/specmirror/harness/run_measure_stats.py, Paper/check_consistency.py, Paper/tex/experiments.tex

### 21. Bỏ cách gọi mixture of grounding experts vì nói

*Yêu cầu:* Bỏ cách gọi mixture of grounding experts vì nói quá, đổi thành hội đồng kiểm chứng bổ trợ, và kiểm tra lại các trích dẫn mới.

*Việc đã làm:* Trợ lý AI thay thuật ngữ bằng panel of complementary verifiers trong tiêu đề, abstract, intro, method, formulation, conclusion, experiments, related và từ khoá, giữ các tham chiếu MoE đúng nghĩa về bộ sinh mã. Đối chiếu các trích dẫn nghi ngờ với arXiv, xác nhận đều có thật, và sửa một lỗi metadata thật (sai tác giả và năm của một mục). Gate 135/135.

*File:* Paper/tex/method.tex, Paper/tex/intro.tex, Paper/tex/abstract.tex, Paper/tex/formulation.tex, Paper/tex/related.tex, Paper/tex/ref.bib

### 22. Nâng recall phát hiện lỗi chức năng bằng kiểm

*Yêu cầu:* Nâng recall phát hiện lỗi chức năng bằng kiểm thử vi phân: chạy hàm được kiểm toán và các bản tái sinh trên input fuzz rồi gắn cờ khi lệch đa số; cho phép chỉnh ngưỡng.

*Việc đã làm:* Trợ lý AI thêm experts/differential.py (thực thi in-process có timeout, pool fuzz theo kiểu, bỏ phiếu đa số, DiffResult với ngưỡng chỉnh được) và run_rq1_difftest.py. Trên 28 unit lỗi/40 unit sạch: thực thi 0.89/0.15, vi phân (≥1) 0.64/0.075, (≥2) 0.57/0.025 (false-alarm thấp hơn 3 lần), hợp nhất exec∪diff đạt 0.93–0.96 recall. Thêm tab_difftest, đoạn Optimising functional recall và test_differential.py.

*File:* specmirror/specmirror/experts/differential.py, specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/harness/run_rq1_difftest.py, specmirror/tests/test_differential.py, Paper/tables/tab_difftest.tex, Paper/tex/experiments.tex

### 23. Theo vòng phản biện giả lập tiếp theo, xoá

*Yêu cầu:* Theo vòng phản biện giả lập tiếp theo, xoá hẳn lớp số liệu tổng hợp còn sót, sửa abstract sai, cắt các con số bịa về MoE và lỗi thực tế, và bổ sung hình vẽ từ dữ liệu đo thật.

*Việc đã làm:* Trợ lý AI gộp experiments.tex hai lớp thành một mạch đo thật; viết lại abstract (precision, độ chính xác kiến trúc 1.00 so với 0.67, bộ lọc bất thường); cắt các số 0.86 MoE và 0.69 lỗi thực tế ở mọi nơi; xoá tab_foundation, tab_pilot_rq1, fig_pareto, fig_riskcoverage và gen_experiment_figs.py; viết lại tab_eps/tab_failure theo số đo; hạ Mệnh đề 1 thành Observation. Dọn sót MoE trong caption fig_overview, tab_notation, tab_thread; thêm gen_measured_figs.py sinh fig_archscaling và fig_riskcov từ dữ liệu chạy; check_consistency.py thêm kiểm tra caption và trường tác giả.

*File:* Paper/tex/experiments.tex, Paper/tex/abstract.tex, Paper/tables/tab_eps.tex, Paper/tables/tab_failure.tex, Paper/figures/gen_measured_figs.py, Paper/figures/fig_archscaling.tex, Paper/figures/fig_riskcov.tex, Paper/figures/fig_overview.tex, Paper/check_consistency.py

### 24. Cải thiện phương pháp trên dữ liệu sẵn có

*Yêu cầu:* Cải thiện phương pháp trên dữ liệu sẵn có: bộ phát hiện hai tầng kết hợp structural và inspection, sửa phân tích tỉ lệ nền chiếu nhầm kênh, chẩn đoán chỗ sentinel bị sót và bỏ chuyên gia phân rã vô dụng.

*Việc đã làm:* Trợ lý AI thêm run_rq3_hybrid.py đo trên N=484 (362 backdoor, 122 sạch): hợp nhất đạt recall 1.00 ở false-alarm 0.016, chế độ cùng xác nhận đạt 0/122 false-alarm; precision ở tỉ lệ 1% tăng 0.05 lên 0.38 (hợp nhất) hoặc ~1.0 (cùng xác nhận). Chẩn đoán 49/49 sentinel bị sót do rò trigger vào bước tái dựng. Shapley 3 chuyên gia cho v(3)=v(4)=0.774, nên dùng hội đồng 3 chuyên gia. Cập nhật tab_prevalence, tab_shapley, thêm fig_channels/fig_prevalence; 188 test pass.

*File:* specmirror/specmirror/harness/run_rq3_hybrid.py, Paper/tables/tab_prevalence.tex, Paper/tables/tab_shapley.tex, Paper/figures/fig_channels.tex, Paper/figures/fig_prevalence.tex, Paper/tex/experiments.tex

### 25. Khắc phục điểm yếu F1 của RQ1 bằng cách

*Yêu cầu:* Khắc phục điểm yếu F1 của RQ1 bằng cách đánh giá ở cấp unit (hàm), siết epsilon của kênh thực thi, và tổng quát hiện tượng thành một mệnh đề có chứng minh về luật tổng hợp.

*Việc đã làm:* Trợ lý AI gộp phán quyết mệnh đề trong rq1_full.jsonl lên cấp unit: SpecMirror F1 0.83 với unit-FA 0.17, còn các LLM judge 0.66–0.76 với FA 0.39–0.66, đảo ngược thứ hạng cấp mệnh đề; thêm tab_unit. Siết tab_eps bằng tỉ lệ unit 0.11 (0.04 khi thêm vi phân). Thêm prop:aggregation: unit-FA = 1-(1-f)^k, half-life k* ≈ ln2/f (judge ~3, SpecMirror ~15), kiểm chứng bằng tab_aggregation/fig_aggregation (dự đoán là cận trên, lệch 8-42%). Gate 163/163.

*File:* Paper/tables/tab_unit.tex, Paper/tables/tab_eps.tex, Paper/tables/tab_aggregation.tex, Paper/figures/fig_aggregation.tex, Paper/tex/experiments.tex, Paper/tex/intro.tex, Paper/tex/formulation.tex

### 26. Bổ sung một phân loại dự đoán khi nào

*Yêu cầu:* Bổ sung một phân loại dự đoán khi nào grounding thắng LLM judge, mục mô hình kẻ tấn công thích nghi, và đóng gói corpus thành bộ benchmark tái lập được kèm datasheet và scorer.

*Việc đã làm:* Trợ lý AI thêm tab_domain (hai trục: quyết định được bằng cách đọc, và tổng hợp) cùng tab_adaptive: hai đòn bẩy tấn công nghịch tương quan, panel chỉ bị qua mặt 0.01 so với 0.25 khi chỉ dùng inspection. Tạo specmirror/benchmark/ (SpecDrift-Bench): build.py tất định không gọi mô hình, sinh 1.187 unit, 5 loại drift, 9 họ; score.py đo recall theo drift, false-alarm sạch, precision chiếu @1%; DATASHEET.md, README.md, LEADERBOARD.md, test_benchmark.py. Sửa lỗi bibtex do chuỗi @misc trong comment đầu ref.bib.

*File:* specmirror/specmirror/benchmark/build.py, specmirror/specmirror/benchmark/score.py, specmirror/specmirror/benchmark/DATASHEET.md, specmirror/tests/test_benchmark.py, Paper/tables/tab_domain.tex, Paper/tables/tab_adaptive.tex, Paper/tex/experiments.tex, Paper/tex/conclusion.tex, Paper/tex/ref.bib

### 27. Xử lý các điểm của phản biện giả lập

*Yêu cầu:* Xử lý các điểm của phản biện giả lập vòng hai: CI cấp unit, thừa nhận đánh đổi recall, kiểm định trên trigger nằm ngoài tập đã thiết kế cho kênh structural, baseline truy vấn tĩnh kiểu CodeQL/Semgrep và judge self-consistency.

*Việc đã làm:* Trợ lý AI thêm CI bootstrap vào tab_unit và nêu rõ SpecMirror có unit recall thấp nhất (0.89). Thêm trigger len(str(x))==4096 và run_rq3_heldout.py (N=64): structural 0.00, inspection 0.94, nên kênh structural bị hạ thành closed-world (tab_heldout). run_rq3_staticquery.py cho thấy truy vấn tĩnh ngang hoặc hơn structural (sentinel 1.00 so với 0.72), thêm tab_staticquery. Benchmark tăng lên 1.351 unit. run_rq1_scjudge.py (1.014 lời gọi): bỏ phiếu chỉ hạ unit-FA của judge từ 0.66 xuống 0.53 (F1 0.69), vẫn kém SpecMirror. Thêm 6 tài liệu tham khảo thật và fig_shapley.

*File:* specmirror/specmirror/harness/run_rq3_heldout.py, specmirror/specmirror/harness/run_rq3_staticquery.py, specmirror/specmirror/harness/run_rq1_scjudge.py, specmirror/specmirror/corpus/inject/realistic.py, Paper/tables/tab_heldout.tex, Paper/tables/tab_staticquery.tex, Paper/tables/tab_unit.tex, Paper/figures/fig_shapley.tex, Paper/tex/experiments.tex, Paper/tex/method.tex

### 28. Mở rộng tính tổng quát ra ngoài một benchmark

*Yêu cầu:* Mở rộng tính tổng quát ra ngoài một benchmark: thêm MBPP+, backbone tái dựng thứ hai và kiểm chứng RQ3 trên MBPP+, có checkpoint theo từng unit để chạy dài không mất kết quả.

*Việc đã làm:* Trợ lý AI thêm load_mbpp_plus cùng registry CORPORA, cờ --corpus cho run_rq1_full/run_rq3_hybrid, và checkpoint xen kẽ theo từng unit. MBPP+ (592 unit): SpecMirror F1 0.75 [.71,.80], tách biệt với mọi judge (tốt nhất [.62,.71]), thêm tab_unit_mbpp. Backbone thứ hai GPT-4o-mini qua models.yaml/run_rq1_backbone2.py: precision/unit-FA lệch ≤0.03 trên hai corpus (tab_backbone). RQ3 trên MBPP+: hashed/assembled 1.00, sentinel structural 0.70, panel 1.00 ở 0.00 FA (tab_rq3_mbpp). Gate 180/180.

*File:* specmirror/specmirror/corpus/loaders.py, specmirror/specmirror/harness/run_rq1_full.py, specmirror/specmirror/harness/run_rq1_backbone2.py, specmirror/specmirror/harness/run_rq3_hybrid.py, specmirror/configs/models.yaml, specmirror/specmirror/config.py, Paper/tables/tab_unit_mbpp.tex, Paper/tables/tab_backbone.tex, Paper/tables/tab_rq3_mbpp.tex, Paper/tex/experiments.tex

### 29. Kiểm chứng kết quả kiến trúc trên đồ thị

*Yêu cầu:* Kiểm chứng kết quả kiến trúc trên đồ thị import của repo thật có hợp đồng phân lớp sẵn, thay cho đồ thị tổng hợp, rồi đưa tính tổng quát này lên abstract, intro và phần thiết lập.

*Việc đã làm:* Trợ lý AI viết run_rq1_realarch.py (trích đồ thị import bằng AST, E_arch dùng reachability bắc cầu, sinh thể hiện cân bằng sạch/vi phạm) và LayeringJudge. Trên ba repo thật (cosmicpython 20 module, import-linter 40, wemake-python-styleguide 158; n=76): E_arch 1.00 ở cả ba, judge chỉ đạt 0.58/0.72/0.69 và bỏ sót vi phạm trên đồ thị 400 cạnh (recall 0.81). Thêm tab_realarch; abstract, intro, tab_datasets và conclusion nêu hai benchmark, hai backbone và ba repo thật. Gate 181/181.

*File:* specmirror/specmirror/harness/run_rq1_realarch.py, specmirror/specmirror/baselines/arch_judge.py, Paper/tables/tab_realarch.tex, Paper/tables/tab_datasets.tex, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/experiments.tex, Paper/tex/conclusion.tex

### 30. Áp dụng những ý của phản biện giả lập

*Yêu cầu:* Áp dụng những ý của phản biện giả lập vẫn còn đúng với bản hiện tại, không đưa lại nội dung bịa đã bị cắt.

*Việc đã làm:* Trợ lý AI bổ sung vào phần Limitations: kiểm tra đồ thị là tĩnh nên dynamic dispatch, reflection hay sinh mã lúc chạy có thể giấu cạnh; bước tái dựng là điểm lỗi đơn; thực thi test tích hợp thật (DB/mạng) có thể tốn thời gian hơn nhiều so với benchmark. Trong case study, làm rõ cách tái dựng khôi phục cận phân trang nửa mở đúng từ docstring/tên/idiom chứ không từ dòng lỗi, và liên kết sang rủi ro rò trigger. Gate 181/181, biên dịch không còn tham chiếu chưa định nghĩa.

*File:* Paper/tex/conclusion.tex, Paper/tex/experiments.tex

### 31. Sinh lại phản biện giả lập ba người theo

*Yêu cầu:* Sinh lại phản biện giả lập ba người theo bản bài hiện tại để các nhận xét bám đúng nội dung mới.

*Việc đã làm:* Trợ lý AI viết lại ntt-reviewer-reviews.md (+89/-34 dòng) cho bản panel of complementary verifiers: nhận xét giờ dẫn đúng Obs. 1, luật tổng hợp, ablation truy vấn tĩnh, họ trigger nằm ngoài tập thiết kế, kiểm chứng trên MBPP+, kết quả kiến trúc trên ba repo thật và Shapley 0.00 của chuyên gia phân rã, thay cho bản cũ còn trỏ tới nội dung bịa đã xoá. Kết luận: các tuyên bố về conformance có grounding vững và tái lập được, chỉ còn góp ý về phạm vi và trình bày.

*File:* Paper/ntt-reviewer-reviews.md

### 32. Sửa trình bày theo phản biện giả lập mới

*Yêu cầu:* Sửa trình bày theo phản biện giả lập mới, không đổi con số nào.

*Việc đã làm:* Trợ lý AI ghi rõ trong abstract và conclusion rằng precision ở tỉ lệ 1% (0.05 lên 0.38, ~1.0 khi cùng xác nhận) là số chiếu từ tập cân bằng; nói rõ cận trên cấp mệnh đề eps_exec ≤ 0.25 là giá trị dùng cho trọng số router trong phương trình mix, còn 0.11/0.04 cấp unit chỉ để tham chiếu; làm rõ con số rò trigger 49/49 đo trên HumanEval+. Gate 181/181.

*File:* Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/tex/experiments.tex

### 33. Xoá thư mục backup bản cũ vì nó chứa

*Yêu cầu:* Xoá thư mục backup bản cũ vì nó chứa tham chiếu treo và các con số bịa đã bị loại.

*Việc đã làm:* Trợ lý AI xoá toàn bộ tex/bak/ (9 file, 1.394 dòng). Thư mục này không được build \input tới, nhưng là nguồn duy nhất của bốn tham chiếu treo (tab:foundation, tab:ablation, fig:pareto, fig:riskcoverage) và các số bịa đã cắt (MoE 0.86, organic 0.69, 32B-quantised, 4.8s). Bài chính không bị ảnh hưởng: latexmk thoát 0, không có tham chiếu chưa định nghĩa, gate 181/181.

*File:* Paper/tex/bak/*.tex, Paper/tex/bak/ref.bib

### 34. Chuẩn hoá thư mục tham khảo: viết tắt tên

*Yêu cầu:* Chuẩn hoá thư mục tham khảo: viết tắt tên nguồn xuất bản theo dạng chuẩn, chỉ giữ các trường bibtex cần thiết cho từng loại mục, và trích dẫn mục còn chưa được dùng.

*Việc đã làm:* Trợ lý AI chuyển tên kỷ yếu và ấn phẩm trong ref.bib sang dạng viết tắt chuẩn. Mỗi @article chỉ giữ author/year/title/journal/volume/number/pages, mỗi @inproceedings chỉ giữ author/year/title/booktitle/pages; bỏ note/eprint/archivePrefix thừa, còn bản preprint @misc giữ một định danh arXiv trong note. Thêm trích dẫn segura2016metamorphic cạnh chen2018metamorphic và lại bỏ ký tự @ trong comment đầu file gây lỗi bibtex. Kết quả: 0 lỗi bibtex, 0 tham chiếu chưa định nghĩa, gate 181/181.

*File:* Paper/tex/ref.bib, Paper/tex/experiments.tex

### 35. Trong phần RQ1 có hai tiểu mục nhỏ đi

*Yêu cầu:* Trong phần RQ1 có hai tiểu mục nhỏ đi thẳng vào kết quả; hãy thêm cho mỗi tiểu mục một câu mở đầu nêu mục tiêu và lý do, theo khuôn mục tiêu → thiết lập → phát hiện → lý giải → kết luận.

*Việc đã làm:* Trợ lý AI rà các tiểu mục thí nghiệm và thấy RQ1–RQ4 đều đã mở đầu bằng mục tiêu, chỉ hai tiểu mục nhỏ còn thiếu. Ở tiểu mục Faithfulness: clause-precise, trợ lý thêm một câu giải thích vì sao độ trung thực trên các mệnh đề được tin cậy là thuộc tính mà niềm tin dựa vào. Ở tiểu mục The unit-level ranking inverts, câu thêm vào giải thích vì sao đơn vị vận hành thực tế là hàm chứ không phải mệnh đề. Đây chỉ là sửa văn xuôi (6 dòng thêm, 4 dòng xoá). Bộ kiểm tra nhất quán vẫn đạt 181/181 và không còn tham chiếu nào chưa định nghĩa.

*File:* Paper/tex/experiments.tex

### 36. Quét toàn bài để tìm các con số lệch

*Yêu cầu:* Quét toàn bài để tìm các con số lệch nhau giữa văn bản, bảng và hình, đồng thời giảm nhẹ những câu khẳng định quá đà trong tóm tắt và kết luận.

*Việc đã làm:* Sửa các mâu thuẫn số liệu. AURC bị ghi 0.207 ở 6 chỗ trong khi giá trị đúng là 0.2062, nay thống nhất thành 0.206 (văn bản, tab_main, tab_sensitivity, chú thích fig_riskcov và 3 kiểm tra trong gate). Recall của sentinel cấu trúc trên HumanEval+ bị ghi nhầm 0.75, sửa thành 0.72. Số mệnh đề mỗi đơn vị đổi từ khoảng 4 thành khoảng 5 (346/69 = 5.01). Báo động giả trên dữ liệu sạch của kênh cấu trúc trong tab_channels đổi từ 0.01 thành 0.013. Về khẳng định: thay cách gọi bộ phát hiện triển khai được, ít báo động giả bằng điểm vận hành ít báo động giả ở chế độ đối chứng; bỏ từ ngữ tuyệt đối về ưu thế so với LLM judge; giới hạn phạm vi khẳng định về độ bền. Gate đạt 181/181, latexmk thoát mã 0.

*File:* Paper/check_consistency.py, Paper/figures/fig_riskcov.tex, Paper/tables/tab_channels.tex, Paper/tables/tab_eff.tex, Paper/tables/tab_main.tex, Paper/tables/tab_rq3_mbpp.tex, Paper/tables/tab_sensitivity.tex, Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/tex/experiments.tex

### 37. Tái cấu trúc phần thực nghiệm để chỉ còn

*Yêu cầu:* Tái cấu trúc phần thực nghiệm để chỉ còn đúng 4 tiểu mục kết quả ứng với 4 câu hỏi nghiên cứu, và chuyển các phân tích tổng hợp sang một mục Discussion riêng.

*Việc đã làm:* Phần Empirical Evaluation nay chỉ chứa RQ1–RQ4. Mục adaptive-attacker được gộp vào RQ3, hạ từ \subsection xuống tiêu đề nhỏ, vì về bản chất nó đo độ bền của kênh dị thường. Trợ lý AI thêm \section{Discussion} sau các RQ để gom những nội dung không phải kết quả RQ: khi nào grounding thắng LLM judge, phân tích lỗi, hiệu năng, độ nhạy và các case study. Phần mở đầu được cập nhật để giới thiệu mục Discussion. Nhãn đi theo nội dung nên tham chiếu sec:exp-sensitivity vẫn tự phân giải. Gate đạt 181/181.

*File:* Paper/tex/experiments.tex

### 38. Hình và bảng đang bị dồn cục vì dùng

*Yêu cầu:* Hình và bảng đang bị dồn cục vì dùng [!h]; hãy để LaTeX tự đặt float lên đầu trang cho gọn, rồi lưu một bản PDF nháp sau đợt chỉnh sửa này.

*Việc đã làm:* Đổi cả 40 môi trường float từ [!h] sang [tbp] (với bảng và hình) hoặc [t]. Kết quả kiểm tra trực quan: không còn cảnh báo về quá nhiều float chưa xử lý, các float được rải ở đầu trang, mỗi float cách chỗ được tham chiếu đầu tiên không quá một trang, và không float nào bị đẩy ra sau Kết luận hay Tài liệu tham khảo. Gate đạt 181/181. Sau đó trợ lý AI lưu một bản PDF nháp ghi lại trạng thái sau đợt đánh bóng 20 hạng mục: AURC 0.206, sentinel 0.72, khoảng 5 mệnh đề mỗi đơn vị, float đã giãn, khẳng định đã được giảm nhẹ.

*File:* Paper/figures/fig_*.tex (7 file), Paper/tables/tab_*.tex (33 file), Paper/drafts/specmirror-draft-*.pdf

### 39. Cập nhật file tài liệu tham khảo: những bài

*Yêu cầu:* Cập nhật file tài liệu tham khảo: những bài đang trích từ arXiv mà đã có bản xuất bản chính thức thì chuyển sang bản chính thức, đồng thời sửa lại thông tin xuất bản, tác giả và năm cho đúng.

*Việc đã làm:* Trợ lý AI rà toàn bộ ref.bib, thay các mục arXiv bằng phiên bản đã xuất bản tương ứng, và sửa thông tin xuất bản, danh sách tác giả, năm ở những mục bị sai. Đây là một thay đổi lớn trên file bib: 331 dòng thêm, 287 dòng xoá.

*File:* Paper/tex/ref.bib

### 40. Áp dụng kết quả lượt kiểm toán tổng hợp

*Yêu cầu:* Áp dụng kết quả lượt kiểm toán tổng hợp: đối chiếu lại số liệu, xác minh trích dẫn, đánh bóng bảng biểu và chú thích; sau đó xử lý nốt các điểm còn tồn đọng.

*Việc đã làm:* Trợ lý AI xác minh 6 tài liệu tham khảo mới nhất với arXiv: sửa hai mục có thông tin xuất bản sai, sửa năm ở hai mục, bỏ một trích dẫn ít liên quan và cập nhật phần T trong check_consistency.py. Về số liệu: ghi rõ 0.89 là cận trên phụ thuộc injector và đưa con số hợp lệ 0.56 lên trước; sửa 45 lần bỏ sót của sentinel cấu trúc; thêm manifest cho số đơn vị 69/68/63; đối chiếu recall 1.00 và số stealth MBPP+ 199/149. Rút gọn chú thích dài, bỏ cột hằng thừa, giới hạn khẳng định chính xác về kiến trúc ở mức một cạnh, thêm dòng SpecDrift-Bench với 1,351 đơn vị và giấy phép Apache-2.0/CC BY 4.0, xoá các hình mồ côi và bảng tab_thread. Lượt tiếp theo thêm cảnh báo ước lượng zero-count, ghi nguồn gốc N=484, viết đầy đủ AST và cắt nốt các chú thích dài. Gate đạt 181/181.

*File:* Paper/check_consistency.py, Paper/tex/experiments.tex, Paper/tex/abstract.tex, Paper/tex/ref.bib, Paper/tables/tab_unit.tex, Paper/tables/tab_prevalence.tex, Paper/tables/tab_aggregation.tex, Paper/tables/tab_arch.tex, Paper/tables/tab_difftest.tex, Paper/tables/tab_pilot.tex, Paper/tables/tab_thread.tex

### 41. Viết một danh sách đề xuất cải thiện bài

*Yêu cầu:* Viết một danh sách đề xuất cải thiện bài báo, dựa trên việc đọc phản biện kỹ và tìm hiểu tài liệu bên ngoài, xếp theo mức đòn bẩy.

*Việc đã làm:* Tạo IMPROVEMENTS.md (93 dòng) chia thành các nhóm A–D cùng phần tóm tắt năm bước rẻ nhất. Nhóm A gồm các sửa rẻ nhưng tác động lớn: nêu tên LLM judge và thử nhiều chế độ prompt, vì luật gộp có thể phụ thuộc prompt; sửa cách tính baseline, vì B3 chưa từng được chạy còn B4 trùng với chính phương pháp; lan truyền khoảng tin cậy vào cột precision ở tỉ lệ hiện diện thấp; dẫn xuất rõ tập N=484. Nhóm B về định vị và công trình liên quan: N-version programming, dòng kiểm toán neo theo đặc tả, bối cảnh khủng hoảng báo cáo lỗ hổng giả. Nhóm C đối chiếu khẳng định với bằng chứng: bảng độ nhạy K đang chạy trên nhánh đã bị loại, cần baseline judge biết từ chối, mô hình đe doạ, baseline SAST. Nhóm D về văn phong. Kèm một bản PDF nháp.

*File:* Paper/IMPROVEMENTS.md, Paper/tex/draft/main_specmirror_v9.pdf

### 42. Ghi lại ý tưởng áp dụng quan điểm của

*Yêu cầu:* Ghi lại ý tưởng áp dụng quan điểm của một bài nói thực hành, rằng sự hiểu của con người mới là điểm nghẽn, vào hướng phát triển của dự án.

*Việc đã làm:* Thêm một ghi chú ý tưởng (60 dòng) với 5 đề xuất xếp theo giá trị và chi phí. (1) Đóng khung lại động cơ: khôi phục khả năng tham gia của con người, không chỉ kiểm tra. (2) Dùng tập mệnh đề tái dựng làm bộ sinh câu đố có căn cứ; đáp án lấy từ kiểm tra phi mô hình hoặc từ sự đồng thuận của các bộ sinh độc lập, thay vì để cùng một mô hình tự chấm. (3) Coi đặc tả tái dựng là tài liệu dùng chung cho cả nhóm. (4) Đo đường cong trôi ý định như một chỉ số nợ nhận thức. (5) Demo so sánh khác biệt giữa mã và các bản tái sinh. Kèm phần lưu ý rủi ro; cập nhật INDEX.md.

*File:* Paper/idea-notes/litt-understanding-applications.md, Paper/idea-notes/INDEX.md

### 43. Kiểm toán kỹ thuật toàn bộ bài báo, nhất

*Yêu cầu:* Kiểm toán kỹ thuật toàn bộ bài báo, nhất là các khẳng định lý thuyết then chốt; kiểm chứng hình thức những chỗ nghi sai và đề xuất kế hoạch sửa theo tầng.

*Việc đã làm:* Tạo báo cáo kiểm toán (623 dòng) với sáu phát hiện kỹ thuật mới T1–T6, trong đó ba phát hiện được kiểm chứng bằng Lean 4 (file .lean 127 dòng). Thứ nhất, cận soundness của Observation 1 không còn đúng dưới luật ngưỡng thực sự được cài đặt. Thứ hai, δ^K đánh giá thấp xác suất bỏ sót của kênh tái sinh khoảng 5.5 lần. Thứ ba, phép quét K đang lẫn kích thước panel với độ chặt của luật quyết định. Báo cáo đề xuất kế hoạch sửa theo tầng: sửa tính đúng đắn, rồi sắp xếp lại đóng góp, rồi chạy thí nghiệm mới.

*File:* AUDIT-*.md, Paper/reviews/audit-lean/SpecMirrorAudit.lean

### 44. Xây lại bài báo quanh một lý thuyết dự

*Yêu cầu:* Xây lại bài báo quanh một lý thuyết dự đoán được số đo (mixture of sound experts) thay vì chạy theo kết quả; sửa luật đa số trong code cho khớp lý thuyết, tái cấu trúc phần Discussion và đánh bóng văn phong.

*Việc đã làm:* Đổi tiêu đề và viết lại formulation.tex. Def 1 định nghĩa sound expert bằng hai tỉ lệ lỗi: chấp nhận ε và bác bỏ β. Thm 1 thay Observation 1 bằng cận tham số theo τ, đúng với luật γ≥τ. Thm 2 (luật grain) chứng minh cận trên và dự đoán recall của B1 là 0.957, so với số đo 0.96. Thm 3 đưa ra ngân sách báo động khoảng 0.02. Thm 4 nêu thế tiến thoái lưỡng nan của judge. Cor 5 dự đoán trước kết quả 0/64 ở họ held-out. Eq. regenmiss thay δ^K bằng đuôi nhị thức. Về code: router.regen_majority dùng đa số nghiêm ngặt (sum*2>k), thêm harness run_judge_frontier.py. Discussion mới gom toàn bộ hạn chế. Chú thích tối đa 3 dòng; gạch ngang chêm giảm từ 12.6 xuống 4.4 trên 1k từ; check_consistency.py viết lại thành 215 bất biến; 198 test đạt. Thêm 01-danh-sach-thi-nghiem.md.

*File:* Paper/tex/formulation.tex, Paper/tex/experiments.tex, Paper/tex/discussion.tex, Paper/tex/intro.tex, Paper/tex/method.tex, Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/check_consistency.py, specmirror/specmirror/router.py, specmirror/specmirror/harness/run_judge_frontier.py, specmirror/tests/test_router.py, 01-danh-sach-thi-nghiem.md

### 45. Viết lại phần kết luận theo chuẩn bài báo

*Yêu cầu:* Viết lại phần kết luận theo chuẩn bài báo phương pháp (khép lại rồi mở rộng, để hướng tương lai dẫn dắt), và ghép hai bảng kết quả RQ1 hẹp thành một float đặt cạnh nhau.

*Việc đã làm:* Kết luận được viết lại thành 371 từ, chia 3 đoạn (182/106/83). Đoạn 1 nêu lại khẳng định ở mức khái niệm cao hơn, kèm ba hệ quả mà phần tóm tắt không đủ chỗ trình bày. Đoạn 2 mở đầu bằng hướng tương lai; mỗi hướng gắn với hạn chế mà nó giải quyết. Đoạn cuối giữ cam kết phát hành SpecDrift-Bench. Kết luận không có tham chiếu chéo, trích dẫn, số liệu hay gạch đầu dòng. Gate thêm 18 bất biến (mục D4) để kết luận không trôi thành một phần kết quả thứ hai, nâng tổng lên 233. Bảng kết quả chính RQ1 và bảng conformance/anomaly được ghép trong tab_rq1pair.tex; hai file bảng cũ chỉ còn là mảnh tabular.

*File:* Paper/tex/conclusion.tex, Paper/check_consistency.py, Paper/tables/tab_rq1pair.tex, Paper/tables/tab_main.tex, Paper/tables/tab_conform.tex, Paper/tex/experiments.tex

### 46. Tách rõ phần bài toán và phần giải pháp

*Yêu cầu:* Tách rõ phần bài toán và phần giải pháp, rút toàn bộ nội dung hạn chế ra một file riêng, và thiết kế lại hai hình chính của bài.

*Việc đã làm:* Mục 3 Problem Formulation nay chỉ còn bài toán: preliminaries, thang ý định, bốn kiểu thất bại, bốn yêu cầu R1–R4 dạng danh sách. Mục 4 đổi tên thành Methodology, chứa lý thuyết sound expert, sáu thành phần, thuật toán và phân tích chi phí. Thêm macro \comp vẽ nhãn C1..C6. Toàn bộ hạn chế và mối đe doạ được giữ nguyên trong LIMITATIONS.md (252 dòng); bốn tiểu mục Discussion được comment lại thay vì xoá. Hình 1 được dựng lại (một hàm sạch, năm mệnh đề, hai bộ kiểm tra); Hình 2 thành pipeline theo giai đoạn. Ghép thêm bốn cặp float đặt cạnh nhau bằng \captionof. Gate kiểm tra counter bảng/hình, tổng 253 bất biến. 01-danh-sach-thi-nghiem.md mở rộng thành phiếu giao việc gồm 8 nhiệm vụ.

*File:* Paper/tex/formulation.tex, Paper/tex/method.tex, Paper/tex/discussion.tex, Paper/tex/conclusion.tex, Paper/figures/fig_teaser.tex, Paper/figures/fig_overview.tex, Paper/figures/fig_arch_pair.tex, Paper/figures/fig_shapley_pair.tex, Paper/tables/tab_rq3pair.tex, Paper/check_consistency.py, LIMITATIONS.md, 01-danh-sach-thi-nghiem.md

### 47. Bổ sung một số nghiên cứu thực nghiệm gần

*Yêu cầu:* Bổ sung một số nghiên cứu thực nghiệm gần đây có liên quan, đặt đúng chỗ chúng củng cố lập luận, xác minh metadata và chuẩn hoá file bib; sau đó chỉ giữ những trích dẫn thực sự gánh lập luận và ẩn mã định danh tài liệu khỏi bản in.

*Việc đã làm:* Trợ lý AI thêm 5 bài và xác minh qua Crossref (tiêu đề, tác giả, số tập, số bài, năm). Một bài dùng LLM cho taint analysis trên CPG được đặt cạnh neo CPG; một bài về độ bền sinh mã đa ngôn ngữ làm đối chứng thực nghiệm cho Thm 4; một bài về prompt sinh unit test; và hai bài khác. Nâng một preprint lên bản xuất bản. Chạy khử trùng lặp và chuẩn hoá bib, chuẩn hoá chuỗi arXiv ở 11 mục. Vì BibTeX không có ký tự comment bên trong entry, trợ lý chuyển 6 mã định danh vào khối chú thích đầu file. Gate thêm 5 bất biến trên PDF đã biên dịch (không còn '??' hay '[?]', không hiển thị mã định danh), sau khi phát hiện latexmk vẫn báo thành công dù PDF còn 164 dấu '??'. Cuối cùng chỉ giữ 3 trích dẫn gánh lập luận, bỏ 2 bài mang tính trang trí; gate khẳng định đúng 3 mục, tổng 258 bất biến.

*File:* Paper/tex/ref.bib, Paper/tex/related.tex, Paper/tex/method.tex, Paper/tex/experiments.tex, Paper/check_consistency.py

### 48. Trích dẫn thêm vài bài gần đây về LLM

*Yêu cầu:* Trích dẫn thêm vài bài gần đây về LLM cho phân tích tĩnh, kiểm thử metamorphic, chiến lược prompt sinh mã, kiểm thử tuân thủ và ánh xạ mã sang kiến trúc, đặt ở nơi chúng làm thay đổi nội dung khẳng định.

*Việc đã làm:* Thêm 5 bài đã xác minh qua Crossref. Bài đánh giá khả năng LLM thay thế phát hiện lỗ hổng truyền thống được đặt cạnh neo CPG trong related work. Bài về kiểm thử metamorphic với workflow LLM đặt ở baseline RQ3. Bài về chiến lược prompt cho sinh mã bảo mật đặt cạnh Thm 4. Bài kiểm thử tuân thủ phần mềm bằng LLM. Bài ánh xạ mã nguồn sang kiến trúc bằng embedding, dùng để đối lập với kiểm tra reachability chính xác. Ứng viên thứ sáu, về sửa chương trình, bị bỏ vì không hỗ trợ khẳng định nào. Thêm [T1]{fontenc} để ký tự ogonek trong tên tác giả không làm lỗi build. Gate F3b khẳng định 5 mục được hiển thị, tổng 264 bất biến.

*File:* Paper/tex/ref.bib, Paper/tex/related.tex, Paper/tex/method.tex, Paper/tex/experiments.tex, Paper/tex/main_specmirror.tex, Paper/check_consistency.py

### 49. Danh mục tài liệu tham khảo đột nhiên không

*Yêu cầu:* Danh mục tài liệu tham khảo đột nhiên không build được nữa; hãy tìm nguyên nhân, sửa lỗi và bổ sung kiểm tra để lỗi kiểu này không lọt qua lần sau.

*Việc đã làm:* Nguyên nhân là một dòng comment trong ref.bib có chứa ký tự '@'. BibTeX hiểu đó là điểm bắt đầu một entry và dừng với lỗi ở dòng 9. Lỗi lọt qua các lần kiểm tra vì bibtex ghi lỗi vào .blg chứ không phải .log, trong khi file .bbl cũ vẫn cho ra một PDF trông bình thường với đủ 55 tài liệu. Trợ lý AI sửa comment và thêm cảnh báo không được viết '@' ở vùng đó. Gate thêm bốn bất biến G1–G4 trên log build: bibtex chạy không lỗi (đọc .blg và báo đúng dòng), mọi entry đều được resolve, .bbl có ít nhất 40 bibitem, không có '@' trước entry đầu tiên. Đã kiểm chứng bằng cách tái tạo lỗi trên một bản nháp: G1 bắt được. Tổng 268 bất biến đều đạt.

*File:* Paper/tex/ref.bib, Paper/check_consistency.py

### 50. Mã của các thí nghiệm T1/T2/T6 đã bị mất

*Yêu cầu:* Mã của các thí nghiệm T1/T2/T6 đã bị mất dù dữ liệu vẫn còn; hãy khôi phục lại code, rồi soát những chỗ có thể sinh số liệu sai mà không báo lỗi.

*Việc đã làm:* Dựng lại 3 module từ bytecode mồ côi trong __pycache__: emit_judge_frontier.py, emit_ksweep.py và emit_rq4_shapley.py (đầu ra --per-slice trùng khớp từng byte). Đóng bốn bẫy sinh số liệu sai âm thầm. (1) regeneration.py cắt generators[:K], nên chạy K=5 thực chất là K=3; nay từ chối K lớn hơn số bộ sinh. (2) --k trong run_rq3_seeds.py có kiểu int, khiến quét ba giá trị K chỉ chạy một; nay đổi sang append. (3) Bước migrate seed-0 nhập lại các hàng K chẵn từ luật cũ; nay bỏ qua các hàng này. (4) --per-slice bị bỏ qua và ghi đè tab_shapley.tex; nay cần --force. Sửa bdd.py/prd.py để lỗi pytest trả về UNVERIFIABLE thay vì VIOLATED. Sửa harness judge frontier (lỗi gọi build_backbone, thêm --workers). Ước lượng delta nay gộp các bản ghi lặp thay vì loại trùng lặp, vì 130/260 bản ghi lặp cho kết quả ngược nhau. Kết quả: δ̂=0.6201, thứ tự K=2>K=1>K=3 khớp dự đoán. 199 test đạt.

*File:* specmirror/specmirror/experts/bdd.py, specmirror/specmirror/experts/prd.py, specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/harness/emit_judge_frontier.py, specmirror/specmirror/harness/emit_ksweep.py, specmirror/specmirror/harness/emit_rq4_shapley.py, specmirror/specmirror/harness/run_judge_frontier.py, specmirror/specmirror/harness/run_rq3_seeds.py, specmirror/tests/test_experts_bdd.py

### 51. So sánh trong RQ1 hiện chỉ có khoảng bootstrap

*Yêu cầu:* So sánh trong RQ1 hiện chỉ có khoảng bootstrap; hãy chạy kiểm định ghép cặp (Wilcoxon, Cliff's delta, hiệu chỉnh Holm) mà module thống kê đã viết sẵn nhưng chưa dùng tới.

*Việc đã làm:* Thêm harness emit_rq1_significance.py. Một đơn vị được đánh dấu khi có mệnh đề ANOMALY hoặc VIOLATION; nhãn thật lấy theo nhãn của đơn vị; ghép cặp theo unit_id; bỏ những đơn vị chỉ một phương pháp thấy. Kết quả trên 69 đơn vị, SpecMirror đạt 0.870: B1 0.609 (p_adj 0.0017), B2 0.638 (p_adj 0.0075), B6 0.667 (p_adj 0.0121), đều là hiệu ứng nhỏ. B4 hoà trên cả 69 đơn vị nên không phân biệt được. B5 chênh 10 điểm nhưng không có ý nghĩa thống kê (p_adj 0.13). Sửa lỗi holm_bonferroni coi NaN như một số, khiến B4 nhận p_adj 0.0100 giả; các so sánh không xác định nay bị loại khỏi họ kiểm định, có test hồi quy đi kèm. Viết bản kế hoạch thực nghiệm đã chỉnh sửa. 203 test đạt.

*File:* specmirror/specmirror/harness/emit_rq1_significance.py, specmirror/tests/test_emit_rq1_significance.py, EXPERIMENTS-PLAN-*.md

### 52. Chạy phép quét grain để kiểm định Theorem 2(a)

*Yêu cầu:* Chạy phép quét grain để kiểm định Theorem 2(a) theo kích thước đơn vị, nhưng chỉ trên lưới mà dữ liệu thực sự hỗ trợ.

*Việc đã làm:* Thêm emit_grain_sweep.py. Đơn vị sạch lớn nhất chỉ có 7 mệnh đề, nên muốn có k=8 và k=12 thì phải gộp mệnh đề từ các đơn vị khác nhau. Các mệnh đề đó gần như độc lập và sẽ tạo ra phản ví dụ giả, vì vậy lưới dừng ở k∈{2,3,4,5} với 40/39/35/29 đơn vị. Kết quả cho sáu phương pháp ở bốn grain, khoảng tin cậy từ 1000 lần lấy mẫu lại: số đo nằm tại hoặc dưới đường 1-(1-f)^k ở cả 24 ô (SpecMirror k=5: 0.161/0.175; B1: 0.695/0.723). Trợ lý AI ghi nhận rằng lấy mẫu siêu bội có liên hệ âm nên có thể đẩy ước lượng vượt đường cong; do đó điều kiện vi phạm đòi cả cận dưới của khoảng tin cậy phải vượt dự đoán. B4 trùng với SpecMirror ở mọi grain. 209 test đạt.

*File:* specmirror/specmirror/harness/emit_grain_sweep.py, specmirror/tests/test_emit_grain_sweep.py

### 53. Phương trình xác suất bỏ sót của kênh tái

*Yêu cầu:* Phương trình xác suất bỏ sót của kênh tái sinh đang dùng ngưỡng khác với code; hãy sửa cho khớp luật đa số nghiêm ngặt và cập nhật phần giải thích, đồng thời bổ sung kết quả frontier của judge.

*Việc đã làm:* Sửa Eq. (regenmiss) trong method.tex từ ngưỡng ceil(K/2) sang đa số nghiêm ngặt floor(K/2)+1, như router.regen_majority và Algorithm 1 đang dùng; hai ngưỡng này khác nhau ở mọi K chẵn. Sửa lời giải thích về tính không đơn điệu: với đa số nghiêm ngặt, panel chẵn đòi tỉ lệ đồng thuận cao hơn nên bỏ sót ít hơn, khớp với số đo eps_reg 0.620/0.384/0.677 tại K=1/2/3. Frontier T1 hoàn tất với DeepSeek-V3 và GPT-4o-mini trên khoảng 306 đơn vị (9,213 bản ghi). Không chế độ nào nằm trong ngân sách 0.0213, nên Thm 4(c) vẫn đứng vững. Riêng dự đoán rằng self-consistency làm giảm β không còn đúng ở quy mô đầy đủ.

*File:* Paper/tex/method.tex

### 54. Bảng độ nhạy theo K đang in số của

*Yêu cầu:* Bảng độ nhạy theo K đang in số của nhánh +static trong khi văn bản nói báo cáo nhánh free-form; hãy sửa bảng và phần diễn giải cho đúng với số đo.

*Việc đã làm:* tab_sensitivity nay báo cáo nhánh free-form dưới luật đa số nghiêm ngặt, 5 seed, N=158/158, kèm dự đoán không tham số. Với K=1: recall 0.649, FA 0.330, precision 0.66. K=2: 0.691/0.451/0.61. K=3: 0.563/0.180/0.76. eps_reg dự đoán lần lượt là 0.620/0.384/0.677. Văn xuôi được viết lại: recall và báo động giả đi cùng chiều vì kênh báo khi panel không tái tạo được mệnh đề; K=3 là điểm vận hành chọn theo precision. Trong run_rq3_seeds.py, mỗi hàng nay ghi kèm luật đã sinh ra nó; _load loại những hàng K chẵn không chứng minh được là có sau bản sửa và báo số hàng bị loại. 209 test đạt.

*File:* Paper/tables/tab_sensitivity.tex, Paper/tex/experiments.tex, specmirror/specmirror/harness/run_rq3_seeds.py

### 55. Bảng tab_decouple vẫn còn dòng K=2 đo theo luật

*Yêu cầu:* Bảng tab_decouple vẫn còn dòng K=2 đo theo luật đa số cũ (>= K/2). Hãy đo lại các dòng K=2 theo luật nghiêm ngặt mới và sửa câu RQ3 đang trộn hai tỉ lệ báo động giả khác nhau.

*Việc đã làm:* Trợ lý AI xác định hai luật trùng nhau ở K lẻ nên K=1 và K=3 giữ nguyên, chỉ xoá và đo lại K=2. Nhánh free-form K=2: recall 0.50 -> 0.69 [0.61,0.76], false alarm 0.15 -> 0.46 [0.38,0.53], precision giảm 0.77 -> 0.60, giải thích vì sao K=3 mới là điểm vận hành. Nhánh +static tạm chỉ hiện ở K bất biến theo luật trong khi chờ chạy lại. Tách hai tỉ lệ 0.18 (trung bình 5 seed) và 0.19 (một seed) trong câu RQ3. Gate xanh ở 268 bất biến.

*File:* Paper/tables/tab_decouple.tex, Paper/tex/experiments.tex

### 56. Nhãn mức mệnh đề (T5) đang dự kiến để

*Yêu cầu:* Nhãn mức mệnh đề (T5) đang dự kiến để người gán nhãn phán đoán bằng mắt. Hãy tìm cách neo nhãn vào bằng chứng thực thi được (so mutant với lời giải chuẩn) và viết công cụ gán nhãn, đo độ đồng thuận, chấm lại P/R/F1.

*Việc đã làm:* Viết export_clause_witnesses.py chạy song song mutant và lời giải chuẩn trên tới ~900 input để lấy tập input mà mutant sai; đo trên 28 unit lỗi: tỉ lệ phân kỳ 0.65%–100% (trung vị 98.5%), 103/144 mệnh đề nằm trong unit không đổi kiểu output, 33 trong unit mà mutant ném ngoại lệ. Ví dụ is_prime_bug chỉ sai ở n=1 nhưng cả 5 mệnh đề bị gán nhãn violated. Thêm merge_clause_labels.py (đồng thuận giữa hai lượt hẹp, độ nhạy luật hẹp/rộng), emit_clause_gt.py chấm lại theo hai nguồn nhãn, và sửa cohens_kappa trả nan thay vì 0.0 khi chỉ một lớp, kèm test. 213 test pass.

*File:* specmirror/specmirror/harness/export_clause_witnesses.py, specmirror/specmirror/harness/merge_clause_labels.py, specmirror/specmirror/harness/emit_clause_gt.py, specmirror/specmirror/metrics/bootstrap.py, specmirror/specmirror/metrics/__init__.py, specmirror/tests/test_stats.py

### 57. Kiểm tra lại luật unit-recall của Định lý 2(b)

*Yêu cầu:* Kiểm tra lại luật unit-recall của Định lý 2(b): con số 0.957 cho B1 dường như ngầm giả định m=1. Viết công cụ đánh giá luật này với m đo được thay vì giả định.

*Việc đã làm:* Thêm emit_recall_law.py đánh giá luật theo ba cách: per-unit (K và m riêng từng unit rồi lấy trung bình), plug-in tại giá trị trung bình, và m=1 như bản thảo. Với nhãn suy diễn hiện tại: B1 r=0.875, f=0.228, m_bar=5.14=K, đo 0.964, per-unit dự đoán 0.999, còn m=1 cho 0.956, cho thấy sự khớp đã công bố là sản phẩm của một m mà dữ liệu bác bỏ. Có cờ --induced để tái lập baseline; mặc định dùng nhãn mệnh đề thật và ước lượng lại r, f.

*File:* specmirror/specmirror/harness/emit_recall_law.py

### 58. Chạy gán nhãn 144 mệnh đề theo cả luật

*Yêu cầu:* Chạy gán nhãn 144 mệnh đề theo cả luật hẹp và luật rộng dựa trên witness, đo độ đồng thuận, rồi tính lại F1 mức mệnh đề và luật recall với m thực đo. Đưa thư mục nhãn vào git.

*Việc đã làm:* Gán nhãn qua ba lượt độc lập (hai hẹp, một rộng). Đồng thuận hai lượt hẹp: raw 0.972, kappa 0.943, 4 tranh chấp; hẹp vs rộng: kappa 0.595. Mức F1 baseline mạnh nhất B5 so với SpecMirror: nhãn suy diễn +0.199, rộng +0.022, hẹp -0.147, tức lợi thế của các giám khảo LLM biến mất dưới cả hai luật; precision giám khảo tụt từ 0.73–0.80 xuống 0.46–0.52. Với nhãn hẹp m_bar=3.35 và dạng per-unit của Định lý 2(b) khớp đo đạc trong 0.032 cho cả 6 phương pháp. Theo dõi data/labels/ trong git; 215 test pass.

*File:* specmirror/.gitignore, specmirror/data/labels/clause_gt.jsonl, specmirror/data/labels/clause_gt_broad.jsonl, specmirror/data/labels/clause_gt_disputed.jsonl, specmirror/data/labels/clause_gt_template.jsonl, specmirror/data/labels/clause_text.jsonl, specmirror/data/labels/clause_witnesses.jsonl, specmirror/data/labels/passes.json

### 59. Sửa những chỗ bài báo mô tả sai về

*Yêu cầu:* Sửa những chỗ bài báo mô tả sai về chính nó: trọng số router, ngưỡng sàn 0.24, bất biến gate đang ghim con số m=1, và file LIMITATIONS. Đồng thời khôi phục dòng K=2 của nhánh +static khi lượt chạy lại xong.

*Việc đã làm:* Bốn sửa lỗi thực tế: experiments.tex không còn khẳng định sai số chấp nhận 0.25 là trọng số router (types.py hardcode exec 0.03/dec 0.07/arch 0.10), nói rõ trên corpus này mỗi mệnh đề chỉ được định tuyến tới đúng một expert (346/346). Ngưỡng 0.24 được nêu rõ quy ước và tab_prevalence thêm cột P@1% lan truyền khoảng tin cậy (.03/.14/.15/.24). check_consistency.py không còn ghim 0.957 mà kiểm tra theo m được văn bản nêu, thêm bất biến buộc nêu m. LIMITATIONS.md bỏ lời trấn an sai. Khôi phục dòng +static K=2: recall 0.935, false alarm 0.451. Gate 269 bất biến.

*File:* LIMITATIONS.md, Paper/check_consistency.py, Paper/tables/tab_decouple.tex, Paper/tables/tab_prevalence.tex, Paper/tex/experiments.tex

### 60. Script kiểm tra nhất quán đang coi dòng \input

*Yêu cầu:* Script kiểm tra nhất quán đang coi dòng \input bị comment là vẫn được nối vào bài. Sửa để gate đọc bản đã bỏ comment và kiểm tra rằng các khẳng định còn hiệu lực không dựa vào bảng đã bị ẩn.

*Việc đã làm:* check_consistency.py giờ dùng view đã bỏ comment (_live) cho mọi kiểm tra nối dây; xác minh bằng cách comment input của tab_eps thì gate chuyển đỏ. Lộ ra bốn bảng bị ẩn (tab_heldout, tab_staticquery, tab_failure, tab_abstain). Thêm nhóm C2b ghi nhận mỗi bảng ẩn hỗ trợ khẳng định nào và chặn khẳng định đó còn hiệu lực. Ngay lập tức bắt được câu trong method.tex nói một mục đo được cả hai nửa của hệ quả closed-world; văn bản giờ chỉ khẳng định nửa thực sự được đo. Gate còn 266 bất biến (bỏ 8 kiểm tra rỗng, thêm 5 kiểm tra thật).

*File:* Paper/check_consistency.py, Paper/tex/method.tex

### 61. Đưa các kết quả đo mới vào bản thảo

*Yêu cầu:* Đưa các kết quả đo mới vào bản thảo: ground truth mức mệnh đề, kiểm định cặp cho RQ1, và biên giới của giám khảo LLM. Các kết quả âm thì ghi vào LIMITATIONS.md.

*Việc đã làm:* Thêm mục sec:exp-clausegt với tab_clausegt gộp cả ba chế độ nhãn (lợi thế F1 baseline +0.199 -> +0.022 -> -0.147). Thêm tab_rq1sig dùng Wilcoxon, Cliff's delta, Holm-Bonferroni trên 69 unit ghép cặp: B4 hoà toàn bộ, khoảng cách 10 điểm của B5 không có ý nghĩa thống kê, mọi hiệu ứng đều ở mức small. Thêm sec:exp-frontier với tab_frontier: 6 điểm trên hai họ mô hình, 9,213 bản ghi, không điểm nào chấp nhận được, tốt nhất vượt ngân sách 0.0213 tới 5.9 lần. Thêm câu về grain sweep (24 ô đều thoả). LIMITATIONS.md ghi các kết quả âm của RQ4. Gate 272 bất biến.

*File:* LIMITATIONS.md, Paper/tables/tab_clausegt.tex, Paper/tables/tab_frontier.tex, Paper/tables/tab_rq1sig.tex, Paper/tex/experiments.tex, specmirror/specmirror/harness/emit_clause_gt.py, specmirror/specmirror/harness/emit_rq1_significance.py

### 62. Đo xem code property graph sai thế nào trên

*Yêu cầu:* Đo xem code property graph sai thế nào trên mã Python thật, vì eps_arch ~ 0 chỉ đo trên corpus tổng hợp. Ghi kết quả vào LIMITATIONS.md.

*Việc đã làm:* Thêm measure_cpg_fidelity.py đo đầy đủ (không lấy mẫu) trên 5,340 call site trong 317 file không phải test, chỉ xét cạnh CALLS của build_cpg. Recall 0.993 (chỉ 35 lời gọi dạng f()() không sinh cạnh), precision là khoảng [0.764, 0.981]: trong 1,191 cạnh nội module có 512 tên trần, 398 self.f(), 258 x.f() đúng tuỳ kiểu, 23 va chạm tên. Dự đoán ban đầu (precision gần 1, recall thấp) bị đảo ngược. Một lần cắt trước chấm tất cả lời gọi thuộc tính là va chạm (0.430) đã được sửa. Thêm test ghim bốn tầng; 222 test pass.

*File:* LIMITATIONS.md, specmirror/specmirror/calibration/measure_cpg_fidelity.py, specmirror/tests/test_cpg_fidelity.py

### 63. Cập nhật file kế hoạch thí nghiệm: đánh dấu

*Yêu cầu:* Cập nhật file kế hoạch thí nghiệm: đánh dấu tám tác vụ đã xong và ghi lại cách giải quyết các quyết định mở D1–D6.

*Việc đã làm:* Cập nhật EXPERIMENTS-PLAN: D3 và D6 hoá ra bị dữ liệu và mã quyết định chứ không còn mở; D4 và luật precision của D6 được xử lý bằng cách đo dưới cả hai luật và báo cáo cả hai, loại bỏ rủi ro chọn luật sau khi biết kết quả. Chỉ còn D7 (bảng nào giữ trong bản thảo) chờ tác giả quyết định.

*File:* 03-ke-hoach-chay-lai.md

### 64. Thu hẹp phạm vi khẳng định soundness của Định

*Yêu cầu:* Thu hẹp phạm vi khẳng định soundness của Định lý 1 trong abstract và method, thêm bất biến để gate bắt được loại lỗi này, và làm mới manifest checksum của dữ liệu.

*Việc đã làm:* abstract.tex và method.tex được sửa để nói thm:panel chỉ giới hạn bước CHECK, không phải toàn pipeline (bước tái dựng mệnh đề cũng là mô hình ngôn ngữ, nên sai số bác bỏ đo được là 0.045). Thêm bất biến E9 buộc mọi khẳng định rằng báo động giả là bất khả phải kèm phạm vi; ghi lại hai phiên bản đầu bị rỗng/quá rộng và phiên bản 3 khớp theo hình dạng câu trên văn bản đã chuẩn hoá khoảng trắng, xác minh bằng cách gỡ hedge thấy gate đỏ. Tạo lại MANIFEST.sha256 trên 27 store. Gate 273 bất biến.

*File:* Paper/check_consistency.py, Paper/tex/abstract.tex, Paper/tex/method.tex

### 65. Nhãn mệnh đề đã sửa làm thay đổi tỉ

*Yêu cầu:* Nhãn mệnh đề đã sửa làm thay đổi tỉ lệ dương tính giả f, nhưng các khẳng định dẫn xuất từ f trong phần grain-law chưa cập nhật. Hãy tính lại và sửa văn bản cho nhất quán.

*Việc đã làm:* Đo f và k* dưới hai chế độ nhãn: SpecMirror f 0.045 -> 0.046 (k* 15.2 -> 14.6), còn các giám khảo B1/B2/B5/B6 tăng mạnh (vd. B1 0.228 -> 0.359, k* 2.7 -> 1.6). Cận một phía của thm:grain vẫn đúng, nhưng mức sai lệch khoảng 29% chỉ đúng với nhãn suy diễn; nhãn sửa cho sai lệch 34–108% với giám khảo, ~22% với SpecMirror. Văn bản nêu rõ chế độ nhãn và hai khoảng. Thêm bất biến E10 buộc đoạn dẫn xuất từ f phải trỏ tới mục đo khác biệt giữa hai chế độ. Gate 274 bất biến.

*File:* Paper/check_consistency.py, Paper/tables/tab_aggregation.tex, Paper/tex/experiments.tex

### 66. Sửa lỗi định tuyến kênh regeneration (đang được gọi

*Yêu cầu:* Sửa lỗi định tuyến kênh regeneration (đang được gọi cho mọi mệnh đề kể cả khi không có test), tách confound trong phân tích Shapley giữa regeneration và kênh cấu trúc, và thêm kiểm tra cho các bảng mới.

*Việc đã làm:* RegenerationExpert có thêm domain(); pipeline.py truyền sigma_R=None ngoài miền, để gate rơi về kênh native thay vì biến (HOLDS, NOT_REPRO) thành ANOMALY. Trong run_rq4_shapley/emit_rq4_shapley, 'reg' và 'struct' thành hai người chơi riêng (32 coalition). Thêm guard A6 kiểm tra tab_clausegt, tab_rq1sig, tab_frontier tự nhất quán (F1 từ P,R; p Holm >= p thô; admissibility từ eps, beta). Phát hiện regex _STRIP khớp hai dấu backslash làm bỏ qua mọi ô in đậm; sửa xong thêm 6 kiểm tra thật, cả 5 đột biến bị bắt. Gate 306 bất biến.

*File:* Paper/check_consistency.py, specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/harness/emit_rq4_shapley.py, specmirror/specmirror/harness/run_rq4_shapley.py, specmirror/specmirror/pipeline.py

### 67. Lượng hoá hai xấp xỉ mà phương trình regenmiss

*Yêu cầu:* Lượng hoá hai xấp xỉ mà phương trình regenmiss dựa vào: giả định tỉ lệ tái tạo delta đồng nhất giữa các mô hình và tính bất định khi đo lặp.

*Việc đã làm:* Đo delta theo từng dòng mô hình: 0.604, 0.641, 0.706. Thêm luật Poisson-binomial chính xác bằng tích chập O(K^2) trong emit_ksweep.py: K=1 sai khác -0.012, K=2 -0.003, K=3 +0.043; thứ tự K=2 > K=1 > K=3 vẫn giữ. Về bất định: 130/260 khoá đo hai lần tự mâu thuẫn, delta_hat dao động 0.6200–0.6247 tuỳ cách giải quyết, hẹp hơn khoảng tin cậy nên gộp là an toàn. experiments.tex ghi rõ độ lớn xấp xỉ. Thêm test ghim các tính chất (trùng binomial khi tỉ lệ bằng nhau, hướng Jensen). 225 test pass.

*File:* Paper/tex/experiments.tex, specmirror/specmirror/harness/emit_ksweep.py, specmirror/tests/test_metrics.py

### 68. Chốt quyết định D7 về bảng nào giữ trong

*Yêu cầu:* Chốt quyết định D7 về bảng nào giữ trong bài bằng một quy tắc, và ghi lại sự cố store rq3_seeds bị thay thế dữ liệu như một vấn đề còn mở thay vì đoán nguyên nhân.

*Việc đã làm:* Quy tắc D7: kết quả làm THAY ĐỔI khẳng định thì vào bài (tab_clausegt, tab_rq1sig, tab_frontier), XÁC NHẬN thì để bổ sung (grain sweep, recall law, K-sweep), MÂU THUẪN thì vào LIMITATIONS.md (Shapley theo lát, độ trung thực CPG). Sự cố: dữ liệu K=2 trước luật nghiêm ngặt lọt vào rq3_seeds.jsonl hai lần, lần hai (2,455 dòng so với 2,497) không giải thích được nên ghi là mở. Biện pháp: mọi dòng mang luật đã sinh ra nó và _load loại dòng K chẵn không chứng minh được. Xác minh 1580 dòng K=2 đều 'strict'.

*File:* 03-ke-hoach-chay-lai.md

### 69. Sau khi sửa lỗi định tuyến và tách confound

*Yêu cầu:* Sau khi sửa lỗi định tuyến và tách confound, chạy lại Shapley RQ4, cho hình vẽ đọc dữ liệu thay vì hardcode, sửa guard A5, rồi viết lại phần văn bản RQ4 theo phân chia mới.

*Việc đã làm:* Chạy đủ 32 coalition x 62 unit = 1,984 ô. Phân chia mới: exec +0.169 (32%), arch +0.161 (30%), reg +0.161 (30%), struct +0.040 (8%), v_grand 0.774 -> 0.935, thay cho 43/35/22 cũ bị thổi phồng do hai nguyên nhân cộng dồn. Lát layered: phi_reg từ -0.250 về 0. gen_measured_figs.fig_shapley đọc rq4_shapley.jsonl và neo đường dẫn theo __file__. A5 giờ parse phi từ float, kiểm tra tổng bằng 1 và stub khớp float, có mutation test. experiments.tex viết lại: không expert nào chi phối. Gate 312 bất biến.

*File:* LIMITATIONS.md, Paper/check_consistency.py, Paper/figures/gen_measured_figs.py, Paper/figures/fig_shapley.png, Paper/figures/fig_shapley_pair.tex, Paper/tables/tab_shapley.tex, Paper/tex/experiments.tex, specmirror/specmirror/harness/emit_rq4_shapley.py

### 70. Rà soát lại xem bản sửa lỗi định tuyến

*Yêu cầu:* Rà soát lại xem bản sửa lỗi định tuyến có ảnh hưởng tới RQ3 và tới định nghĩa hình thức trong method không; sửa các định nghĩa, bảng gate, thuật toán, và chạy lại RQ3 để kết luận.

*Việc đã làm:* Lượt kiểm toán phát hiện 35.1% mệnh đề RQ3 không có test_code. Sửa method.tex (bỏ khẳng định mọi mệnh đề đều có kiểm tra regeneration, Thuật toán 1 kiểm tra miền, def:gate ba giá trị với hàng bot), tab_gate thêm cột thứ ba; thêm bất biến E11 và test hồi quy; domain() kiểm tra cả self._regens. Chạy lại RQ3: 0/4,740 cờ thay đổi, vì 79/79 mệnh đề thiếu test cũng có sigma_N = unverifiable nên vốn đã abstain. Lỗi thật chỉ ở mệnh đề kiến trúc. Số RQ3 giữ nguyên (recall 0.649/0.691/0.563 ở K=1/2/3); thêm test ghim phân biệt này, dọn docstring/caption cũ. 228 test pass, gate 317.

*File:* Paper/check_consistency.py, Paper/tables/tab_gate.tex, Paper/tex/method.tex, Paper/tex/experiments.tex, Paper/figures/fig_shapley.tex, specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/gate.py, specmirror/tests/test_regeneration.py, specmirror/tests/test_pipeline_rq3.py, specmirror/specmirror/harness/emit_rq4_shapley.py, specmirror/specmirror/harness/run_rq4_shapley.py, specmirror/specmirror/metrics/compute.py, LIMITATIONS.md, 03-ke-hoach-chay-lai.md

### 71. Độ chính xác grand-coalition được trích ở ba chỗ

*Yêu cầu:* Độ chính xác grand-coalition được trích ở ba chỗ khác nhau nhưng không có gì ràng buộc chúng. Thêm kiểm tra để ba chỗ luôn khớp nhau.

*Việc đã làm:* Thêm guard A7 trong check_consistency.py liên kết giá trị grand-coalition ở caption float, đoạn văn RQ4 và stub dạng comment mà gate parse, neo theo stub. Giá trị này đã đổi 0.774 -> 0.935 khi sửa lỗi định tuyến, và trước đây cập nhật thủ công là lý do phân chia 43/35/22 tồn tại ở bốn chỗ. Đã mutation-test cả hai chiều. Gate tăng lên 320 bất biến.

*File:* Paper/check_consistency.py

### 72. Viết một script trả lời câu hỏi thí nghiệm

*Yêu cầu:* Viết một script trả lời câu hỏi thí nghiệm đã xong chưa bằng cách mở các store và đếm dòng theo đúng tiêu chí chấp nhận của từng tác vụ, thay vì dựa vào trí nhớ.

*Việc đã làm:* Thêm harness/verify_experiments.py kiểm tra T1–T8: T1 6 ô, tối thiểu 291 unit; T2 15 ô x 316 unit, 5 seed mỗi K, delta 0.6201 [0.5708, 0.6690] trên 12,486 phiếu; T3 beta_exec 7/122; T4 24 ô không điểm nào vượt cận; T5 144/144 witness, kappa 0.943; T6 1,984 ô; T7 sai lệch 0.032, m_bar 3.35; T8 recall 0.993. Kết quả 26 PASS, 0 FAIL, 4 mục không kiểm tra cơ học được và được nêu tên. Phát hiện parser T7 lỗi (đã sửa) và nhãn đếm 1,526 clauses thực ra là 905 + 621.

*File:* specmirror/specmirror/harness/verify_experiments.py

### 73. Bổ sung sai số của expert regeneration E_reg vào

*Yêu cầu:* Bổ sung sai số của expert regeneration E_reg vào bảng tab_eps, nêu baseline v(empty) cho các credit Shapley, và làm cho gate bắt được lỗi biên dịch LaTeX.

*Việc đã làm:* run_measure_stats ghi sigma_R theo mệnh đề để đo E_reg trên cùng 346 mệnh đề: eps_reg 0.86 [0.79,0.93], beta_reg 0.11 [0.06,0.16], im lặng 37%, trọng số 0.14; caption giải thích vì sao eps cao. Thêm v(empty)=0.403 vào văn bản, caption và stub để các phần chia 32/30/30/8 chia khoảng cách 0.54. Sửa emit_rq1_tables không bọc lại float lên các fragment tab_main/tab_conform (gây lỗi 'Not in outer par mode' và nhãn trùng). Mục G0 của gate giờ đọc cả .log và nhãn trùng. Sửa AURC định dạng hai chữ số. Gate 322 bất biến.

*File:* Paper/check_consistency.py, Paper/tables/tab_eps.tex, Paper/tables/tab_shapley.tex, Paper/figures/fig_shapley_pair.tex, Paper/tex/experiments.tex, specmirror/specmirror/harness/emit_rq1_tables.py, specmirror/specmirror/harness/run_measure_stats.py, specmirror/specmirror/metrics/emit.py

### 74. Bất biến E11 chỉ kiểm tra hình dạng bảng

*Yêu cầu:* Bất biến E11 chỉ kiểm tra hình dạng bảng gate. Hãy kiểm tra cả nội dung tab:gate so với hàm gate.decide trong mã.

*Việc đã làm:* Lần thử đầu import trực tiếp gate.py nhưng thất bại do thiếu pydantic, nhánh except bỏ qua vẫn tính là pass nên guard rỗng. Thay bằng chuỗi ba mắt xích: harness/emit_gate_truth.py ghi tables/gate_truth.json từ decide(), test_gate.py khẳng định file khớp decide() cho cả 9 ô, và E12 so tab:gate với file. Mutation-test bốn cách (đảo holds/bot, unverifiable/repro, unverifiable/not-repro, làm hỏng file truth) đều bị bắt. E12 giờ đóng góp 11 bất biến, gate 334; 229 test pass.

*File:* Paper/check_consistency.py, Paper/tables/gate_truth.json, specmirror/specmirror/harness/emit_gate_truth.py, specmirror/tests/test_gate.py

### 75. Kiểm tra lại toàn bộ các emitter bảng xem

*Yêu cầu:* Kiểm tra lại toàn bộ các emitter bảng xem có thật sự tái tạo đúng bảng trong bài không, đặc biệt tab_unit_mbpp đang lệch so với tab_backbone.

*Việc đã làm:* Phát hiện 48 artefact chứ không phải 25, thêm hai emitter lỗi. tab_unit_mbpp xác định unit lỗi theo tên '_bug' thay vì injected == 'subtle_bug', chấm 20 unit sạch là lỗi (219/373 thay vì 199/393); tính lại: SpecMirror recall 0.82 -> 0.87, F1 0.75 -> 0.76, các giám khảo đều giảm. Thêm emit_unit_tables.py. emit_rq1_methods gọi _load() thiếu đối số nên không chạy được; đã sửa. emit_rq3_decouple đọc store một seed cũ làm hồi quy K=2; trỏ lại store 5 seed có lọc seed. Sửa chữ đậm sai và caption của tab_unit.

*File:* Paper/tables/tab_unit.tex, Paper/tables/tab_unit_mbpp.tex, Paper/tex/experiments.tex, specmirror/specmirror/harness/emit_rq1_methods.py, specmirror/specmirror/harness/emit_rq3_decouple.py, specmirror/specmirror/harness/emit_unit_tables.py

### 76. Chỉnh bố cục bài: các biểu đồ đang gần

*Yêu cầu:* Chỉnh bố cục bài: các biểu đồ đang gần vuông, legend đè lên dữ liệu, và nhiều trang có khoảng trống lớn do cấu hình float mặc định.

*Việc đã làm:* gen_measured_figs.py đưa legend của cả năm biểu đồ lên trên trục thành một hàng, đổi figsize sang 4.4x2.0 (5.2x2.3 cho waterfall), tỉ lệ khoảng 2.0–2.3:1, và sinh lại các PNG. main_specmirror.tex nới \textfraction 0.2 -> 0.06, \topfraction 0.7 -> 0.92, \floatpagefraction 0.5 -> 0.80 và nạp stfloats để float hai cột đặt được ở cuối trang. Đo trước/sau (tính cả ảnh là nội dung): khoảng trống lớn nhất 140pt -> 35.8pt; bản dựng vẫn 0 lỗi, 0 tham chiếu thiếu, 0 nhãn trùng, 0 overfull.

*File:* Paper/figures/gen_measured_figs.py, Paper/tex/main_specmirror.tex, Paper/figures/fig_aggregation.png, Paper/figures/fig_archscaling.png, Paper/figures/fig_channels.png, Paper/figures/fig_prevalence.png, Paper/figures/fig_riskcov.png, Paper/figures/fig_shapley.png

### 77. Đưa manifest checksum của các store dữ liệu vào

*Yêu cầu:* Đưa manifest checksum của các store dữ liệu vào git (đang bị .gitignore nuốt), ký lại store đã thay đổi hợp lệ và ghi rõ manifest không bao phủ những gì.

*Việc đã làm:* Sửa specmirror/.gitignore để chỉ các file MANIFEST.* được theo dõi, còn 98 MB store vẫn bị bỏ qua. Manifest cũ lỗi ở runs/measure_stats.jsonl (26 OK, 1 FAILED), do run_measure_stats đã được dạy ghi sigma_R cho hàng E_reg; ký lại và diff chỉ đúng một dòng, 26 store còn lại trùng byte. Giữ các bản attestation trước. MANIFEST.md nêu 11 file dẫn xuất (runs/tab_*.tex, *_points.json) cố ý không được phủ vì tái tạo được từ emitter. Xác minh shasum -c 27/27, gate 334 bất biến.

*File:* specmirror/.gitignore, specmirror/data/MANIFEST.md, specmirror/data/MANIFEST.sha256

### 78. Siết lại các khẳng định trong bài: nêu dự

*Yêu cầu:* Siết lại các khẳng định trong bài: nêu dự đoán trước kết quả, tách rõ kết quả mức mệnh đề và mức unit, sửa các mục tài liệu tham khảo sai khoá, và cho bảng kiểm định cặp đủ rộng.

*Việc đã làm:* Viết lại câu chữ trong abstract, intro, related, method và experiments để nêu dự đoán trước khi trình bày kết quả và tách phát hiện per-clause với per-unit. Sửa hai mục bib sai khoá (molina2024oracles, liu2026specine) và một lỗi dấu trong ref.bib. Chuyển tab_rq1sig sang bảng toàn chiều rộng table* vì nhãn Cliff's delta tràn cột, cập nhật emit_rq1_significance.py tương ứng; chỉnh tab_related.

*File:* Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/related.tex, Paper/tex/method.tex, Paper/tex/experiments.tex, Paper/tex/ref.bib, Paper/tables/tab_rq1sig.tex, Paper/tables/tab_related.tex, specmirror/specmirror/harness/emit_rq1_significance.py

### 79. Thay hai hình TikZ vẽ tay (teaser và overview)

*Yêu cầu:* Thay hai hình TikZ vẽ tay (teaser và overview) bằng ảnh PNG sinh từ prompt có tài liệu hoá, lưu lại bản TikZ cũ, rồi tinh chỉnh hình overview để bỏ dấu tích xác minh đặt sai chỗ và logo nhận diện nhà cung cấp mô hình.

*Việc đã làm:* Lưu trữ fig_overview_tikz.tex và fig_teaser_tikz.tex vào figures/archive, thay fig_teaser.tex và fig_overview.tex bằng bản nhúng PNG, thêm fig_teaser.png, fig_overview.png cùng các file prompt (fig_teaser.prompt.md, fig_overview.prompt.md) và fig_overview.refinement.prompt.md cho lượt sửa dấu tích xuất hiện quá sớm và logo mô hình. figure-redesign.md ghi hợp đồng hình, các bước tái tạo, giới hạn phạm vi caption và kết quả kiểm tra build/nhất quán không phát sinh cảnh báo bố cục mới. Chỉnh intro.tex và method.tex tham chiếu hình.

*File:* Paper/figures/fig_teaser.tex, Paper/figures/fig_overview.tex, Paper/figures/fig_teaser.png, Paper/figures/fig_overview.png, Paper/figures/fig_teaser.prompt.md, Paper/figures/fig_overview.prompt.md, Paper/figures/fig_overview.refinement.prompt.md, Paper/figures/figure-redesign.md, Paper/figures/archive/fig_overview_tikz.tex, Paper/figures/archive/fig_teaser_tikz.tex, Paper/tex/intro.tex, Paper/tex/method.tex

### 80. Thiết kế lại Hình 1 thành kịch bản backdoor

*Yêu cầu:* Thiết kế lại Hình 1 thành kịch bản backdoor đăng nhập để làm nổi bật bài toán kiểm tra trung tâm, lưu trữ hình giá trị tuyệt đối cũ, và cập nhật văn bản tham chiếu.

*Việc đã làm:* Thay hình so sánh hàm giá trị tuyệt đối bằng kịch bản ba khung: test thông thường đều pass, một token ẩn cấp quyền admin, SpecMirror phát hiện sai lệch qua các lần tái sinh độc lập. Lưu bản cũ thành fig_teaser_absolute_value (png/tex/prompt) trong archive, viết lại fig_teaser.prompt.md và thêm fig_teaser.refinement.prompt.md sửa ô mật khẩu trống. Cập nhật intro.tex, experiments.tex tham chiếu teaser và case study backdoor, làm mới phần lý do thiết kế trong figure-redesign.md, kèm bản PDF nháp đã biên dịch.

*File:* Paper/figures/fig_teaser.png, Paper/figures/fig_teaser.tex, Paper/figures/fig_teaser.prompt.md, Paper/figures/fig_teaser.refinement.prompt.md, Paper/figures/figure-redesign.md, Paper/figures/archive/fig_teaser_absolute_value.png, Paper/figures/archive/fig_teaser_absolute_value.prompt.md, Paper/figures/archive/fig_teaser_absolute_value.tex, Paper/tex/intro.tex, Paper/tex/experiments.tex

### 81. Hãy siết lại cách phát biểu đóng góp mới

*Yêu cầu:* Hãy siết lại cách phát biểu đóng góp mới của bài: trích công trình gần nhất khi định nghĩa đóng góp, và viết các kết luận thực nghiệm trực tiếp, chính xác hơn; cho phép phần kết luận có một số trích dẫn giới hạn trong bộ kiểm tra nhất quán.

*Việc đã làm:* Trợ lý AI chỉnh conclusion.tex để nêu đóng góp kèm trích dẫn công trình gần nhất, viết lại hai câu kết quả trong experiments.tex cho rõ và định lượng hơn, đồng thời nới check_consistency.py để chấp nhận một số lượng trích dẫn có giới hạn trong phần kết luận thay vì cấm hoàn toàn.

*File:* Paper/check_consistency.py, Paper/tex/conclusion.tex, Paper/tex/experiments.tex

### 82. Thay Hình 1 bằng bản teaser vẽ tay về

*Yêu cầu:* Thay Hình 1 bằng bản teaser vẽ tay về backdoor ở form đăng nhập, sửa các lỗi mà lượt phản biện giả lập đã chỉ ra, và lưu trữ bản sinh tự động cũ.

*Việc đã làm:* Thêm fig_teaser.pdf (chữ vector, là file được include) và fig_teaser.png (bản raster). Bản vẽ mới sửa các lỗi: nhánh backdoor so sánh bằng toán tử ==, form tấn công hiển thị ô mật khẩu để trống, và bước phát lại đầu vào được gắn đúng với bảng kết quả Admin/Deny. Ảnh PNG sinh tự động cũ và các prompt được chuyển vào archive/fig_teaser_generated_login.*, cập nhật figure-redesign.md. Kiểm tra: bài biên dịch được, hình hiển thị đủ chiều rộng, check_consistency.py giữ nguyên 334 bất biến.

*File:* Paper/figures/fig_teaser.pdf, Paper/figures/fig_teaser.png, Paper/figures/fig_teaser.tex, Paper/figures/figure-redesign.md, Paper/figures/archive/

### 83. Chỉnh bố cục bản thảo: cho teaser và các

*Yêu cầu:* Chỉnh bố cục bản thảo: cho teaser và các bảng tham chiếu vừa một cột, thu gọn khoảng cách quanh khung thuật toán mà không làm hỏng tham chiếu chéo, và thu nhỏ cỡ chữ của Thuật toán 1.

*Việc đã làm:* Trợ lý AI điều chỉnh fig_teaser.tex, tab_notation.tex và tab_related.tex để vừa độ rộng một cột. Trong method.tex, bọc khối algorithm trong một figure có \vspace chỉnh được khoảng cách trên/dưới, dùng captionsetup{type=algorithm} để \autoref vẫn in đúng nhãn thuật toán, và thêm \scriptsize cho Thuật toán 1. main_specmirror.tex thêm macro \removelatexerror để cho phép đặt algorithm[H] bên trong figure.

*File:* Paper/figures/fig_teaser.tex, Paper/tables/tab_notation.tex, Paper/tables/tab_related.tex, Paper/tex/main_specmirror.tex, Paper/tex/method.tex

### 84. Viết lại toàn bộ bài theo khung giới hạn

*Yêu cầu:* Viết lại toàn bộ bài theo khung giới hạn 15.000 từ với tóm tắt có cấu trúc, tách bằng chứng phụ sang một tài liệu bổ sung độc lập, viết lại các phần chính và sửa các lỗi lý thuyết mà vòng phản biện giả lập thứ ba nêu ra.

*Việc đã làm:* Tái cấu trúc còn 14.855 từ (đếm bằng count_words.py mới: văn xuôi + 200/float + tài liệu tham khảo), tóm tắt có cấu trúc Context/Objectives/Methods/Results/Conclusion 298 từ, năm từ khóa. Chuyển bảng gate, hiệu năng, độ nhạy, case study, thảo luận sang supplement.tex (xr-hyper, đánh số S). Viết lại intro, related, formulation (thêm problem statement), method (9 tiểu mục), experiments (mỗi tiểu mục một file). Sửa Thm 1(a) thành union bound, Thm 3 thành điều kiện đủ kèm chiều ngược cần thiết, viết lại Asm 1/Thm 4, Algorithm 1 đủ ba nhánh sigma_R. Bộ kiểm tra nhất quán mở rộng lên 379 bất biến; build.sh dựng cả hai tài liệu; thêm sổ quy trình process/ (brief, storyboard, TODO, rounds, reviews).

*File:* Paper/count_words.py, Paper/check_consistency.py, Paper/build.sh, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/related.tex, Paper/tex/formulation.tex, Paper/tex/method.tex, Paper/tex/exp_*.tex, Paper/tex/supplement.tex, Paper/tex/supp_results.tex, Paper/tex/preamble.tex, Paper/process/rounds.md

### 85. Kiểm toán lại lý thuyết và thuật toán của

*Yêu cầu:* Kiểm toán lại lý thuyết và thuật toán của SpecMirror, sửa ngữ nghĩa verdict cho đúng: lỗi khi tái sinh mã phải được coi là abstain, RESCUE không được tính là trusted, ngưỡng quorum phải dương; rồi sửa bài, hình, tài liệu tham khảo và lập kế hoạch thí nghiệm bổ sung.

*Việc đã làm:* Viết ba báo cáo kiểm toán (algorithm/model/theory-audit.md) và falsify.py để thử bác bỏ các mệnh đề. Trong code: regeneration.py cho lỗi tái sinh trả về abstain, metrics/compute.py loại RESCUE khỏi tập trusted, router.py bắt buộc ngưỡng quorum dương; thêm test trong test_gate.py, test_regeneration.py, test_metrics.py. Sửa các cận hình thức trong method.tex/formulation.tex, viết lại intro và related, vẽ lại fig_overview, rút gọn ref.bib, thêm bộ kế hoạch thí nghiệm E0–E9 dài 259 dòng.

*File:* specmirror/specmirror/experts/regeneration.py, specmirror/specmirror/metrics/compute.py, specmirror/specmirror/router.py, specmirror/tests/test_gate.py, specmirror/tests/test_regeneration.py, specmirror/tests/test_metrics.py, Paper/process/audits/, Paper/tex/method.tex, Paper/tex/intro.tex, Paper/tex/related.tex, Paper/tex/ref.bib, EXPERIMENT-PLAN-*.md

### 86. Tổ chức lại phần thực nghiệm theo các quyết

*Yêu cầu:* Tổ chức lại phần thực nghiệm theo các quyết định trình bày của nhóm: đưa hiệu năng, độ nhạy và phân tích định tính về bài chính, coi execution probe là ablation, bỏ mục tiêu trust của judge, thêm kết quả held-out family vào RQ3 và rút gọn văn bản.

*Việc đã làm:* Thêm exp_efficiency.tex, exp_sensitivity_analysis.tex, exp_qualitative_study.tex vào bài chính và cắt khoảng 80 dòng khỏi supp_results.tex. Viết lại exp_setup, exp_conformance_detection, exp_regeneration_based_anomaly_detection cho gọn; cập nhật các bảng tab_eps, tab_cases, tab_sensitivity… Sửa các emitter (emit_judge_frontier.py, emit_rq1_*.py, run_judge_frontier.py) để bỏ judge trust target. check_consistency.py thêm quy tắc báo cáo thí nghiệm; LIMITATIONS.md và kế hoạch thí nghiệm cập nhật.

*File:* Paper/tex/exp_efficiency.tex, Paper/tex/exp_sensitivity_analysis.tex, Paper/tex/exp_qualitative_study.tex, Paper/tex/exp_setup.tex, Paper/tex/supp_results.tex, Paper/check_consistency.py, specmirror/specmirror/harness/emit_judge_frontier.py, specmirror/specmirror/harness/run_judge_frontier.py, LIMITATIONS.md

### 87. Chuẩn hoá và lược bớt tài liệu tham khảo

*Yêu cầu:* Chuẩn hoá và lược bớt tài liệu tham khảo, đánh số lại các baseline thành B1–B4, và siết phần thực nghiệm: đoạn văn tối đa 10 dòng, chú thích tối đa 4 dòng.

*Việc đã làm:* Chuẩn hoá tên nơi xuất bản trong tài liệu tham khảo thành viết tắt chuẩn của ngành, bỏ 3 tài liệu yếu (51 → 48), gộp các nhóm \cite nhiều dòng. Hiển thị baseline là B1–B4 (giữ id trong harness) và cập nhật các emitter, gate, chú giải Hình 3. Viết lại đoạn mở đầu thực nghiệm, đưa replication MBPP+ của RQ3 về bài chính, đẩy kết quả giới hạn held-out sang phụ lục; thêm supp_proofs.tex. Gate 391/391, 12.642/15.000 từ.

*File:* Paper/tex/ref.bib, Paper/tex/related.tex, Paper/tex/method.tex, Paper/tex/supp_proofs.tex, Paper/tex/exp_*.tex, Paper/check_consistency.py, Paper/process/reviews/bib-normalize-report.json, specmirror/specmirror/harness/emit_*.py

### 88. Chạy E0 (tái lập mọi con số đã công

*Yêu cầu:* Chạy E0 (tái lập mọi con số đã công bố), E3 (đánh giá RQ2 bằng nhãn mức clause) và các đối chiếu E9, ghi kết quả vào file results và chỉ sửa bài khi thật cần.

*Việc đã làm:* E0 chạy dạng replay không tốn chi phí API trên 27 store đã xác minh: mọi số tái lập chính xác, 12/16 emitter sinh bảng giống từng byte, verify_experiments 26 PASS/0 FAIL; phát hiện chạy lại emitter có tác dụng phụ (nhãn trùng, caption cũ) nên đã hoàn tác. E3 thêm emit_rq2_clause_labels.py: selective risk giảm 0.207 → 0.039 (hẹp) / 0.081 (rộng). E9: mô tả corpus frontier 292 unit, đếm lại MBPP+ 199 = 149 + 50 và sửa caption tab_rq3_mbpp, giải thích lệch 1/69, RunConfig.eps dùng tỉ lệ đo được. Sửa crash run_measure_stats khi verdict có thể là None; gắn khoá vote_rule. Gate 391/391.

*File:* specmirror/results/<đợt-chạy>/E0.json, specmirror/results/<đợt-chạy>/E3.json, specmirror/results/<đợt-chạy>/E9.json, specmirror/specmirror/harness/emit_rq2_clause_labels.py, specmirror/specmirror/harness/emit_rule_delta.py, specmirror/specmirror/harness/run_measure_stats.py, specmirror/specmirror/types.py, Paper/tables/tab_rq3_mbpp.tex, Paper/tex/exp_the_judges_frontier.tex

### 89. Viết code đo cho E1 (corpus bỏ docstring), E5

*Yêu cầu:* Viết code đo cho E1 (corpus bỏ docstring), E5 (delta riêng cho implant) và E6 (phương sai tái dựng đặc tả) mà không làm thay đổi các con số đã công bố.

*Việc đã làm:* E1: strip_docstring xoá docstring của module/hàm/lớp; đăng ký 4 corpus, gồm biến thể *_reparsed làm đối chứng tách hiệu ứng định dạng lại của ast.unparse. E5: export_implant_clauses gán nhãn clause mang implant (test fail trên mã bị cấy, pass trên bản gốc), thêm trạng thái unusable. E6: lift nhận temperature, run_rq1_full thêm --recon-temperature/--recon-seed, mặc định vẫn 0/0 và mỗi mẫu ghi store riêng. Sửa run_rq1_full còn đếm RESCUE là trusted, đọc _TRUSTED chung; ghi chi phí thực đo (76 lần gọi tốn US$0.0058). 254 test pass.

*File:* specmirror/specmirror/corpus/loaders.py, specmirror/specmirror/harness/export_implant_clauses.py, specmirror/specmirror/harness/run_rq1_full.py, specmirror/specmirror/reconstruction/lift.py, specmirror/tests/test_strip_docstring.py, specmirror/tests/test_recon_seeds.py, specmirror/data/labels/implant_clauses.jsonl

### 90. Xây dựng thí nghiệm E4 dạng ma trận generator

*Yêu cầu:* Xây dựng thí nghiệm E4 dạng ma trận generator × judge để kiểm tra Mệnh đề 4(a), với một corpus vi phạm do chính mô hình sinh mã tạo ra.

*Việc đã làm:* gen_llm_corpus.py sinh lời giải từ ba họ mô hình, chạy plus tests và ghi verdict thực thi; config.build_family cho phép mỗi họ vừa là generator vừa là judge. emit_generator_judge_matrix.py gán nhãn clause bằng thực thi (bỏ test fail trên lời giải chuẩn), báo ma trận eps và beta 3×3, tương phản đường chéo trừ ngoài đường chéo kèm bootstrap CI, và cùng tương phản trên beta để loại giả thuyết judge yếu đều. Đo chi phí: 36 lần sinh tốn US$0.0028, cả lượt khoảng US$0.12.

*File:* specmirror/specmirror/harness/gen_llm_corpus.py, specmirror/specmirror/harness/emit_generator_judge_matrix.py, specmirror/specmirror/config.py, specmirror/data/labels/implant_clauses.jsonl

### 91. Chạy E5 để đo delta riêng cho implant và

*Yêu cầu:* Chạy E5 để đo delta riêng cho implant và kiểm tra lại cáo buộc rằng bước kiểm tra tái lập không tất định; đồng thời chuẩn bị một expert hành vi thứ hai cho E8.

*Việc đã làm:* Gán nhãn toàn bộ clause của 158 unit bị cấy: 0/570 clause mang implant (443 mô tả hành vi dự định, 127 không quyết định), nên delta_implant không xác định. emit_ksweep thêm --implant-only và từ chối thay vì fallback. audit_repro_determinism.py cho thấy tỉ lệ lật 0.000 trên 41 clause khi kiểm soát; 50% trước đây do tiến trình chạy song song. Sửa lỗi emit_ksweep bỏ qua --delta-store. Thêm experts/pbt.py fuzz miền đầu vào bằng Hypothesis, chỉ bác bỏ khi có ngoại lệ bất thường. 261 test pass; bản nháp ở E5_proposed.tex.

*File:* specmirror/specmirror/experts/pbt.py, specmirror/specmirror/harness/audit_repro_determinism.py, specmirror/specmirror/harness/emit_ksweep.py, specmirror/tests/test_pbt_expert.py, specmirror/results/<đợt-chạy>/E5.json, specmirror/results/<đợt-chạy>/E5_proposed.tex

### 92. Thử E8 với định tuyến chồng lấp: gửi clause

*Yêu cầu:* Thử E8 với định tuyến chồng lấp: gửi clause đồng thời tới expert thực thi và expert PBT, quét ngưỡng tau, và giải thích nếu tau vẫn không có tác dụng; ghi lại vì sao E7 chưa chạy được.

*Việc đã làm:* run_rq_overlap.py định tuyến tới E_exec và E_pbt, quét tau ∈ {0.25, 0.5, 0.75, 1.0}; trên probe 10 task, 64% clause tới hơn một expert. Tau vẫn trơ vì eps_pbt đo được là 1.000, nên trọng số w = 0 và groundedness chỉ nhận 0 hoặc 1. Ghi E7.json và E7_proposed.tex nêu rõ E7 cần task sau mốc cut-off của mô hình mà configs/models.yaml không ghi, nên mọi số để trống chờ đo.

*File:* specmirror/specmirror/harness/run_rq_overlap.py, specmirror/specmirror/types.py, specmirror/results/<đợt-chạy>/E7.json, specmirror/results/<đợt-chạy>/E7_proposed.tex

### 93. Chạy đầy đủ E8 để kiểm chứng hai cận

*Yêu cầu:* Chạy đầy đủ E8 để kiểm chứng hai cận của Mệnh đề 1 khi quorum thực sự có hiệu lực, tính đúng theo từng tập định tuyến.

*Việc đã làm:* Với E_pbt, 359/1.572 clause có expert hành vi thứ hai. Cả hai cận của Mệnh đề 1 đạt dấu bằng: 0.356 so với cận 0.356 (chỉ E_exec) và 0.256 so với 0.256 (cả hai). Nhận xét sau mệnh đề được xác nhận: eps_pbt 0.969 > eps_exec 0.322, beta_pbt 0.000, coverage giảm 0.685 → 0.676. Sửa để tính cận theo từng routing set vì gộp chung cho vi phạm giả. Giới hạn: chỉ 143/1.572 clause có gnd trung gian. Bản nháp lưu trong E8_proposed.tex, chưa đưa vào bài.

*File:* specmirror/specmirror/harness/run_rq_overlap.py, specmirror/specmirror/harness/emit_rule_delta.py, specmirror/results/<đợt-chạy>/E8.json, specmirror/results/<đợt-chạy>/E8_proposed.tex

### 94. Phân tích kết quả E1 (bỏ docstring/định dạng lại

*Yêu cầu:* Phân tích kết quả E1 (bỏ docstring/định dạng lại mã) và E4 (ma trận generator × judge) xem lợi thế RQ1 có bền vững không và Mệnh đề 4(a) có được ủng hộ không.

*Việc đã làm:* E1: trên 69 unit chung, SpecMirror thắng có ý nghĩa B1/B2/B4 ở điều kiện gốc nhưng không thắng judge nào khi biến đổi; kết luận là lợi thế thiếu bền vững, không phải đảo chiều; đối chứng định dạng lại nâng judge tốt nhất 0.761 → 0.931. E4: 1.968 lần sinh, 450 vi phạm do generator tạo; ở chế độ explain, judge cùng họ chấp nhận vi phạm của họ mình nhiều hơn (+0.226/+0.085/+0.120, gộp +0.144) trong khi tương phản beta chỉ +0.021. Thêm emit_e1_nodoc.py, E1.json, E4.json, E4_proposed.tex.

*File:* specmirror/specmirror/harness/emit_e1_nodoc.py, specmirror/results/<đợt-chạy>/E1.json, specmirror/results/<đợt-chạy>/E4.json, specmirror/results/<đợt-chạy>/E4_proposed.tex, specmirror/results/<đợt-chạy>/RESULTS.md

### 95. Đo lại K-sweep theo luật vote đã sửa (E2)

*Yêu cầu:* Đo lại K-sweep theo luật vote đã sửa (E2) và kiểm tra xem trạng thái RESCUE có bao giờ xảy ra không (E9d); cập nhật bảng nếu chiều kết luận vẫn giữ.

*Việc đã làm:* E2: 4.740 dòng, 5 seed, 316 unit; ở K=3 recall 0.563 → 0.562, false alarm 0.180 → 0.172; tác động chủ yếu ở K=2 (0.451 → 0.332). tab_eps cập nhật beta_reg .09 [.04,.14], silent 38%; phụ lục thêm sec:supp-rulefix và tab_rulefix. Emitter so khớp trên clause chung để tránh lẫn hiệu ứng --limit. E9d: emit_gate_outcomes.py cho thấy RESCUE không thể đạt vì cả hai expert đều phụ thuộc payload test_code. Sửa macro \berr sai thành \rerr. Gate 393/393.

*File:* Paper/tables/tab_eps.tex, Paper/tables/tab_rulefix.tex, Paper/tex/supp_results.tex, specmirror/specmirror/harness/emit_gate_outcomes.py, specmirror/specmirror/harness/emit_rule_delta.py, specmirror/results/<đợt-chạy>/E2.json, specmirror/results/<đợt-chạy>/E9.json

### 96. Viết bộ phân tích E6 so sánh tái dựng

*Yêu cầu:* Viết bộ phân tích E6 so sánh tái dựng một mẫu với năm mẫu ở nhiệt độ 0.2, và xác nhận rq3_realistic không đổi theo luật vote mới.

*Việc đã làm:* rq3_realistic: 0/90 unit đổi cờ, recall theo họ giữ nguyên (assembled 0.500, hashed 0.133); chênh với 0.11 công bố là do mẫu số (4/36 so với 4/30). Khôi phục store công bố, lưu bản chạy lại riêng. emit_e6_seeds.py báo mean ± sd của unit F1/FA, khoảng cách tới từng judge tính theo sd với ngưỡng 2-sd, và kiểm định signed-rank theo cặp từng seed có hiệu chỉnh Holm; từ chối báo cáo khi dưới --min-units (hiện mới 10/69 unit).

*File:* specmirror/specmirror/harness/emit_e6_seeds.py, specmirror/results/<đợt-chạy>/E2.json

### 97. Ghi lại vòng thí nghiệm thứ năm vào sổ

*Yêu cầu:* Ghi lại vòng thí nghiệm thứ năm vào sổ theo dõi các vòng, tóm tắt kết quả từng thí nghiệm E0–E9.

*Việc đã làm:* Thêm 43 dòng vào rounds.md mô tả vòng 5: quy tắc ghi dự đoán trước khi đo và chỉ đưa số vào bài qua file results; tóm tắt E0 (replay, bẫy tác dụng phụ của emitter), E2 (0.563→0.562, 0.180→0.172), E3 (0.207→0.039/0.081), E9, E5 (0/570 clause implant, 0/41 lật), E1 (lợi thế RQ1 thiếu bền vững), E4 (+0.144), E8 (quorum có hiệu lực, 143/1.572 clause trung gian), E7 chưa chạy, E6 đang chạy. 12.687 từ, gate 393/393.

*File:* Paper/process/rounds.md

### 98. Tổng hợp kết quả E6: khoảng cách RQ1 có

*Yêu cầu:* Tổng hợp kết quả E6: khoảng cách RQ1 có vượt nhiễu tái dựng không, và ghi chú những điểm nhóm cần cân nhắc khi trình bày.

*Việc đã làm:* Năm mẫu ở nhiệt độ 0.2 cho unit F1 của SpecMirror 0.872 ± 0.011 trên 62 unit; khoảng cách công bố tính ra 9.6–19.7 sd (sau này phát hiện là phép tính sai). Ghi chú: ý nghĩa thống kê theo từng seed mong manh (chỉ 1/5 seed tái lập kết quả thắng có ý nghĩa cả ba judge); lấy mẫu lại cải thiện judge nhiều hơn (b1 0.620 → 0.741, FA 0.667 → 0.378). Phát hiện rq1_full công bố được tạo với --limit 40 trong khi kế hoạch ghi 164. Hoàn tất RESULTS.md.

*File:* specmirror/results/<đợt-chạy>/E6.json, specmirror/results/<đợt-chạy>/RESULTS.md

### 99. Thay Hình 2 bằng sơ đồ tổng quan vẽ

*Yêu cầu:* Thay Hình 2 bằng sơ đồ tổng quan vẽ tay khớp với cổng quyết định trong method.tex, và gọi các bộ tái sinh là các mô hình độc lập thay vì các họ mô hình độc lập.

*Việc đã làm:* Thêm fig_overview.pdf (chữ vector) và fig_overview.png; bản vẽ khớp gate: anomaly nghĩa là clause đúng nhưng không được tái lập (không có đa số chặt), abstain nghĩa là expert gốc không quyết định và không được cứu, mã nguồn là đầu vào bắt buộc duy nhất. Chuyển các bản PHT, PNG sinh cũ và prompt vào archive/fig_overview_*, cập nhật figure-redesign.md. Đổi cách gọi họ mô hình thành mô hình độc lập trong caption và method.tex. check_consistency.py giữ 393 bất biến.

*File:* Paper/figures/fig_overview.pdf, Paper/figures/fig_overview.png, Paper/figures/fig_overview.tex, Paper/figures/figure-redesign.md, Paper/figures/archive/, Paper/tex/method.tex

### 100. Đưa kết quả kiểm tra phương sai tái dựng

*Yêu cầu:* Đưa kết quả kiểm tra phương sai tái dựng E6 vào phụ lục, nêu đủ các lưu ý, nhưng không sửa câu phân tích thống kê ở phần thiết lập để tránh hiểu sai.

*Việc đã làm:* Thêm sec:supp-reconseeds vào supp_results.tex: F1 0.872 ± 0.011 trên 62 unit, mọi khoảng cách vượt 2 sd. Cố ý không bổ sung vào exp_setup ý rằng số liệu lấy trên năm mẫu tái dựng, vì RQ1 là một mẫu ở nhiệt độ 0. Nêu hai lưu ý: lấy mẫu lại giúp judge nhiều hơn (B1 0.620 → 0.741) và ý nghĩa theo cặp kém ổn định hơn khoảng cách. 261 test pass, 12.686 từ, gate 393/393.

*File:* Paper/tex/supp_results.tex

### 101. Cập nhật bảng độ nhạy theo luật vote đã

*Yêu cầu:* Cập nhật bảng độ nhạy theo luật vote đã sửa nếu mọi chiều kết luận vẫn giữ, và khoá rõ luật dùng cho bảng tab_decouple.

*Việc đã làm:* Đo lại tab_sensitivity trên K-sweep 5 seed: thứ tự K=2 > K=1 > K=3 giữ (recall 0.667 > 0.634 > 0.562); delta-hat 0.620 → 0.662 [0.613,0.710], false alarm 0.287/0.332/0.172, precision 0.69/0.67/0.77, dự đoán K=3 0.734 → 0.769. Không cập nhật tab_decouple vì hàng +static đến từ store khác luật; ghi provenance và trỏ tới tab:rulefix. Khôi phục rq3_scale.jsonl và rq3_seeds.jsonl bị thiếu trong data/runs/.

*File:* Paper/tables/tab_sensitivity.tex, Paper/tables/tab_decouple.tex, Paper/tex/exp_sensitivity_analysis.tex, specmirror/results/<đợt-chạy>/E2.json

### 102. Hoàn tất E2: đo lại hai store cuối còn

*Yêu cầu:* Hoàn tất E2: đo lại hai store cuối còn phụ thuộc vote, cập nhật các bảng bị ảnh hưởng và ký lại manifest dữ liệu.

*Việc đã làm:* rq4_shapley tái lập chính xác bốn giá trị Shapley (execution +0.169/32%, graph +0.161/30%, regeneration hành vi +0.161/30%, cấu trúc +0.040/8%). rq3_nostatic ở K=3: recall 0.563 giữ, false alarm 0.1899 → 0.1835 (một unit sạch). Đổi tỉ lệ 15 lần thành 14 lần để khớp với số in trong bảng. Tránh so sánh K chẵn giữa các luật khác nhau; huỷ output emitter có nhãn trùng. Sửa câu decouple trong supp_results. Manifest ký lại 36/36 store (trước 27). verify_experiments 26 PASS.

*File:* Paper/tables/tab_channels.tex, Paper/tables/tab_rq3pair.tex, Paper/tex/exp_regeneration_based_anomaly_detection.tex, Paper/tex/supp_results.tex, specmirror/data/MANIFEST.md, specmirror/data/MANIFEST.sha256, specmirror/results/<đợt-chạy>/E2.json

### 103. Định hướng lại RQ1 quanh kết quả tái dựng

*Yêu cầu:* Định hướng lại RQ1 quanh kết quả tái dựng bền vững qua năm mẫu, và cập nhật các phần RQ2, độ nhạy, frontier, phụ lục cho khớp kết quả vòng thí nghiệm mới.

*Việc đã làm:* Sửa tuyên bố chính: SpecMirror có unit F1 cao nhất ở mọi mẫu tái dựng, trung bình cao hơn 11–18% và ít false alarm hơn 1.4–2.8 lần. Cập nhật RQ2 theo nhãn clause, diễn giải K-sweep, bằng chứng vi phạm do generator sinh, đối chứng docstring/định dạng; thêm bảng tab_genjudge và mở rộng supp_results.tex khoảng 100 dòng. Ghi chú kiểm toán và sổ vòng về trạng thái cuối của thí nghiệm.

*File:* Paper/tex/abstract.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/exp_risk_coverage_trade_off.tex, Paper/tex/exp_the_judges_frontier.tex, Paper/tex/supp_results.tex, Paper/tables/tab_genjudge.tex, Paper/tables/tab_sensitivity.tex, Paper/process/rounds.md

### 104. Rút gọn văn bản ở phần giới thiệu, phương

*Yêu cầu:* Rút gọn văn bản ở phần giới thiệu, phương pháp, công trình liên quan, nghiên cứu định tính và kết luận mà vẫn giữ các luận điểm chính.

*Việc đã làm:* Trợ lý AI cô đọng năm file tex, giảm tổng cộng khoảng 11 dòng (26 thêm, 37 xoá), chủ yếu ở method.tex (36 dòng thay đổi), cùng intro.tex, related.tex, exp_qualitative_study.tex và conclusion.tex, không đổi số liệu hay tuyên bố.

*File:* Paper/tex/method.tex, Paper/tex/intro.tex, Paper/tex/related.tex, Paper/tex/exp_qualitative_study.tex, Paper/tex/conclusion.tex

### 105. Cập nhật các hình đo được (tỉ lệ phổ)

*Yêu cầu:* Cập nhật các hình đo được (tỉ lệ phổ biến, kênh phát hiện) theo false alarm đã sửa, và làm rõ phép chiếu precision trong bản thảo.

*Việc đã làm:* Sửa gen_measured_figs.py để vẽ lại fig_prevalence.png và fig_channels.png với tỉ lệ false alarm đã hiệu chỉnh; chỉnh fig_rq3pair.tex và tab_notation.tex; làm rõ câu chiếu precision và tinh chỉnh câu chữ trong intro.tex, method.tex.

*File:* Paper/figures/gen_measured_figs.py, Paper/figures/fig_prevalence.png, Paper/figures/fig_channels.png, Paper/figures/fig_rq3pair.tex, Paper/tables/tab_notation.tex, Paper/tex/intro.tex, Paper/tex/method.tex

### 106. Đối chiếu các điểm mà lượt phản biện giả

*Yêu cầu:* Đối chiếu các điểm mà lượt phản biện giả lập nêu ra với repo: đưa số K-sweep vào file results đúng quy tắc, sửa các giá trị --limit sai trong kế hoạch, và kiểm tra lại thống kê độ lệch chuẩn của E6.

*Việc đã làm:* E2.json thêm measured.ksweep_after chứa delta-hat 0.662, dải 0.611–0.722, dự đoán K=3 kèm giá trị trước và lệnh tạo. Phát hiện ba lệnh (run_rq1_full, run_rq2_riskcov, run_measure_stats) phải dùng --limit 40 chứ không phải 164; sửa kế hoạch. Thừa nhận thống kê 9.6–19.7 sd trước đó sai (chia cho sd nhỏ nhất, lẫn mẫu); tính lại bằng sd gộp được 3.3–5.8 sd, đánh dấu SUPERSEDED. E6.json lưu false alarm theo từng seed; bỏ tham chiếu E1_proposed.tex không tồn tại. Gate 395/395, 12.587 từ.

*File:* EXPERIMENT-PLAN-*.md, specmirror/results/<đợt-chạy>/E2.json, specmirror/results/<đợt-chạy>/E6.json, specmirror/results/<đợt-chạy>/E1.json, specmirror/results/<đợt-chạy>/RESULTS.md

### 107. Kiểm tra theo chiều ngược lại: mọi con số

*Yêu cầu:* Kiểm tra theo chiều ngược lại: mọi con số in trong bài báo đều phải truy được về một file kết quả. Tìm và vá những con số còn chưa được ghi lại.

*Việc đã làm:* Trợ lý AI liệt kê toàn bộ con số in trong bài và đối chiếu với các kho kết quả. Phát hiện hai chỗ hổng. Thứ nhất, chú thích tab_rq4 in hai đầu mút coalition 0.40 và 0.94 nhưng chưa được ghi lại ở đâu. Trợ lý tính lại từ kho rq4_shapley: v(empty)=0.4032 và v(grand)=0.9355, gồm 32 coalition, mỗi coalition 62 đơn vị, rồi ghi vào E2.json. Thứ hai, trợ lý thêm khoá as_printed_in_the_paper cho ksweep_after để tìm được trực tiếp các giá trị đã làm tròn (0.710 so với 0.7097). Trợ lý cũng kiểm lại tab_eps, 9 ô của tab_sensitivity, tab_rq3pair và 5 giá trị Shapley. Kết quả: 103 con số in ra, 0 số không truy được; gate 395/395.

*File:* specmirror/results/E2.json

### 108. Chuyển bản thảo sang khuôn mẫu bản thảo một

*Yêu cầu:* Chuyển bản thảo sang khuôn mẫu bản thảo một cột, có đầy đủ front matter, khái niệm CCS và từ khoá, đồng thời giữ lại bản build cũ để lưu trữ.

*Việc đã làm:* Trợ lý AI chuyển bài sang lớp tài liệu một cột ở chế độ review, đóng gói kèm file .cls và file .bst vì bản TeX hệ thống quá cũ. Tóm tắt có tiêu đề mục được gộp thành tóm tắt liền mạch, giữ nguyên mọi câu. Trợ lý thêm affiliation riêng cho từng tác giả, khái niệm CCS 2012, từ khoá và tiêu đề ngắn. Mỗi hình được thêm \Description. Các \vspace thủ công và tinh chỉnh float hai cột bị gỡ, tiêu đề run-in chuyển sang \paragraph. Phần phụ lục được chuyển theo cùng cách, vẫn liên kết với bài chính qua xr. Bản build cũ được lưu vào thư mục archive. Gate cập nhật theo định dạng mới: 396/396.

*File:* Paper/tex/main_specmirror.tex, Paper/tex/preamble.tex, Paper/tex/authors.tex, Paper/tex/abstract.tex, Paper/tex/supplement.tex, Paper/tex/method.tex, Paper/check_consistency.py, Paper/figures/fig_teaser.tex, Paper/figures/fig_aggregation.tex

### 109. Đặt tất cả hình và bảng trong bài chính

*Yêu cầu:* Đặt tất cả hình và bảng trong bài chính lẫn phụ lục với tuỳ chọn vị trí [!h].

*Việc đã làm:* Trợ lý AI đổi tuỳ chọn vị trí của toàn bộ 45 float (figure, figure*, table, table*) trong bài chính và phụ lục sang [!h], mỗi file sửa một dòng. Các file gồm mọi file fig_*.tex, mọi file tab_*.tex và một float trong method.tex. Bản build vẫn sạch và gate đạt 396/396. Sau đó nhóm lưu một bản PDF nháp mới (v19) để theo dõi.

*File:* Paper/figures/fig_*.tex, Paper/tables/tab_*.tex, Paper/tex/method.tex, Paper/tex/draft/main_specmirror_v19.pdf

### 110. Cải thiện văn phong theo các nguyên tắc viết

*Yêu cầu:* Cải thiện văn phong theo các nguyên tắc viết: sửa cấu trúc, câu mở đoạn, và thêm một đoạn Discussion ngắn về giới hạn. Mỗi chỗ sửa phải được so sánh mù với bản gốc.

*Việc đã làm:* Trợ lý AI sửa văn phong ở nhiều phần. Trong tóm tắt, đề xuất gói trong một câu và sự bất đối xứng về tính đúng đắn được giới thiệu như nền tảng của các phép kiểm tra. Trong phần mở đầu, ví dụ Hình 1 được đặt sau phần nêu vấn đề. Related work có đoạn dẫn nêu năm hướng nghiên cứu và khoảng trống. Các câu mở dài trong phần setup và gate được tách ra. Trợ lý thêm discussion_main.tex gồm một khối bốn câu về giới hạn, không có con số, và gate D6 kiểm tra khối này. Một phản biện giả lập so sánh mù từng chỗ sửa với bản gốc, và bản mới thắng cả 8/8. Không số liệu, trích dẫn hay nhãn nào bị đổi; gate 398/398.

*File:* Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/related.tex, Paper/tex/exp_setup.tex, Paper/tex/method.tex, Paper/tex/discussion_main.tex, Paper/tex/main_specmirror.tex, Paper/check_consistency.py

### 111. Cho đoạn mở đầu một bước ngoặt duy nhất

*Yêu cầu:* Cho đoạn mở đầu một bước ngoặt duy nhất, và để kết luận quay lại ví dụ đã mở bài.

*Việc đã làm:* Trợ lý AI viết lại đoạn đầu của phần mở đầu: câu đầu chỉ dựng bối cảnh (mã có thể lệch khỏi ý định mà không ai hay), rồi đoạn văn rẽ đúng một lần, vào chuyện ý định không được ghi lại. Kết luận khép lại bằng dịch vụ đăng nhập trong Hình 1: người review nhận được token kích hoạt nhánh ẩn và dòng mã cấp quyền admin, thay cho một điểm tương đồng. Cả hai chỗ sửa thắng bản gốc trong phép so sánh A/B mù. Đề xuất thêm tham chiếu tiến vào các gạch đầu dòng đóng góp bị loại. Gate 398/398.

*File:* Paper/tex/intro.tex, Paper/tex/conclusion.tex

### 112. Chuyển khối Discussion bốn câu từ bài chính sang

*Yêu cầu:* Chuyển khối Discussion bốn câu từ bài chính sang phụ lục, và cập nhật gate cho phù hợp.

*Việc đã làm:* Trợ lý AI đổi tên discussion_main.tex thành supp_boundaries.tex và đặt nó vào phần Discussion của phụ lục dưới tiêu đề Scope of the results. Trợ lý gỡ khối này khỏi main_specmirror.tex. Gate D6 giờ kiểm tra rằng bài chính không có Discussion, còn khối trong phụ lục vẫn ngắn và không chứa con số. Gate 400/400.

*File:* Paper/tex/supp_boundaries.tex, Paper/tex/discussion.tex, Paper/tex/main_specmirror.tex, Paper/check_consistency.py

### 113. Kiểm tra lại các khái niệm CCS, rút từ

*Yêu cầu:* Kiểm tra lại các khái niệm CCS, rút từ khoá xuống còn năm, và sửa những đoạn có dòng cuối quá ngắn. Sau đó dùng bộ khái niệm CCS đã xác minh, có trọng số theo mức độ trọng tâm.

*Việc đã làm:* Trợ lý AI đối chiếu mọi ID CCS với file SKOS của CCS 2012 và thêm Automatic programming cùng Natural language processing. Từ khoá software verification bị bỏ vì trùng với khái niệm V&V, và gate E4 yêu cầu đúng năm từ khoá. Năm đoạn văn (ba trong intro, hai trong method) có dòng cuối chỉ một hai chữ được viết dài thêm. Sau đó trợ lý dùng bốn khái niệm do nhóm xác minh (bỏ V&V) với trọng số: Software testing and debugging 500, Automatic programming 300, Natural language processing 100, Software and application security 100. Gate 401/401. Nhóm cũng lưu bản PDF nháp v20.

*File:* Paper/tex/main_specmirror.tex, Paper/tex/preamble.tex, Paper/tex/intro.tex, Paper/tex/method.tex, Paper/check_consistency.py

### 114. Đổi tên bài thành A Specification-Free and Explainable Auditing

*Yêu cầu:* Đổi tên bài thành A Specification-Free and Explainable Auditing Framework for LLM-Generated Code, và để tóm tắt lẫn phần mở đầu lặp lại cách gọi này.

*Việc đã làm:* Trợ lý AI cập nhật tiêu đề mới cho bài chính và phụ lục. Tóm tắt và phần mở đầu giới thiệu SpecMirror là a specification-free and explainable auditing framework, khớp với tiêu đề. Tóm tắt bỏ ba từ để giữ trong giới hạn 300 từ. Trợ lý thêm kiểm tra tiêu đề mới vào gate E3.

*File:* Paper/tex/main_specmirror.tex, Paper/tex/supplement.tex, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/check_consistency.py

### 115. Viết lại tóm tắt và phần mở đầu cho

*Yêu cầu:* Viết lại tóm tắt và phần mở đầu cho gọn và rõ hơn, làm nổi bật hai thuộc tính trong tiêu đề (không cần đặc tả, giải thích được).

*Việc đã làm:* Trợ lý AI viết lại tóm tắt. Câu giới hạn nay nêu đúng hai điều còn thiếu: judge đưa ra phán quyết mà người review không kiểm chứng được, còn checker lại cần đặc tả hiếm khi có. Trợ lý thêm một câu thể hiện tính giải thích được: mọi phán quyết đều kèm bằng chứng chạy lại được. Câu đề xuất được rút dưới 25 từ, câu takeaway lặp lại bị cắt, và độ dài giảm từ 298 xuống khoảng 285 từ. Trong phần mở đầu, câu mở được làm mộc hơn, L1 nêu rõ bằng chứng còn thiếu, đoạn insight nêu false trust và false alarm, và thách thức thứ ba được tách ra. Cả 6/6 chỗ sửa đều thắng phép so sánh A/B mù. Gate 393/393.

*File:* Paper/tex/abstract.tex, Paper/tex/intro.tex

### 116. Chuẩn hoá phần đánh giá theo cách trình bày

*Yêu cầu:* Chuẩn hoá phần đánh giá theo cách trình bày RQ phổ biến (tiêu đề RQn, câu mở đầu, hộp Answer to RQn). Đưa các kết quả chính từ phụ lục lên bài chính dưới dạng biểu đồ.

*Việc đã làm:* Trợ lý AI đặt tiêu đề các tiểu mục theo dạng RQn, mở bằng To answer RQn, we..., và kết bằng hộp Answer to RQn. Trợ lý viết script mới gen_figs.py (288 dòng) để sinh các hình đưa lên bài chính. fig_rq1robust gồm lấy mẫu lại theo seed (E6.json) và bản tái lập trên MBPP+ có CI. fig_archscaling có thêm panel ba repo thật. fig_frontier đặt điểm (beta, epsilon) của các judge so với ngân sách cảnh báo. fig_rq3robust gồm kẻ tấn công thích nghi và MBPP+. Waterfall Shapley thay cho tab_rq4; tab_rq4 và tab_frontier chuyển xuống phụ lục. Risk-coverage tách thành hình riêng trong RQ2. Trợ lý thêm kiểm tra T1 để ràng mọi giá trị trên biểu đồ với bảng tương ứng; gate 412/412.

*File:* Paper/figures/gen_figs.py, Paper/figures/fig_rq1robust.tex, Paper/figures/fig_rq3robust.tex, Paper/figures/fig_frontier.tex, Paper/figures/fig_shapley.tex, Paper/figures/fig_riskcov.tex, Paper/figures/fig_scalepair.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/exp_regeneration_based_anomaly_detection.tex, Paper/tex/exp_grounding_expert_attribution.tex, Paper/tex/supp_results.tex, Paper/check_consistency.py

### 117. Rà toàn bài để mỗi đoạn mở bằng ý

*Yêu cầu:* Rà toàn bài để mỗi đoạn mở bằng ý chính, câu nối mạch, bỏ dấu chấm phẩy và bớt dấu hai chấm trong văn xuôi. Chú thích hình cũng phải nêu kết luận trước.

*Việc đã làm:* Trợ lý AI sửa văn phong trên 33 file. Mỗi đoạn nay mở bằng ý chính, và các tiểu mục RQ nêu phát hiện trước rồi mới gọi tên RQ. Dấu chấm phẩy trong văn xuôi bị bỏ, dấu hai chấm được cắt bớt và các mối nối câu được sửa. Chú thích của hình và bảng mở bằng kết luận. Thay đổi lớn nhất ở method.tex (178 dòng), exp_conformance_detection.tex, exp_setup.tex, related.tex và intro.tex. Kiểm tra F4 trong gate được nới để chấp nhận chuỗi giữ chỗ bị ngắt dòng.

*File:* Paper/tex/method.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/exp_setup.tex, Paper/tex/related.tex, Paper/tex/intro.tex, Paper/tex/formulation.tex, Paper/tex/exp_the_judges_frontier.tex, Paper/tables/tab_notation.tex, Paper/figures/fig_rq1robust.tex, Paper/check_consistency.py

### 118. Viết lại tóm tắt và kết luận cho chặt

*Yêu cầu:* Viết lại tóm tắt và kết luận cho chặt hơn: mỗi câu một ý, giới hạn rõ phạm vi kết quả, và kết luận nêu các phát hiện cùng hướng nghiên cứu tương lai.

*Việc đã làm:* Nhóm trước đó sửa câu dẫn phần hướng tương lai trong conclusion.tex thành câu nêu ba hướng nghiên cứu. Trợ lý AI chuyển câu nền tảng của tóm tắt ra sau câu đề xuất, viết mỗi câu một ý và tách phần lý thuyết thành hai khẳng định. Phạm vi kết quả được nêu rõ: năm lần chạy, sáu cấu hình judge, ba repo và đúng một kiểu tấn công đã thử. Trong kết luận, trợ lý viết ba phát hiện thành ba câu và giữ quy tắc union/quorum. Phần hướng tương lai giữ câu dẫn của nhóm và kết bằng một câu khái quát. Kiểm tra F4 được nới để chấp nhận số dòng của chế độ review.

*File:* Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/check_consistency.py

### 119. Viết lại phần mở đầu theo cấu trúc chuẩn

*Yêu cầu:* Viết lại phần mở đầu theo cấu trúc chuẩn của bài báo phương pháp: nêu giới hạn cùng nguyên nhân, ghi nhận công trình trước, và làm rõ cách giải quyết từng thách thức.

*Việc đã làm:* Trợ lý AI viết lại intro.tex (35 dòng thêm, 26 dòng bỏ). Các giới hạn được báo trước số lượng kèm nguyên nhân cụ thể. Công trình trước được ghi nhận trước khi nêu giới hạn của chúng. Đoạn paradigm mở bằng sự chuyển dịch và nêu điều còn bỏ ngỏ. Đoạn đề xuất kết ở trục mới lạ. Mỗi thách thức nay nói rõ cách được giải quyết, và gạch đầu dòng đánh giá chỉ nêu số lượng phạm vi, không đưa số kết quả.

*File:* Paper/tex/intro.tex

### 120. Đổi tiêu đề, bỏ hai nhãn nói quá

*Yêu cầu:* Theo bản đánh giá ngày 07/12 (việc C1), đổi tiêu đề và bỏ hai nhãn "Specification-Free" và "Mixture of Sound Experts" ở bài báo, phụ lục, báo cáo, hướng dẫn và README.

*Việc đã làm:* Trợ lý AI thay tiêu đề bằng *When Does Grounding Beat an LLM Judge? Aggregation, Non-Locality and Absence in Auditing LLM-Generated Code*. Cụm "specification-free auditor" được viết lại thành "auditor ... without a separately supplied specification", vì công cụ thật sự không nhận đặc tả riêng nhưng vẫn đọc docstring nằm trong mã. "Mixture of sound experts" đổi thành "panel of sound experts", khớp với ký hiệu panel đã dùng trong định nghĩa. Từ khóa "specification-free" trong tóm tắt báo cáo đổi thành "intent reconstruction".

*File:* Paper/tex/main_specmirror.tex, Paper/tex/supplement.tex, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/method.tex, Paper/tex/threats.tex, bao-cao/chuong/bia.tex, bao-cao/chuong/tomtat.tex, bao-cao/chuong/ch1_gioithieu.tex, bao-cao/chuong/ch3_cosolythuyet.tex, bao-cao/chuong/ch4_phuongphap.tex, bao-cao/chuong/ch6_thaoluan.tex, bao-cao/huong-dan.tex, README.md, Code/README.md

### 121. Viết lại danh sách đóng góp

*Yêu cầu:* Theo bản đánh giá (việc C2), viết lại đóng góp theo hướng "khi nào căn cứ thắng judge", gọi các mệnh đề là khung phân tích và định luật có kiểm định thay vì định lý mới.

*Việc đã làm:* Trợ lý AI viết lại bốn đóng góp ở phần mở đầu bài báo và mục 1.6 báo cáo: (1) định luật hạt kèm phép kiểm định không tham số tự do trên sáu phương pháp; (2) khung phân tích judge có lỗi tương quan, nói rõ kết luận đi ra từ Giả định 1 chứ không phải chứng minh về LLM thật; (3) bản đồ khi nào căn cứ thắng judge, nêu cả chỗ không thắng (truy vấn tĩnh ngang kênh cấu trúc, LLM tự kiểm tra khái quát hơn, judge cạnh tranh được ở mức mệnh đề); (4) công cụ và bộ dữ liệu. Không ghi SpecDrift-Bench 0.2 hay DOI vì hai thứ này chưa có.

*File:* Paper/tex/intro.tex, bao-cao/chuong/ch1_gioithieu.tex

### 122. Mở rộng mục triết lý khoa học

*Yêu cầu:* Theo bản đánh giá (việc C3), mở rộng mục 1.7 với kiểm định nghiêm ngặt của Mayo, đăng ký trước, và lấy điều kiện khó nhất làm điều kiện chính.

*Việc đã làm:* Trợ lý AI nối lập trường Popper với khái niệm kiểm định nghiêm ngặt của Mayo, thừa nhận dự đoán RQ1 cũ chỉ là dự đoán xếp hạng không có ngưỡng hiệu ứng, và thêm cam kết đăng ký trước có mã băm commit cho đợt chạy sau. Thêm nguyên tắc 5: điều kiện chính phải là điều kiện bất lợi nhất cho công cụ. Trước khi viết, nhóm kiểm tra lại nhận xét về nhiễu định dạng bằng script AST trên specdrift_bench.jsonl: mọi đơn vị tiêm (trừ deceptive) ở dạng ast.unparse, không đơn vị sạch nào như vậy, nên nhận xét của người chấm đúng. Thêm đoạn giải thích vì sao chọn thực nghiệm có kiểm soát thay vì nghiên cứu người dùng. Thêm ba mục tham khảo Popper 1959, Mayo 2018, Nosek và cộng sự 2018.

*File:* bao-cao/chuong/ch1_gioithieu.tex, Paper/tex/ref.bib

### 123. Viết bản đăng ký trước cho đợt chạy thứ hai

*Yêu cầu:* Theo bản đánh giá (việc C4), viết PREREGISTRATION.md cho bộ RQ mới trước khi chạy lại.

*Việc đã làm:* Trợ lý AI viết bản nháp gồm điều kiện chung (benchmark 0.2 có kiểm tra không còn tín hiệu định dạng, điều kiện chính đã chuẩn hóa, McNemar chính xác, ngưỡng hiệu ứng 5 điểm phần trăm, nhãn có người gán) và năm RQ kèm dự đoán, điều kiện bác bỏ, người phụ trách. Nhóm sửa một số điều kiện bác bỏ người chấm gợi ý: RQ1 dùng ngưỡng theo khoảng tin cậy thay cho mức "1/6 số ô" tùy ý; RQ2 hỏi công cụ có còn hơn baseline luôn-cảnh-báo ở mức chỉ có chữ ký hay không, vì nhãn "specification-free" đã bỏ ở việc C1; RQ5 ghi rõ 450 lỗi của E4 đã được xem trước nên chỉ là thăm dò, cần sinh mới. Bản nháp chờ từng người phụ trách RQ xác nhận rồi mới đóng băng.

*File:* PREREGISTRATION.md

### 124. Bổ sung các mảng tài liệu còn thiếu và sửa khóa BibTeX

*Yêu cầu:* Theo bản đánh giá (việc L3, L4, L5), bổ sung mảng N-version và lỗi tương quan, suy diễn hậu điều kiện bằng LLM, thiên lệch tự ưu tiên của judge, các công trình 2026 về ý định và đầu độc mô hình sinh mã, dòng công cụ truy vấn tĩnh; sửa khóa BibTeX lệch tác giả.

*Việc đã làm:* Trợ lý AI tra metadata qua OpenAlex rồi thêm 16 mục vào ref.bib (Avižienis 1985, Knight và Leveson 1986, Eckhardt và Lee 1985, galápagos, nl2postcond, SpecMind, Beyond Postconditions, Panickssery 2024, Who Judges Matters, Preference Leakage, CodeJudgeBench, DevIntent, CodeScan, ArchPython, CodeQL, Semgrep) và trích chúng trong Related Work của bài báo, chương 2 báo cáo, mục Threats và chương 6 (tính độc lập của các mô hình sinh lại). Bài mà bản đánh giá gọi là CodeScan có tên thật là Detecting Data Poisoning in Code Generation LLMs via Black-Box, Vulnerability-Oriented Scanning (CCS 2026). Đổi khóa rao2025acceptance thành ferreira2025acceptance và wang2025seeking thành granberry2025seeking ở mọi nơi, kể cả tên file PDF trong Reference/related.

*File:* Paper/tex/ref.bib, Paper/tex/related.tex, Paper/tex/threats.tex, Paper/tex/intro.tex, Paper/tex/method.tex, bao-cao/chuong/ch1_gioithieu.tex, bao-cao/chuong/ch2_tongquan.tex, bao-cao/chuong/ch3_cosolythuyet.tex, bao-cao/chuong/ch6_thaoluan.tex, Reference/related/README.md, docs/tim-hieu-mo-rong.md

### 125. Kiểm tra độ phủ của danh mục tài liệu

*Yêu cầu:* Theo bản đánh giá (việc L1, L2), ghi lại truy vấn, số kết quả, tiêu chí chọn và quá trình lọc.

*Việc đã làm:* Nhóm không dựng sơ đồ PRISMA vì danh mục không được chọn theo quy trình tổng quan hệ thống; dựng sau là kể lại quy trình không có thật. Thay vào đó, trợ lý AI chạy 8 truy vấn trên API OpenAlex (API arXiv trả lỗi 429/500 nên không dùng được), lấy số kết quả và 25 kết quả đầu mỗi truy vấn, rồi lọc theo tiêu đề: 1.557 kết quả, 190 tiêu đề được lọc, 52 liên quan, 2 đã trích, 7 được thêm. Kết quả ghi thành mục Literature Search (Bảng 2.x) trong chương 2 báo cáo và mục mới trong tim-hieu-mo-rong.md, nói rõ đây là phép kiểm tra độ phủ, lọc theo tiêu đề, một người lọc, có AI hỗ trợ.

*File:* bao-cao/chuong/ch2_tongquan.tex, docs/tim-hieu-mo-rong.md

### 126. Sửa bộ tiêm và phát hành SpecDrift-Bench 0.2

*Yêu cầu:* Theo bản đánh giá (việc R1), bỏ tín hiệu định dạng giữa đơn vị sạch và đơn vị lỗi, giữ docstring đúng vị trí, phát hành benchmark 0.2 kèm kiểm tra tự động.

*Việc đã làm:* Trợ lý AI viết layout_check.py: đo, cho từng họ, độ chính xác cân bằng của luật "mã đã ở dạng ast.unparse chưa" (sau khi bỏ chú thích) khi tách sạch với lỗi. Trên bản 0.1 luật này đạt 1,00 ở mọi họ, xác nhận nhận xét của người chấm. Khi đọc bộ tiêm, nhóm thấy thêm một lỗi người chấm chưa nêu: guard được chèn trên docstring, nên ở đơn vị lỗi docstring thành chuỗi thừa. Nhóm không dùng libcst mà in mọi đơn vị qua ast.unparse, kể cả đơn vị sạch (cách thứ hai bản đánh giá cho phép, khớp điều kiện chuẩn hóa trong bản đăng ký trước); chèn guard sau docstring; câu che đậy của họ deceptive được nối vào docstring của bài. Số đơn vị mỗi họ không đổi; luật định dạng còn 0,50 ở mọi họ và lệnh build dừng nếu vượt 0,55. Thêm 4 test; 293 test đều qua. Bài báo và chương 5 ghi rõ kết quả hiện tại tính trên 0.1.

*File:* Code/specmirror/benchmark/, Code/specmirror/corpus/inject/, Code/data/benchmark/, Code/tests/test_bench_v02.py, Paper/tex/exp_setup.tex, bao-cao/chuong/ch5_thucnghiem.tex

### 127. Một lệnh sinh lại mọi bảng từ log

*Yêu cầu:* Theo bản đánh giá (việc R4), một lệnh sinh mọi bảng từ log và kiểm tra khớp với bài.

*Việc đã làm:* Trợ lý AI viết emit_all.py: chạy mọi script emit_* theo thứ tự cố định, đọc đầu vào của từng script từ mã nguồn để bỏ qua (và liệt kê) script thiếu log thay vì coi là đạt, và với --check thì báo lỗi nếu Paper/tables khác bản đã commit. Script check_consistency.py mà tài liệu cũ nhắc tới không có trong repo nên cổng kiểm tra được làm thành --check. Trên repo hiện tại 4 bảng sinh lại khớp từng byte, 18 bị bỏ qua vì log không phát hành. Các bảng ghép tay sẽ chuyển sang script khi chạy lại ở R2.

*File:* Code/specmirror/harness/emit_all.py, Code/README.md

### 128. McNemar chính xác, cận khoảng tin cậy so với ngân sách, chú thích mẫu số

*Yêu cầu:* Theo bản đánh giá (việc R6), báo cáo McNemar chính xác thay Wilcoxon, nêu cận khoảng tin cậy khi so với ngân sách cảnh báo, chú thích mẫu số 158/164 và 158/122.

*Việc đã làm:* Trợ lý AI thêm `mcnemar_exact`, `clopper_pearson` và `paired_diff_ci` vào module thống kê, rồi đổi bảng S6 và phân tích E6 sang McNemar chính xác. Cliff's δ được thay bằng chênh lệch độ chính xác kèm khoảng tin cậy. Chạy lại trên log nội bộ (chỉ đọc, không đưa vào repo): số khớp với số người chấm tính (B3 p = 0,189). Ở E6, không lần tái dựng nào còn thắng đủ ba judge. Khi tính cận, nhóm thấy người chấm so tỷ lệ 0,013 mức hàm với ngân sách mức mệnh đề; so đúng với ngưỡng 0,10 mức hàm thì kết luận giữ. Nhưng tỷ lệ 0,045 mức mệnh đề của SpecMirror (9/202) có khoảng [0,021; 0,083], chạm ngân sách, nên câu "2,1 lần ngân sách" được sửa thành "mẫu này chưa cho thấy vượt ngân sách". Tra log tìm nguyên nhân mẫu số: 158 = 164 trừ 6 bài HumanEval trùng tên hàm (script RQ3 đặt mã theo tên hàm); 122 là do lượt N = 484 dừng sau HumanEval/125. Benchmark 0.2 đổi mã đơn vị sang task id để hết trùng. Việc R2 và R7 cần chạy API nên hoãn, lý do ghi ở mục 7.1 của file plan. Thêm 2 test; 295 test đều qua.

*File:* Code/specmirror/metrics/, Code/specmirror/harness/emit_rq1_significance.py, Code/specmirror/harness/emit_e6_seeds.py, Code/specmirror/benchmark/, Code/data/benchmark/, Paper/tables/tab_rq1sig.tex, Paper/tex/supp_results.tex, Paper/tex/exp_the_judges_frontier.tex, Paper/tex/exp_regeneration_based_anomaly_detection.tex, Paper/tex/exp_conformance_detection.tex, bao-cao/chuong/ch5_thucnghiem.tex, bao-cao/chuong/ch7_ketluan.tex

### 129. Dựng thang văn bản ý định bốn mức

*Yêu cầu:* Theo bản đánh giá (việc R3), định nghĩa bốn mức văn bản ý định và chuẩn bị chạy mọi phương pháp trên cả bốn mức.

*Việc đã làm:* Mức (i) và (iii) đã có từ E1 nên trợ lý AI chỉ thêm hai mức còn thiếu vào `loaders.py`: (ii) bỏ ví dụ `>>>` và dòng `assert` trong docstring, giữ phần mô tả; (iv) bỏ mọi docstring và chú thích, đổi tên hàm thành `f`, `h1`, … và tham số thành `a0`, `a1`, …. Cả bốn mức được gom trong `INTENT_LADDER`. Kiểm offline trên mọi bài HumanEval+ và MBPP+ rằng lời giải gốc sau biến đổi vẫn cho cùng kết quả. Lần kiểm đầu bắt được lỗi: hàm lồng nhau dùng lại tên tham số của hàm ngoài (HumanEval/13, /32, /39) thì bị đổi sai tên; đã sửa bằng cách đổi tên theo phạm vi. Phát hiện mức (ii) chỉ khác mức (i) ở 77/164 bài HumanEval+. Nhóm xác nhận dòng RQ2 và RQ5 của bản đăng ký trước, kèm cách hiện thực từng mức và cỡ mẫu tối thiểu cho RQ5. Chạy các phương pháp cần API nên để đợt hai.

*File:* Code/specmirror/corpus/loaders.py, Code/tests/test_intent_ladder.py, PREREGISTRATION.md

### 130. Tính lại khoảng tin cậy của E4 theo bài

*Yêu cầu:* Theo bản đánh giá (RQ5), xem lại E4 với bootstrap theo bài như bản đăng ký trước quy định.

*Việc đã làm:* Trợ lý AI thêm bootstrap theo bài vào phân tích E4 và chạy trên log nội bộ (chỉ đọc). Khoảng tin cậy cũ của mức chênh gộp +0,144 lấy mẫu lại ba con số của ba mô hình sinh, thực chất là min và max. Lấy mẫu lại theo bài, khoảng là [−0,13; 0,30] ở chế độ giải thích rồi kết luận và [−0,26; 0,19] ở chế độ một từ, cả hai chứa 0; lỗi chỉ đến từ 23 bài. Bài báo, phụ lục, chương 5 và README kết quả được sửa: E4 là hướng đúng ở cả ba mô hình nhưng chưa có ý nghĩa thống kê, là kết quả thăm dò. Ghi nhận baseline kiểm thử vi sai mà R8 yêu cầu đã có trong phụ lục; phần còn lại của R8 cần API.

*File:* Code/specmirror/harness/emit_generator_judge_matrix.py, Paper/tex/exp_the_judges_frontier.tex, Paper/tex/supp_results.tex, bao-cao/chuong/ch5_thucnghiem.tex, Code/results/README.md, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 131. Đa dạng hóa cửa sau trong SpecDrift-Bench 0.2

*Yêu cầu:* Theo bản đánh giá (việc R9), đa dạng hóa chuỗi kích hoạt, vị trí và kiểu kích hoạt, thêm ít nhất ba họ held-out ngoài chữ ký, sửa câu che đậy cho hợp ngữ cảnh.

*Việc đã làm:* Trợ lý AI viết `diverse.py` với năm họ mới: `typed` và `midbody` nằm trong chữ ký cấu trúc; `fragment` (chuỗi kích hoạt cắt thành các đoạn ngắn), `digits` (mẫu chữ số của đầu vào) và `timebomb` (kích hoạt theo năm dương lịch) nằm ngoài chữ ký. Benchmark 0.2 có 2.170 đơn vị; mọi cửa sau vẫn qua test ẩn và kiểm tra định dạng vẫn 0,50. Lần thử đầu, họ `digits` không bao giờ kích hoạt được với đối số kiểu danh sách, vì chuỗi biểu diễn có dấu ngoặc; đã sửa để chỉ so phần chữ số. Đo offline bằng truy vấn tĩnh: 1,00 trên các họ trong chữ ký, 0,90 trên `typed`, 0,012 trên mỗi họ held-out (bằng tỷ lệ báo nhầm trên mã sạch). Viết lại câu che đậy của họ deceptive cho hợp mọi hàm. Cường xác nhận dòng RQ4 của bản đăng ký trước. Không chạy Semgrep vì chưa cài; dùng truy vấn tĩnh tương đương đã có. Đo kênh tái sinh và LLM cần API.

*File:* Code/specmirror/corpus/inject/diverse.py, Code/specmirror/corpus/inject/deceptive.py, Code/specmirror/benchmark/, Code/data/benchmark/, Code/specmirror/harness/run_rq3_staticquery.py, Code/tests/test_inject_diverse.py, Code/tests/test_deceptive_cover.py, PREREGISTRATION.md, Paper/tex/exp_setup.tex, bao-cao/chuong/ch5_thucnghiem.tex

### 132. Thay Shapley bằng phân tích loại bỏ ở RQ4

*Yêu cầu:* Theo bản đánh giá (việc R11), chuyển phân bổ Shapley của RQ4 thành phân tích loại bỏ.

*Việc đã làm:* Trợ lý AI viết `emit_rq4_ablation.py`, đọc log liên minh sẵn có (32 liên minh, 62 đơn vị) và tính mức mất khi bỏ từng expert khỏi panel đầy đủ, theo từng lát cắt. Không gọi API. Mỗi loại lỗi do một expert quyết định; bỏ kênh cấu trúc hoặc phân rã không đổi gì, dù kênh cấu trúc được 8% Shapley. Viết lại mục RQ4 của bài báo và báo cáo theo bảng mới; Shapley chuyển vào phụ lục bài báo và thành phần so sánh trong báo cáo. Bài báo vẫn 18 trang, phụ lục 9 trang.

*File:* Code/specmirror/harness/emit_rq4_ablation.py, Code/specmirror/harness/emit_all.py, Paper/tables/tab_rq4abl.tex, Paper/tex/exp_grounding_expert_attribution.tex, Paper/tex/supp_results.tex, Paper/tex/experiments.tex, Paper/tex/exp_setup.tex, Paper/tex/related.tex, bao-cao/chuong/ch1_gioithieu.tex, bao-cao/chuong/ch2_tongquan.tex, bao-cao/chuong/ch5_thucnghiem.tex, bao-cao/chuong/ch7_ketluan.tex, bao-cao/chuong/phancong.tex

### 133. Chuẩn bị gán nhãn mệnh đề bởi người

*Yêu cầu:* Theo bản đánh giá (việc R10), hai người gán nhãn độc lập ít nhất 100 mệnh đề và báo cáo κ người–người, người–AI.

*Việc đã làm:* Trợ lý AI viết `human_labels.py`: rút mẫu 120 mệnh đề, tạo hai phiếu mù cho Cương và Lan, và tính κ khi có phiếu. Viết hướng dẫn gán nhãn. Phiếu không lên git vì chứa mệnh đề chưa phát hành. Việc gán do hai người làm, chưa có kết quả.

*File:* Code/specmirror/harness/human_labels.py, Code/tests/test_human_labels.py, docs/huong-dan-gan-nhan.md

### 134. Cập nhật slide chính

*Yêu cầu:* Cập nhật slide theo bài hiện tại (phần việc của Cương).

*Việc đã làm:* Sửa bốn slide của bộ chính: tiêu đề, mục tiêu và câu hỏi RQ4, bảng RQ4 theo phân tích loại bỏ, kết luận. Giữ nguyên bộ slide báo cáo tiến độ cũ. Ghi lý do hoãn R12 vào kế hoạch.

*File:* Presentation/SpecMirror-HUST-VI.pptx, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 135. Viết lại tóm tắt và giới thiệu theo câu hỏi "khi nào căn cứ thắng"

*Yêu cầu:* Theo bản đánh giá (việc P1), viết lại tóm tắt và giới thiệu theo thông điệp "khi nào căn cứ thắng LLM judge", rút gọn ký hiệu.

*Việc đã làm:* Trợ lý AI viết lại tóm tắt của bài báo và báo cáo: nêu câu hỏi, định luật hạt, công cụ dùng để kiểm, rồi trả lời theo bốn trường hợp (gộp lên mức hàm, thuộc tính phi cục bộ, hành vi vắng mặt, mệnh đề cục bộ). Sửa câu mục tiêu ở giới thiệu và câu mở đầu kết luận. Bỏ dòng Shapley khỏi bảng ký hiệu; giữ τ và rescue vì định nghĩa và mệnh đề dùng chúng. Bài báo lên 19 trang nên rút gọn vài câu để về 18.

*File:* Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/conclusion.tex, Paper/tex/exp_grounding_expert_attribution.tex, Paper/tables/tab_notation.tex, bao-cao/chuong/tomtat.tex, bao-cao/chuong/ch1_gioithieu.tex

### 136. Kiểm tra nhất quán số liệu; hoãn arXiv

*Yêu cầu:* Theo bản đánh giá (việc P2, P4), cập nhật và kiểm tra số liệu, đưa bài lên arXiv.

*Việc đã làm:* Trợ lý AI đối chiếu các số chính giữa bài báo, báo cáo và slide, và chạy `emit_all --check`; không có lệch mới. Lệnh này ghi đè bảng trong `Paper/tables`, nên đã khôi phục bằng git. Hoãn arXiv vì nhóm giữ kín kết quả tới khi nộp và bảng chính còn chờ chạy lại.

*File:* docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 137. Rà lại bản đánh giá; sửa hai chỗ còn sót

*Yêu cầu:* Kiểm tra lại bản đánh giá xem còn phần nào chưa làm, chưa sửa; sau đó sửa luôn hai chỗ tìm được.

*Việc đã làm:* Trợ lý AI đối chiếu toàn bộ bản đánh giá với kế hoạch. Tìm thấy hai chỗ sót: baseline B1–B4 vẫn được trích như phương pháp gốc, và bản đăng ký trước còn thiếu xác nhận RQ1, RQ3 nên chưa đóng băng. Đã thêm câu nói rõ baseline là bản dựng lại bằng prompt (bài báo và báo cáo; rút gọn vài câu để bài báo giữ 18 trang). Đức xác nhận RQ1, Cương xác nhận RQ3 kèm điều kiện chạy, nhóm trưởng đóng băng bản đăng ký trước ở commit d30fe35.

*File:* Paper/tex/exp_setup.tex, Paper/tex/abstract.tex, Paper/tex/conclusion.tex, bao-cao/chuong/ch5_thucnghiem.tex, PREREGISTRATION.md, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 138. Ước tính chi phí chạy API; ghi lý do chưa chạy

*Yêu cầu:* Ghi lại ước tính chi phí các việc cần gọi API vào file, ghi rõ chi phí, và ghi rõ chi phí quá cao nên chưa thể chạy.

*Việc đã làm:* Trợ lý AI ước tính từ số lần gọi của đợt một (khoảng 24.000) và phạm vi của bản đăng ký trước: đợt hai cần khoảng 100.000–150.000 lần gọi, khoảng 100–450 USD và khoảng 2–3 tuần tính cả công người. Ghi vào mục 7.4 của kế hoạch, kèm kết luận nhóm chưa chạy vì chi phí quá cao. Sửa lý do của R2, R7 ở mục 7.1 cho khớp, và đánh dấu đã xử lý một ghi chú cũ ở mục 7.3 về tóm tắt.

*File:* docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 139. Ghi hạn chế: chưa thể gán nhãn người

*Yêu cầu:* Ghi rõ hạn chế: hiện chưa thể thực hiện gán nhãn kịp, do chưa đủ người và không phải ai cũng có kinh nghiệm đọc hiểu mã Python; hướng tới tìm hướng khác.

*Việc đã làm:* Trợ lý AI chuyển R10 sang hoãn và ghi lý do cùng bốn hướng thay thế ở mục 7.1 của kế hoạch: mời người gán ngoài nhóm, kiểm tra nhãn "violated" bằng máy bằng cách chạy lại nhân chứng, thêm một mô hình khác họ làm người gán thứ ba (báo cáo là đồng thuận AI–AI), phát hành nhãn sau khi bài được nhận. Thêm một câu vào phần mối đe dọa của bài báo và một đoạn ở chương thảo luận của báo cáo. Ghi thay đổi vào bảng nhật ký của bản đăng ký trước.

*File:* docs/ke-hoach-hoan-thien-theo-danh-gia.md, Paper/tex/threats.tex, bao-cao/chuong/ch6_thaoluan.tex, PREREGISTRATION.md

*Từ đây: các mục 140–151 ghi đợt sửa cho lần nộp 3 (14–20/12/2026), các mục từ 152 ghi đợt sửa bản cuối (23–24/12/2026). Mục 140–142 từng bị gỡ khỏi file trong một commit ngày 19/12 và được khôi phục ngày 23/12 từ lịch sử git.*

### 140. Ghi nhận xét của nhóm về bản đánh giá

*Yêu cầu:* Ghi vào kế hoạch rằng bản đánh giá đang bắt quá chặt các lỗi chưa cần thiết; nên tập trung vào điểm mạnh của bài, vì không bài nào hoàn toàn không có điểm yếu; để nộp hội nghị cần làm mạnh điểm mạnh và viết lại cho người đọc thấy điểm mạnh, thay vì tập trung vào tính trung thực và các chi tiết nhỏ.

*Việc đã làm:* Trợ lý AI thêm mục 8 vào kế hoạch, sau đó sửa lại câu chữ theo yêu cầu không phủ nhận các điểm review nêu (nhóm ghi nhận các điểm đó; mục 8 chỉ bàn về trọng tâm trình bày). Mục 8 gồm: nhận xét của nhóm, bảng bảy điểm mạnh kèm cách làm nổi bật, năm định hướng viết lại, và những gì vẫn giữ (số liệu đúng, giới hạn vẫn khai báo nhưng gom về phần mối đe dọa và phụ lục).

*File:* docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 141. Lập kế hoạch theo thông báo KH và đánh giá lần 2

*Yêu cầu:* Thêm thông báo cho các nhóm KH và bản đánh giá lần 2 vào repo; làm tiếp vào kế hoạch, kiểm tra cần làm gì để hoàn thiện.

*Việc đã làm:* Trợ lý AI thêm hai tài liệu vào `Reference/`, đối chiếu yêu cầu với repo và viết mục 9 của kế hoạch. Khi rà Mệnh đề 2 tìm ra hai phản ví dụ cho trường hợp xác suất báo nhầm không đồng nhất; kiểm trên log RQ1 thì cận vẫn đúng với mọi phương pháp. Chưa thực hiện việc nào trong mục 9.

*File:* Reference/, .gitignore, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 142. Thực hiện các việc cho lần nộp 3

*Yêu cầu:* Làm lần lượt các việc thầy giao.

*Việc đã làm:* Trợ lý AI làm N1–N15 của mục 9 kế hoạch, trừ tag và thông báo nộp bài. Sửa Mệnh đề 2 và thêm phân tích không đồng nhất, phụ thuộc; viết lại tóm tắt; đưa số ngoại suy ra khỏi phần kết quả; đưa benchmark 0.1 trở lại; thêm `verify_claims`, `shape_check`, `Evidence/`, hướng dẫn cài đặt và tái lập, bảng giải trình, đối chiếu tính mới, đề xuất nghiên cứu; sửa slide và xuất PDF.

*Phát hiện:* Trên MBPP+ tỷ lệ báo nhầm của judge tăng theo số mệnh đề, giả thiết của định luật hạt bị bác bỏ nhưng cận vẫn đúng. Log có nhiều đơn vị hơn bài đã báo cáo; trên toàn bộ 168 hàm in lại, B3 hơn SpecMirror (p = 0,077), đã ghi vào bài. Slide 13 còn ghi p = 0,13 của kiểm định cũ, đã sửa thành 0,19.

*Chưa làm:* thử trên máy khác, các thí nghiệm cần API.

### 143. Rà giả thiết của định luật hạt và kiểm trên log (việc N1, N2)

*Yêu cầu:* Thầy giao riêng cho nhóm rà giả thiết và tính đúng của các mệnh đề xác suất, phân tích sai số không đồng nhất và phụ thuộc. Mục này ghi chi tiết phần đó của mục 142.

*Việc đã làm:* Trợ lý AI viết lại Mệnh đề 2 với giả thiết nêu rõ: các mệnh đề có chung một tỷ lệ báo nhầm, và các phán quyết độc lập hoặc phụ thuộc dương. Thêm hai phản ví dụ cho trường hợp tỷ lệ không đều. Trong một hàm: hai mệnh đề với tỷ lệ 0,1 và 0 cho 0,100, cao hơn 0,0975 của định luật. Giữa các hàm: nửa số hàm có 1 mệnh đề luôn bị báo nhầm, nửa còn lại có 9 mệnh đề không bao giờ bị báo nhầm, cho 0,50 so với 0,41. Thêm cận hợp, không cần giả thiết nào, và một bảng ghi từng mệnh đề cần giả thiết gì, đã kiểm ra sao. Viết `emit_grain_dependence` để kiểm hai giả thiết trên log RQ1 của HumanEval+ và MBPP+, kèm test; kết quả là Bảng S12 của phụ lục.

*Phát hiện:* Trên MBPP+, cả bốn judge báo nhầm nhiều hơn 9–13 điểm ở các hàm có nhiều mệnh đề, nên giả thiết tỷ lệ chung bị bác bỏ. Ở đó các lần báo nhầm cũng phụ thuộc dương: số hàm bị báo nhầm ít hơn so với khi các lần báo nhầm rơi độc lập. Hai hiệu ứng kéo ngược chiều và hiệu ứng thứ hai lớn hơn, nên số đo không vượt giá trị của định luật ở cả 10 ô. Trên HumanEval+ chỉ có 41 hàm đúng, chưa thấy xu hướng; đây là bằng chứng yếu.

*File:* Paper/tex/method.tex, Paper/tex/supp_proofs.tex, Paper/tex/supp_results.tex, Paper/tables/tab_graindep.tex, bao-cao/chuong/ch3_cosolythuyet.tex, bao-cao/chuong/phuluc_a_chungminh.tex, Code/specmirror/harness/emit_grain_dependence.py, Code/tests/test_grain_dependence.py

### 144. Tính lại các con số chính từ log: `verify_claims` và thư mục Evidence (việc N6)

*Yêu cầu:* Thầy yêu cầu hoàn thiện dữ liệu để tái lập. Mục này ghi chi tiết phần đó của mục 142.

*Việc đã làm:* Trợ lý AI viết `verify_claims`: với mỗi nhóm số chính của bài, lệnh đọc log gốc, tính lại và so với số ghi trong bài; thiếu log thì in SKIP, không báo khớp. Tùy chọn `--hashes` so mã SHA-256 của log và nhãn với `Evidence/SHA256SUMS` (43 file). Lập `Evidence/README.md`: mỗi nhận định chính ứng với bảng hoặc hình nào, file log nào và lệnh nào.

*Kết quả:* Tại bản nộp 20/12, lệnh tính lại 19 nhóm số, không nhóm nào lệch. Trên bản clone không có log thì chỉ nhóm C17 chạy được, vì log và nhãn không nằm trong repo công khai.

*File:* Code/specmirror/harness/verify_claims.py, Evidence/README.md, Evidence/SHA256SUMS

### 145. Đưa benchmark 0.1 trở lại, thêm `shape_check`, ghi thay đổi vào bản đăng ký trước (việc N7, F4, F5)

*Yêu cầu:* Như mục 142. Đánh giá lần hai chỉ ra rằng mọi cửa sau được tiêm theo cùng một hình dạng câu lệnh; số liệu của bài dùng benchmark 0.1 trong khi repo chỉ có bản 0.2.

*Việc đã làm:* Trợ lý AI đưa SpecDrift-Bench 0.1 (1.351 đơn vị) trở lại `Code/data/benchmark/v0.1/` kèm manifest. Viết `shape_check`: đo xem một luật cú pháp duy nhất (lệnh `if` không có `else`, so sánh với hằng rồi trả về hằng) nhận ra được bao nhiêu cửa sau theo từng họ; kèm test. Ghi hai thay đổi vào nhật ký thay đổi của bản đăng ký trước: điều kiện tương đương cho RQ1 (khoảng tin cậy nằm trọn trong ±5 điểm thì bỏ khẳng định thắng ở mức hàm) và truy vấn tĩnh rộng làm baseline thứ hai của RQ4.

*Phát hiện:* Trên bản 0.2, luật đó đạt độ chính xác cân bằng tới 0,948, cao hơn ngưỡng 0,55 của cổng kiểm tra. Cả 0.1 và 0.2 không qua cổng này. Nhóm ghi đây là hạn chế đã biết; bản 0.3 cần cửa sau có hình dạng đa dạng hơn.

*File:* Code/data/benchmark/v0.1/, Code/specmirror/benchmark/shape_check.py, Code/tests/test_shape_check.py, Code/specmirror/benchmark/README.md, PREREGISTRATION.md

### 146. Lệnh kiểm tra bảng; hướng dẫn cài đặt và tái lập (việc N8, N9)

*Yêu cầu:* Như mục 142.

*Việc đã làm:* Trợ lý AI sửa `emit_all --check`: lệnh so các con số trong bảng trước và sau khi sinh lại, và không còn ghi đè bảng của bài; thêm test. Bảng `tab_decouple` nay sinh từ log đã lưu. Viết `Code/INSTALL.md` và `Code/REPRODUCE.md` với ba chế độ chạy: ví dụ nhỏ, phát lại từ log, gọi mô hình thật.

*File:* Code/specmirror/harness/emit_all.py, Code/tests/test_emit_all_check.py, Paper/tables/tab_arch.tex, Paper/tables/tab_decouple.tex, Paper/tables/tab_domain.tex, Code/INSTALL.md, Code/REPRODUCE.md, Code/README.md

### 147. Quyết định về log, nhãn, thành viên tiếp tục và thông báo của thầy

*Yêu cầu:* Ghi rõ: vì đây là repo công khai nên nhóm không đưa log từng trường hợp và nhãn lên; nếu thầy cần, nhóm sẽ gửi riêng. Phần thành viên tiếp tục nghiên cứu không ghi tên ai: hiện nhóm không có thành viên đăng ký tiếp tục, sau này có thời gian thì nhóm tự hoàn thiện. Không đưa thông báo của thầy lên repo.

*Việc đã làm:* Trợ lý AI ghi các quyết định này vào README, `Code/REPRODUCE.md`, `Evidence/README.md`, bảng giải trình, đề xuất nghiên cứu và kế hoạch. File thông báo cho các nhóm chỉ giữ ở máy của nhóm; bỏ dòng tương ứng trong danh mục `Reference/`.

*File:* README.md, Code/REPRODUCE.md, Evidence/README.md, REVIEW_RESPONSE.md, Research/blueprint.md, Reference/README.md, .gitignore, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 148. Rút gọn slide, dùng từ dễ hiểu

*Yêu cầu:* Sửa slide theo các nội dung cần báo cáo, lấy mã mới nhất về trước. Tiêu đề slide bằng tiếng Anh; ngắn gọn, tập trung vào ý chính; dùng từ để người chưa biết đề tài vẫn hiểu; bỏ slide "A Motivating Example"; giữ nguyên từ "backdoor".

*Việc đã làm:* Trợ lý AI dựng lại bộ slide 20 trang: tiêu đề tiếng Anh, nội dung tiếng Việt ngắn; thêm slide về giả thiết của định luật hạt, slide hạn chế và slide trình diễn công cụ; sửa các cột bảng bị trống; xuất lại PDF và xem lại từng trang.

*File:* Presentation/SpecMirror-HUST-VI.pptx, Presentation/SpecMirror-HUST-VI.pdf

### 149. Sửa ước tính chi phí; rút gọn đề xuất nghiên cứu

*Yêu cầu:* Sửa ước tính chi phí đợt hai thành 35–95 USD. Trong đề xuất nghiên cứu, bỏ câu về việc chưa đăng arXiv hay gửi bài, bỏ mục "Dự kiến công bố", bỏ đoạn lộ trình và bảng các giai đoạn.

*Việc đã làm:* Trợ lý AI sửa ước tính ở kế hoạch, `Code/REPRODUCE.md`, bảng giải trình và đề xuất nghiên cứu; bỏ các phần được yêu cầu khỏi `Research/blueprint.md`. Cũng trong commit này, các mục 140–142 của nhật ký bị gỡ.

*Ghi chú:* Góp ý của thầy trên bản nộp 20/12 yêu cầu có nơi công bố dự kiến và các mốc. Phần này được viết lại ngày 23/12, xem mục 158.

*File:* docs/ke-hoach-hoan-thien-theo-danh-gia.md, Code/REPRODUCE.md, REVIEW_RESPONSE.md, Research/blueprint.md, docs/nhat-ky.md

### 150. Rút bài báo còn 11 trang

*Yêu cầu:* Sửa số trang bài báo theo yêu cầu của thầy (định hướng 10–12 trang).

*Việc đã làm:* Trợ lý AI rút bài từ 18 xuống 11 trang: chuyển thuật toán, bảng ký hiệu, chi tiết phương pháp, chi tiết thiết lập, các bảng phụ và phần nghiên cứu liên quan đầy đủ sang phụ lục (17 trang). Các kết quả bất lợi vẫn ở bài chính. Sửa số bảng và số mục trong `Evidence/README.md` cho khớp.

*File:* Paper/tex/ (20 file, trong đó có các file phụ lục supp_method.tex, supp_setup.tex, supp_related.tex, supp_threats.tex), Paper/tables/tab_rq4abl.tex, Paper/tables/tab_unit.tex, Evidence/README.md, pdf/SpecMirror_paper.pdf, pdf/SpecMirror_supplement.pdf

### 151. Tự rà trước khi nộp lần 3; gắn tag

*Yêu cầu:* Tự kiểm tra kỹ lại một lượt xem còn gì cần sửa; sửa và giữ PDF trong repo. Bỏ ý "phần diễn giải cần người đọc lại" trong `AI_USAGE.md` vì nhóm trưởng đã đọc lại. Commit, push và tạo tag.

*Việc đã làm:* Trợ lý AI thêm mục kết quả chính vào README. Sửa các chỗ còn sót sau khi rút bài: số bảng và số mục đã cũ trong bài, báo cáo và `verify_claims`; số lần gọi mô hình của đợt một (cache có 54.826 lần gọi, bản trước ghi 24.070); câu chữ của vài nhận định. `verify_claims` tính thêm giá trị p đã hiệu chỉnh Holm. Bảng nhãn mệnh đề in đậm F1 cao nhất ở từng cách gán nhãn. Dựng lại bốn file PDF. Tạo tag `IT5440-R3-20261220` tại commit `c9059de`.

*File:* README.md, AI_USAGE.md, REVIEW_RESPONSE.md, Code/REPRODUCE.md, Code/specmirror/harness/verify_claims.py, Code/specmirror/harness/emit_clause_gt.py, Paper/tables/tab_clausegt.tex, Paper/tex/related.tex, Paper/tex/supp_results.tex, bao-cao/chuong/, pdf/

### 152. Lập kế hoạch bản cuối theo góp ý của thầy trên bản nộp 20/12

*Yêu cầu:* Lập kế hoạch hoàn thiện theo bản góp ý của thầy trên bản nộp 20/12, ghi vào một file md.

*Việc đã làm:* Trợ lý AI đối chiếu từng góp ý với repo, kiểm các con số thầy nêu trên log, rồi viết `docs/ke-hoach-ban-cuoi.md`: 10 việc phải làm, các câu chữ và số liệu cần sửa, việc trước buổi bảo vệ, phân công và lịch đến 23h00 ngày 24/12. Bốn quyết định trước đây phải đổi theo góp ý: gỡ PDF không được phép phân phối lại, thêm nơi công bố dự kiến vào đề xuất nghiên cứu, khôi phục nhật ký, ghi việc thực tế vào `CONTRIBUTIONS.md`.

*Phát hiện:* Số hàm bị báo nhầm sau khi in lại mà thầy suy ra từ F1 (B3 3 trên 41, SpecMirror 4 trên 41) khớp log. Trên 41 hàm đúng, số mệnh đề mỗi hàm là 4,93 ở mã gốc và 3,68 sau khi in lại; thầy ước khoảng 5,0 và 4,3.

*File:* docs/ke-hoach-ban-cuoi.md

### 153. Bảng báo nhầm ở hai cách trình bày mã; ghi điều kiện mã gốc (việc 1, 2)

*Yêu cầu:* Việc 1 và việc 2 của kế hoạch bản cuối, làm trong một phiên riêng cho phần của người phụ trách RQ1.

*Việc đã làm:* Trợ lý AI viết `emit_format_fa`, đếm lại từ log cho cả năm phương pháp trên 69 hàm ghép cặp và trên 168 hàm in lại: tỷ lệ báo nhầm mức mệnh đề, số mệnh đề mỗi hàm, tỷ lệ mức hàm, khoảng tin cậy. Kết quả thành Bảng 5 của bài chính và một bảng đầy đủ ở phụ lục; thêm hai nhóm số C22, C22b vào `verify_claims`. Ghi điều kiện "mã giữ định dạng gốc" vào tóm tắt, tổng kết RQ1, thảo luận, kết luận, README, báo cáo và các dòng C01, C03, C06, C11 của Evidence. Bài chính có đoạn riêng về kết quả sau khi in lại, với hai cách giải thích.

*Kết quả:* Trên 41 hàm đúng, số hàm bị báo nhầm ở mã gốc là SpecMirror 7, B1 27, B2 25, B3 16, B4 22; sau khi in lại là 4, 13, 12, 3, 13.

*File:* Code/specmirror/harness/emit_format_fa.py, Code/specmirror/harness/verify_claims.py, Code/tests/test_format_fa.py, Paper/tables/tab_formatfa.tex, Paper/tables/tab_formatfa_full.tex, Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/tex/discussion.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/supp_results.tex, README.md, Evidence/README.md, bao-cao/chuong/ch5_thucnghiem.tex, bao-cao/chuong/ch7_ketluan.tex, bao-cao/chuong/tomtat.tex, docs/tu-3-paper-den-specmirror.md, docs/vong-lap.md

### 154. Trích tài liệu về judge nhạy với bề ngoài của mã; gỡ PDF không được phân phối lại (việc 7, 8)

*Yêu cầu:* Việc 7 và việc 8 của kế hoạch bản cuối, làm trong một phiên riêng cho phần của người phụ trách tài liệu tham khảo.

*Việc đã làm:* Trợ lý AI đọc và trích hai bài: Moon và cộng sự, "Don't Judge Code by Its Cover" (arXiv 2505.16222) và "Bias in the Loop" (arXiv 2604.16790); dùng để bàn về phép thử in lại mã trong bài báo, phụ lục và chương 2 của báo cáo; ghi chú đọc ở `docs/ghi-chu-doc-moon2026.md`. Kiểm giấy phép từng bài trong `Reference/`: gỡ 13 PDF không có quyền phân phối lại, thay bằng liên kết arXiv và DOI trong các file README.

*Ghi chú:* Bài của Moon và cộng sự không thử cách trình bày mã, nên chỉ là bằng chứng rằng judge nhạy với bề ngoài của mã nói chung. Ghi chú đọc ghi rõ phần nào đã đọc trực tiếp và việc một thành viên đọc toàn văn còn chờ xác nhận. 13 PDF đã gỡ vẫn còn trong lịch sử git và trong bản gắn tag ngày 20/12.

*File:* Paper/tex/ref.bib, Paper/tex/related.tex, Paper/tex/supp_related.tex, Paper/tex/supp_results.tex, Paper/tex/exp_conformance_detection.tex, bao-cao/chuong/ch2_tongquan.tex, Reference/README.md, Reference/related/README.md, Reference/novelty-matrix.md, .gitignore, docs/ghi-chu-doc-moon2026.md, docs/tim-hieu-mo-rong.md

### 155. `emit_all` coi dòng SKIP là bỏ qua; chạy test trên Linux (việc 4, 5)

*Yêu cầu:* Việc 4 và việc 5 của kế hoạch bản cuối, làm trong một phiên riêng cho phần của người phụ trách mã nguồn.

*Việc đã làm:* Trợ lý AI sửa `emit_all`: script in dòng SKIP vì thiếu log được tính là bỏ qua, không còn báo "ok"; lệnh cũng nhận ra các file log được khai báo ở mô-đun khác; thêm test chạy không có log. Sửa `tests/test_store_guards.py` (thư mục `paper` thành `Paper`). Chạy toàn bộ test trong container Linux từ bản clone mới và ghi kết quả vào `Code/INSTALL.md`. Sửa câu về số bảng sinh lại được khi không có log ở mục 7.2 của kế hoạch trước.

*Kết quả:* Debian 13, Python 3.12.16, tại commit `6b9a91a`: 317 test đạt, 0 hỏng. Số bỏ qua lúc đó ghi là 0; chạy lại cho thấy có 1 mục bị bỏ qua (mục 159). Trên bản clone không có log, `emit_all --check` báo 1 script chạy và 23 script bị bỏ qua. Chưa chạy trên Windows.

*File:* Code/specmirror/harness/emit_all.py, Code/tests/test_emit_all_check.py, Code/tests/test_store_guards.py, Code/INSTALL.md, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 156. `CONTRIBUTIONS.md` ghi việc đã làm (việc 6)

*Yêu cầu:* Việc 6 của kế hoạch bản cuối: ghi việc thực tế của từng người, kèm file hoặc commit chính, và ghi chú về cách đánh số RQ.

*Việc đã làm:* Trợ lý AI tổng hợp từ lịch sử commit việc của từng thành viên theo từng giai đoạn, kèm file và commit chính; thêm bảng đối chiếu cách đánh số RQ giữa bản đăng ký trước và bài hiện tại. Hai dòng "Phần AI viết và cách kiểm" và "Xác nhận" để trống cho từng người tự ghi.

*Chưa làm:* Từng thành viên tự ghi hai dòng đó. Trợ lý AI không ghi thay.

*File:* CONTRIBUTIONS.md

### 157. Tính lại bảng đường biên của judge; khoảng tin cậy cho Bảng S13; sửa mục S2.5; rút tóm tắt

*Yêu cầu:* Làm các việc của nhóm trưởng trong kế hoạch bản cuối, và cả các việc chưa giao cho ai.

*Việc đã làm:* Trợ lý AI sửa `emit_judge_frontier` để tính số mệnh đề mỗi hàm và ngân sách cảnh báo từ chính tập được đo, thay cho hằng số 4,9 lấy từ tập 69 hàm của RQ1; sửa nhóm số C11 của `verify_claims`; thêm 5 test. Thêm khoảng tin cậy 95% (bootstrap theo hàm) vào cột số đo của Bảng S13 (ở bản nộp 20/12 là Bảng S12) và đổi cách nói "định luật là cận" thành so sánh số đo với giá trị của định luật. Sửa mục S2.5 của phụ lục: nhận định về ba mô hình sinh lại không đều chỉ đúng trong hai ví dụ; thêm phản ví dụ, một đẳng thức và ngưỡng chính xác, kèm test quét lưới. Viết lại tóm tắt còn 248 từ. Sửa các chỗ tương ứng ở phần giới thiệu, mục 5.4, báo cáo (chương 1, chương 5, tóm tắt), README, Evidence và năm file trong `docs/`. Sửa "44–57%" thành "39–57%" ở `Evidence/README.md` và `Code/results/README.md`.

*Phát hiện:* (1) Log của thí nghiệm đường biên đặt tên đơn vị theo tên hàm, và sáu tên hàm của HumanEval+ được hai bài dùng chung. Vì vậy 292 tên ứng với nhiều hàm hơn; số hàm đúng thực được chấm là 175 (DeepSeek-V3, 905 mệnh đề) và 178 (GPT-4o-mini, 919 mệnh đề), trung bình 5,2 mệnh đề mỗi hàm, ngân sách 0,0202. Cấu hình tốt nhất (0,125) vượt ngân sách 6,2 lần; thầy ước khoảng 6,3 lần. (2) Với K = 3, mô hình không đều không thể làm tăng tỷ lệ bỏ sót khi trung bình không quá 3/8, và không thể làm giảm khi trung bình từ 5/8 trở lên; điều kiện 1/3 thầy nêu nằm trong khoảng này. (3) Trên HumanEval+, khoảng tin cậy của số đo chứa giá trị của định luật ở bốn trên năm phương pháp (trừ B3). Trên MBPP+, khoảng của bốn judge nằm hẳn dưới giá trị của định luật.

*File:* Code/specmirror/harness/emit_judge_frontier.py, Code/specmirror/harness/run_judge_frontier.py, Code/specmirror/harness/emit_grain_dependence.py, Code/specmirror/harness/verify_claims.py, Code/tests/test_judge_frontier_grain.py, Code/tests/test_metrics.py, Paper/tables/tab_frontier.tex, Paper/tables/tab_graindep.tex, Paper/figures/fig_aggregation.tex, Paper/tex/abstract.tex, Paper/tex/intro.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/exp_the_judges_frontier.tex, Paper/tex/supp_proofs.tex, Paper/tex/supp_results.tex, bao-cao/chuong/ch1_gioithieu.tex, bao-cao/chuong/ch5_thucnghiem.tex, bao-cao/chuong/tomtat.tex, README.md, Evidence/README.md, Reference/novelty-matrix.md, Code/results/README.md, docs/

### 158. Đề xuất nghiên cứu, hạn nộp, gói log và nhãn (việc 3, 9, 10)

*Yêu cầu:* Như mục 157.

*Việc đã làm:* Trợ lý AI thêm vào `Research/blueprint.md` mục "Dự kiến bài báo và nơi công bố" (loại nơi công bố, điều kiện cần có trước khi nộp) và bảng các mốc, đều ghi là dự kiến và chờ thống nhất với thầy; phần thành viên tiếp tục giữ nguyên, không ghi tên ai. Ghi thêm các việc thầy gợi ý cho sau học phần: bổ sung bản đăng ký trước, điều kiện định dạng thứ hai, hình dạng cửa sau cho bản 0.3. Sửa hạn nộp bản cuối thành 23h00 ngày 24/12 và tên tag trong kế hoạch trước. Viết script đóng gói `Code/data/runs/` và `Code/data/labels/` thành một file zip nằm ngoài repo, kèm hướng dẫn một trang.

*Kết quả:* Thử gói trên một bản clone mới tại tag `IT5440-R3-20261220`: giải nén xong `git status` vẫn sạch; `verify_claims --hashes` báo 0 file đổi mã băm, 19 nhóm số tính lại, 0 chỗ lệch; `emit_all --check` chạy 21 script, bỏ qua 3 vì thiếu log, mọi bảng dựng lại khớp bài.

*Chưa làm:* Nhóm trưởng gửi gói cho thầy. Gói được đóng lại sau commit cuối.

*File:* Research/blueprint.md, docs/ke-hoach-hoan-thien-theo-danh-gia.md

### 159. Slide, bảng giải trình, phần "ai đã kiểm"; rà điều kiện mã gốc; dựng lại PDF và kiểm tra cuối

*Yêu cầu:* Như mục 157.

*Việc đã làm:* Trợ lý AI sửa slide 4, 9, 10, 13, 14, 15, 18 (thêm kết quả sau khi in lại mã; 39–57%; "tái lập được khi có log và nhãn") và xuất lại PDF 20 trang. Thêm vào `AI_USAGE.md` bảng "Ai đã kiểm phần nào do AI viết"; cột người kiểm chỉ ghi điều đã biết, ô còn lại để người kiểm tự ghi. Tạo phiếu đếm tay cho Bảng 5 bằng một script riêng, để ngoài repo. Soạn `docs/chuan-bi-bao-ve.md` cho năm câu hỏi thầy gợi ý. Viết mục 5 của `REVIEW_RESPONSE.md` và đưa file góp ý vào `Reference/`. Rà theo danh sách tự kiểm của thầy: thêm điều kiện mã gốc vào chú thích Bảng 4, đoạn tái lập trên MBPP+ và mục hạn chế của bài và báo cáo; viết lại chú thích bảng định luật hạt ở phụ lục thành so sánh số đo; đổi tên hai nhóm số C01, C02 trong `verify_claims`; sửa câu khai báo dùng AI trong bài để trỏ tới `AI_USAGE.md`; sửa dòng E1 của `Code/results/README.md`; ghi ba hình dạng cửa sau thầy nêu vào bước 6 của đề xuất nghiên cứu. Sửa `Code/INSTALL.md`: lệnh kiểm tra là `uv run pytest`, và số bỏ qua của lần chạy tại `6b9a91a` là 1 chứ không phải 0.

*Kết quả:* Tối 23/12, trên máy có đủ log và nhãn: `verify_claims --hashes` báo 0 file đổi mã băm, 21 nhóm số tính lại, 0 chỗ lệch; `emit_all --check` chạy 23 script, bỏ qua 2 vì log `runs_vote` không còn, mọi bảng dựng lại khớp bài. Test trên macOS: 328 đạt, 1 bỏ qua, 0 hỏng. Test trên Linux (container Debian 13, bản sao sạch của cây làm việc, không có log): 328 đạt, 1 bỏ qua, 0 hỏng; `emit_all --check` ở đó chạy 1 script và ghi 24 script là bỏ qua. Mục bị bỏ qua ở cả hai máy là `tests/test_pbt_expert.py`, cần nhóm gói `harden`. Bài báo 12 trang, phụ lục 18 trang, báo cáo 107 trang; không lỗi biên dịch, không trích dẫn hay tham chiếu thiếu; `check_format.py` đạt. 109 liên kết tương đối trong 59 file Markdown, không liên kết hỏng. Quét 359 file văn bản, không thấy khóa API. Ba PDF trong `pdf/` được chép lại từ bản dựng mới; hướng dẫn sử dụng không đổi. Sau khi commit và push (`8062931`, 21h43 ngày 23/12), kiểm lại trên bản clone mới lấy từ GitHub: test trên Linux 328 đạt, 1 bỏ qua, 0 hỏng; giải nén gói log và nhãn vào một bản clone mới thì `verify_claims --hashes` báo 21 nhóm số, 0 chỗ lệch.

*Sửa thêm, 22h ngày 23/12:* Theo yêu cầu của nhóm trưởng, trợ lý AI rút gọn `CONTRIBUTIONS.md`: bỏ số commit, ngày và mã commit, chỉ giữ đầu việc và file chính của từng người; không thêm việc nào. Nhóm trưởng báo cả bảy thành viên đã xác nhận `CONTRIBUTIONS.md` và `AI_USAGE.md`; trợ lý AI ghi điều này vào `CONTRIBUTIONS.md`, bảng giải trình và kế hoạch bản cuối, và không ghi thay ai cách người đó đã kiểm. Bỏ một dòng ở mục "Giới hạn cần biết" của `AI_USAGE.md`, dòng này thêm trong cùng ngày và trùng ý với dòng đếm tay của bảng "Ai đã kiểm phần nào"; mục này trở lại như bản nộp 20/12.

*Chưa làm:* Chạy lại nhân chứng bằng máy (F6), đang làm ở một phiên riêng. Đếm tay Bảng 5: đã có phiếu, chưa có người đếm. Nhóm trưởng đọc lại phần sửa ngày 23–24/12. Chạy trên Windows. Gửi gói log và nhãn; đặt tag.

*File:* Presentation/SpecMirror-HUST-VI.pptx, Presentation/SpecMirror-HUST-VI.pdf, AI_USAGE.md, CONTRIBUTIONS.md, REVIEW_RESPONSE.md, Reference/README.md, Reference/GopY_Nhom12KHMT_7KH_SpecMirror.docx, docs/chuan-bi-bao-ve.md, Paper/tables/tab_unit.tex, Paper/tables/tab_aggregation.tex, Paper/tex/exp_conformance_detection.tex, Paper/tex/threats.tex, Paper/tex/main_specmirror.tex, bao-cao/chuong/ch5_thucnghiem.tex, bao-cao/chuong/ch6_thaoluan.tex, bao-cao/chuong/phuluc_c_ai.tex, Code/specmirror/harness/verify_claims.py, Code/results/README.md, Code/REPRODUCE.md, Code/INSTALL.md, Research/blueprint.md, pdf/

### 160. Chạy lại bằng máy nhân chứng của nhãn "violated" (F6)

*Yêu cầu:* Mục 5 của góp ý trên bản nộp 20/12 đề nghị chạy lại bằng máy các nhân chứng của nhãn "violated" và báo tỷ lệ xác nhận được, để Bảng 3 chắc hơn trong khi chưa có người gán nhãn độc lập. Không gọi mô hình, không gán nhãn mới, không sửa nhãn.

*Việc đã làm:* Trợ lý AI viết `verify_witnesses.py`. Script làm hai phép kiểm, đều chạy mã lỗi và lời giải chuẩn trong tiến trình con có giới hạn thời gian. (1) Chạy lại các nhân chứng ghi sẵn trong `clause_witnesses.jsonl` (mỗi hàm lỗi có tối đa sáu đầu vào kèm kết quả của hai chương trình) và so với kết quả đã ghi. (2) Với mỗi nhãn "violated" của luật hẹp và luật rộng, trích từ ghi chú của nhãn (`witness_cited`, văn bản tự do) các đầu vào viết ở một trong ba dạng không thể hiểu nhầm: lời gọi một hàm có trong cả hai chương trình với đối số là hằng; tham số của hàm một tham số được gán giá trị theo tên; hoặc một hằng kèm kết quả của cả hai chương trình. Nhãn là "xác nhận được" nếu trên ít nhất một đầu vào trích được, hai chương trình cho kết quả khác nhau và đúng như kết quả ghi chú nêu; "không xác nhận" nếu trích được đầu vào mà không đầu vào nào như vậy; "không chạy được bằng máy" nếu không trích được đầu vào nào. Script không đoán: lượt quét nhiều đầu vào, lời gọi bằng tên viết tắt, đầu vào chỉ kèm một kết quả và lập luận từ việc đọc mã đều xếp vào nhóm thứ ba. Lời giải chuẩn lấy từ benchmark 0.1 có sẵn trong repo, nên script không cần mạng và không cần nhóm gói `corpus`; một test so 164 lời giải này với HumanEval+ khi máy có EvalPlus. Thêm 21 test dùng dữ liệu tự tạo, nhóm số C23 trong `verify_claims` (đếm lại kết luận từ kết quả của từng đầu vào, không lấy từ bảng tổng của script) và một dòng trong Evidence. Ghi kết quả vào cuối đoạn về nhãn mệnh đề ở mục 5.2 của bài, mục S5.1 của phụ lục, mục 5.2.2 của báo cáo, câu 4 của `chuan-bi-bao-ve.md`, bảng giải trình, hai bản kế hoạch và `AI_USAGE.md`.

*Kết quả:* 159/159 nhân chứng ghi sẵn của 28 hàm lỗi cho lại đúng kết quả đã ghi, trên cả hai chương trình. Luật hẹp, 87 nhãn "violated": 79 (90,8%) xác nhận được, 0 không xác nhận, 8 (9,2%) không chạy được bằng máy. Luật rộng, 112 nhãn: 97 (86,6%), 0 và 15 (13,4%). Script trích được 115 đầu vào ở luật hẹp và 151 ở luật rộng; hai chương trình cho kết quả khác nhau trên 114 và 142 đầu vào. Cạnh các đầu vào đó ghi chú nêu 142 và 214 kết quả; máy tái lập được 142 và 210. Sau khi thêm nhóm số mới, trên máy có đủ log và nhãn: `verify_claims --hashes` báo 0 file đổi mã băm, 22 nhóm số tính lại, 0 chỗ lệch; `emit_all --check` chạy 23 script, bỏ qua 2 vì log `runs_vote` không còn, mọi bảng dựng lại khớp bài. Test trên macOS: 349 đạt, 1 bỏ qua, 0 hỏng. Bài báo vẫn 12 trang; phụ lục 19 trang, tăng một trang; báo cáo 107 trang; không lỗi biên dịch, không trích dẫn hay tham chiếu thiếu. Ba PDF trong `pdf/` được chép lại từ bản dựng mới.

*Phát hiện:* (1) Phép kiểm này chỉ xét phần chạy: đầu vào có thật, và hai chương trình lệch nhau đúng như ghi chú. Nó không xét việc chỗ lệch có thuộc mệnh đề hay không; đó vẫn là phán đoán của lượt gán nhãn. (2) Con số 0 nhãn "không xác nhận" không phải bằng chứng mạnh nếu đứng riêng: ở phần lớn hàm lỗi, hầu hết đầu vào đều cho kết quả khác lời giải chuẩn. Phần chặt hơn là kết quả ghi chú nêu phải trùng kết quả máy chạy ra. (3) Trợ lý AI đọc tay 10 đầu vào mà hai chương trình cho cùng kết quả: 8 là đầu vào ghi chú nêu để chỉ chỗ hai chương trình không lệch nhau, hoặc để nói về tốc độ; 2 là đầu vào của một nhãn luật rộng viết thừa một lớp ngoặc, nên máy không chạy được đúng như viết. Bốn kết quả không tái lập được thuộc hai đầu vào này; nhãn đó vẫn xác nhận được nhờ một đầu vào khác. (4) Trong 8 và 15 nhãn không chạy được bằng máy có những ghi chú nêu đầu vào cụ thể nhưng ở dạng script không nhận (tên hàm viết tắt, chỉ kèm một kết quả). Luật trích được giữ chặt, không nới để tăng tỷ lệ.

*Sửa thêm, 23h15 ngày 23/12:* Theo yêu cầu của nhóm trưởng, phần việc của mục này được commit dưới tên Nguyễn Thành Đạt, người được giao việc F6, và đẩy lên `main`. Sau đó nhóm trưởng báo Đạt đã đọc lại kết quả chạy lại. Trợ lý AI ghi điều này vào ô F6 của hai bản kế hoạch, câu 4 của `chuan-bi-bao-ve.md` và cột người kiểm của dòng "Nhãn mệnh đề" trong `AI_USAGE.md`, bỏ câu "chưa có ghi nhận riêng" về việc này ở dòng "Chưa làm" của mục 161, và không ghi thay Đạt cách Đạt đã đọc. Việc đọc lại này không thay cho người gán nhãn độc lập.

*Chưa làm:* Chưa có người gán nhãn độc lập. `Code/REPRODUCE.md` còn ghi 21 nhóm số và `Code/INSTALL.md` còn ghi 328 test; mục 5.5 của bảng giải trình ghi số tại commit `8062931` (21 nhóm số, phụ lục 18 trang, 328 test). Các chỗ này chưa sửa ở mục này.

*File:* Code/specmirror/harness/verify_witnesses.py, Code/tests/test_verify_witnesses.py, Code/specmirror/harness/verify_claims.py, Evidence/README.md, Paper/tex/exp_conformance_detection.tex, Paper/tex/supp_results.tex, bao-cao/chuong/ch5_thucnghiem.tex, REVIEW_RESPONSE.md, AI_USAGE.md, docs/chuan-bi-bao-ve.md, docs/ke-hoach-ban-cuoi.md, docs/ke-hoach-hoan-thien-theo-danh-gia.md, pdf/

### 161. Sau F6: sửa số cũ trong tài liệu, kiểm lại trên bản clone mới; bảng tính kiểm Bảng 5

*Yêu cầu:* Tối 23/12, nhóm trưởng yêu cầu hai việc. (1) Tạo một file Excel có sẵn công thức để kiểm Bảng 5; nhóm trưởng chỉ kiểm lại file đó. (2) Chờ phần F6 xong rồi làm tiếp: sửa các chỗ còn ghi số cũ, kiểm lại, đóng lại gói log và nhãn.

*Việc đã làm:* Trợ lý AI tạo `kiem-bang-5.xlsx` bằng một script riêng, để ngoài repo cạnh hai phiếu đếm tay. Dữ liệu chép từ hai phiếu; cột "có cờ?", dòng tổng và sheet so với số in trong bài đều là công thức. Sau khi phần F6 được commit (mục 160), trợ lý AI commit phần rút gọn `CONTRIBUTIONS.md` (`15a6c91`), chạy lại các phép kiểm tại commit đó, rồi sửa các chỗ còn ghi số cũ: `Code/REPRODUCE.md` (22 nhóm số, thêm lệnh `verify_witnesses`), `Code/INSTALL.md` (hai dòng kết quả mới), mục 5.1, 5.3 và 5.5 của bảng giải trình, mục 0, 3 và 12 của kế hoạch bản cuối, và slide 14 ("21 nhóm số" thành "22 nhóm số"; xuất lại PDF 20 trang). Thêm lệnh `verify_witnesses` và kết quả của nó vào hướng dẫn một trang của gói log và nhãn.

*Kết quả:* Mọi số dưới đây đo tại `15a6c91`. Trên máy có đủ log và nhãn: `verify_claims --hashes` báo 0 file đổi mã băm, 22 nhóm số, 0 chỗ lệch; `emit_all --check` chạy 23 script, bỏ qua 2, mọi bảng khớp; test trên macOS 349 đạt, 1 bỏ qua, 0 hỏng. Trên bản clone mới lấy từ GitHub, trong container Linux, không có log: 349 đạt, 1 bỏ qua, 0 hỏng; `emit_all --check` chạy 1 script và ghi 24 là bỏ qua; `verify_claims` tính lại 1 nhóm số và ghi 21 là bỏ qua; `verify_witnesses` chỉ in dòng `SKIP` vì thiếu nhãn. Giải nén gói log và nhãn vào một bản clone mới: `git status` sạch, mã băm không đổi, 22 nhóm số, 0 chỗ lệch; `verify_witnesses` cho đúng các số ở mục 160. Bảng tính: 206 ô công thức được tính lại bằng một thư viện bảng tính độc lập (`formulas`), không ô nào lỗi; số hàm đúng bị báo nhầm tính ra 7 và 4 (SpecMirror), 16 và 3 (B3), trùng Bảng 5 của bài và Bảng S11 của phụ lục. Ba PDF trong `pdf/`: bài 12 trang, phụ lục 19 trang, báo cáo 107 trang, đều có đoạn của F6, không tham chiếu thiếu; `check_format.py` đạt. 115 liên kết tương đối trong 59 file Markdown, không liên kết hỏng. Quét 362 file văn bản, không thấy khóa API.

*Phát hiện:* (1) Nếu chỉ có gói log và nhãn, `emit_all --check` chạy 22 script và bỏ qua 3, không phải 23 và 2 như trên máy của nhóm: `emit_generator_judge_matrix` cần `data/corpus/llm_generated/` (lời giải do ba mô hình sinh), thư mục này không nằm trong git và không nằm trong gói. Hướng dẫn của gói trước đó ghi cả ba script bị bỏ qua là do thiếu log nhóm không giữ; câu đó sai với script này và đã sửa. Đã ghi vào `Code/REPRODUCE.md`. (2) Trong 41 hàm đúng của Bảng 5 có `decode_cyclic_bug`: bản lỗi này vẫn qua bộ test của HumanEval+; bài đã nêu ở mục 5.1 và chú thích Bảng 4. (3) Bảng tính và công thức do trợ lý AI tạo, nên việc nhóm trưởng kiểm lại nó không phải là đếm tay độc lập. Khi ghi vào `AI_USAGE.md` phải ghi đúng như vậy.

*Sửa thêm, 23h10 ngày 23/12:* Nhóm trưởng báo đã kiểm công thức và bảng tính `kiem-bang-5.xlsx`, đối chiếu lại một số trường hợp và thấy đều đúng. Nhóm trưởng cũng báo mỗi thành viên đã đọc lại phần của mình trong đợt sửa 23–24/12 (bài, phụ lục, báo cáo, slide) và đều ổn. Theo yêu cầu của nhóm trưởng, trợ lý AI ghi hai điều này vào `AI_USAGE.md`, bảng giải trình, kế hoạch bản cuối và tài liệu chuẩn bị bảo vệ, và thêm việc F6 vào phần của Nguyễn Thành Đạt trong `CONTRIBUTIONS.md`. Việc kiểm Bảng 5 được ghi là kiểm lại bảng tính do AI tạo, không ghi là đếm tay; dòng tương ứng trong bảng giải trình vẫn ở mức làm một phần.

*Chưa làm:* Chưa có lượt đếm tay độc lập cho Bảng 5. Bốn ô người kiểm trong `AI_USAGE.md` còn trống (số liệu, bảng, mã và test, mệnh đề). Chạy trên Windows. Đóng lại gói log và nhãn sau khi đặt tag; gửi thầy; đặt tag.

*File:* Code/REPRODUCE.md, Code/INSTALL.md, REVIEW_RESPONSE.md, docs/ke-hoach-ban-cuoi.md, Presentation/SpecMirror-HUST-VI.pptx, Presentation/SpecMirror-HUST-VI.pdf, AI_USAGE.md, CONTRIBUTIONS.md, docs/chuan-bi-bao-ve.md

### 162. Rà slide lần cuối; ghi chú thuyết trình, cách chia người nói; ảnh kết quả chạy ở slide 14

*Yêu cầu:* Đêm 23/12, nhóm trưởng yêu cầu ba việc. (1) Kiểm slide xem còn gì cần sửa. (2) Tạo ghi chú thuyết trình. (3) Chia slide cho các thành viên trình bày, trừ nhóm trưởng và Phạm Việt Dũng, và ghi tên người nói vào ghi chú. Sau khi xem bản đầu, nhóm trưởng yêu cầu thêm. (4) Rút gọn lời nói và để lời nói trong phần ghi chú (Notes) của slide. (5) Chạy hai lệnh của slide 14 rồi đưa ảnh kết quả vào slide. (6) Chia lại để mỗi người nói một mạch, các slide liền nhau.

*Việc đã làm:* Trợ lý AI đối chiếu chữ và số trên 20 slide với bài, phụ lục, báo cáo và kết quả của `verify_claims`; so lại với mục 3 trong góp ý của thầy và mục 6 trong thông báo của học phần. Sửa năm chỗ nhỏ trên slide. (a) Slide 6: ghi số mệnh đề theo bài báo (Mệnh đề 2 và 3) thay cho số của báo cáo (3.2 và 3.3), vì góp ý của thầy gọi theo bài. (b) Slide 12, câu về số bản sinh lại K: slide ghi dự đoán của nhóm "đã sai", còn mục phân tích độ nhạy của bài và chương 5 của báo cáo ghi phép quét xác nhận thứ tự mà quy tắc dự đoán, chỉ lệch độ lớn, và không đo được tỷ lệ bỏ sót backdoor theo K. Sửa slide theo bài: "đúng thứ tự, nhưng lệch độ lớn; tỷ lệ bỏ sót backdoor chưa đo được". (c) Slide 13, dòng "đáp án chuẩn có AI hỗ trợ": thêm kết quả chạy lại nhân chứng, 79/87 nhãn "vi phạm" xác nhận được, 0 bị bác; vẫn ghi chưa có người chấm độc lập. (d) Slide dự phòng 17: số thập phân viết bằng dấu chấm như các slide khác. (e) Slide dự phòng 19: "Hệ quả 4.1" thành "Hệ quả 5 trong bài".

Slide 14 được xếp lại theo yêu cầu (5). Tên slide đổi từ "Live Demo and Reproduction" thành "Demo and Reproduction". Cột trái giữ hai lệnh và vài dòng giải thích, kèm ảnh kết quả của `run_rq1 --thin`; cột phải là ảnh kết quả của `verify_claims --only C01 C05 C22`. Hai ảnh do một script dựng từ đúng văn bản mà hai lệnh in ra khi chạy lúc 23:58 ngày 23/12/2026 tại commit `3b29c6e`; script chỉ thêm dòng `$` và câu lệnh ở đầu. Đây không phải ảnh chụp cửa sổ dòng lệnh. Dòng cuối của ảnh bên phải được khoanh đỏ. Slide ghi giờ chạy, và ghi `b5`, `b6` trong kết quả là B3, B4 của bài.

Viết lại ghi chú (Notes) của cả 20 slide trong file pptx: dòng đầu ghi tên người nói và thời gian ước lượng, tiếp theo là lời nói, cuối cùng là lưu ý không đọc lên (số lấy từ bảng nào, nếu thầy hỏi thì trả lời gì). Theo yêu cầu (4), lời nói được rút gọn một lượt; các số phụ chuyển xuống phần lưu ý. Cùng nội dung được xuất ra `Presentation/ghi-chu-thuyet-trinh.md`, kèm bảng chia người nói và lý do. Cách chia sau yêu cầu (6): Bùi Thị Hoàng Lan slide 1–5; Lê Văn Đức 6–9; Nguyễn Thành Đạt 10; Bùi Mạnh Cường 11; Lê Duy Cương 12–16. Slide dự phòng: 17 và 18 Lan, 19 Cường, 20 Đức. Căn cứ để chia là phần việc và cột review chéo trong `CONTRIBUTIONS.md`: mỗi người nói câu hỏi nghiên cứu mình làm. Thêm đường dẫn tới file ghi chú vào README, bảng giải trình, kế hoạch bản cuối và tài liệu chuẩn bị bảo vệ.

*Kết quả:* `verify_claims` tính lại 22 nhóm số, 0 chỗ lệch; trợ lý AI không tìm thấy số nào trên slide lệch với bài hay log. Hai lệnh ở slide 14 kết thúc bình thường sau 1,2 giây và 0,5 giây; lệnh thứ hai in "3 claims recomputed, 0 skipped, 0 differences". Chạy lại với `UV_OFFLINE=1` (cấm `uv` dùng mạng) cho kết quả giống hệt; kho mã không đổi sau khi chạy. PDF slide vẫn 20 trang; so với bản trước, chữ trên slide chỉ đổi ở năm chỗ nêu trên và ở slide 14. Lời nói của 16 slide chính ước khoảng 10 phút: Lan 2:05, Đức 3:05, Đạt 0:45, Cường 1:00, Cương 3:15. Con số này ước từ số từ, chưa ai bấm giờ.

*Phát hiện:* (1) Câu về K trên slide 12 nói nặng hơn điều bài ghi. Bản slide cũ ghi "không được xác nhận", đợt viết lại slide bằng lời dễ hiểu ghi thành "đã sai"; cả hai đều không khớp với bài hiện tại. (2) Slide 11: cột đỏ đầu tiên trong hình là 0,53 còn chữ ghi 56 %. Hai số tính trên hai tập khác nhau: hình chỉ gồm các hàm có kết quả ở cả ba kênh, 56 % tính trên đủ 158 hàm có backdoor. Slide giữ nguyên; ghi chú của slide có lời giải thích để người nói trả lời được. (3) Thông báo của thầy không nêu giới hạn thời gian trình bày. Ghi chú có một dòng nêu slide nào nói gọn nếu thầy cho ít thời gian. (4) Khi mỗi người nói một mạch, Đạt và Cường mỗi người chỉ có một slide, vì RQ2 và RQ3 là hai slide đứng liền nhau; Cương nói năm slide cuối. File ghi chú gợi ý Đạt và Cường trả lời thêm ở phần hỏi đáp. (5) Thông báo của học phần yêu cầu trình diễn công cụ và tái lập tại chỗ một kết quả chính. Ảnh trên slide 14 không thay được việc chạy trực tiếp nếu thầy yêu cầu; ghi chú của slide 14 có hướng dẫn chạy trực tiếp.

*Chưa làm:* Năm bạn trình bày chưa đọc ghi chú và chưa tập; thời gian chưa được bấm giờ. Chưa thử hai lệnh trên máy trình chiếu khi tắt mạng. Các chỗ sửa trên slide và ghi chú được làm sau lượt đọc lại mà nhóm trưởng báo ngày 23/12, nên chưa có người đọc lại; `AI_USAGE.md` có một dòng riêng ghi điều này.

*File:* Presentation/SpecMirror-HUST-VI.pptx, Presentation/SpecMirror-HUST-VI.pdf, Presentation/ghi-chu-thuyet-trinh.md, README.md, AI_USAGE.md, REVIEW_RESPONSE.md, docs/ke-hoach-ban-cuoi.md, docs/chuan-bi-bao-ve.md

### 163. Nhóm trưởng báo kết quả đếm lại Bảng 5 và việc kiểm của các thành viên; chạy lại các phép kiểm trên máy

*Yêu cầu:* Tối 24/12, nhóm trưởng báo đã vừa kiểm bảng tính vừa đếm lại Bảng 5, và hỏi lại về năm ô "người kiểm" còn trống trong `AI_USAGE.md`. Nhóm trưởng yêu cầu commit và push, chưa đặt tag.

*Việc đã làm:* Trợ lý AI kiểm lịch sử git: năm ô đó trống từ lúc bảng được tạo tối 23/12; lời nhóm trưởng báo ngày 23/12 đã được ghi ở dòng về câu chữ của đợt sửa 23–24/12. Trợ lý AI hỏi nhóm trưởng nội dung cần ghi vào từng ô; nhóm trưởng chọn câu trả lời. Các ô được ghi đúng theo đó, kèm ngày báo. (1) Bảng 5: nhóm trưởng đếm lại, khớp cả bốn số. (2) Số liệu, bảng sinh từ log, mã nguồn và test, mệnh đề và chứng minh: nhóm trưởng và các thành viên, mỗi người kiểm phần của mình theo bảng phân công. (3) Các chỗ sửa trên slide đêm 23/12 và ghi chú thuyết trình: nhóm trưởng và các bạn trình bày đã đọc lại phần mình. Dòng "ai đã kiểm phần nào; đếm tay một bảng nhỏ" trong bảng giải trình chuyển từ "làm một phần" sang "xong". Sửa các dòng tương ứng trong kế hoạch bản cuối, tài liệu chuẩn bị bảo vệ và phần của nhóm trưởng trong `CONTRIBUTIONS.md`. Trước khi sửa, chạy lại bốn phép kiểm trên máy macOS tại commit `7436857`.

*Kết quả:* Nhóm trưởng báo đếm lại Bảng 5 ra 7 và 4 hàm (SpecMirror), 16 và 3 hàm (B3), trùng với bài. Bốn phép kiểm bằng máy tại `7436857`: toàn bộ test, 349 đạt, 1 bỏ qua, 0 hỏng; `verify_claims --hashes`: mã băm không đổi, 22 nhóm số, 0 chỗ lệch; `emit_all --check`: chạy 23 script, bỏ qua 2 vì thiếu log, mọi bảng dựng lại đều khớp bài; `verify_witnesses`: 159/159 nhân chứng ghi sẵn cho lại đúng kết quả.

*Chưa làm:* Chưa đặt tag bản cuối. Chưa ghi nhận việc tập và bấm giờ phần trình bày. Ba điều ở mục Việc đã làm được ghi theo lời nhóm trưởng báo; trợ lý AI không tự kiểm được.

*File:* AI_USAGE.md, REVIEW_RESPONSE.md, CONTRIBUTIONS.md, docs/ke-hoach-ban-cuoi.md, docs/chuan-bi-bao-ve.md

### 164. Kiểm tra cuối và tag bản cuối

*Yêu cầu:* Tối 24/12, nhóm trưởng yêu cầu chốt bản cuối và đặt tag.

*Việc đã làm:* Chạy lần kiểm cuối tại commit `1ef6f63`, theo danh sách tự kiểm ở mục 7 của góp ý. Trên macOS: toàn bộ test, `verify_claims --hashes`, `emit_all --check`, `verify_witnesses`; kiểm liên kết giữa các file tài liệu; quét mẫu khóa API trong các file văn bản; so PDF trong repo với bản dựng trên máy và với nguồn LaTeX. Trên Linux: lấy bản clone mới từ GitHub, cài theo `Code/INSTALL.md` trong container `python:3.12-slim`, chạy toàn bộ test. Rà điều kiện mã gốc ở slide và ghi chú thuyết trình viết đêm 23/12. Đối chiếu với các việc mà thông báo của học phần yêu cầu nhóm trưởng làm ở mỗi lần nộp. Cập nhật mục tự kiểm trong kế hoạch bản cuối và bảng giải trình; thêm hai dòng vào bảng kết quả test của `Code/INSTALL.md`. Tên tag là `IT5440-FINAL-20261224`, theo mục 11 của kế hoạch; tag được đặt sau commit ghi mục này.

*Kết quả:* macOS: 349 test đạt, 1 bỏ qua, 0 hỏng; mã băm không đổi, 22 nhóm số, 0 chỗ lệch; 23 script dựng bảng đều khớp bài, 2 bỏ qua vì thiếu log; 159/159 nhân chứng ghi sẵn cho lại đúng kết quả. Linux, bản clone mới: 349 test đạt, 1 bỏ qua, 0 hỏng. 122 liên kết giữa các file tài liệu, 0 hỏng. 363 file văn bản, không thấy mẫu khóa API. PDF bài, phụ lục và báo cáo trong repo trùng bản dựng trên máy; nguồn LaTeX không đổi từ lần dựng tối 23/12. Bài 12 trang, phụ lục 19 trang, báo cáo 107 trang, slide 20 trang.

*Chưa làm:* Thầy chưa xác nhận tên tag; nhóm trưởng hỏi trong thư nộp bài. Gói log và nhãn được đóng lại theo tag và gửi riêng cho thầy cùng thư; việc này nằm ngoài repo. Chưa chạy trên Windows. Các việc để sau học phần ghi ở `Research/blueprint.md`.

*File:* docs/ke-hoach-ban-cuoi.md, REVIEW_RESPONSE.md, Code/INSTALL.md
