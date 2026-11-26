> Mình vừa tải bài P1 "What Breaks When LLMs Code?" ở references/papers/2605.30777v3.pdf. Bạn đọc giúp rồi tóm tắt cho mình trong khoảng 10 gạch đầu dòng: bài toán, dữ liệu, phương pháp, kết quả chính, đề xuất. Ghi rõ số liệu nằm ở mục nào nhé.

> "33 loại rủi ro thuộc 7 chiều" là sao vậy? Bảng 1 mình đếm không ra 33. Giải thích giúp 7 dimension và cách ra con số 33.

> Ba loại Deception, Fabrication, False Assurance nghe na ná nhau. Phân biệt rõ giúp mình, có ví dụ trong bài thì càng tốt.

> Khoan, bài nói Bug Fixing + Setup/Config chiếm "over 65%" sự cố, nhưng 46,6% + 43,3% = 89,9% mà? Cái nào đúng?

> Kappa 0.93 và 1.00 là đo cho cái gì? Severity có đo agreement không? Mình sợ thầy hỏi chỗ này.

> Liệt kê hạn chế của P1, gồm cả cái tác giả tự nhận và cái tụi mình tự thấy. Có chỗ nào bài tự mâu thuẫn không?

> Qua P2 nhé. Tóm tắt VeriGen-C: input/output là gì, gồm mấy thành phần, kết quả chính trên 3 benchmark.

> Mình chưa học ACSL bao giờ. Giải thích ngắn ACSL, Frama-C/WP, proof obligation, loop invariant; rồi giải thích 'proof anchor' qua ví dụ A/B/C trong bài.

> Tại sao bài cứ nhấn mạnh WP pass rate không đủ? Cho mình số cụ thể chứng minh điều đó.

> Nhưng mà requirement-alignment check cũng dùng LLM để phân rã mệnh đề mà? Vậy nó có thật sự độc lập không, kappa 0.96 có nói lên gì?

> Hỏi nhanh: SPEC repair và JOINT repair khác nhau sao, ngân sách mấy lần?

> Hạn chế của P2? Thêm nữa: P2 có đánh giá độ mạnh của spec bằng mutation testing không, hay mình nhớ nhầm?

> Giờ tới P3 "Are LLM-Generated Formal Specs Faithful?". Tóm tắt giúp: setting bimodal là gì, benchmark ra sao, 4 RQ.

> Giải thích kỹ giúp mình 'implementation-misled' và 'weak' spec, rồi cách họ phân loại bằng E-ACSL với các ngưỡng θ. Có số liệu Bảng 6 nữa.

> Lạ nhỉ, RQ1 cho thấy chỉ đưa code thì verify nhiều hơn đưa cả requirement. Vậy requirement vô dụng à?

> RULER có cứu được không? Và MCC âm ở RQ4 nghĩa là gì, có đáng tin không?

> P3 có dùng mutation không? Và tóm lại 'faithfulness gap' liên quan gì tới chuyện code do AI sinh?

> Cuối buổi rồi, bạn kiểm tra giúp 3 phiếu đọc trong các phiếu đọc trong docs và file so-sanh-va-tu-khoa.md có số nào lệch PDF không. Chọn các số quan trọng nhất mà dò thôi.

> Mình đọc P2 thấy nói spec phải 'requirement-aligned', sang P3 lại gọi là 'requirement-faithful'. Hai cái này có phải cùng một ý không? Giải thích giúp mình chỗ giống và khác, mỗi bài đo nó bằng cách nào, để lỡ thầy hỏi thì trả lời được.

> Nếu thầy hỏi 'ba bài P1, P2, P3 liên quan gì đến nhau, và tại sao từ đó nhóm lại làm SpecMirror' thì nên trả lời trong khoảng 1 phút thế nào? Gợi ý luôn RQ nào xuất phát từ bài nào.

> Thầy có thể hỏi 'benchmark của em tự chèn lỗi thì liên quan gì tới taxonomy của P1?'. Bạn tra giúp bảng ánh xạ trong báo cáo, kèm tỉ lệ các loại lỗi của P1, và chỉ ra phần nào của P1 mình không phủ.

> Chương 1 báo cáo ghi đặc tả pass trên code sai chiếm 'khoảng 3,7% đến 9,2%' và phần lớn là misled. Bạn truy lại xem số này tính từ bảng nào của P3, mỗi mô hình bao nhiêu, để mình giải thích được nếu thầy hỏi.

> Đọc giúp mình 3 paper thầy giao (P1 What Breaks When LLMs Code, P2 VeriGen-C, P3 Faithful Formal Specs) rồi lập bảng so sánh nhanh theo: loại nghiên cứu, đối tượng, dữ liệu, có cần requirement NL không, bằng chứng đúng đắn lấy từ đâu, vai trò của LLM. Ngắn gọn thôi nhé.

> Mấy con số kết luận chính trong bảng (P1 bốn loại rủi ro trội, P2 tỉ lệ success tăng bao nhiêu, P3 'chỉ khoảng 1/4') bạn kiểm tra lại trong PDF gốc giúp mình, đừng lấy từ ghi chú.

> Ok vậy 3 bài có điểm chung gì? Từ bảng so sánh rút ra khoảng trống nào mà chưa bài nào làm được? Map luôn sang G1–G4 của nhóm.

> Khoan, bảng so sánh trong docs và bảng tab:sosanh trong báo cáo chương 2 có thật sự giống nhau không? Mình sợ hai bản lệch nhau khi thầy đọc.

> Rút giúp mình bộ từ khóa để đi search tài liệu mở rộng, chia theo nhóm (đối tượng, lỗi, kiểm chứng, đặc tả, LLM judge, bằng chứng độc lập...). Kèm vài truy vấn arXiv/Scholar mẫu.

> Liên hệ với nội dung môn IT5440 đi: phân tích tĩnh, phân tích động, CPG, differential/metamorphic testing, symbolic execution. Mỗi kỹ thuật thì P1–P3 có dùng không, SpecMirror dùng ở thành phần nào?

> Bảng thuật ngữ định nghĩa CPG là gộp AST + control flow + data flow (Yamaguchi). Nhưng code của mình build CPG thế nào? Có đúng nghĩa đó không hay chỉ là call graph? Kiểm tra code thật giúp mình.

> Giải thích nhanh differential testing khác metamorphic testing chỗ nào, và trong repo kết quả differential testing của mình là bao nhiêu?

> Ủa sao bảng differential ghi execution FA 0.15 với 40 hàm sạch, mà bảng RQ1 lại ghi native FA 0.17 với 41 hàm sạch? Có phải số liệu bị lệch không, check lại giùm.

> Hai baseline B3 Specine-lift với B4 Req-conformance là từ bài nào, làm gì? Tại sao chọn chúng làm đại diện, và chúng chạy ở cấu hình gì để công bằng?

> Còn CodeT với differential prompting thì sao, khác gì cách sinh lại K bản của mình? Tóm lại bảng định vị P1, P2, P3 và CodeT ở mấy cột.

> Cuối buổi rồi, rà lại docs/tim-hieu-mo-rong.md giúp mình: các khóa BibTeX trong bản đồ 6 nhóm có đủ trong ref.bib không, và câu kết luận 'chưa công trình nào làm đủ (i)(ii)(iii)' có khớp bảng định vị không?

> Nếu thầy hỏi: môn mình học abstract interpretation là phân tích 'sound', vậy SpecMirror nói 'mixture of sound experts' thì sound theo nghĩa nào, có giống abstract interpretation không? Giải thích giúp mình và gợi ý cách trả lời ngắn gọn khi bảo vệ.

> Trong ref.bib có những tài liệu nào là kinh điển về phân tích chương trình và kiểm thử (không phải bài LLM)? Mỗi cái được trích ở đâu trong bài báo và báo cáo? Bảng bản đồ ở docs/02 có thiếu cái nào không?

> Differential testing (McKeeman, Csmith) cần các cài đặt độc lập. Nếu thầy hỏi 'ba mô hình sinh lại có thật sự độc lập không, lỡ chúng cùng sai giống nhau thì sao' thì mình trả lời thế nào? Tóm tắt giúp mình thành 3–4 ý để nói.

> Mình đã đọc xong 3 paper thầy giao (P1 What Breaks When LLMs Code?, P2 VeriGen-C, P3 Are LLM-Generated Formal Specs Faithful?). Bạn đọc mục 8 'câu hỏi mở' của ba phiếu đọc rồi gom lại thành 3–5 khoảng trống chung, mỗi khoảng trống 1 câu, ghi rõ căn cứ từ bài nào. Ưu tiên khoảng trống thuộc phạm vi phân tích chương trình (bằng chứng, đặc tả, kiểm tra tự động), đừng đưa mấy vấn đề quy trình/tổ chức vào.

> G1 với G3 nghe na ná nhau quá, đều là 'đặc tả do LLM viết từ mã'. Khác nhau chỗ nào, có nên gộp không?

> Check lại giúp mình: mỗi G phải trỏ về ít nhất 1 câu/số cụ thể trong phiếu đọc. Bạn liệt kê căn cứ thật (mục nào, số nào) cho từng G, chỗ nào chỉ là suy luận của nhóm thì đánh dấu.

> Ok, từ G1–G4 ở trên, đề xuất giúp 5–7 hướng nghiên cứu làm được trong thời gian môn học với dữ liệu công khai. Mỗi hướng ghi: ý tưởng 1 câu, nhắm G nào, dữ liệu dùng được, rủi ro lớn nhất, cách đánh giá.

> Giờ bạn đóng vai reviewer khó tính nhé. Với từng I1–I6, chỉ ra điểm yếu nhất: trùng công trình nào, khó đo ở đâu, dễ bị bác bỏ thế nào. Đừng nương tay với I6.

> Chấm I1–I6 thang 1–5 theo 5 tiêu chí: tính mới, phủ khoảng trống, khả thi (trong thời gian môn, data công khai), khớp Chương 15, đo được. Lập bảng có cột tổng.

> Mình hơi nghi bảng điểm thiên vị I6, vì tính mới với phủ khoảng trống là do mình tự chấm. Bạn thử bỏ cột tính mới, rồi thử nhân đôi trọng số khả thi, rồi bỏ cả mới lẫn phủ, xem I6 còn đứng đầu không?

> Khoan, I4 (hội đồng LLM judge) bị loại nhưng sau này bài vẫn có B1–B4 toàn là judge? Vậy rốt cuộc I4 bị loại hay không? Giải thích rõ giúp.

> I5 được ghi là 'giữ lại như tín hiệu cấu trúc phụ'. Về sau nó thành kênh cấu trúc trong C5 đúng không? Kết quả nó ra sao, có đáng giữ không?

> Giờ đóng vai 3 reviewer độc lập (một người lý thuyết, một người thực nghiệm, một người phần mềm & tái lập) + 1 người tổng hợp, chấm ý tưởng I6 bản hiện tại: tái dựng đặc tả thực tế ở 3 độ cao PRD/ADR/BDD từ mã rồi so với đặc tả viết sẵn. Mỗi người cho điểm 1–10, nêu 3 điểm yếu nặng nhất, điều kiện để nâng điểm, và chỉ ra công trình nào làm gần giống.

> Từ 5,3 lên 6,7 là nhờ sửa những gì cụ thể? Người tổng hợp ưu tiên việc nào, nhóm quyết định ra sao?

> Lập giúp bảng ánh xạ G1–G4 → thành phần C1–C6 của SpecMirror (C1 tái dựng ý định, C2 sound experts, C3 sinh lại K bản, C4 interaction gate, C5 gắn cờ bất thường, C6 đối chiếu đặc tả), mỗi dòng ghi 1 câu 'trả lời thế nào'. Nhớ phân biệt C1–C6 thành phần với C1–C4 đóng góp kẻo người đọc nhầm.

> Check chéo giúp: bảng G→C trong docs/03 có khớp với yêu cầu R1–R4 trong ch3 và danh sách 'discharges' trong ch4 của báo cáo không? Có lệch chỗ nào thì chỉ ra.

> Một câu hỏi xoáy: C1 tái dựng ý định cũng dùng LLM, vậy SpecMirror có tự rơi lại vào G1 không? Liệt kê các rủi ro nhóm thấy ngay từ brainstorm và cách xử lý, rồi cho biết về sau rủi ro nào thật sự xảy ra.

> Cuối buổi rồi, tổng hợp nhanh: ngoài I1–I5, trong quá trình phát triển I6 còn những thiết kế/khẳng định nào bị loại hoặc hạ vai trò mà có gốc từ bước brainstorm? Mỗi cái 1 dòng lý do.

> Mai nhóm tập thuyết trình, phần brainstorm chỉ có khoảng 1 phút. Tóm giúp mình lý do chọn I6 thành 4–5 câu nói được luôn, dựa đúng vào docs/03 và slide 4, đừng thêm gì repo không có.

> Nếu thầy hỏi "I2 với I3 rẻ hơn, ghép lại (sinh đặc tả chỉ từ yêu cầu rồi đo độ mạnh bằng mutation) là xong, cần gì I6?" thì trả lời thế nào cho chắc? Lấy căn cứ trong repo nhé.

> docs/03 có ghi "bốn khoảng trống G1–G4 chính là bốn hạn chế L1–L4 trong báo cáo". Bạn đọc mục Limitations ở chương 1 rồi so từng cặp xem có thật sự trùng không, chỗ nào chỉ là diễn đạt khác.

> Slide 4 có cột RQ cho từng khoảng trống, còn chương 1 có bảng nguồn gốc RQ. Kiểm tra nhanh giúp mình hai chỗ này có nói cùng một điều không, để lỡ thầy hỏi "RQ nào trả lời khoảng trống nào" thì nhóm không nói hai kiểu.

> Dựa vào 3 paper thầy giao (What Breaks When LLMs Code?, VeriGen-C, Are LLM-Generated Formal Specs Faithful?) và 4 khoảng trống G1–G4 nhóm đã chốt, viết giúp mình 4 câu hỏi nghiên cứu RQ1–RQ4 cho SpecMirror. Mỗi RQ ghi rõ: câu hỏi, paper/khoảng trống gốc, và một dự đoán có thể bị bác bỏ (nói rõ kết quả nào thì coi như sai). Trình bày dạng bảng.

> Khoan, dự đoán RQ4 là mọi expert Shapley dương — kết quả thực nghiệm có giữ được không hay bị bác bỏ?

> Mình thấy dự đoán RQ3 viết "recall > 0 với tỷ lệ cảnh báo sai trong ngân sách" hơi dễ dãi. Kênh hành vi FA 0.17 thì có trong ngân sách 0.10 đâu? Kiểm tra lại xem kênh nào thật sự đạt, và recall 1.00 có áp dụng ngoài tập chữ ký không.

> Ok giờ viết phần đóng góp: 4 đóng góp, phân loại lý thuyết/công cụ/thực nghiệm, mỗi cái 1 câu kiểm chứng được. Đối chiếu luôn với bullet contributions trong intro.tex để hai bản không nói khác nhau.

> Giải thích grain law (Proposition thm:grain) bằng lời dễ hiểu giúp mình, có ví dụ số. Sao lại nói biểu thức 1-(1-f)^k̄ là cận trên vì "hai lý do riêng biệt"?

> Tính lại giúp mình ngân sách mỗi mệnh đề ở α*=0.10, k̄=4.9 theo cả hai dạng (i) α*/k̄ và (ii) 1-(1-α*)^(1/k̄). Paper nói hai dạng chênh dưới 5%, và judge tốt nhất vượt 5.9× (4.9× ở cận dưới 95%), SpecMirror 2.1× — có đúng không?

> Đọc kỹ chứng minh Proposition Alarm budget trong supp_proofs.tex. Phần (i) dùng union bound, (ii) cần liên kết dương. Phản ví dụ k=2, f=0.0513 có đúng không? Có lỗ hổng lập luận nào không?

> Paper nói dự đoán 1-(1-f)^k̄ vượt giá trị đo 9–43% cho mọi phương pháp. Lấy tab_aggregation tính lại thử xem khoảng đó có đúng không.

> Mình muốn đóng vai phản biện: Assumption shared representation (ψ=φ, mọi regime là ngưỡng trên cùng một score) nghe như giả định cho có kết quả. Phần nào của Judge's dilemma thực sự kiểm được bằng thực nghiệm, phần nào không?

> Thêm một phản biện nữa cho RQ1: ở mức mệnh đề judge thắng mà, sao ta lại chọn mức hàm? Và có kết quả nào cho thấy lợi thế của SpecMirror không bền không? Tìm thẳng trong paper, đừng bào chữa.

> Viết lại phần triết lý khoa học (phản chứng Popper) thành 4 nguyên tắc, nhưng lần này mỗi nguyên tắc phải nối với một mệnh đề/kết quả cụ thể trong paper chứ không nói chung chung.

> Kiểm tra lại lần cuối giúp mình: ánh xạ C1→G2, C2→G1, C3→G3, C4→G2/G3, C5→G4, C6→G4 có khớp với Requirements R1–R4 trong formulation.tex không? Và mỗi đóng góp lý thuyết đã có RQ hay thí nghiệm nào kiểm chứng chưa?

> Phần Panel bounds (Prop. thm:panel) mình đọc mãi chưa thấm. Giải thích giúp bằng lời thường: (a) Trust và (b) Alarm nói gì, quorum θ tác động thế nào? Lấy luôn số trong bảng sai số từng expert để làm ví dụ cho dễ trình bày.

> Thầy có thể hỏi 'k* = 15 với SpecMirror còn baseline chỉ 3 nghĩa là gì?'. Tính lại giúp k* ≈ ln2/f cho cả 5 dòng trong bảng aggregation và giải thích ý nghĩa thực tế ngắn gọn để mình trả lời miệng.

> Trong bài ghi judge tốt nhất vẫn 5,9× ngân sách (4,9× cận dưới). Giải thích nhanh hai số này tính từ đâu, và nếu thầy hỏi 'đổi prompt khác thì sao?' thì trả lời thế nào dựa trên bảng frontier?

> Đoán trước câu thầy hỏi: 'Expert tái sinh mã bằng K mô hình độc lập nghe rất hay, sao không để nó cờ thẳng mọi hàm?' Dùng ngân sách b ≈ α*/k̄ và grain law trả lời giúp mình, kèm ví dụ số.

> Đọc giúp mình phần method của bài (paper/tex/method.tex) rồi tóm tắt 6 thành phần C1–C6 của SpecMirror: mỗi cái nhận gì, trả gì, và lấp khoảng trống nào trong G1–G4 rút ra từ 3 paper thầy giao (P1 What Breaks When LLMs Code, P2 VeriGen-C, P3 Are LLM-Generated Formal Specs Faithful). Trình bày dạng bảng ngắn để bọn mình đưa vào chương thiết kế.

> Ok, hỏi tiếp về C4: gate có bao nhiêu trường hợp? Tại sao phải tách σ_R = ⊥ riêng chứ không gộp luôn vào not-repro cho gọn?

> Giờ sang benchmark. SpecDrift-Bench được dựng thế nào? Có những họ lỗi nào, tiêm bằng gì, và làm sao đảm bảo đơn vị 'sạch' thật sự sạch? Mình cần số liệu chính xác theo manifest chứ đừng lấy số trong slide.

> Khoan, sao subtle_bug chỉ có 124 với scope_creep 163 mà không phải 164 như các họ backdoor? Có phải bị rớt mẫu do lỗi gì không, thầy hỏi thì trả lời sao?

> Tại sao chọn đúng 4 baseline B1–B4? Mình nhớ có lúc nhóm có ADR-RAG với Fidelity Probes, giờ đâu rồi? Viết giúp đoạn giải thích ngắn.

> Mình thấy hơi yếu: cả 4 baseline đều do nhóm tự cài lại, và không có công cụ phân tích tĩnh nào kiểu CodeQL/Semgrep. Môn này là phân tích chương trình mà thiếu SAST thì dễ bị hỏi. Repo có xử lý điểm này chưa hay mình phải ghi vào hạn chế?

> Liệt kê các độ đo dùng cho từng RQ, phân biệt rõ mức mệnh đề và mức đơn vị (hàm). Nhãn mức mệnh đề lấy từ đâu?

> Cụ thể FA với recall được tính bằng công thức nào trong code? Và con số FA 0.17 của kênh hành vi, 0.013 kênh cấu trúc, tỷ lệ 13× với recall 1.00 lấy từ đâu, có đúng không?

> Ngân sách cảnh báo b ≈ α*/k̄ tính ra bao nhiêu với số của nhóm? Kiểm tra giúp con số judge vượt 5,9× ngân sách.

> Tóm tắt kế hoạch 4 đợt A, B, C, D thành 1 đoạn để đưa vào báo cáo: mỗi đợt làm gì, dự đoán nào bị bác bỏ, còn gì chưa chạy?

> Mình lo vụ rò nhãn. Rà giúp xem có chỗ nào detector hoặc bước tái dựng có thể 'nhìn thấy' đáp án không: trong file jsonl, trong docstring, trong prompt tái dựng... Chạy thử trên data thật chứ đừng chỉ đọc docs.

> Ok, cuối buổi kiểm tra lại giúp: id trong specdrift_bench.jsonl có duy nhất không, có task nào nằm cả ở train lẫn test không? Vì score.py chấm theo id nên trùng là toang.

> Nhóm em sắp thuyết trình phần kết quả RQ1. Bảng so sánh mức mệnh đề thì B3 có F1 cao nhất, còn bảng mức hàm thì SpecMirror lại cao nhất. Bạn đọc giúp hai bảng này trong chương 5, giải thích vì sao thứ hạng đảo được, và gợi ý 3 câu ngắn để nói trên slide.

> Em mở file manifest của SpecDrift-Bench thì thấy có trường split, chia 269 train và 1 082 test. SpecMirror có huấn luyện gì đâu mà lại có tập train? Nếu thầy hỏi câu này thì trả lời thế nào? Bạn kiểm tra giúp em cách chia và xem code chấm điểm có dùng trường này không.

> Giả sử khi bảo vệ thầy hỏi: "Benchmark của các em có 1 351 đơn vị, sao RQ1 chỉ báo cáo trên 69 hàm? Có phải các em chọn mẫu có lợi không?". Bạn tìm trong báo cáo xem 69 hàm lấy ra thế nào, các phần còn lại của SpecDrift-Bench được dùng ở RQ nào, rồi soạn giúp em câu trả lời khoảng 1 phút.

> Mình bắt đầu phần cài đặt nhé. Đọc giúp mình code/README.md và liệt kê code/ gồm những thư mục gì, cần Python bản nào, cài bằng lệnh gì, extra nào là tùy chọn. Cái gì KHÔNG được phân phối kèm thì cũng ghi ra luôn.

> Hỏi nhanh: C1 tới C6 trong bài nằm ở module nào trong code vậy?

> Giải thích giúp mình hàm decide() trong gate.py. Mình muốn hiểu khi sigma_R là None thì nó xử lý sao, và vì sao ô (holds, not_repro) lại thành ANOMALY.

> Ok còn router.py thì sao? aggregate_native với tau hoạt động thế nào, regen_majority dùng đa số kiểu gì? Có chỗ nào chặn tau=0 không?

> Chạy pytest kiểu gì mà không cần key OpenRouter? Chạy thử thật giúp mình luôn, nhưng đừng để nó ghi file gì vào repo nha (cache, pycache...).

> Khoan, README có chỗ ghi 261 tests mà mình chạy ra 254+1 = 255 thôi. Thiếu 6 test ở đâu, có phải test bị hỏng không?

> Mở docs/bug-va-bay.md đi, rồi soát xem các bug #2, #3, #4, #7, #8, #18 đã thật sự được sửa trong code chưa, chỉ rõ file + dòng.

> Viết thêm cho mình mấy unit test nhỏ để tự tay kiểm lại: hòa 1/2 ở K=2 phải ra NOT_REPRO, ô ANOMALY/RESCUE của gate, tau=0 phải báo lỗi, và differential_test có bắt được backdoor kiểu `if x == 0: return 99` không. Chạy thử luôn.

> Trong bài, tab_eps ghi arch ≈ .00, exec ≤ .25. Kiểm tra giùm configs/default.yaml và RunConfig đang dùng eps bao nhiêu, có khớp với bảng không?

> Bug #23 nói manifest.json từng lệch với dữ liệu. Đếm lại specdrift_bench.jsonl xem giờ có đúng 1351 = 1147 tiêm lỗi + 204 sạch và khớp manifest không.

> Lạ nhỉ, bench có 164 đơn vị heldout mà bài ghi recall kênh cấu trúc 0/64. 100 đơn vị kia đi đâu? Và vì sao kênh cấu trúc ra 0?

> Quay lại vụ C6. Trong method.tex có mục 'Prompt and specification overlay' nói sẽ ra nhãn spec-stale / code-stale. Kiểm tra kỹ xem code có hàm nào cài cái này không, grep hết specmirror/ cho mình.

> Bài viết nói các mệnh đề hành vi chạy 'sandboxed'. Kiểm tra lại giúp mình differential.py chạy code audit kiểu gì, có qua sandbox/runner.py không?

> Cuối buổi: soát .gitignore và các file đang được git theo dõi, xem có lộ API key, file .env, log chạy data/runs hay nhãn mệnh đề (không được phân phối) không.

> Mình cần trình bày phần cài đặt mà đọc code còn rối. Bạn đi theo pipeline.py giúp mình: một đơn vị mã vào thì qua lift, router, các expert rồi gate như thế nào, hàm nào gọi hàm nào? Giải thích bằng lời dễ hiểu thôi.

> Thầy có thể bảo chạy thử ngay trên máy. Lệnh --thin chạy ra cái gì vậy, có cần API key không? Bạn chạy thật cả rq1 lẫn rq3 rồi giải thích từng cột cho mình.

> Nếu thầy hỏi 'các em test cái gì', mình muốn trả lời gọn trong 30 giây. Bạn nhóm 52 file test thành mấy cụm giúp mình, và nói test nào chứng minh gate với router đúng.

> Câu kiểu 'người khác clone repo về có tái lập được số liệu trong bài không' mình nên trả lời thế nào cho trung thực? Bạn đọc README phần tái lập rồi chạy thử verify_experiments xem nó báo gì.

> Giờ bắt đầu khâu viết và sửa bài nhé. Bạn đóng vai một panel 3 người phản biện khó tính (một người mảng phân tích chương trình, một người mảng LLM4Code, một người chuyên soi thực nghiệm). Đọc paper/tex (abstract, intro, các file exp_*, supp_results) và các chương bao-cao, rồi liệt kê 5 điểm yếu lớn nhất mà phản biện sẽ đánh vào. Mỗi điểm phải chỉ ra file và dòng cụ thể, và có con số trong bài làm căn cứ, đừng nói chung chung.

> Điểm 1 hơi căng. Kiểm tra giúp mình: con số 0/64 của họ backdoor held-out xuất hiện ở đâu trong paper, báo cáo và slide? Thân paper có câu nào nói rõ kênh cấu trúc mù ngoài tập chữ ký không, hay chỉ nằm trong supplement?

> Soát số 13× cho mình: tính lại từ hai giá trị FA gốc, rồi liệt kê mọi chỗ nó xuất hiện trong paper, báo cáo, slide. Chỗ nào bỏ mất điều kiện 'trong tập chữ ký' thì đánh dấu.

> Tiếp theo là judge frontier: kiểm tra 5,9× và 4,9× có tính đúng từ bảng tab_frontier không, và số này có mặt đồng bộ ở abstract, tóm tắt báo cáo, ch5 và slide chưa.

> Khoan, mình thấy hơi lạ: k̄ = 4.9 mà cận dưới cũng ra 4,9×. Có phải ai đó copy nhầm số không? Hội đồng hỏi thì mình trả lời sao?

> Check nhanh: 1 351 = 1 147 + 204 đúng không, và bảng dataset ở slide 12 có khớp tab_datasets của paper không?

> Đọc file references/HuongDanTieuLuan 2026.pdf mục III.1.2, rồi so từng quy định (font, cỡ chữ, giãn dòng, lề, cỡ tiêu đề, đánh số đề mục) với bao-cao/preamble.tex và main.tex. Chạy luôn check_format.py (chỉ đọc, không build lại).

> Tiếp theo soát mấy quy định nhỏ: đầu đề bảng phải ở trên, đầu đề hình ở dưới, đánh số theo chương, danh mục viết tắt xếp A-Z. Viết script quét các file chuong/*.tex rồi báo lỗi, kèm số trang PDF và số overfull box.

> Hướng dẫn mục III.1.3 yêu cầu trích dẫn dạng [x,y,z], và tài liệu có hơn 3 tác giả thì ghi người đầu kèm 'và cộng sự'. Báo cáo của mình đang cấu hình bib thế nào, có đáp ứng không?

> Giờ soát ref.bib kỹ hơn: đếm số mục, tìm khóa trùng, khóa được cite mà không có trong bib, mục có trong bib mà không ai cite, và các mục không có doi/url/arXiv để mình bổ sung.

> Ba bài P1, P2, P3 là quan trọng nhất, sai là mất điểm. So bib entry của từng bài với trang đầu PDF trong references/papers: tác giả, tiêu đề, mã arXiv, và P1 có đúng là ASE'26 không.

> Thầy rất chú ý việc báo cáo bám ba bài được giao. Đếm giúp mình mỗi chương cite P1/P2/P3 bao nhiêu lần, rồi đọc ch1, ch2, ch6 xem các con số trích từ P1 có đúng với PDF không.

> Ch5 không cite P1–P3 lần nào thì có bị coi là thực nghiệm tách rời đề bài không? Mình không muốn nhồi cite cho có. Đề xuất cách nối tối thiểu thôi.

> Bảng định vị ở slide 8 với Bảng tab:dinhvi trong ch2 có khớp từng ô không? Thêm nữa: SpecMirror được tick đủ 5 cột, phản biện sẽ bắt bẻ ô nào?

> Slide 10 kiến trúc đang là bảng C1–C6 → G1–G4. So với ch4 (mục components và hình overview) xem ánh xạ có lệch không, và slide có nên dùng hình thay cho bảng?

> Deck 18 slide mà nhìn chữ đặc quá. Đếm số từ mỗi slide, chỉ ra những slide nào nên cắt và cắt gì. Nhớ giữ đủ các mục mà hướng dẫn mục IV yêu cầu slide phải có (cơ sở lý thuyết, phương pháp, cải tiến, thực nghiệm, kết quả).

> Cuối cùng là Phụ lục C về dùng AI. Đọc phuluc_c_ai.tex và các file prompt trong docs, rồi cho mình biết còn thiếu gì so với yêu cầu 'cần sự trải nghiệm và hỗ trợ từ các công cụ AI' trong mục I.1. Viết thêm 1 đoạn về khâu phản biện và soát nhất quán vừa làm, giọng trung thực, không phóng đại.

> slide 9 grain law nhìn công thức hơi khó nói, viết giúp mình lời nói tầm 1 phút cho người không chuyên nghe hiểu, giữ đúng số trên slide nha

> nếu thầy hỏi "F1 0.83 mà so với B3 không có ý nghĩa thống kê thì SpecMirror hơn ở chỗ nào" thì nhóm trả lời sao cho thật thà mà vẫn bảo vệ được?

> câu thầy dễ hỏi nhất chắc là "sao không viết prompt tốt hơn cho LLM judge là xong". Trả lời bằng số nào? slide có số đó chưa?

> check giúp slide 14 RQ2 với mục RQ2 trong ch5 có khớp số không, nhất là mấy cái phần trăm AURC

