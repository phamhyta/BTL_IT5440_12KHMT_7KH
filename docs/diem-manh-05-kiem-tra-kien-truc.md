# Điểm mạnh 5: Kiểm tra kiến trúc chính xác tuyệt đối trên kho mã thật

## Điểm mạnh

Với các tính chất **phi cục bộ** như "không có đường nào từ handler tới database mà bỏ qua tầng repository", SpecMirror dùng một **bất biến đồ thị** (duyệt khả năng tới được trên đồ thị gọi/import) thay vì để LLM đọc mã. Kết quả: chính xác tuyệt đối, trong khi LLM judge suy luận từng bước suy giảm rõ khi mã lớn dần.

## Bằng chứng trong bài

- Trên kiến trúc tổng hợp, judge "steelman" (mô hình hiện đại, suy luận từng bước) hòa ở trường hợp một chuỗi đơn, nhưng **giảm xuống 0,67 balanced accuracy ở 120 hàm**, còn expert kiến trúc **luôn chính xác**.
- Trên **ba kho mã nguồn mở thật** có hợp đồng tầng do chính tác giả khai báo (import-linter, cosmicpython, wemake-python-styleguide), với đồ thị import thật cộng/trừ một cạnh tiêm vào: phép duyệt **vẫn chính xác tuyệt đối**, judge chỉ đạt **0,58–0,72**.
- Độ trung thực của đồ thị được đo riêng trên 317 file, 5.340 điểm gọi: **recall 0,993**, precision 0,764 (0,981 nếu tính cả dynamic dispatch).
- Commit của các kho được ghi cố định, nên người khác có thể chạy lại đúng phiên bản đã dùng.

## Vì sao có giá trị

- Đây là kết quả **mạnh nhất và vô điều kiện nhất** của bài: không phụ thuộc vào bước tái dựng hay vào docstring.
- Kiểm chứng trên **kho mã thật**, không chỉ dữ liệu tổng hợp, nên có giá trị thực tiễn cao.
- Minh họa rõ ràng lập luận trung tâm của bài: bài toán khả năng tới được toàn cục là việc của thuật toán đồ thị, không phải việc của mô hình ngôn ngữ đọc văn bản. Đây cũng là chỗ kết nối đẹp với nội dung phân tích chương trình của môn học.
