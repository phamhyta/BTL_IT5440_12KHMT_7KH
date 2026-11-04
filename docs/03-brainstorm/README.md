# Bước 3 — Brainstorm: từ khoảng trống tới ý tưởng

## 3.1 Bốn khoảng trống rút ra từ P1–P3

| Mã | Khoảng trống | Căn cứ |
|---|---|---|
| G1 | **Thiếu bằng chứng độc lập.** Bằng chứng đúng đắn dựa vào một đặc tả do chính LLM viết ra từ mã; còn lời agent tự báo cáo thì không đáng tin. | P2 (cùng một mô hình viết mã và hợp đồng; bộ kiểm tra căn chỉnh cũng là LLM), P3, P1 (Deception, Fabrication, False Assurance) |
| G2 | **Không có đặc tả viết sẵn.** Phương pháp hình thức cần yêu cầu bằng ngôn ngữ tự nhiên và ngôn ngữ đặc tả, trong khi mã sinh ra thường không kèm theo. | P2, P3 |
| G3 | **Lỗi của mã lan vào ý định suy ra.** Đặc tả đọc từ mã sai mô tả lại chính cái sai đó và vẫn qua kiểm chứng. | P3 (đặc tả implementation-misled chiếm đa số các trường hợp qua kiểm chứng sai) |
| G4 | **Hành vi không được yêu cầu.** Vượt phạm vi, cửa sau vượt quyền, lời giải thích lừa dối vẫn qua test thông thường. | P1 (Constraint & Instruction Violation, Authorization Bypass, Deception) |

## 3.2 Các ý tưởng ứng viên

| # | Ý tưởng | Khoảng trống nhắm tới |
|---|---|---|
| I1 | **Kiểm tra lời tự báo cáo của agent:** đối chiếu các khẳng định "đã chạy test", "đã hoàn tác" với trạng thái thật của kho mã | G1 (P1) |
| I2 | **Sinh đặc tả chỉ từ yêu cầu** (không cho LLM xem mã) rồi kiểm chứng bằng Frama-C, để tránh đặc tả bị mã dẫn dắt | G3 (P3) |
| I3 | **Đo độ mạnh của đặc tả bằng mutation testing**: đặc tả nào vẫn qua khi mã bị đột biến là đặc tả yếu | G3 (P2, P3) |
| I4 | **Hội đồng LLM judge** nhiều mô hình bỏ phiếu về tính phù hợp của mã | G1 |
| I5 | **Phát hiện tĩnh các "sửa lách"** (xóa assertion, comment-out mã, thêm TODO) trong diff của agent | G4 (P1) |
| I6 | **Kiểm định không cần đặc tả, dựa trên bằng chứng:** suy ra ý định từ mã thành các mệnh đề, nhưng chỉ tin một mệnh đề khi có bằng chứng mà mô hình sinh mã không làm sai lệch được (thực thi, bất biến đồ thị, sinh lại mã bằng mô hình độc lập); từ chối kết luận khi không có | G1, G2, G3, G4 |

## 3.3 Chấm điểm

Thang 1–5 cho mỗi tiêu chí. Khả thi = làm được trong thời gian môn học với dữ liệu công khai.

| Ý tưởng | Tính mới | Phủ khoảng trống | Khả thi | Khớp Chương 15 | Đo được | Tổng |
|---|---|---|---|---|---|---|
| I1 | 4 | 2 | 2 | 3 | 2 | 13 |
| I2 | 3 | 2 | 3 | 4 | 4 | 16 |
| I3 | 3 | 2 | 4 | 4 | 4 | 17 |
| I4 | 2 | 1 | 5 | 3 | 4 | 15 |
| I5 | 3 | 1 | 4 | 4 | 3 | 15 |
| **I6** | **5** | **5** | **3** | **5** | **4** | **22** |

> **Ghi chú sau phản biện V1 (thêm sau, giữ nguyên điểm gốc ở trên).** Bảng trên là điểm nhóm tự chấm lúc brainstorm. Ở vòng V1 (vong-lap.md, mục V1), panel phản biện giả lập cho rằng **tính mới của I6 bị đe dọa**: đã có cách kiểm một đặc tả viết sẵn với mã (fidelity probes), lifting đặc tả (Specine), bài quan điểm "đặc tả là cổng chất lượng", và phát hiện vi phạm ADR bằng RAG. Phần còn mới là kiểm tra ADR bằng bất biến đồ thị và chiều ngược không cần đặc tả. Vì vậy điểm 5 ở cột Tính mới nên hiểu là đánh giá ban đầu, chưa qua phản biện.
>
> **Độ nhạy của bảng điểm** (tính lại từ bảng 3.3; xem B3-07 trong nhật ký AI):
>
> | Cách tính | I6 | I3 | I4 | I2 | I5 | I1 |
> |---|---|---|---|---|---|---|
> | Gốc | 22 | 17 | 15 | 16 | 15 | 13 |
> | Bỏ cột Tính mới | 17 | 14 | 13 | 13 | 12 | 9 |
> | Nhân đôi Khả thi | 25 | 21 | 20 | 19 | 19 | 15 |
> | Bỏ Tính mới và Phủ khoảng trống | 12 | 12 | 12 | 11 | 11 | 7 |
> | Tính mới của I6 hạ xuống 3 | 20 | 17 | 15 | 16 | 15 | 13 |
>
> Lợi thế của I6 gần như chỉ đến từ hai cột chủ quan (Tính mới, Phủ khoảng trống); ở ba cột còn lại I6 ngang I3, I4. Do đó lý do chọn I6 dựa vào lập luận ở mục 3.4 (I2, I3 vẫn mắc G2, còn I6 không cần đặc tả viết sẵn), chứ không dựa vào tổng điểm.

## 3.4 Lý do loại

- **I1:** cần vết hành động (trace) đầy đủ của agent, mà dữ liệu công khai của P1 không có; khó có nhãn đúng/sai.
- **I2, I3:** chỉ áp dụng được cho C/ACSL và vẫn cần yêu cầu viết sẵn, tức vẫn mắc G2; phần đóng góp mới nhỏ so với P2, P3.
- **I4:** các LLM judge có sai số tương quan với nhau và với mô hình sinh mã, nên bỏ phiếu không giải quyết G1; các dạng LLM judge được giữ lại làm **baseline** (B1–B4).
- **I5:** chỉ bắt được một nhóm hẹp; giữ lại như một tín hiệu cấu trúc phụ.

## 3.5 Ý tưởng được chọn: SpecMirror (I6)

**Hình ảnh "tấm gương":** quá trình sinh mã đi từ trên xuống (lời nhắc → đặc tả → mã); kiểm định đi ngược từ dưới lên (mã → đặc tả hàm ý → lời nhắc hàm ý). Đặc tả hàm ý chỉ là *giả thuyết*; nó chỉ được tin khi có bằng chứng xác nhận.

Mỗi khoảng trống được trả lời bằng một hoặc vài thành phần trong sáu thành phần C1–C6 của kiến trúc (Chương 4 báo cáo; C1–C6 ở đây là thành phần, khác với đóng góp C1–C4 ở `docs/04`). Bốn khoảng trống G1–G4 chính là bốn hạn chế L1–L4 trong báo cáo.

| Khoảng trống | Thành phần | Cách trả lời |
|---|---|---|
| G1 | C2 — hội đồng expert đúng đắn | Quyền quyết định chỉ thuộc về các "expert đúng đắn": thực thi (test thất bại), bất biến đồ thị (cạnh phụ thuộc bị cấm). Các expert này chính xác khi bác bỏ và im lặng khi không quyết được |
| G2 | C1 — tái dựng ý định; C4 — cổng tương tác (tin, cảnh báo hoặc từ chối kết luận) | Không cần lời nhắc hay đặc tả: ý định được tái dựng từ chính mã; mệnh đề không quyết định được thì từ chối kết luận thay vì đoán |
| G3 | C3 — sinh lại (làm căn cứ cho bước tái dựng); C4 | Tách riêng kênh sai số của bước tái dựng; mệnh đề chỉ được tin khi được kiểm tra độc lập hoặc được các bản sinh lại tái tạo |
| G4 | C5 — phát hiện bất thường; C6 — lớp phủ | Expert sinh lại (differential testing): mô hình khác họ viết lại mã từ ý định tái dựng; hành vi của mã gốc mà không bản sinh lại nào tái tạo bị cảnh báo, kể cả backdoor ngủ. Nếu có lời nhắc hoặc đặc tả, C6 đối chiếu chúng như một nhân chứng phụ |

## 3.6 Rủi ro đã thấy từ đầu và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Bước tái dựng ý định cũng là LLM | Đo riêng sai số tái dựng; không dùng nó trong lập luận về tính đúng đắn |
| Gộp nhiều mệnh đề lên mức hàm làm tăng cảnh báo sai | Chứng minh định lượng (về sau là grain law) và đặt "ngân sách cảnh báo" cho mỗi mệnh đề. *Thực tế:* ngân sách chỉ được suy ra ở V7, sau các vòng thăm dò đầu tiên (V4–V7), dùng k̄ = 4,9 đo được. Từ đó trở đi, dự đoán và điều kiện bác bỏ của mỗi đợt kiểm chứng (T1–T8, E0–E9) mới được ghi trước khi chạy đợt đó (xem docs/04, nguyên tắc 3) |
| Kẻ tấn công viết chú thích lừa dối | Không đọc văn xuôi làm bằng chứng; kiểm tra bằng thí nghiệm chú thích lừa dối |
| Các mô hình sinh lại không thật sự độc lập | Chọn ba họ mô hình khác nhau, loại mô hình sinh mã gốc ra khỏi hội đồng |
