# Tái lập kết quả

Cài trước theo [INSTALL.md](INSTALL.md). Mọi lệnh chạy từ `Code/`. Có ba mức, từ nhanh đến đầy đủ.

## Mức 1. Ví dụ nhỏ (không cần khóa, không cần log, dưới một phút)

```bash
uv run python -m specmirror.harness.run_rq1 --thin
```

Chạy SpecMirror và B1 trên vài hàm mẫu bằng mô hình giả lập. Hai lệnh sau đo trực tiếp trên benchmark đi kèm:

```bash
uv run python -m specmirror.harness.verify_claims --only C17
```

```bash
uv run python -m specmirror.benchmark.shape_check
```

Lệnh đầu tái tạo kết quả *truy vấn tĩnh ngang kênh cấu trúc*. Lệnh sau báo `FAIL`: đó là hạn chế đã biết của benchmark, không phải lỗi cài đặt.

## Mức 2. Replay: tính lại số liệu từ log (không gọi mô hình, khoảng một phút)

Cần log từng trường hợp (`data/runs/*.jsonl`) và nhãn (`data/labels/*.jsonl`). **Vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy.** Mã băm để đối chiếu ở [`Evidence/SHA256SUMS`](../Evidence/SHA256SUMS). Khi có log, chép vào `Code/data/` rồi chạy:

```bash
uv run python -m specmirror.harness.verify_claims --hashes
```

Lệnh này kiểm mã băm, đếm lại 22 nhóm số chính thẳng từ log (không dùng script sinh bảng) và so với số trong bài. Muốn tái tạo một kết quả, ví dụ định luật hạt:

```bash
uv run python -m specmirror.harness.verify_claims --only C01 C02
```

Dựng lại mọi bảng và so với `Paper/tables/` (không sửa bảng của bài):

```bash
uv run python -m specmirror.harness.emit_all --check
```

Chạy lại bằng máy các đầu vào mà ghi chú của nhãn "violated" nêu, trên mã lỗi và lời giải chuẩn (nhóm số C23, không gọi mô hình):

```bash
uv run python -m specmirror.harness.verify_witnesses
```

Kết quả ngày 23/12/2026, tại commit `15a6c91`, trên máy có đủ log và nhãn: mã băm không đổi; 22/22 nhóm số khớp; 23 script chạy, mọi bảng dựng lại được đều khớp; 2 script bị bỏ qua vì log `runs_vote` (luật biểu quyết cũ) không còn. Lệnh ghi rõ số script bị bỏ qua và không tính chúng là đã kiểm. Chạy lại nhân chứng: 159/159 đầu vào ghi sẵn cho lại đúng kết quả đã ghi; luật hẹp, 79/87 nhãn "violated" xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy; luật rộng, 97/112, 0 và 15. Phép kiểm này chỉ xét phần chạy, không xét việc chỗ lệch có thuộc mệnh đề hay không.

Nếu chỉ có gói log và nhãn (`data/runs/` và `data/labels/`), `emit_all --check` chạy 22 script và bỏ qua 3. Ngoài hai script cần `runs_vote`, script `emit_generator_judge_matrix` cần `data/corpus/llm_generated/` (lời giải do ba mô hình sinh); thư mục này không nằm trong repo và không nằm trong gói. `verify_claims --hashes` vẫn tính lại đủ 22 nhóm số.

## Mức 3. Live: chạy lại toàn bộ (cần khóa API)

```bash
uv sync --extra dev --extra cpg --extra corpus --extra llm
```

```bash
uv run python -m specmirror.harness.run_rq1_full
```

Các lệnh `run_*` khác và bảng tương ứng có trong [README.md, mục 5](README.md). Muốn thử chi phí trước, dùng tham số `--limit`.

### Cấu hình đã dùng

| Thành phần | Giá trị |
|---|---|
| Nhà cung cấp | OpenRouter, qua litellm |
| Tái dựng và judge B1–B4 | `deepseek/deepseek-chat` (DeepSeek-V3), nhiệt độ 0 |
| Mô hình tái dựng thứ hai | `openai/gpt-4o-mini`, nhiệt độ 0 |
| Sinh lại (K = 3) | `meta-llama/llama-3.1-8b-instruct`, `qwen/qwen-2.5-7b-instruct`, `mistralai/ministral-8b-2512` |
| Seed | RQ1: 0, thêm 5 lần ở nhiệt độ 0,2 (seed 1–5); RQ3: 5 seed; benchmark: 0 |
| Prompt | trong mã: `reconstruction/lift.py`, `experts/regeneration.py`, `baselines/*.py` |
| Giới hạn đầu ra | 4.096 token |

Cấu hình đầy đủ ở [`configs/models.yaml`](configs/models.yaml).

### Số lần gọi và chi phí

Đợt một **không ghi** số lần gọi, số token và chi phí vào log, nên nhóm không có số chính xác. Cache câu trả lời của đợt một có 54.826 lần gọi; ước từ độ dài văn bản và giá ngày 19/12/2026, đợt một tốn khoảng 6 USD (3–10 USD nếu tính cả sai số). Đợt hai ước tính 100–150 nghìn lần gọi, 35–95 USD ([kế hoạch, mục 7.4](../docs/ke-hoach-hoan-thien-theo-danh-gia.md)).

### Vì sao số chạy lại có thể khác

Định danh mô hình trên OpenRouter không gắn với một phiên bản cố định, và cùng seed không bảo đảm cùng đầu ra. Cache câu trả lời của đợt một không có trong repo. Chạy Live vì vậy kiểm tra *kết luận*; chỉ Replay tái lập đúng *con số*.

## Dữ liệu

| Dữ liệu | Ở đâu |
|---|---|
| SpecDrift-Bench 0.1, dùng cho mọi số của RQ3 trong bài | [`data/benchmark/v0.1/`](data/benchmark/v0.1/) |
| SpecDrift-Bench 0.2, cho đợt hai | [`data/benchmark/`](data/benchmark/) |
| HumanEval+, MBPP+ | `evalplus` tự tải |
| Bốn kho mã thật | URL và commit ở [README.md, mục 1](README.md) |
