# Ghi chú thuyết trình

Dùng cho buổi bảo vệ sáng 26/12/2026, đi cùng `SpecMirror-HUST-VI.pptx` (16 slide chính, 4 slide dự phòng). Lời nói dưới đây cũng nằm trong phần ghi chú (Notes) của từng slide trong file pptx, kèm tên người nói. Thời gian là ước lượng khi nói vừa phải.

Năm thành viên trình bày slide. Mỗi người nói một lượt, các slide liền nhau. Trần Xuân Hương (nhóm trưởng) và Phạm Việt Dũng không nằm trong danh sách trình bày slide.

## 1. Ai nói slide nào

| Lượt | Người nói | Slide | Nội dung | Thời gian | Vì sao giao phần này |
|---|---|---|---|---|---|
| 1 | Bùi Thị Hoàng Lan | 1–5 | Mở đầu, khoảng trống của ba bài báo, mục tiêu và câu hỏi, đóng góp, tính mới | 2:05 | Lan làm phần ba bài báo gốc và tính mới (slide 2, 5), và review chéo chương 1 của báo cáo (giới thiệu). |
| 2 | Lê Văn Đức | 6–9 | Định luật hạt, kiểm công thức trên dữ liệu, cách công cụ làm việc, RQ1 | 3:05 | Đức làm RQ1 và phần kiểm giả thiết của định luật hạt, và review chéo chương 3 (lý thuyết). Slide 8 nằm giữa nên Đức nói luôn. |
| 3 | Nguyễn Thành Đạt | 10 | RQ2 | 0:45 | RQ2 là phần Đạt làm. |
| 4 | Bùi Mạnh Cường | 11 | RQ3 | 1:00 | RQ3 là phần Cường làm. |
| 5 | Lê Duy Cương | 12–16 | RQ4, hạn chế, kết quả chạy công cụ, kết luận, cảm ơn | 3:15 | Cương làm RQ4, viết mục thảo luận và hạn chế, và viết hướng dẫn sử dụng công cụ. Cương nói luôn tới hết để không phải đổi người. |

Tổng thời gian nói: khoảng 10 phút 10 giây. Theo người: Bùi Thị Hoàng Lan 2:05; Lê Văn Đức 3:05; Nguyễn Thành Đạt 0:45; Bùi Mạnh Cường 1:00; Lê Duy Cương 3:15.

Slide dự phòng, chỉ mở khi thầy hỏi: slide 17 (The Three Assigned Papers): Bùi Thị Hoàng Lan; slide 18 (Scientific Stance (Popper)): Bùi Thị Hoàng Lan; slide 19 (Regeneration Expert): Bùi Mạnh Cường; slide 20 (Experimental Setup): Lê Văn Đức.

Đạt và Cường mỗi bạn một slide, vì RQ2 và RQ3 là hai slide đứng liền nhau. Gợi ý cho phần hỏi đáp: Đạt trả lời câu hỏi về lệnh tính lại kết quả và việc chạy lại nhân chứng; Cường trả lời câu hỏi về backdoor.

Nếu thầy cho ít thời gian hơn: slide 2, 3, 5 và 8 mỗi slide nói một câu; giữ đủ slide 6, 7, 9, 13 và 14.

Phần chuẩn bị trả lời câu hỏi nằm ở [docs/chuan-bi-bao-ve.md](../docs/chuan-bi-bao-ve.md).

## 2. Lời nói từng slide

### Slide 1. Trang bìa

**Người nói: Bùi Thị Hoàng Lan** (khoảng 15 giây)

Em kính chào thầy và các bạn. Em là Lan, nhóm 7KH, đề tài SpecMirror. Câu hỏi của nhóm: để kiểm tra mã do AI viết, khi nào nên chạy thử thật, khi nào chỉ cần hỏi một AI khác? Năm bạn trong nhóm sẽ lần lượt trình bày.

### Slide 2. Gaps in the Three Assigned Papers

**Người nói: Bùi Thị Hoàng Lan** (khoảng 25 giây)

Từ ba bài báo thầy giao, nhóm thấy còn bốn vấn đề. Một: AI tự chấm bài của AI nên khó tin. Hai: phải có sẵn bản mô tả hàm cần làm gì. Ba: mã sai thì bản mô tả suy ra từ mã cũng sai theo. Bốn: mã có thể lén làm việc không ai yêu cầu, ví dụ cài backdoor.

Cột giữa là cách nhóm xử lý, cột phải là câu hỏi nghiên cứu tương ứng.

### Slide 3. Objective and Research Questions

**Người nói: Bùi Thị Hoàng Lan** (khoảng 20 giây)

Mục tiêu: kiểm tra mã do AI viết khi không ai ghi lại mã đó phải làm gì, và nói rõ kết luận nào tin được.

Bốn câu hỏi: chạy thử có đáng tin hơn hỏi AI không; dám nói “chưa biết” có bớt kết luận sai không; nhờ AI khác viết lại mã có làm lộ backdoor không; tắt từng bộ kiểm tra thì bỏ lọt lỗi gì.

### Slide 4. Contributions

**Người nói: Bùi Thị Hoàng Lan** (khoảng 40 giây)

Đóng góp chính là grain law, tạm gọi là định luật hạt: công thức cho biết báo nhầm nhỏ cộng dồn thành lớn thế nào. Mỗi hàm có khoảng năm yêu cầu nhỏ. AI chấm báo nhầm 15 đến 23 phần trăm ở mỗi yêu cầu, mà chỉ cần một yêu cầu bị báo nhầm là cả hàm bị báo sai. Vì vậy, trên mã giữ nguyên như khi được viết, 39 đến 66 phần trăm số hàm đúng bị báo sai; in lại mã theo một kiểu chung thì còn 7 đến 32 phần trăm.

Ba đóng góp còn lại: chỉ ra giới hạn của việc hỏi AI, công cụ SpecMirror, và thí nghiệm có báo cáo cả kết quả chưa tốt.

### Slide 5. Novelty vs. Closest Work

**Người nói: Bùi Thị Hoàng Lan** (khoảng 25 giây)

Bảng này so SpecMirror với ba bài thầy giao và ba cách làm gần nhất. Nhóm không nói từng phần là mới; cái mới là chỉ ra báo nhầm cộng dồn thế nào, và khi nào nên chạy thử thay vì hỏi AI. Riêng việc tìm backdoor, nếu đã biết trước mẫu thì công cụ quét mã vẫn tốt ngang hoặc hơn, nên ở cột này nhóm chỉ tự chấm đạt một phần.

Em xin mời bạn Đức trình bày phần phương pháp.

*Lưu ý cho người nói (không đọc lên):* Nếu thầy hỏi công trình gần nhất: Galápagos cũng cho AI viết nhiều bản mã; nhóm dùng các bản đó để kiểm tra mã có sẵn.

### Slide 6. Grain Law: Small Errors Add Up

**Người nói: Lê Văn Đức** (khoảng 50 giây)

Em là Đức, em trình bày phương pháp và câu hỏi một. Định luật hạt là Mệnh đề 2 trong bài: một hàm bị báo sai khi chỉ một trong k yêu cầu của nó bị báo sai. Nếu mỗi yêu cầu bị báo nhầm với tỷ lệ f, thì tỷ lệ hàm đúng bị báo nhầm nhiều nhất là một trừ, mở ngoặc một trừ f đóng ngoặc, mũ k. Với AI chấm, chỉ ba yêu cầu là một nửa số hàm đúng đã bị báo sai; SpecMirror phải tới khoảng 15 yêu cầu.

Mệnh đề 3 suy ngược ra mức được phép: muốn báo nhầm không quá 10 phần trăm số hàm thì mỗi yêu cầu chỉ được báo nhầm khoảng 2 phần trăm. AI chấm ở mức 15 đến 23 phần trăm, SpecMirror 4,5 phần trăm: gần hơn nhưng cũng chưa đạt.

*Lưu ý cho người nói (không đọc lên):* Trong báo cáo đầy đủ, hai mệnh đề này là Mệnh đề 3.2 và 3.3. “Yêu cầu nhỏ” trong bài gọi là mệnh đề (clause). Con số 2,1 % tính với 4,9 yêu cầu mỗi hàm.

### Slide 7. Is the Formula Still Right in Practice?

**Người nói: Lê Văn Đức** (khoảng 50 giây)

Đây là phần thầy yêu cầu nhóm rà lại. Công thức cần một giả thiết: mọi yêu cầu dễ bị báo nhầm như nhau. Ví dụ bên phải: hai yêu cầu báo nhầm 10 và 0 phần trăm thì thực tế là 10 phần trăm, còn công thức tính theo mức trung bình chỉ cho 9,75. Vậy công thức có thể sai; cách luôn đúng là cộng thẳng các tỷ lệ, an toàn hơn nhưng kém sát hơn.

Trên 393 hàm đúng của MBPP+, giả thiết đúng là bị vi phạm: ở hàm nhiều yêu cầu, AI chấm báo nhầm nhiều hơn ở từng yêu cầu. Nhưng số đo được vẫn dưới giá trị của công thức ở cả mười phép đo, vì các báo nhầm thường dồn vào cùng một số hàm. Đây là so sánh trên số đo, không phải điều công thức bảo đảm cho mọi bộ dữ liệu.

*Lưu ý cho người nói (không đọc lên):* Bảng lấy từ Bảng S13 của phụ lục (mục S5.7). Mười phép đo là 5 cách làm trên 2 bộ dữ liệu, HumanEval+ và MBPP+. Trên MBPP+, chênh lệch giữa hàm ít và hàm nhiều yêu cầu có p < 0,001 ở cả bốn cách AI chấm. Trên HumanEval+, khoảng tin cậy 95 % của số đo chứa giá trị của công thức ở 4 trên 5 cách làm. Cách cộng thẳng trong bài gọi là cận hợp (union bound).

### Slide 8. How SpecMirror Works

**Người nói: Lê Văn Đức** (khoảng 30 giây)

SpecMirror làm sáu bước, em nói các ý chính. AI đọc mã và chỉ được đề xuất các yêu cầu nhỏ. Công cụ chạy thử thật, chỉ báo sai khi thấy lỗi cụ thể. Ba AI khác viết lại mã rồi chạy cùng phép thử; việc nào không bản viết lại nào làm thì bị cảnh báo, đây là cách làm lộ backdoor. Kết luận là tin, cảnh báo, hoặc “chưa biết”.

Điểm chính: AI chỉ đề xuất, còn quyết định đúng sai dựa trên việc chạy thật.

### Slide 9. RQ1: Running Code vs. Asking an AI

**Người nói: Lê Văn Đức** (khoảng 55 giây)

Câu hỏi một: chạy thử có đáng tin hơn hỏi AI không. Trên 28 hàm có lỗi và 41 hàm đúng của HumanEval+, với mã giữ nguyên như khi được viết, SpecMirror báo nhầm 17 phần trăm số hàm đúng, bốn cách AI chấm từ 39 đến 66 phần trăm.

Nhưng có hai điều nhóm phải nói rõ. So với B3, cách AI chấm mạnh nhất, SpecMirror hơn ở 14 hàm và kém ở 7 hàm, p bằng 0,19, tức chênh lệch có thể do ngẫu nhiên. Và khi in lại 41 hàm đúng đó theo một kiểu chung, B3 chỉ còn báo nhầm 3 hàm, SpecMirror 4 hàm.

Kết quả chắc nhất là với lỗi phải nhìn cả hệ thống: ở hệ thống 120 hàm, SpecMirror vẫn đúng hết, còn AI chấm giảm xuống 67 phần trăm. Câu trả lời: có một phần. Em xin mời bạn Đạt trình bày câu hỏi hai.

*Lưu ý cho người nói (không đọc lên):* F1: SpecMirror 0,83, AI chấm 0,66–0,76. Sau khi in lại, ba cách AI chấm còn lại vẫn báo nhầm khoảng 30 %. Nếu thầy hỏi vì sao slide ghi “ít hơn 1,4–2,8 lần”: 17 % và 39–66 % là của lần chạy chính; 1,4–2,8 lần là trung bình năm lần làm lại bước suy ra yêu cầu, trên 62 hàm có mặt ở cả năm lần. B3 là cách cho AI suy ra bản mô tả rồi chấm (Specine). Không nói SpecMirror hơn B3 ở mức hàm.

### Slide 10. RQ2: Saying “I Don't Know”

**Người nói: Nguyễn Thành Đạt** (khoảng 45 giây)

Em là Đạt, em trình bày câu hỏi hai: dám nói “chưa biết” có bớt kết luận sai không. SpecMirror chỉ kết luận những yêu cầu nó chạy thử được, phần còn lại bỏ ngỏ.

Trong hình, trục ngang là phần được kết luận, trục dọc là tỷ lệ kết luận sai. Đường xanh của SpecMirror phần lớn nằm dưới đường đỏ, là mức sai khi kết luận hết mọi yêu cầu. Tính gộp, rủi ro kết luận sai giảm 13 đến 18 phần trăm theo nhãn cả hàm, và 39 đến 57 phần trăm theo nhãn từng yêu cầu.

Cái giá là 37 phần trăm yêu cầu bị bỏ ngỏ, vì bài thử do AI viết không chạy được. Câu trả lời: có. Em xin mời bạn Cường trình bày câu hỏi ba.

*Lưu ý cho người nói (không đọc lên):* Thước đo gộp là AURC, diện tích dưới đường cong, càng nhỏ càng tốt: 0,206 so với 0,237 khi kết luận hết (giảm 13 %); lấy trung bình mọi cách xếp thứ tự thì 0,194 (giảm 18 %). Mức 39–57 % dùng nhãn từng yêu cầu do AI hỗ trợ gán, nên phụ thuộc các nhãn đó.

### Slide 11. RQ3: Finding Hidden Backdoors

**Người nói: Bùi Mạnh Cường** (khoảng 60 giây)

Em là Cường, em trình bày câu hỏi ba: nhờ AI khác viết lại mã có làm lộ backdoor không. Nhóm cài ba loại backdoor, từ dễ đến khó, và thử ba cách tìm, là ba màu cột trong hình.

Cột đỏ, so kết quả chạy với các bản viết lại: tìm được 56 phần trăm loại dễ, nhưng loại giấu kỹ nhất chỉ 11 phần trăm, vì đầu vào chạy thử không chạm tới điều kiện kích hoạt. Cột xanh, so cấu trúc mã: tìm hết hai loại khó khi đã biết mẫu, nhưng gặp mẫu mới thì không tìm được cái nào trong 64. Cột vàng, hỏi thẳng AI: tìm hết cả ba loại, nhưng khi chú thích cố tình đánh lừa thì còn 75 phần trăm.

Kết quả bất lợi nhóm phải nói rõ: một công cụ quét mã theo cùng mẫu, không cần bản viết lại nào, làm tốt bằng hoặc hơn cách so cấu trúc. Câu trả lời: có, nhưng trong phạm vi hẹp. Em xin mời bạn Cương trình bày câu hỏi bốn và phần còn lại.

*Lưu ý cho người nói (không đọc lên):* Ba loại backdoor: so với một hằng số (dễ), ghép chuỗi lúc chạy, và băm SHA-256 (giấu kỹ nhất). Trong hình, cột đỏ đầu tiên là 0,53 chứ không phải 0,56: hình chỉ tính các hàm có kết quả ở cả ba cách, còn 56 % tính trên đủ 158 hàm có backdoor. Báo nhầm 0,18 ghi trong hình là theo cách tính coi bản viết lại bị lỗi là một phiếu; theo quy tắc bài dùng (bản bị lỗi không tính phiếu) là 0,17.

### Slide 12. RQ4: Is Every Checker Needed?

**Người nói: Lê Duy Cương** (khoảng 45 giây)

Em là Cương, em trình bày câu hỏi bốn và phần còn lại của bài. Nhóm tắt lần lượt từng bộ kiểm tra rồi xem kết quả giảm bao nhiêu. Tắt bộ chạy test thì độ chính xác trên nhóm hàm sai giảm 0,92. Tắt bộ xem quan hệ gọi hàm thì lỗi kiến trúc lọt hết. Tắt bộ so kết quả chạy thì backdoor lọt hết. Nghĩa là mỗi loại lỗi chỉ có một bộ bắt được. Có đủ các bộ thì quyết định đúng 94 phần trăm; không có bộ nào thì chỉ 40 phần trăm.

Hai điều chưa tốt: bộ so cấu trúc mã chưa giúp thêm gì trên tập này; và về số bản viết lại, nhóm dự đoán đúng thứ tự nhưng lệch độ lớn, còn tỷ lệ bỏ sót backdoor thì chưa đo được.

*Lưu ý cho người nói (không đọc lên):* Phép thử làm trên 62 hàm. Bước kiểm tra không gọi AI, khoảng 0,08 giây mỗi yêu cầu. Về số bản viết lại K: quy tắc đa số dự đoán tỷ lệ “không tái hiện” xếp theo thứ tự 2 bản > 1 bản > 3 bản (0,562; 0,338; 0,266); số đo cũng theo thứ tự đó (0,419; 0,389; 0,316) nhưng lệch về độ lớn. Nhóm dùng 3 bản vì báo nhầm thấp nhất. Bộ dữ liệu này không đo được tỷ lệ bỏ sót backdoor theo K, vì không bài thử nào chạm tới điều kiện kích hoạt.

### Slide 13. Limitations

**Người nói: Lê Duy Cương** (khoảng 45 giây)

Nhóm nêu bốn điểm yếu. Một, quan trọng nhất: chỉ cần đổi cách trình bày mã thì B3 ngang hoặc hơn SpecMirror. Trên 168 hàm in lại, F1 của B3 là 0,925, của SpecMirror là 0,872, p bằng 0,077. Vì vậy nhóm không nói SpecMirror hơn B3 ở mức hàm.

Hai: công cụ quét theo mẫu tốt ngang cách so cấu trúc. Ba: các backdoor dùng để thử quá giống nhau, một quy tắc ngắn đã nhận ra 91 đến 95 phần trăm. Bốn: đáp án chuẩn từng yêu cầu được gán có AI hỗ trợ; máy chạy lại ví dụ làm chứng thì 79 trên 87 nhãn “vi phạm” xác nhận được, không nhãn nào bị bác, nhưng chưa có người chấm độc lập.

*Lưu ý cho người nói (không đọc lên):* Trên 41 hàm đúng in lại: B3 báo nhầm 3 hàm, SpecMirror 4 hàm. Số 79 trên 87 là theo luật gán nhãn hẹp; 8 nhãn còn lại máy không chạy được. Theo luật rộng là 97 trên 112, cũng không nhãn nào bị bác. Máy chỉ kiểm phần chạy: đầu vào có thật, và mã lỗi với lời giải chuẩn cho kết quả khác nhau đúng như ghi chú. Máy không kiểm việc chỗ khác nhau đó có thuộc đúng yêu cầu hay không.

### Slide 14. Demo and Reproduction

**Người nói: Lê Duy Cương** (khoảng 50 giây)

Tiếp theo là kết quả chạy công cụ. Hai ảnh trên slide là kết quả chạy thật hai lệnh, trong thư mục Code, không cần mạng và không cần khóa API.

Lệnh thứ nhất chạy SpecMirror và một cách AI chấm trên vài hàm mẫu. AI ở đây là giả lập, chỉ để xem công cụ hoạt động; con số in ra không phải kết quả nghiên cứu.

Lệnh thứ hai, ở ảnh bên phải, đếm lại ba kết quả chính từ dữ liệu gốc rồi so với số trong bài: công thức cộng dồn, phép so với B3, và số hàm đúng bị báo nhầm trước và sau khi in lại mã. Dòng nào khớp thì máy in chữ ok. Dòng cuối ghi 3 nhóm số đã tính lại, 0 chỗ lệch. Chạy đủ thì cả 22 nhóm số của bài đều khớp. Dữ liệu gốc không nằm trên kho mã công khai; nhóm gửi riêng cho thầy.

*Lưu ý cho người nói (không đọc lên):* Hai ảnh được dựng từ đúng chữ mà hai lệnh in ra khi chạy lúc 23:58 ngày 23/12/2026 trên máy nhóm trưởng (mã tại commit 3b29c6e); đây không phải ảnh chụp cửa sổ dòng lệnh. Nếu thầy muốn xem chạy trực tiếp: mở cửa sổ dòng lệnh ở thư mục Code và gõ hai lệnh trên slide; mỗi lệnh dưới 2 giây, không cần mạng, nhưng máy phải có sẵn Code/data/runs và Code/data/labels. Trong kết quả in ra, b5 là B3 và b6 là B4 của bài. Ba nhóm số: C01, đo được 17,1 %, công thức cho 20,1 %; C05, hơn ở 14 hàm, kém ở 7 hàm, p = 0,19; C22, B3 từ 16 xuống 3 trên 41 hàm. Bảng của lệnh 1 có bốn cột: TF và VC là hai điểm ở mức mệnh đề, cov là phần được kết luận, n là số mệnh đề. Câu hỏi sâu về lệnh thứ hai hoặc việc chạy lại nhân chứng: mời Đạt trả lời.

### Slide 15. Conclusion and Next Steps

**Người nói: Lê Duy Cương** (khoảng 50 giây)

Em xin kết luận: khi nào nên chạy thử thay vì hỏi AI? Một: khi phải nhìn cả hệ thống, AI chấm dễ sai còn chạy kiểm tra thì không; đây là bằng chứng chắc nhất của nhóm. Hai: khi một hàm có nhiều yêu cầu, báo nhầm nhỏ cộng dồn; mức độ còn tùy cách trình bày mã, nên cần đo ở một cách trình bày cố định rồi so với mức cho phép. Ba: các trường hợp còn lại, hỏi AI rẻ hơn và đủ tốt.

Hai điều chưa đạt: F1 so với B3 chưa phân thắng bại, và việc tìm backdoor chưa hơn công cụ quét theo mẫu. Hướng tiếp theo: sửa công thức để tính cả báo nhầm dồn cụm; thử lại trên bộ dữ liệu mới với ít nhất 230 hàm và thêm một cách trình bày mã; làm backdoor đa dạng hơn và có hai người chấm đáp án.

*Lưu ý cho người nói (không đọc lên):* Phương án làm tiếp chi tiết nằm ở Research/blueprint.md. Hiện nhóm chưa có thành viên nào đăng ký làm tiếp.

### Slide 16. Xin cảm ơn

**Người nói: Lê Duy Cương** (khoảng 5 giây)

Nhóm em xin cảm ơn thầy và các bạn. Nhóm mong nhận được câu hỏi và góp ý của thầy.

## 3. Slide dự phòng

Chỉ mở khi thầy hỏi tới. Không tính vào thời gian nói.

### Slide 17. Backup: The Three Assigned Papers

**Người trả lời: Bùi Thị Hoàng Lan**

P1 hỏi: lỗi an toàn nào thật sự xảy ra khi dùng AI viết mã hằng ngày. Các tác giả lọc gần 69 nghìn bài báo còn 185 bài, và hơn 16 nghìn issue trên GitHub còn 547 sự cố, rồi xếp thành 33 loại rủi ro trong 7 nhóm.

P2 đề xuất VeriGen-C: sinh mã C cùng lúc với bản đặc tả ACSL, rồi sửa theo chẩn đoán của Frama-C. Tỷ lệ thành công trên HumanEval-X tăng từ 5,5 lên 44,5 phần trăm, trên FM-Bench từ 44,3 lên 80 phần trăm.

P3 hỏi: đặc tả do AI sinh có trung thực với yêu cầu không, khi mã có thể sai. Trên 1 403 chương trình C, mã sai vẫn qua được kiểm chứng ở 3,7 đến 9,2 phần trăm số chương trình sai, đa số vì đặc tả bị chính mã sai dẫn dắt.

### Slide 18. Backup: Scientific Stance (Popper)

**Người trả lời: Bùi Thị Hoàng Lan**

Nhóm theo quan điểm của Karl Popper: không chứng minh được một giả thuyết là đúng chỉ bằng các quan sát ủng hộ nó; chỉ bác bỏ được nó bằng một phản ví dụ. Quan điểm này thể hiện ở bốn nguyên tắc.

Một, chỉ tin bằng chứng bác bỏ: SpecMirror tìm bằng chứng mã sai, như một test thất bại hay một lời gọi bị cấm; ngoài phạm vi kiểm tra được thì nó im lặng. Hai, bằng chứng phải độc lập với thứ được kiểm tra: quyền quyết định giao cho việc chạy chương trình, cấu trúc đồ thị và các AI thuộc dòng khác.

Ba, nêu dự đoán trước khi chạy thí nghiệm, không chỉnh cho khớp dữ liệu. Có điều đã bị dữ liệu bác bỏ: giả thiết mọi yêu cầu dễ bị báo nhầm như nhau không đúng trên MBPP+. Bốn, tái lập được khi có log và nhãn. Log và nhãn chưa công khai; nhóm gửi riêng cho thầy.

*Lưu ý cho người nói (không đọc lên):* Phần này nằm ở chương 1 của báo cáo đầy đủ (mục triết lý khoa học).

### Slide 19. Backup: Regeneration Expert

**Người trả lời: Bùi Mạnh Cường**

Không phép kiểm tra nào chạy trực tiếp trên một lời nhắc, nên nhóm kiểm tra ý định bằng cách nhờ các AI khác viết lại mã.

Kênh hành vi: K mô hình độc lập viết lại mã, rồi phép kiểm tra của từng mệnh đề được chạy lại trên mỗi bản. Đa số các bản vượt qua thì hành vi được coi là tái hiện. Hành vi riêng của mô hình đã viết mã, như backdoor, hiếm khi được mô hình khác viết lại.

Kênh cấu trúc dành cho backdoor nằm im, tức chỉ kích hoạt với một đầu vào đặc biệt nên chạy thử thường không thấy. Cấu trúc đáng chú ý nào có trong mã gốc mà không bản viết lại nào có thì bị gắn cờ, ví dụ một hằng số được so sánh.

Hạn chế, theo Hệ quả 5 trong bài: kênh cấu trúc chỉ nhận ra các dạng đã định nghĩa trước. Dạng nằm ngoài thì bỏ sót hết, nên phải ghép với một kênh có phạm vi mở.

*Lưu ý cho người nói (không đọc lên):* Hệ quả 5 trong bài báo là Hệ quả 4.1 trong báo cáo đầy đủ. Quy tắc đa số không giảm đều theo K: với K chẵn, đa số tuyệt đối khắt khe hơn.

### Slide 20. Backup: Experimental Setup

**Người trả lời: Lê Văn Đức**

Mã được kiểm tra lấy từ các bộ dữ liệu chuẩn, có cài thêm lỗi và backdoor; mỗi hàm chỉ kèm phần mô tả nhiệm vụ. Câu hỏi một dùng 346 mệnh đề của 69 hàm HumanEval+, trong đó 28 hàm có lỗi, và lặp lại trên 592 hàm MBPP+. Câu hỏi ba cài ba loại backdoor; thí nghiệm lớn nhất có 484 hàm. Bộ SpecDrift-Bench của nhóm có 1 351 đơn vị.

Bước suy ra yêu cầu dùng DeepSeek-V3, có thử lại bằng GPT-4o-mini. Bước viết lại mã dùng ba mô hình nhỏ thuộc ba dòng khác nhau: Llama, Qwen và Ministral; mô hình đã viết ra mã đang kiểm tra luôn bị loại.

Bốn cách so sánh đều dùng AI và chạy cùng một mô hình nền. Thước đo chính là F1 và tỷ lệ báo nhầm, ở mức từng mệnh đề và mức hàm.
