# Điểm mạnh 3: Định luật gộp cảnh báo nhầm và ngân sách cảnh báo

## Điểm mạnh

Bài báo chứng minh một kết quả đơn giản nhưng có sức nặng: khi gộp kết luận từ mức mệnh đề lên mức hàm, **cảnh báo nhầm bị khuếch đại** theo công thức

$$FA_{unit} = 1 - (1 - f)^k$$

với $f$ là tỷ lệ cảnh báo nhầm mỗi mệnh đề và $k$ là số mệnh đề mỗi hàm. Từ đó suy ra **"nửa-đời cảnh báo nhầm"** $k^\star$ (số mệnh đề khiến một nửa số hàm sạch bị báo nhầm) và **ngân sách cảnh báo** cho mỗi mệnh đề mà bất kỳ bộ kiểm tra nào cũng có thể được đo theo.

## Bằng chứng trong bài

- Định lý grain (`method.tex`) có chứng minh đầy đủ ở phụ lục, dùng positive association và bất đẳng thức Jensen.
- **Định luật được kiểm chứng, không được khớp theo dữ liệu**: dự đoán $1-(1-f)^{\bar k}$ không thấp hơn giá trị đo được ở mọi phương pháp (so sánh ước lượng điểm; trên HumanEval+ khoảng tin cậy 95% của số đo chứa giá trị dự đoán ở 4 trên 5 phương pháp), và đúng ở **cả 24/24 ô** khi gom lại thành các nhóm giả có $k \in \{2,3,4,5\}$.
- Phần (b) của định lý dự đoán **recall mức hàm** từ các tỷ lệ mức mệnh đề, sai lệch **không quá 0,032** cho cả sáu phương pháp, **không có tham số tự do nào**.
- Ví dụ cụ thể: một LLM judge ($f \approx 0{,}23$, $k^\star \approx 3$) đã vượt quá nửa-đời ở một hàm khoảng 5 mệnh đề, còn SpecMirror ($f = 0{,}045$, $k^\star \approx 15$) thì chưa.

## Vì sao có giá trị

- Giải thích được một hiện tượng nghịch lý mà bài quan sát: các judge thắng ở mức mệnh đề nhưng **thua ở mức hàm**, là mức mà người review thực sự hành động.
- Cho ra một **quy tắc thiết kế có thể chuyển giao**: với bộ kiểm định chọn lọc, hãy tối ưu *precision mỗi mệnh đề* thay vì recall. Quy tắc này áp dụng được cho các công cụ khác, không chỉ SpecMirror.
- Một dự đoán định lượng khớp dữ liệu mà không cần chỉnh tham số là dấu hiệu rõ của lý thuyết tốt.
