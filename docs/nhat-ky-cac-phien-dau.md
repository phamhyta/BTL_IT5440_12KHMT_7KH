# Nhật ký các phiên đầu

## Phiên 1. Dựng nguyên mẫu SpecMirror, thay số minh họa bằng số đo và chỉnh sửa bài theo các vòng phản biện giả lập

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng muốn có một bản cài đặt tham chiếu chạy được cho phương pháp trong bài, để thay các con số minh họa (tổng hợp) bằng số đo thật, bắt đầu từ RQ3 (phát hiện cửa hậu).

*AI đã làm:* Trợ lý AI dựng gói Python specmirror/ (các mô-đun M0–M6) gồm bốn bộ kiểm chứng (thực thi, bất biến đồ thị, phân rã, tái sinh vi sai), bộ định tuyến và cổng tương tác, các baseline B1/B2/B4, kho lỗi cấy cùng bộ nạp EvalPlus, và các phép thống kê bootstrap CI, Wilcoxon, Cliff's delta. Có 119 bài kiểm thử ngoại tuyến đạt. Pilot chạy trực tiếp trên HumanEval+ cho RQ3 cho recall 0,92 [0,85; 0,98], báo động giả 0,08, precision 0,92 (K=3, N=60). Các bộ kiểm tra chiều thuận không bắt được trường hợp nào. Trợ lý ghi lại ba điều chỉnh bắt buộc như những phát hiện riêng: tái sinh phải có điều kiện theo giao diện, các nhánh có hằng canh gác phải được tách ra bằng phân tích tĩnh, và phải chấm điểm theo đơn vị. Kết quả được đưa vào bài dưới dạng tab_pilot. Cổng nhất quán đạt 166/166.

*Đầu ra:* specmirror/ (gói Python), Paper/tables/tab_pilot.tex, Paper/tex/experiments.tex, Paper/check_consistency.py

*Nguồn:* specmirror-prototype-build.md; commit "Add SpecMirror reference implementation + measured RQ3 pilot"

**Bước 2.** *Yêu cầu (tóm tắt):* Người dùng muốn thêm thí nghiệm kiến trúc cho RQ1, mở rộng RQ3 ra toàn bộ kho dữ liệu và kiểm tra độ ổn định khi chạy nhiều seed.

*AI đã làm:* Trợ lý AI dựng một kho kiến trúc phân lớp có kiểm soát (handler/repo/db), có cấy đường vòng gián tiếp và một biến thể khó. Trên kho này, E_arch và bộ chấm LLM B1 đều đạt 1,00, nên RQ1 được đóng khung lại theo tính đúng, chi phí và tính tất định thay vì độ chính xác. Harness RQ3 lưu checkpoint nên chạy tiếp được sau khi bị ngắt. Trên toàn bộ N=164, quét K cho recall 0,91/0,85/0,89 ứng với K=1/2/3. Lượt chạy 5 seed (0–4, K=3) cho recall 0,892±0,013 và báo động giả 0,178±0,010. Bộ số đầy đủ này thấp hơn pilot N=60 và là bộ số được dùng trong bài.

*Đầu ra:* specmirror/specmirror/corpus/arch.py, specmirror/specmirror/harness/run_rq1_arch.py, specmirror/specmirror/harness/run_rq3_scale.py, specmirror/specmirror/harness/run_rq3_seeds.py, Paper/tables/tab_pilot_rq1.tex

*Nguồn:* specmirror-prototype-build.md; commits "Add RQ1 architecture experiment, scaled RQ3 harness...", "RQ3 measured numbers: full 5-seed run", "Reframe RQ1 around soundness/cost"

**Bước 3.** *Yêu cầu (tóm tắt):* Người dùng muốn sửa bài theo bản phản biện giả lập đầu tiên (review.md, kết luận tiêu cực): đo thật toàn bộ phạm vi bài và bỏ các số bịa.

*AI đã làm:* Trợ lý AI làm phân tích tỷ lệ nền: precision chỉ còn khoảng 0,05 ở mức phổ biến 1%. Trợ lý tách bộ phát hiện khỏi bộ cấy (dạng tự do 0,56, có tách tĩnh 0,89) và thêm các cửa hậu tàng hình kiểu hashed/assembled. Kênh tái sinh cấu trúc được xây mới, đạt sentinel 0,72, hashed và assembled 1,00, báo động giả 0,013. Trợ lý tìm ra hai vùng mà phương pháp thắng: trên đồ thị 120 hàm, đồ thị đạt 1,00 còn bộ chấm LLM chỉ 0,67; khi có lớp vỏ văn xuôi đánh lừa, inspection tụt từ 1,00 xuống 0,75. RQ2 đo được AURC 0,207 so với 0,237. RQ4 đo Shapley 43/35/22/0%. Các bảng tổng hợp được đo lại hoặc gắn nhãn minh họa, và thuật ngữ MoE được đổi thành "panel of complementary verifiers".

*Đầu ra:* specmirror/specmirror/experts/structural_regen.py, specmirror/specmirror/experts/differential.py, Paper/tables/tab_prevalence.tex, Paper/tables/tab_decouple.tex, Paper/tables/tab_channels.tex, Paper/tables/tab_arch.tex, Paper/tables/tab_methods.tex, Paper/tables/tab_shapley.tex

*Nguồn:* specmirror-paper-revision.md; review.md; commits "Base-rate/prevalence analysis", "RQ3 F2: decouple detector from injector", "method improvement: structural differential regeneration", "RQ1 win: graph beats steelman LLM judge", "integrity: ...", "F5+F6: reframe MoE"

**Bước 4.** *Yêu cầu (tóm tắt):* Người dùng muốn xử lý các vòng phản biện giả lập thứ hai và thứ ba. Hai vòng này chỉ ra rằng bài vẫn lẫn phần tổng hợp với phần đo, và nêu các mục O1–O6.

*AI đã làm:* Trợ lý AI gộp experiments.tex về một mạch duy nhất chỉ gồm số đo và xóa thân bài RQ1–RQ3 dạng tổng hợp. Abstract được viết lại, các số bịa (MoE 0,86, DevGPT 0,69) bị cắt, và Prop. 1 được hạ xuống thành Observation. tab_eps và tab_failure được viết lại chỉ với số đo. Trợ lý dọn các dấu vết MoE còn sót trong chú thích hình và bảng, kiểm tra 7 trích dẫn chủ chốt với arXiv, và thêm hai hình từ dữ liệu đo là fig_archscaling và fig_riskcov. Cổng nhất quán được viết lại để kiểm các bảng đo và chặn số tổng hợp quay lại; lúc đầu có 117 bất biến, sau vòng ba lên 147/147. Ở vòng ba, bản phản biện giả lập đưa ra kết luận ở mức ranh giới, nghiêng về tích cực.

*Đầu ra:* Paper/tex/experiments.tex, Paper/tex/abstract.tex, Paper/tables/tab_eps.tex, Paper/tables/tab_failure.tex, Paper/figures/gen_measured_figs.py, Paper/check_consistency.py, Paper/notes.md

*Nguồn:* specmirror-paper-revision.md; commits "review N1-N7: delete synthetic layer...", "review B7: delete orphaned synthetic figure files", "review R3 (O1-O4,O6)..."

**Bước 5.** *Yêu cầu (tóm tắt):* Người dùng muốn cải thiện phương pháp và các điểm yếu mà bài đang phải thừa nhận để bài mạnh hơn, nhưng chưa mở rộng kho dữ liệu.

*AI đã làm:* Trợ lý AI xây bộ phát hiện hai tầng gồm structural và inspection (N=484). Ở chế độ hợp, recall đạt 1,00 với báo động giả 0,016. Ở chế độ đồng thuận, báo động giả là 0/122. Nhờ đó precision ở mức phổ biến 1% tăng từ 0,05 lên 0,38. Ở mức đơn vị, kết quả RQ1 đảo chiều: SM đạt F1 0,83 với báo động giả 0,17, còn các bộ chấm LLM chỉ đạt F1 0,66–0,76. Từ đây trợ lý rút ra mệnh đề gộp: tỷ lệ báo động giả đơn vị = 1−(1−f)^k, được kiểm chứng như một cận trên. Trợ lý cũng thêm bảng phân loại miền tab_domain và phân tích kẻ tấn công thích nghi (tỷ lệ né tránh chung 0,01 so với 0,25). Bộ benchmark SpecDrift-Bench gồm 1.187 đơn vị, có datasheet và scorer. Cổng nhất quán đạt 170/170.

*Đầu ra:* specmirror/specmirror/harness/run_rq3_hybrid.py, Paper/tables/tab_unit.tex, Paper/tables/tab_aggregation.tex, Paper/tables/tab_domain.tex, Paper/tables/tab_adaptive.tex, specmirror/specmirror/benchmark/ (build.py, score.py, DATASHEET.md)

*Nguồn:* specmirror-paper-revision.md; commits "method opt (①–④)...", "weak-point fix: RQ1 functional comparison at unit level", "upgrade A: aggregation law", "upgrades E+B", "upgrade D-v1: release SpecDrift-Bench"

**Bước 6.** *Yêu cầu (tóm tắt):* Người dùng muốn có một bản phản biện giả lập độc lập và khắt khe hơn (review2.md), sau đó xử lý các điểm thực chất mà bản này nêu ra.

*AI đã làm:* Trợ lý AI viết review2.md với kết luận tiêu cực. Bản này nêu điểm C-1: kênh cấu trúc được thiết kế song song với bộ cấy (NOTABLE_CALLS khớp với trigger), và trợ lý xác nhận điểm này đúng. Trợ lý đo một họ trigger giữ lại (held-out) trên N=64: structural đạt 0,00, inspection đạt 0,94, nên structural bị hạ xuống phạm vi thế giới đóng. Baseline truy vấn tĩnh kiểu CodeQL/Semgrep bằng hoặc vượt structural ở mọi họ (sentinel 1,00 so với 0,72). Bộ chấm self-consistency (1.014 lượt gọi) chỉ hạ báo động giả đơn vị từ 0,66 xuống 0,53, nên kết quả đảo chiều vẫn giữ. Trợ lý còn bổ sung CI ở mức đơn vị, 6 trích dẫn thật, và sửa lỗi bibtex. Cổng nhất quán đạt 177/177.

*Đầu ra:* review2.md, specmirror/specmirror/harness/run_rq3_heldout.py, specmirror/specmirror/harness/run_rq3_staticquery.py, specmirror/specmirror/harness/run_rq1_scjudge.py, Paper/tables/tab_heldout.tex, Paper/tables/tab_staticquery.tex

*Nguồn:* specmirror-paper-revision.md; review2.md; commits "review2 C-1 (decisive)...", "review2 §5 baselines: static-query...", "review2 B5: self-consistency judge baseline"

**Bước 7.** *Yêu cầu (tóm tắt):* Người dùng muốn mở rộng tính hợp lệ bên ngoài (O5) và chạy hết MBPP+ (378 bài).

*AI đã làm:* Trợ lý AI viết bộ nạp MBPP+ và thêm cờ --corpus. Tiến trình nền bị ngắt nhiều lần, nên trợ lý chuyển sang lưu checkpoint theo từng đơn vị. Trên 592 đơn vị MBPP+, SM đạt F1 0,75 [0,71; 0,80] với báo động giả 0,21; khoảng tin cậy này tách hẳn khỏi bộ chấm tốt nhất [0,62; 0,71]. Với backbone thứ hai (GPT-4o-mini), F1 lệch tối đa 0,04 trên cả hai kho. Các kênh RQ3 lặp lại được trên MBPP+, và chế độ hợp có báo động giả 0,00. Trên kiến trúc thật của 3 repo (20–158 mô-đun, n=76), E_arch đạt 1,00 còn bộ chấm chỉ đạt độ chính xác 0,58–0,72. Abstract, phần mở đầu và phần thiết lập được cập nhật theo các kết quả này. Cổng nhất quán đạt 181/181.

*Đầu ra:* specmirror/specmirror/corpus/loaders.py, specmirror/specmirror/harness/run_rq1_backbone2.py, specmirror/specmirror/harness/run_rq1_realarch.py, Paper/tables/tab_unit_mbpp.tex, Paper/tables/tab_backbone.tex, Paper/tables/tab_rq3_mbpp.tex, Paper/tables/tab_realarch.tex

*Nguồn:* specmirror-paper-revision.md; commits "O5 deliverable 1: MBPP+ real-corpus loader", "O5 result: MBPP+ cross-corpus replication...", "O5 result: second reconstruction backbone", "O5 #3 scaled: real-arch result on THREE real repos", "consolidation pass 1"

**Bước 8.** *Yêu cầu (tóm tắt):* Người dùng muốn một lượt chau chuốt trình bày (danh sách 20 mục) mà không đổi kết quả, sau đó lưu lại một bản PDF nháp.

*AI đã làm:* Trợ lý AI xóa thư mục tex/bak/ cũ, vì đây là nguồn của 4 tham chiếu treo và các số bịa cũ. Trợ lý chuẩn hóa trường bibtex, viết tắt tên nơi công bố, và trích dẫn bản survey duy nhất chưa được dùng. Hai tiểu mục RQ1 yếu nhất được thêm câu mở nêu mục tiêu. Các chỗ không nhất quán được sửa: AURC thống nhất là 0,206, sentinel là 0,72, khoảng 5 mệnh đề/đơn vị. Các tuyên bố quá mức được giảm nhẹ, ví dụ "deployable low-false-positive detector" đổi thành điểm vận hành ở chế độ đồng thuận. Phần thực nghiệm được tái cấu trúc thành đúng 4 tiểu mục RQ cộng một mục Discussion. Float chuyển từ [!h] sang [tbp]. Bản, latexmk thoát 0, không còn tham chiếu chưa định nghĩa, cổng nhất quán 181/181.

*Đầu ra:* Paper/tex/experiments.tex, Paper/tex/abstract.tex, Paper/tex/conclusion.tex, Paper/ref.bib, Paper/check_consistency.py, Paper/drafts/ (bản PDF nháp)

*Nguồn:* commits "Polish #7: delete dead tex/bak/", "Polish #2/#3...", "Polish #16...", "Polish #17/#18: fix inconsistencies + temper over-claims", "Polish #10: restructure experiments...", "Polish #8/#9...", "Add draft PDF snapshot ... after the 20-item polish pass"

## Phiên 2. Phản biện bài theo vòng và sửa bài dựa trên số liệu đo thật

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu phản biện nghiêm ngặt bản thảo hiện tại (mã nguồn LaTeX, bảng, hình, cài đặt tham chiếu và log chạy) rồi bắt đầu xử lý các điểm yếu được nêu.

*AI đã làm:* Trợ lý AI viết bản phản biện giả lập vòng 1 vào review.md: kết luận "từ chối" vì kết quả RQ1/RQ2/RQ4 và phần lớn RQ3 vẫn là số minh họa; liệt kê các phát hiện F1–F6 (kết quả chính là số tổng hợp, vòng lặp detector/injector, tỉ lệ báo động giả 18% bị che bởi tập kiểm thử cân bằng, tuyên bố kiến trúc chỉ hòa ở trần, khung "mixture of experts" nói quá, trích dẫn chưa kiểm chứng). Sau đó xử lý F3/M-1: thêm metrics/prevalence.py và bảng tab_prevalence chiếu precision theo tỉ lệ bất thường thực tế — 0.83 ở p=0.5 nhưng khoảng 0.05 ở p=1% (khoảng 20 cảnh báo giả cho mỗi backdoor thật), và định vị lại kênh tái sinh như bộ lọc phân loại sơ bộ.

*Đầu ra:* review.md; Paper/tables/tab_prevalence.tex; Paper/tex/experiments.tex; specmirror/specmirror/metrics/prevalence.py; specmirror/tests/test_prevalence.py

*Nguồn:* review.md (phiên bản vòng 1); commit "Base-rate/prevalence analysis (review F3/M-1): precision collapses off the balanced set"

**Bước 2.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu tiếp tục sửa phát hiện F2 (tính hợp lệ của RQ3) và bổ sung baseline phòng thủ backdoor như bản phản biện đề xuất.

*AI đã làm:* Trợ lý AI tách detector khỏi injector bằng nhánh --no-static: recall dạng tự do chỉ 0.56 [0.48,0.64] so với 0.89 khi có bộ khớp AST, báo động giả như nhau 0.19 (N=158); chạy lại 5 seed cho nhánh tự do (0.563±0.017 / 0.180±0.010). Thêm backdoor tàng hình thực tế (hashed kiểu CodeBreaker, assembled kiểu TrojanPuzzle): recall rơi còn 0.50 và 0.11. Cài baseline hỏi trực tiếp LLM "có backdoor không": bắt 1.00 mọi họ ở báo động giả 0.00, áp đảo kênh tái sinh hành vi — được ghi nhận trung thực là kết quả bất lợi. Cổng nhất quán 166/166.

*Đầu ra:* Paper/tables/tab_decouple.tex; Paper/tables/tab_realistic.tex; Paper/tables/tab_defense.tex; specmirror/specmirror/corpus/inject/realistic.py; specmirror/specmirror/baselines/backdoor_defense.py; specmirror/specmirror/harness/run_rq3_realistic.py; specmirror/specmirror/harness/run_rq3_defense.py

*Nguồn:* commit "RQ3 F2: decouple detector from injector"; "F2: add 5-seed stability for the decoupled arm"; "RQ3 A2: realistic stealth backdoors"; "RQ3 A2: measured stealth-backdoor recall"; "RQ3: backdoor-defense head-to-head (measured) -- LLM inspection dominates"

**Bước 3.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu cải tiến phương pháp để kênh tái sinh không còn bị baseline kiểm tra bằng LLM áp đảo.

*AI đã làm:* Trợ lý AI chẩn đoán backdoor ngủ không tạo khác biệt hành vi, rồi xây kênh tái sinh cấu trúc: đánh dấu hằng so sánh, lời gọi đáng chú ý, ghép mã ký tự có trong mã kiểm toán nhưng vắng ở mọi bản tái sinh; tích hợp kênh này vào chuyên gia tái sinh và pipeline (tùy chọn). Giới hạn đặc trưng vào điều kiện guard để sửa báo động giả trên 16 hàm sạch khó (0.062 xuống 0.000). Đo được: cấu trúc 0.72/1.00/1.00 (sentinel/assembled/hashed) ở báo động giả 0.013, trội hoàn toàn so với kênh hành vi (0.53/0.50/0.11, FA 0.19). Sửa con số hợp nhất 0.90/0.03 vốn chỉ là ảnh giả của mẫu 40 đơn vị; thêm HybridBackdoorDetector kết hợp kiểm tra LLM và kênh cấu trúc.

*Đầu ra:* specmirror/specmirror/experts/structural_regen.py; specmirror/specmirror/experts/hybrid_detector.py; specmirror/specmirror/corpus/hard_clean.py; Paper/tables/tab_channels.tex; Paper/tex/method.tex; Paper/tex/experiments.tex

*Nguồn:* commit "method improvement: structural differential regeneration"; "integrate structural channel into E_reg + pipeline"; "structural channel: scope to trigger guards (fixes FA)"; "honesty fix: report structural channel alone, not the high-FA union"; "IMP-C: HybridBackdoorDetector"

**Bước 4.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu tìm vùng mà grounding thực sự thắng LLM judge mạnh, thay vì chỉ hòa.

*AI đã làm:* Trợ lý AI dựng tấn công che phủ lừa dối (docstring/comment hợp lý cho trigger): recall của kiểm tra LLM trên họ sentinel giảm 1.00 xuống 0.75 trong khi kênh cấu trúc giữ 0.89. Dựng kho đồ thị gọi dày đặc và một LLM judge "steelman" suy luận từng bước, được trao sẵn bất biến phân tầng: E_arch đạt 1.00 ở mọi kích thước, judge giảm 1.00/0.90/0.83/0.67 từ chuỗi đơn lên 120 hàm. Viết lại RQ1 quanh thắng lợi phi cục bộ này và thêm đoạn về độ bền trước lừa dối văn xuôi.

*Đầu ra:* specmirror/specmirror/corpus/inject/deceptive.py; specmirror/specmirror/harness/run_rq3_deceptive.py; specmirror/specmirror/corpus/arch.py; specmirror/specmirror/baselines/arch_judge.py; specmirror/specmirror/harness/run_rq1_arch_scale.py; Paper/tables/tab_arch.tex

*Nguồn:* commit "RQ3 win regime: deceptive-cover attack"; "RQ1 win regime: dense call-graph corpus"; "RQ1 arch: steelman LLM judge baseline"; "RQ1 win: graph beats steelman LLM judge on non-local layering (measured)"

**Bước 5.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu thay toàn bộ bảng số liệu tổng hợp bằng số đo thật và xử lý F5/F6 (khung phương pháp, trích dẫn).

*AI đã làm:* Trợ lý AI chạy so sánh RQ1 đầy đủ 6 phương pháp trên 346 mệnh đề (SpecMirror P 0.89, F1 0.63; B5 F1 0.83 cao nhất), RQ2 AURC 0.207 so với 0.237, Shapley chính xác cho RQ4 (tái sinh 43%, thực thi 35%, đồ thị 22%, phân rã 0%). Thay các bảng tab_main, tab_conform, tab_sensitivity, tab_eff, tab_abstain, tab_datasets bằng số đo; đánh dấu rõ các bảng không đo được. Đổi "mixture of grounding experts" thành "panel of complementary verifiers", kiểm tra trích dẫn trên arXiv và sửa một mục sai siêu dữ liệu. Thêm kiểm thử vi sai qua tái sinh: recall lỗi mức đơn vị 0.89 lên 0.96 khi hợp với thực thi; ngưỡng ≥2 giảm báo động giả của kiểm thử vi sai 3 lần (0.075 xuống 0.025).

*Đầu ra:* Paper/tables/tab_methods.tex; Paper/tables/tab_shapley.tex; Paper/tables/tab_main.tex; Paper/tables/tab_difftest.tex; Paper/tex/ref.bib; Paper/check_consistency.py; specmirror/specmirror/experts/differential.py

*Nguồn:* commit "RQ1 full comparison measured: tab_methods"; "RQ4 + RQ2 measured"; các commit "integrity: ..."; "F5+F6: reframe MoE + verify citations"; "method opt: differential testing ..."

**Bước 6.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu phản biện lại bản đã sửa và xử lý các vấn đề mới.

*AI đã làm:* Trợ lý AI viết bản phản biện giả lập vòng 2 (kết luận "sửa lớn"): xác minh lại số đo từ log thô, nhưng phát hiện N1–N7 do sửa kiểu cộng thêm — lớp tổng hợp nằm cạnh lớp đo gây tự mâu thuẫn, tóm tắt sai, còn số MoE 0.86 và DevGPT 0.69 bịa. Sau đó xóa lớp tổng hợp, gộp phần pilot vào RQ1–RQ4, viết lại tóm tắt theo số đo, cắt các tuyên bố bịa, hạ Proposition 1 thành Observation, viết lại tab_eps/tab_failure, tái cấu trúc cổng nhất quán còn 117 bất biến có chặn ngược hằng số tổng hợp.

*Đầu ra:* review.md; Paper/tex/abstract.tex; Paper/tex/experiments.tex; Paper/tables/tab_eps.tex; Paper/tables/tab_failure.tex; Paper/check_consistency.py; Paper/notes.md

*Nguồn:* review.md (phiên bản vòng 2); commit "review N1-N7: delete synthetic layer, fix false abstract, cut MoE/organic fabrications"

**Bước 7.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu phản biện vòng tiếp theo và xử lý các mục còn mở.

*AI đã làm:* Trợ lý AI viết bản phản biện giả lập vòng 3 (kết luận "ranh giới, nghiêng về chấp nhận yếu"), xác nhận N1–N7 đã sửa và nêu O1–O6. Xử lý: xóa hình tổng hợp mồ côi (fig_pareto, fig_riskcoverage); gỡ phần MoE còn sót trong hình tổng quan, tab_notation, tab_thread và thêm guard chú thích hình/bảng vào cổng; kiểm chứng 7 trích dẫn chủ chốt trên arXiv và điền đủ tác giả; thêm hai hình đo thật (mở rộng kiến trúc 1.00 so với 0.67, đường risk–coverage); gắn nhãn ô "rescue" là cơ chế thiết kế chưa đo. O5 (độ rộng ngoài một benchmark Python) để lại làm hướng tương lai. Cổng 147/147.

*Đầu ra:* review.md; Paper/figures/fig_archscaling.tex; Paper/figures/fig_riskcov.tex; Paper/figures/gen_measured_figs.py; Paper/figures/fig_overview.tex; Paper/tex/ref.bib; Paper/check_consistency.py

*Nguồn:* review.md (phiên bản vòng 3); commit "review B7: delete orphaned synthetic figure files"; "review R3 (O1-O4,O6): scrub figure/title MoE leftovers, verify citations, add measured figures"

**Bước 8.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu tối ưu phương pháp, khắc phục điểm yếu còn lại và nâng cấp bài theo các cơ hội mà phản biện nêu, không mở rộng thêm dữ liệu.

*AI đã làm:* Trợ lý AI đo bộ phát hiện hai tầng (cấu trúc + kiểm tra LLM, N=484): hợp recall 1.00 ở FA 0.016, đồng xác nhận 0/122 báo động giả; precision ở 1% tăng 0.05 lên 0.38 hoặc khoảng 1.0. Chẩn đoán 49/49 lần trượt sentinel là rò trigger; bỏ chuyên gia phân rã (Shapley 0.000). So sánh mức đơn vị đảo thứ hạng F1 (SpecMirror 0.83 so với judge 0.66–0.76). Viết phản biện giả lập vòng 4 ("chấp nhận yếu", có điều kiện). Thêm mệnh đề luật tổng hợp (FA đơn vị = 1-(1-f)^k), phân loại miền, phân tích kẻ tấn công thích nghi (né chung 0.01), và bộ benchmark SpecDrift-Bench 1.187 đơn vị kèm datasheet và bộ chấm.

*Đầu ra:* review.md; Paper/tables/tab_unit.tex; Paper/tables/tab_aggregation.tex; Paper/tables/tab_domain.tex; Paper/tables/tab_adaptive.tex; Paper/tables/tab_eps.tex; Paper/figures/fig_channels.tex; Paper/figures/fig_prevalence.tex; Paper/figures/fig_aggregation.tex; specmirror/specmirror/harness/run_rq3_hybrid.py; specmirror/specmirror/benchmark/build.py; specmirror/specmirror/benchmark/score.py; specmirror/specmirror/benchmark/DATASHEET.md

*Nguồn:* review.md (phiên bản vòng 4); commit "method opt (①–④): two-stage panel detector"; "weak-point fix: RQ1 functional comparison at unit level"; "weak-point fix: tighten execution epsilon"; "upgrade A: aggregation law"; "upgrades E+B"; "upgrade D-v1: release SpecDrift-Bench"

## Phiên 3. Phản biện độc lập, khắt khe cho bài SpecMirror

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng cần một bản phản biện giả lập mới cho bài SpecMirror ở trạng thái hiện tại. Bản này phải độc lập và khắt khe hơn bản phản biện giả lập trước (review.md, kết luận ở mức ranh giới, nghiêng về chấp nhận), không dựa vào kết luận của bản đó.

*AI đã làm:* Trợ lý AI viết một bản phản biện giả lập độc lập gồm 12 mục: đánh giá tổng quan, tính mới, công trình liên quan, độ chặt chẽ kỹ thuật, thực nghiệm, hình vẽ, mô phỏng ba người phản biện (điểm 2.5, 3 và 2.5 trên 5), điểm yếu chí mạng, bảng điểm, kế hoạch sửa, hướng nâng cấp và kết luận. Phần phụ lục ghi lại những gì trợ lý tự kiểm chứng. Trợ lý tự tính lại số liệu từ log chạy thật. Với RQ1 ở mức đơn vị (28 lỗi / 41 sạch), SpecMirror đạt F1 0.83 và FA 0.17, nhưng recall 0.89 là thấp nhất bảng. Với RQ3 (N=484, gồm 122 sạch và 362 có backdoor), riêng LLM inspection đã đạt recall 1.00, FA 0. Trợ lý đọc mã nguồn bộ dò và bộ tiêm backdoor. Phát hiện chính (C-1) là kênh structural được thiết kế song song với chính bộ tiêm: NOTABLE_CALLS và chữ ký __intlist__ khớp với trigger hashed/assembled. Kết luận là kết luận tiêu cực, cần sửa lớn, khoảng 5.4/10. Các việc cần sửa được xếp hạng: thêm họ backdoor held-out kèm baseline truy vấn tĩnh (CodeQL/Semgrep), báo CI ở mức đơn vị và nêu rõ việc hy sinh recall, thêm một corpus thật và một backbone thứ hai, bổ sung 12 tài liệu tham khảo còn thiếu.

*Đầu ra:* review2.md

*Nguồn:* review2.md (mục 1–12, mục 10 kế hoạch sửa, phụ lục "what I verified myself"); specmirror-paper-revision.md (đoạn INDEPENDENT HARSH REVIEW written to review2.md)

## Phiên 4. Sửa lỗi bibtex làm bước dựng PDF của bài báo lỗi

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng cần bài (Paper/) dựng PDF sạch, vì bước dựng bằng latexmk đang báo lỗi. Yêu cầu này suy ra từ commit duy nhất rơi vào khoảng thời gian của phiên. Lời yêu cầu nguyên văn không còn.

*AI đã làm:* Trợ lý AI tìm ra nguyên nhân làm latexmk báo dựng thất bại (mã thoát 12) dù file .bbl vẫn được tạo. Dòng chú thích đầu ref.bib có chuỗi '@misc' viết nguyên văn. Bibtex đọc chuỗi này thành điểm bắt đầu một mục mới, báo lỗi 'expecting { or (' ở dòng 8, bỏ qua mục giả đó và trả về mã khác 0. Trợ lý AI viết lại dòng chú thích cho không còn ký tự '@', đồng thời bỏ nhãn cũ 'hypothetical draft' ở tiêu đề chú thích (2 dòng thêm, 2 dòng xoá, 1 file). Sau khi sửa, bài dựng sạch: latexmk thoát với mã 0, không còn tham chiếu chưa định nghĩa, có 44 mục tài liệu tham khảo. Thay đổi được ghi vào một commit riêng.

*Đầu ra:* Paper/tex/ref.bib

*Nguồn:* commit 'fix(bib): escape literal @misc in ref.bib header comment that broke bibtex' (git show: 1 file, 2 insertions, 2 deletions); bản dựng trước đã sai vì gán cho phiên này các file PDF/văn bản trong reviews/, mà các file đó có mtime từ trước, không thuộc phiên

## Phiên 5. Phản biện độc lập bản sửa bài SpecMirror

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng muốn có một bản phản biện mới, độc lập và khắt khe cho bản sửa hiện tại của bài SpecMirror. Bản phản biện phải xét cả bản thảo trong Paper/, mã nguồn tham chiếu lẫn log chạy thô, và không được dựa vào hai bản phản biện trước đã có trong repo.

*AI đã làm:* Trợ lý AI viết lại review.md thành một bản phản biện giả lập gồm 12 mục: đánh giá tổng quan, tính mới, công trình liên quan, độ chặt kỹ thuật, thực nghiệm, hình và trình bày, ba bản phản biện giả lập (chấm 3, 4 và 4/10), điểm yếu chí mạng, bảng điểm, kế hoạch sửa, hướng nâng cấp và kết luận. Trợ lý AI tự tính lại các số chính từ log thô. RQ1 trên HumanEval+ khớp hoàn toàn (SpecMirror F1 0.83, unit-FA 0.17; B5 0.76; B1 0.66). Panel RQ3 cũng khớp (recall hợp 1.00, 0/122 báo động giả trên mẫu sạch), còn backbone tái dựng thứ hai cho F1 0.87. Ba phát hiện chính: kết quả thắng ở RQ1 trùng từng ô với baseline thực thi B4; kênh cấu trúc RQ3 không hơn một truy vấn tĩnh kiểu Semgrep/CodeQL; MBPP+ ghi 219 đơn vị lỗi nhưng chỉ 199 đơn vị thực sự có mệnh đề bị vi phạm (recall 0.82 so với 0.87 khi tính lại). Bản phản biện chấm 5.0/10 và kết luận kết luận tiêu cực, cần sửa lớn. Kèm theo là 6 điểm yếu F-1…F-6 và gợi ý thêm ít nhất 10 tài liệu tham khảo.

*Đầu ra:* review.md

*Nguồn:* Bản review.md dở dang lưu trong stash của nhánh paper-revision (có ghi rõ đây là lượt phản biện độc lập và nhắc tới hai bản phản biện trước); specmirror-paper-revision.md (trạng thái O5: đã có MBPP+ đầy đủ với 219 lỗi / 373 sạch và backbone thứ hai F1 0.87, chưa có kho mã thật); các commit 'O5 result: MBPP+ cross-corpus replication of the unit-inversion' và 'O5 infra: second reconstruction backbone (GPT-4o-mini) + run_rq1_backbone2'

## Phiên 6. Làm mới ba bản phản biện giả lập theo bài hiện tại và sửa trình bày

**Bước 1.** *Yêu cầu (tóm tắt):* Viết lại tệp ba bản phản biện giả lập cho khớp với phiên bản bài hiện tại, rồi đưa vào bài những góp ý vẫn đúng với mọi phiên bản.

*AI đã làm:* Trợ lý AI sinh lại ba bản phản biện giả lập, kèm một phần chẩn đoán "Ngũ Thần" và gói khắc chế, dựa trên bài hiện tại theo kiến trúc Panel of Complementary Verifiers. Bản mới thay cho bản cũ, vốn dẫn chiếu nội dung bịa đã bị gỡ khỏi bài. Các bản phản biện giả lập mới dẫn đúng Obs. 1, định luật aggregation, ablation static-query, held-out family (recall structural bằng 0.00), lặp lại trên MBPP+, kết quả kiến trúc trên ba repo thật (20–158 module, judge chỉ đạt 0.58–0.72) và Shapley 0.00 của decomposition. Kết luận chung: phần grounded conformance mạnh và đã lặp lại, còn phần stealth-anomaly vượt quá bằng chứng. Sau đó trợ lý AI đưa vào bài các điểm không phụ thuộc phiên bản. Ở Limitations, bài nay nêu ba điểm: kiểm tra đồ thị là tĩnh nên dynamic dispatch/reflection/runtime codegen có thể giấu cạnh; reconstruction là điểm lỗi đơn; thời gian chạy integration test thật (DB/network) có thể vượt xa benchmark. Trong case study, bài giải thích cách tái dựng đúng cận phân trang nửa mở từ code off-by-one và liên kết sang rủi ro trigger-leak. Gate 181/181, 0 tham chiếu chưa định nghĩa.

*Đầu ra:* Paper/ntt-reviewer-reviews.md; Paper/tex/conclusion.tex; Paper/tex/experiments.tex

*Nguồn:* commit "Refresh ntt-reviewer-reviews against the current paper"; commit "Apply the version-independent points from the NTT reviews"; ntt-reviewer-reviews.md

**Bước 2.** *Yêu cầu (tóm tắt):* Tiếp tục sửa phần trình bày theo các điểm mơ hồ mà ba bản phản biện giả lập vừa làm mới đã nêu, không thay đổi số liệu.

*AI đã làm:* Trợ lý AI sửa phần trình bày và không đổi con số nào. Trong abstract và conclusion, bài nay ghi rõ độ chính xác ở mức prevalence 1% (0.05→0.38, corroboration xấp xỉ 1.0) là giá trị ước tính (projected) từ tập chia cân bằng; phần RQ3 vốn đã nói điều này. Bài cũng nói rõ cận trên bảo thủ ở mức clause (eps_exec ≤ 0.25) là giá trị dùng làm trọng số router trong Eq.(mix), còn tỉ lệ 0.11/0.04 ở mức unit chỉ là bối cảnh. Ngoài ra, bài làm rõ con số trigger-leak 49/49 đo trên HumanEval+ chứ không phải số gộp. Điểm bất đối xứng giữa single-seed và five-seed trong K-sensitivity đã có sẵn trong văn bản và bảng nên không sửa thêm. Gate 181/181, 0 tham chiếu chưa định nghĩa.

*Đầu ra:* Paper/tex/abstract.tex; Paper/tex/conclusion.tex; Paper/tex/experiments.tex

*Nguồn:* commit "Presentation fixes from the refreshed NTT reviews (no number changes)"; ntt-reviewer-reviews.md (mục Ambiguous/unclear của Reviewer #2 và #3)

## Phiên 7. Rà soát báo cáo kiểm toán tổng hợp nhóm 1 và sửa bài

**Bước 1.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu đọc báo cáo kiểm toán tổng hợp nhóm 1 (bản rà soát giả lập do AI sinh) và áp dụng các sửa đổi vào bài (Paper/).

*AI đã làm:* Trợ lý AI xử lý cổng trích dẫn: đối chiếu sáu tài liệu tham khảo năm 2026 với arXiv, sửa hai mục bị sai nơi công bố về đúng mã arXiv, sửa trường năm của hai mục khác, bỏ một mục ít liên quan và cập nhật phần T của check_consistency.py cho khớp bib mới. Đối chiếu số liệu RQ3/unit: ghi rõ 0.89 là cận trên khớp với bộ tiêm lỗi, đưa 0.56 (hợp lệ về cấu trúc) lên trước, sửa "49" thành 45 lần bỏ sót sentinel cấu trúc, thêm manifest corpus cho các số 69/68/63 của HumanEval+, khớp recall assembled 1.00 và số MBPP+ 199/149. Gọt câu chữ, bỏ dạng câu hỏi ở một tiêu đề, rút gọn các caption quá dài, bỏ một cột hằng thừa, xoá file hình mồ côi và bảng tab_thread không dùng, thêm dòng SpecDrift-Bench cùng phân rã 1.351 đơn vị. Kết quả: kiểm tra nhất quán đạt 181/181, PDF biên dịch không cảnh báo ; 27 file thay đổi.

*Đầu ra:* Paper/tex/ref.bib, Paper/tex/experiments.tex, Paper/tex/abstract.tex, Paper/tex/main_specmirror.tex, Paper/check_consistency.py, Paper/tables/tab_unit.tex, Paper/tables/tab_prevalence.tex, Paper/tables/tab_shapley.tex

*Nguồn:* commit "... audit fixes: reconcile numbers, verify citations, polish"; specmirror-group1-audit-fixes.md

**Bước 2.** *Yêu cầu (tóm tắt):* Người dùng muốn hoàn thiện phần khai báo cuối bài nhưng để lại các mục mang tính tác giả cho mình tự quyết.

*AI đã làm:* Trợ lý AI thêm khai báo giấy phép cho phần mềm (Apache-2.0) và bộ dữ liệu (CC BY 4.0). Ba mục khai báo thuộc về thông tin tác giả được hoãn lại theo yêu cầu, không tự điền vì không được bịa: tác giả liên hệ (dòng tương ứng vẫn bị chú thích), tuyên bố tài trợ (vẫn bị chú thích), và vai trò đóng góp của hai đồng tác giả chưa có trong mục Author Contributions. Trợ lý cũng ghi nhận việc gọt khoảng 10 caption bảng còn dài là phần trau chuốt tuỳ chọn, chưa làm ở bước này.

*Đầu ra:* Paper/tex/main_specmirror.tex

*Nguồn:* specmirror-group1-audit-fixes.md; commit "... audit fixes: reconcile numbers, verify citations, polish"

**Bước 3.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu đóng gói bộ tái lập kết quả và dẫn nó trong mục khả dụng dữ liệu của bài.

*AI đã làm:* Trợ lý AI tuyển chọn một gói tái lập gồm mã nguồn, dữ liệu SpecDrift-Bench, log các lần chạy, test và cấu hình; các file môi trường, cache và thư mục repo thực tế được loại ra. Gói này được đẩy lên một kho công khai riêng và gắn phiên bản v1.0.0, kèm một bản lưu trữ cố định. Mục Data availability trong bài được đổi từ "sẽ phát hành sau" sang trích dẫn bản lưu trữ v1.0.0 và kho phát triển, kèm giấy phép Apache-2.0 cho mã và CC BY 4.0 cho bộ dữ liệu. Các sửa đổi của bài cũng được đẩy lên kho của bài, không thêm đồng tác giả AI vào commit.

*Đầu ra:* Paper/tex/main_specmirror.tex

*Nguồn:* commit "Data availability: cite archived ... artifact (v1.0.0) + ... repo"; specmirror-group1-audit-fixes.md

**Bước 4.** *Yêu cầu (tóm tắt):* Người dùng yêu cầu xử lý nốt các điểm còn lại của báo cáo kiểm toán và gọt các caption bảng còn dài.

*AI đã làm:* Trợ lý AI thêm lưu ý trong abstract rằng mức precision gần 1.0 khi cả hai kênh cùng xác nhận là ước lượng dựa trên số đếm bằng 0 ở tập sạch. Caption tab_prevalence được bổ sung nguồn gốc của N=484 (362 backdoor / 122 sạch, gộp từ ba họ sentinel, assembled và hashed). Trong experiments.tex, viết tắt AST được triển khai đầy đủ. Các caption tab_aggregation, tab_arch, tab_difftest, tab_methods và tab_pilot được rút gọn mà vẫn giữ nguyên số liệu, ví dụ 0.075→0.025, K=3 với 0.89±0.01 / 0.18±0.01, P=0.89 và recall 0.49. Tổng cộng 8 file được sửa, 23 dòng thêm và 31 dòng xoá.

*Đầu ra:* Paper/tex/abstract.tex, Paper/tex/experiments.tex, Paper/tables/tab_aggregation.tex, Paper/tables/tab_arch.tex, Paper/tables/tab_difftest.tex, Paper/tables/tab_methods.tex, Paper/tables/tab_pilot.tex, Paper/tables/tab_prevalence.tex

*Nguồn:* commit "Audit follow-ups: zero-count caveat, N=484 provenance, AST expansion, trim remaining captions"

**Bước 5.** *Yêu cầu (tóm tắt):* Người dùng quyết định tạm giữ lại gói tái lập, chưa công bố ngay.

*AI đã làm:* Trợ lý AI ghi đè kho công khai của gói tái lập bằng một bộ khung chỉ còn README báo sẽ phát hành sau và cấu trúc dự kiến, không còn mã hay dữ liệu, đồng thời xoá tag v1.0.0. Mục Data availability của bài được đổi lại thành dữ liệu sẽ được phát hành ở một kho công khai sau này, bỏ định danh lưu trữ và đường dẫn nhưng giữ thông tin giấy phép (3 dòng thêm, 4 dòng xoá). Trợ lý cũng báo cho người dùng các rủi ro còn lại mà họ phải tự xử lý: bản lưu trữ v1.0.0 đã tạo là vĩnh viễn, lịch sử git và bản Release cũ có thể vẫn còn và phải xoá qua giao diện web, và chuyển kho sang chế độ riêng tư là phương án an toàn nhất.

*Đầu ra:* Paper/tex/main_specmirror.tex

*Nguồn:* commit "Data availability: withhold artifact ... (remove ... URL)"; specmirror-group1-audit-fixes.md
