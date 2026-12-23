# Tìm hiểu mở rộng

## Cách làm

1. Từ bộ từ khóa ở bước 1, tạo truy vấn cho arXiv, Google Scholar, ACM DL, IEEE Xplore.
2. Với mỗi tài liệu ứng viên: đọc tóm tắt, ghi một dòng "liên quan thế nào tới khoảng trống của P1–P3".
3. Chỉ đưa vào danh mục tham khảo khi đã kiểm tra tên bài, tác giả, nơi công bố và năm (đối chiếu Crossref/arXiv).

## Truy vấn đã dùng (ví dụ)

| Xuất phát từ | Truy vấn |
|---|---|
| P1 | "LLM code generation" AND (backdoor OR "scope creep" OR "intent deviation") |
| P1 | "code hallucination" taxonomy |
| P2 | "specification generation" LLM verification ACSL OR JML OR Dafny |
| P3 | "specification inference" OR "specification lifting" LLM code |
| P3 | "LLM as a judge" code correctness reliability |
| Chung | "differential testing" independent implementations LLM |
| Chung | "selective prediction" OR abstention risk coverage |

## Bản đồ tài liệu liên quan

Sáu nhóm hướng nghiên cứu (chi tiết ở Chương 2 báo cáo và mục Related Work của bài báo):

| Nhóm | Tài liệu tiêu biểu (khóa BibTeX) | Điều rút ra |
|---|---|---|
| Mã do LLM sinh | `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2026beyond`, `schuster2021autocomplete`, `aghakhani2024trojanpuzzle`, `yan2024codebreaker` | Benchmark chỉ đo đúng chức năng; mã có thể sai khó thấy hoặc bị cài backdoor tàng hình |
| Kiểm tra tính phù hợp bằng LLM | `crupi2025effectiveness`, `jin2026overcorrection`, `jin2025verify`, `su2026adrviolation`, `lopezgil2026compliance`, `moon2026cover`, `zhao2026biasloop` | LLM judge thiếu tin cậy, hay cảnh báo nhầm, đổi phán quyết theo bề ngoài của mã, vẫn cần chân lý thực thi được |
| Suy diễn đặc tả | `ernst2007daikon`, `granberry2025seeking`, `tian2025specine` | Đặc tả suy ra từ mã phục vụ sinh mã hơn là kiểm định (cùng chiều với P3). Gần nhất là `erata2026fidelity` (Fidelity Probes): kiểm một đặc tả có sẵn so với mã bằng câu hỏi rút từ mã, LLM trả lời chỉ dựa trên đặc tả; cần đặc tả viết sẵn và coi mã là đúng |
| Đồng thuận đa mẫu, differential testing | `wang2023selfconsistency`, `chen2023codet`, `mckeeman1998differential`, `li2023nuances` | Các cài đặt độc lập có thể làm "oracle" khi không có đặc tả |
| Mixture of experts | `jacobs1991mixtures`, `shazeer2017outrageously`, `wang2024moa`, `yamaguchi2014cpg` | Định tuyến đầu vào tới bộ kiểm tra chuyên biệt; phân tích tĩnh có bảo đảm một chiều |
| Phát triển hướng đặc tả | `piskala2026contract`, `zietsman2026qualitygate` | Quy trình sinh–rồi–duyệt đồng nhất là tự kiểm tra chính mình |

## Kết luận

Chưa có công trình nào vừa (i) không cần đặc tả hay lời nhắc gốc, (ii) chỉ tin vào bằng chứng mà mô hình sinh mã không làm sai lệch được, và (iii) phát hiện được hành vi không được yêu cầu như backdoor. Đây là đầu vào cho bước brainstorm.

## Kiểm tra độ phủ của danh mục tài liệu

Danh mục tài liệu ban đầu được dựng bằng cách lần theo trích dẫn từ ba bài được giao và tìm có chủ đích, không theo quy trình tổng quan hệ thống. Để kiểm tra độ phủ, nhóm chạy lại 8 truy vấn (mỗi mảng một truy vấn) trên OpenAlex, nguồn đánh chỉ mục cả arXiv, ACM DL và IEEE Xplore, tìm trong tiêu đề và tóm tắt từ năm 2020 (Q8 tìm mọi năm). API arXiv lỗi khi tìm và Scopus cần tài khoản trường nên không tra trực tiếp. Với mỗi truy vấn, nhóm lọc 25 kết quả đầu theo tiêu đề.

| | Truy vấn | Số kết quả | Liên quan (trong 25) | Đã trích | Thêm mới |
|---|---|---|---|---|---|
| Q1 | ("LLM-generated code" OR "AI-generated code") AND (audit OR conformance OR "code review" OR intent) | 215 | 9 | 1 | 1 |
| Q2 | "LLM-as-a-judge" AND code | 523 | 10 | 1 | 2 |
| Q3 | ("specification inference" OR postcondition OR "specification generation") AND ("large language model" OR LLM) | 200 | 12 | 0 | 2 |
| Q4 | ("differential testing" OR "N-version") AND ("large language model" OR LLM) | 131 | 4 | 0 | 1 |
| Q5 | backdoor AND ("code generation" OR "code model" OR "code LLM") | 70 | 3 | 0 | 0 |
| Q6 | "architecture conformance" OR "reflexion model" OR "architectural violation" | 255 | 5 | 0 | 1 |
| Q7 | ("selective prediction" OR abstention) AND ("risk-coverage" OR "risk coverage") | 148 | 3 | 0 | 0 |
| Q8 | ("N-version" OR "design diversity") AND ("correlated failures" OR "coincident failures"), mọi năm | 15 | 6 | 0 | 0 |
| | **Tổng** (190 tiêu đề đã lọc) | **1.557** | **52** | **2** | **7** |

Thêm 9 tài liệu nữa bằng tìm ngược từ các bài N-version kinh điển và từ góp ý của bản đánh giá: Avižienis 1985, Knight và Leveson 1986, Eckhardt và Lee 1985, SpecMind, Panickssery 2024, Who Judges Matters, CodeScan (tên thật: *Detecting Data Poisoning in Code Generation LLMs via Black-Box, Vulnerability-Oriented Scanning*, CCS 2026), CodeQL, Semgrep. Không thêm bản thảo chỉ đăng trên Zenodo hoặc SSRN mà không có bình duyệt hay bản arXiv. Bảng tương ứng trong báo cáo: mục "Literature Search", chương 2.
