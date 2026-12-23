# Bảng đối chiếu tính mới

Nhóm **không** cho rằng từng thành phần là mới. Kiểm thử, truy vấn đồ thị, sinh lại bằng nhiều mô hình và tái dựng đặc tả đều đã có. Cái mới nằm ở cột cuối.

## 1. So với công trình gần nhất

| Công trình | Đã làm được | Hạn chế đối với bài toán này | SpecMirror kế thừa | Khác biệt |
|---|---|---|---|---|
| P1, *What Breaks When LLMs Code?* ([2605.30777](https://arxiv.org/abs/2605.30777)) | Phân loại 547 sự cố, 33 rủi ro | Khảo sát, không có bộ kiểm tra | Các nhóm rủi ro "vượt yêu cầu" và "lừa dối" | Đo khả năng phát hiện hai nhóm này trên lỗi được tiêm |
| P2, *VeriGen-C* ([2610.30725](https://arxiv.org/abs/2610.30725)) | Sinh mã C và hợp đồng ACSL, chứng minh bằng Frama-C | Cần yêu cầu viết sẵn | Bằng chứng do công cụ quyết định, không do LLM | Chỉ dựa vào *bác bỏ*; không cần đặc tả viết riêng, đổi lại không chứng minh được mã đúng |
| P3, *Are LLM-Generated Formal Specs Faithful?* ([2610.32053](https://arxiv.org/abs/2610.32053)) | Cho thấy đặc tả bị mã sai dẫn dắt | Không có cách phát hiện khi thiếu yêu cầu | Cảnh báo đặc tả học theo mã sai | Đối chiếu ý định tái dựng với bản sinh lại của mô hình khác |
| Specine (`tian2025specine`) | Nâng đặc tả từ mã để sinh mã tốt hơn | Dùng LLM để so khớp | Bước tái dựng ý định | Phán quyết bằng phép chạy; dùng làm baseline B3 |
| Moon và cộng sự, *Don't Judge Code by Its Cover* (`moon2026cover`, [2505.16222](https://arxiv.org/abs/2505.16222)); *Bias in the Loop* (`zhao2026biasloop`, [2604.16790](https://arxiv.org/abs/2604.16790)) | Đo việc LLM judge đổi phán quyết trên mã tương đương về chức năng khi đổi tên biến, thêm chú thích hoặc hàm không được gọi; và khi prompt có gợi ý trình bày | Không thử cách trình bày mã (thụt lề, khoảng trắng); không nối tỷ lệ báo nhầm mức mệnh đề với mức hàm | Cảnh báo rằng số đo của judge phụ thuộc bề ngoài của mã | Phép thử in lại mã bằng `ast.unparse` là một quan sát trên trục họ chưa thử; định luật hạt cho biết mức báo nhầm mỗi mệnh đề cần đạt ở một định dạng bất kỳ. **Không mới:** hiện tượng judge nhạy với bề ngoài đã được họ nêu trước |
| Fidelity Probes (`erata2026fidelity`) | Kiểm đặc tả và mã bằng phép thử | Cần đặc tả viết sẵn | | Chưa so sánh trực tiếp; đây là hạn chế |
| CodeT (`chen2023codet`) | Chọn mã theo đồng thuận giữa mã và test | Dùng khi sinh mã, không phải kiểm định | Ý tưởng đồng thuận | Sinh lại bằng mô hình *khác họ* |
| Galápagos (`ron2026galapagos`), Knight–Leveson (`knight1986independence`) | N-version; lỗi tương quan giữa các phiên bản | | Cảnh báo về tính độc lập | Chỉ rõ công thức sinh lại là lạc quan khi các mô hình sai cùng nhau |
| CodeQL, Semgrep | Truy vấn tĩnh nhanh, tất định | Phải biết trước mẫu | Kênh cấu trúc | **Chưa hơn:** truy vấn tĩnh cùng chữ ký đạt bằng hoặc tốt hơn |

Khóa trong ngoặc là khóa BibTeX ở [`Paper/tex/ref.bib`](../Paper/tex/ref.bib).

## 2. Điểm mới và bằng chứng

| Điểm mới | Giải quyết hạn chế nào | Bằng chứng | Mức chắc chắn |
|---|---|---|---|
| Định luật hạt: nối báo nhầm mức mệnh đề với mức hàm, có giả thiết, phản ví dụ và ngân sách cảnh báo | Các đánh giá LLM judge thường chỉ báo ở một mức | Số đo không vượt giá trị dự đoán ở cả 10 ô, hai kho dữ liệu (so sánh ước lượng điểm; trên HumanEval+ khoảng tin cậy của số đo chứa giá trị dự đoán ở 4 trên 5 phương pháp) | Cao với các phương pháp đã đo; phép xác suất bên dưới là cơ bản |
| Nhãn quảng bá làm judge trông tốt hơn thực tế | Nhãn mức hàm bị gán cho mọi mệnh đề | Đảo chiều so sánh trên 144 mệnh đề | Trung bình: nhãn có AI hỗ trợ |
| Bản đồ khi nào căn cứ thắng judge | Chưa có ranh giới đo được | RQ1–RQ4, gồm cả kết quả bất lợi | Cao với phi cục bộ; còn mở với F1 mức hàm |
| SpecMirror và SpecDrift-Bench | Công cụ một mức, cần đặc tả | Mã, test, benchmark trong repo | Nguyên mẫu nghiên cứu |

## 3. Cách tìm tài liệu

**Từ khóa chính:** LLM-generated code; conformance checking; specification inference; LLM-as-a-judge; N-version programming; code backdoor; architecture conformance; selective prediction.

**Chiến lược:** đi từ ba bài được giao theo trích dẫn xuôi và ngược, cộng tìm kiếm có chủ đích. Sau đó kiểm độ phủ bằng 8 truy vấn trên OpenAlex: 1.557 kết quả, lọc 190 tiêu đề, 52 liên quan, thêm 7.

**Giữ** công trình về kiểm định, chấm, đặc tả hoặc đối chiếu chéo mã nguồn. **Loại** bản trùng và ứng dụng ở lĩnh vực khác.

**Giới hạn:** một người lọc, chỉ theo tiêu đề, có AI hỗ trợ; đây không phải tổng quan hệ thống. Bảng truy vấn đầy đủ ở mục 2.4 của báo cáo.
