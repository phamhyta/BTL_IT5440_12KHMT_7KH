# Kế hoạch thực nghiệm theo từng đợt

## Đợt A — Thiết kế lại (vòng V2–V3)

| Mã | Câu hỏi | Kết quả |
|---|---|---|
| A1 | Đo εΛ theo từng độ cao; Mệnh đề 1 còn đứng được không? | Đổi "bảo đảm" thành "tính chất", thêm cảnh báo kênh bỏ sót |
| A2 | Kết quả có phụ thuộc backbone tái dựng không? Recall của bước tái dựng? | Thêm quét backbone và bảng recall |
| A3 | Threats to validity và thống kê bộ dữ liệu | Thêm mục ToV và bảng bộ dữ liệu |

## Đợt B — Cải tiến sau phản biện độc lập (vòng V5)

| Mã | Việc | Trạng thái |
|---|---|---|
| C1 | Nêu tên judge, thử chế độ bắt buộc giải thích | Làm ở T1 |
| C2 | Sửa cách tính baseline (ADR-RAG, Fidelity Probes) | ADR-RAG bỏ, Fidelity Probes thành biến thể ablation exec-only |
| C3 | Lan truyền khoảng tin cậy vào precision ở tỷ lệ lỗi thấp | Làm (.03/.14/.15/.24) |
| C4 | Suy ra N = 484 | Suy ra: khoảng 122 hàm × 3 họ − 4 lỗi chạy = 362 hàm có cài cắm |
| C5 | Quét K, 5 seed | Làm ở T2 |
| C6 | Baseline judge có chọn lọc cho RQ2 | Chưa làm |
| C7 | Mô hình mối đe dọa + cột SAST | Có ablation truy vấn tĩnh; mô hình đe dọa chưa làm |
| C8 | So ý định tái dựng với lời nhắc gốc; P/R cạnh CPG | P/R CPG làm ở T8 |

## Đợt C — Danh sách việc T1–T8 (vòng V7–V8)

| Mã | Câu hỏi | Dự đoán | Kết quả |
|---|---|---|---|
| T1 | Có cấu hình judge nào đạt ngân sách cảnh báo không? | Không | **Xác nhận** trên 2 họ mô hình × 3 chế độ prompt; tốt nhất vẫn vượt ngân sách 6,2 lần (5,2 lần ở cận dưới 95%), đo trên mã giữ định dạng gốc |
| T2 | Quét K với luật đa số nghiêm ngặt | Recall giảm từ K = 1 sang K = 2 | Dự đoán ghi trong mô tả task **bị bác bỏ**; dự đoán nhị thức K2 > K1 > K3 **khớp** |
| T3 | β của các expert gốc có bằng 0 không? | β = 0 | **Một phần**: tìm ra bug pytest ERROR; phần còn lại là lỗi tái dựng |
| T4 | Grain law qua nhiều k | Đường cong ≤ 1 − (1 − f)^k | **Xác nhận** ở 24 ô (k = 2–5) |
| T5 | Nhãn thật ở mức mệnh đề | Lợi thế mức mệnh đề của judge co lại | **Xác nhận**: chỉ 40% / 22% mệnh đề của hàm lỗi thật sự bị vi phạm |
| T6 | Shapley theo từng lát dữ liệu | Mỗi expert phụ trách một lát | **Xác nhận** sau khi sửa bug định tuyến |
| T7 | Luật recall với m đo được | Sai lệch trong vài điểm | **Xác nhận**, lệch 0,032 với m̄ = 3,35 |
| T8 | Độ trung thực của CPG trên 3 kho mã thật | Precision ≈ 1, recall < 1 | **Bác bỏ (ngược chiều)**: recall 0,993, precision 0,764–0,981 |
| thêm | Kiểm định cặp trên F1 mức hàm | — | Biến thể exec-only (mã b4) hòa với native channel ở cả 69/69 hàm; Specine-lift (B3) không có ý nghĩa thống kê |

## Đợt D — Thực nghiệm E0–E9 (vòng V10–V11)

| Mã | Câu hỏi | Dự đoán | Kết quả |
|---|---|---|---|
| E0 | Tái lập các con số đã báo cáo trong bài chính | Lệch trong ±0,01 | **Xác nhận** (không con số nào đổi); phát hiện bẫy của script sinh bảng |
| E1 | RQ1/RQ3 khi bỏ docstring | Thứ hạng giữ nguyên | **Bác bỏ**: lợi thế có ý nghĩa thống kê biến mất (nhưng cũng không đảo chiều) |
| E2 | RQ3 với luật biểu quyết đã sửa | Cảnh báo sai kênh hành vi giảm mạnh | **Một phần**: chỉ giảm khoảng 0,008 |
| E3 | Rủi ro RQ2 với nhãn mệnh đề | Giảm rõ dưới 0,206 | **Xác nhận**: 0,039 / 0,081 |
| E4 | Judge cùng họ có dễ chấp nhận vi phạm do mô hình đó sinh không? | Có | **Xác nhận** khi prompt yêu cầu giải thích (+0,144, 3/3 mô hình) |
| E5 | δ riêng của phần cài cắm < ½ | Có | **Bác bỏ**: không ước lượng được (0/570 mệnh đề chứa phần cài cắm) |
| E6 | Phương sai theo seed tái dựng | SD ≤ 0,03, chênh lệch giữ nguyên | **Xác nhận**: 0,872 ± 0,011; cao nhất ở cả 5 mẫu |
| E7 | Bộ dữ liệu chống nhiễm (sau mốc huấn luyện) | — | **Chưa chạy** |
| E8 | Định tuyến chồng lấn có kích hoạt Mệnh đề 1 không? | Các cận đúng | **Xác nhận**, đạt dấu bằng |
| E9 | Đối chiếu các con số đếm | — | **Xác nhận**: 292 hàm; 149 + 50 = 199; RESCUE = 0 |
