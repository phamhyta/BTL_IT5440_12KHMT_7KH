# Hướng dẫn gán nhãn mệnh đề (việc R10)

Mục đích: kiểm tra nhãn mệnh đề của đợt một, vốn do hai lượt có AI hỗ trợ gán (κ = 0,94 giữa hai lượt). Hai người gán **độc lập** cùng một mẫu; nhóm báo cáo κ người–người và người–AI.

## Người gán và phiếu

- Người A: Lê Duy Cương. Người B: Bùi Thị Hoàng Lan.
- Tạo phiếu (một lần, đã chạy với seed 0):

```bash
cd Code && uv run python -m specmirror.harness.human_labels sample
```

- Phiếu nằm ở `Code/data/labels/human/sheet_A.csv` và `sheet_B.csv`. Thư mục này không đưa lên git vì chứa mệnh đề do mô hình tái dựng, thuộc dữ liệu chưa phát hành. Gửi phiếu cho người gán qua kênh nội bộ.
- Mẫu: 120 mệnh đề của 27 hàm có lỗi tiêm, cân bằng theo nhãn AI (63 vi phạm, 57 đúng). Phiếu **không** có nhãn AI và không có tên đơn vị; hai phiếu xếp thứ tự khác nhau.

## Cách gán

Mỗi dòng có đoạn mã (đã có lỗi) và một mệnh đề. Ghi vào cột `label`:

- `holds`: mã thỏa mệnh đề với **mọi** đầu vào hợp lệ mà mệnh đề nói tới.
- `violated`: có ít nhất một đầu vào hợp lệ mà mã làm sai điều mệnh đề nói. Ghi đầu vào đó vào cột `note`.
- `unclear`: mệnh đề mơ hồ đến mức không quyết được. Ghi lý do vào `note`. Các mục này bị loại khỏi κ và được đếm riêng.

Quy tắc:

1. Được chạy mã để thử đầu vào. Không dùng AI để gán.
2. Không bàn với người kia cho tới khi cả hai nộp phiếu.
3. Đánh giá mệnh đề như nó được viết, không theo ý đồ của bài toán gốc.

## Tính kết quả

Khi có đủ hai phiếu:

```bash
cd Code && uv run python -m specmirror.harness.human_labels kappa
```

Lệnh in κ A–B, A–AI, B–AI kèm khoảng tin cậy 95% (bootstrap) và ghi `agreement.json`. Các mục bất đồng giữa hai người được bàn lại sau khi đã tính κ, và kết quả bàn lại báo cáo riêng, không thay số κ.
