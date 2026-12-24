# Kế hoạch bản cuối theo góp ý của thầy trên bản nộp 20/12

**Lập:** tối 23/12/2026. **Căn cứ:** góp ý của thầy trên bản nộp ngày 20/12/2026 (commit `c9059de`, tag `IT5440-R3-20261220`). **Hạn bản cuối:** 23h00 thứ Năm 24/12/2026. **Bảo vệ:** dự kiến sáng thứ Bảy 26/12/2026.

File này thay cho mục 9.4 của [kế hoạch trước](ke-hoach-hoan-thien-theo-danh-gia.md). "Việc 1" đến "việc 10" và số mục được gọi đúng theo file góp ý của thầy.

## 0. Tình trạng lúc 21h45 ngày 23/12

Các phần ghi "Xong" đã được commit và push lên nhánh `main` tối 23/12 và ngày 24/12. Bản cuối mang tag `IT5440-FINAL-20261224`, đặt tối 24/12 sau lần kiểm cuối ở mục 12.

| Việc | Tình trạng | Còn lại |
|---|---|---|
| 1. Bảng báo nhầm ở hai định dạng | Xong | |
| 2. Điều kiện định dạng ở mọi câu kết luận | Xong. Tối 23/12 rà thêm theo danh sách tự kiểm: chú thích Bảng 4, đoạn MBPP+, mục hạn chế của bài và báo cáo | |
| 3. Log và nhãn | Gói zip và hướng dẫn một trang đã có ngoài repo; đóng lại và thử trên bản clone mới tại `15a6c91`: mã băm không đổi, 22 nhóm số, 0 chỗ lệch; `emit_all --check` chạy 22 script, bỏ qua 3 (lý do ở `Code/REPRODUCE.md`) | Đóng lại lần cuối sau khi đặt tag. Nhóm trưởng gửi thầy cùng thư nộp bài |
| 4. Test trên Linux | Xong: 349 đạt, 1 bỏ qua, 0 hỏng, trên bản clone mới tại `15a6c91`; chạy lại ngày 24/12 tại `1ef6f63`, kết quả như cũ | Windows chưa chạy |
| 5. `emit_all --check` | Xong | |
| 6. `CONTRIBUTIONS.md` | Đầu việc và file chính của từng người đã ghi; cả bảy người đã xác nhận (nhóm trưởng ghi nhận 23/12) | Phần AI viết và cách kiểm mới ghi chung ở `AI_USAGE.md`, chưa ghi riêng từng người |
| 7. Tài liệu về judge nhạy với bề ngoài | Đã trích | Một thành viên xác nhận đã đọc toàn văn bài của Moon |
| 8. PDF trong repo công khai | Xong | |
| 9. Đề xuất nghiên cứu | Xong | Thống nhất với thầy khi có dịp |
| 10. Hạn và tag | Hạn đã sửa. Tag `IT5440-FINAL-20261224` đặt tối 24/12 sau lần kiểm cuối | Nhóm trưởng gửi mã commit và hỏi thầy về tên tag ngay trong thư nộp bài |
| Giải trình | Mục 5 của `REVIEW_RESPONSE.md`; file góp ý đã vào `Reference/` | |
| Mục 6: mười chỗ câu chữ và số liệu | Xong cả mười | |
| Mục 7: bài báo | Tóm tắt 248 từ; đoạn riêng có bảng; bài 12 trang, phụ lục 19 trang (thêm một trang sau khi ghi kết quả F6) | |
| Mục 8: chạy lại nhân chứng (F6) | Đã chạy bằng máy tối 23/12 (script `verify_witnesses`, nhóm số C23): 159/159 nhân chứng ghi sẵn cho lại đúng kết quả. Luật hẹp: 79/87 nhãn "violated" xác nhận được, 0 không xác nhận, 8 không chạy được bằng máy. Luật rộng: 97/112, 0 và 15. Kết quả đã ghi cạnh Bảng 3, ở phụ lục S5.1, báo cáo 5.2.2, Evidence và bảng giải trình. Đạt đã đọc lại kết quả (nhóm trưởng báo ngày 23/12) | 8 và 15 nhãn máy không chạy được vẫn cần người đọc; chưa có người gán nhãn độc lập |
| Mục 8: nhật ký | Xong tới mục 164 | |
| Mục 8: ai đã kiểm phần nào; đếm tay | Xong. Bảng trong `AI_USAGE.md` đã ghi đủ người kiểm, theo lời nhóm trưởng báo ngày 23 và 24/12: mỗi người kiểm phần của mình (số liệu, bảng, mã và test, mệnh đề) và đọc lại phần của mình trong đợt sửa 23–24/12, kể cả slide và ghi chú thuyết trình. Bảng 5: nhóm trưởng kiểm bảng tính (công thức, đối chiếu lại một số trường hợp) rồi đếm lại, ra đúng bốn số của bài | |
| Mục 8: chuẩn bị trả lời | Bản nháp ở [chuan-bi-bao-ve.md](chuan-bi-bao-ve.md). Lời nói từng slide và tên người nói ở [ghi-chu-thuyet-trinh.md](../Presentation/ghi-chu-thuyet-trinh.md). Các bạn trình bày đã đọc slide và ghi chú phần mình (nhóm trưởng báo ngày 24/12) | Tập và bấm giờ |
| Mục 9: sau học phần | Đã ghi vào `Research/blueprint.md` | |

## 1. Tóm tắt

- Thầy ghi nhận phần mệnh đề xác suất đã đạt, và đề nghị giữ nguyên bảng Evidence, phần hạn chế và cách ghi việc hoãn.
- **Điểm phải sửa trước hết** là câu kết luận về tỷ lệ báo nhầm mức hàm. Bài đang viết rằng LLM judge (dùng một mô hình ngôn ngữ để chấm mã) thất bại khi gộp phán quyết lên mức hàm. Con số 39–66% chỉ đo được khi mã giữ định dạng gốc. Khi in lại mọi hàm theo cùng một cách trình bày, judge mạnh nhất (B3) chỉ báo nhầm 3 trên 41 hàm đúng, ít hơn SpecMirror (4 trên 41).
- Mọi việc bắt buộc đều dùng log sẵn có: không gọi mô hình, không tốn phí API.
- Khối lượng: 10 việc bắt buộc, 10 chỗ câu chữ, 3 yêu cầu với bài báo, 4 việc nên làm trước buổi bảo vệ. Ước tính 8–10 giờ làm việc, nên cần bắt đầu ngay tối 23/12.

## 2. Đã đối chiếu khi lập kế hoạch

Các nhận xét dưới đây đã được kiểm lại trên repo và trên log của nhóm (log không nằm trong repo công khai).

| Nhận xét của thầy | Kết quả đối chiếu |
|---|---|
| Việc 1: số báo nhầm sau khi in lại mã | Khớp với log. Xem bảng bên dưới. |
| Mục 3: Bảng 5 dùng 4,9 mệnh đề mỗi hàm | Đúng. Tập đo của Bảng 5 có 292 hàm; 172 hàm đúng trong đó có trung bình 5,26 mệnh đề. Ngân sách tính lại khoảng 0,020, cấu hình tốt nhất vượt khoảng 6,3 lần. Trong log, 20 cặp (hàm, mã mệnh đề) ở mỗi cấu hình DeepSeek-V3 và 45 cặp ở mỗi cấu hình GPT-4o-mini xuất hiện hai lần, vài cặp có phán quyết khác nhau. Cần xem đó là dòng lặp hay hai mệnh đề trùng mã trước khi tính lại. |
| Mục 3: phản ví dụ ở S2.5 | Đúng: (0,6; 0,6; 0) cho 0,360, cao hơn 0,352. |
| Việc 4: test hỏng trên Linux | Đúng: `Code/tests/test_store_guards.py` dòng 20 ghi `"paper"`. Quét 72 link trong các file `.md` và 108 tham chiếu trong LaTeX không thấy chỗ sai chữ hoa nào khác. |
| Việc 5: `emit_all --check` báo "ok" cho script bị bỏ qua | Đúng. Hàm `inputs()` chỉ nhận ra đường dẫn log khai báo ở đầu file, nên bỏ sót ba script lấy đường dẫn từ mô-đun khác hoặc khai báo bên trong hàm. |
| Mục 3: slide | Số slide thầy ghi là số trang của file PDF: 4, 9, 10, 13, 15, 18. |
| Mục 4: tóm tắt dài | Đúng: 338 từ. |
| Mục 5: nhật ký dừng ở mục 139 | Đúng. Mục 140–142 từng có, đã bị gỡ trong một commit ngày 19/12. |
| Việc 8: 23 PDF | Đã tra giấy phép trên arXiv ngày 20/12: 10 bài CC BY 4.0, 13 bài theo giấy phép mặc định của arXiv, không cho phân phối lại. Danh sách ở mục 5. |
| Việc 10: hạn và tên tag | Kế hoạch trước ghi 23/12 và `IT5440-FINAL-20261223` ở mục 9. |
| Chỗ thầy chưa nêu nhưng cùng lỗi | Dòng C18 của Evidence và `Code/results/README.md` cũng ghi 44–57% như slide 10. |

**Số hàm đúng bị báo nhầm, đếm sơ bộ từ log** (sẽ đếm lại bằng script chính thức ở việc 1):

| Phương pháp | Mã gốc, 69 hàm | In lại, cùng 69 hàm | In lại, 168 hàm |
|---|---|---|---|
| SpecMirror | 7/41 (17,1%) | 4/41 (9,8%) | 13/97 (13,4%) |
| B1 | 27/41 (65,9%) | 13/41 (31,7%) | 33/97 (34,0%) |
| B2 | 25/41 (61,0%) | 12/41 (29,3%) | 30/97 (30,9%) |
| B3 | 16/41 (39,0%) | 3/41 (7,3%) | 8/97 (8,2%) |
| B4 | 22/41 (53,7%) | 13/41 (31,7%) | 29/97 (29,9%) |
| Báo nhầm mỗi mệnh đề: SpecMirror; các judge | 4,5%; 15,3–22,8% | 3,3%; 4,6–15,2% | 4,1%; 4,6–15,3% |
| Số mệnh đề mỗi hàm đúng | 4,93 | 3,68 | 4,26 |

Hai điều cần nhớ khi viết lại câu chữ:

- Số lỗi tìm được trên 69 hàm không đổi khi in lại mã (25, 27, 27, 27, 26 trên 28). Thay đổi nằm hết ở số hàm đúng bị báo nhầm.
- Sau khi in lại, B1, B2 và B4 vẫn báo nhầm khoảng 30% số hàm đúng. Chỉ B3 xuống thấp hơn SpecMirror. Câu mới phải nói đúng cả hai nửa này.

## 3. Việc cần người trong nhóm làm

Những việc dưới đây không ai làm thay được, và có việc phải làm ngay tối 23/12.

| Việc | Ai | Hạn |
|---|---|---|
| Nhắn thầy xin xác nhận tên tag bản cuối (đề xuất `IT5440-FINAL-20261224`) | Nhóm trưởng | Tối 23/12 |
| Xác nhận bốn điểm ở mục 4 | Nhóm trưởng | Tối 23/12 |
| Ghi phần của mình vào `CONTRIBUTIONS.md` (việc 6) | Cả bảy người | 12h00 ngày 24/12 |
| Gửi riêng cho thầy gói log và nhãn (việc 3) | Nhóm trưởng | Sáng 24/12 |
| Chạy test trên Linux (việc 4): bật Docker trên một máy, hoặc dùng máy Linux của một thành viên | Dũng hoặc nhóm trưởng | 15h00 ngày 24/12 |
| Đếm tay một bảng nhỏ từ log và ghi kết quả (mục 8) | Một thành viên không viết script | 15h00 ngày 24/12 |
| Đọc toàn văn bài của Moon và cộng sự (việc 7) | Lan | Trong ngày 24/12 |
| Đọc lại bài báo và slide sau khi sửa | Cả nhóm | 17h00–19h00 ngày 24/12 |
| Tập trình bày và trả lời năm câu hỏi ở mục 8 | Cả nhóm | Trước 26/12 |

Tình trạng tối 23/12: cả bảy người đã xác nhận `CONTRIBUTIONS.md`, và test trên Linux đã chạy. Nhóm trưởng quyết định hỏi thầy về tên tag và gửi gói log và nhãn trong cùng thư nộp bài ngày 24/12. Về việc đếm tay: theo yêu cầu của nhóm trưởng, trợ lý AI đã tạo một bảng tính có sẵn công thức; nhóm trưởng đã kiểm công thức và đối chiếu lại một số trường hợp, thấy đều đúng. Bảng tính do AI tạo, nên kết quả được ghi là kiểm lại bảng tính, không ghi là đếm tay. Nhóm trưởng cũng báo mỗi thành viên đã đọc lại phần của mình trong đợt sửa 23–24/12.

Tình trạng tối 24/12: nhóm trưởng báo đã đếm lại Bảng 5, ra đúng bốn số của bài, nên việc này nay được ghi là đã đếm lại. Nhóm trưởng cũng báo mỗi người đã kiểm phần của mình (số liệu, bảng, mã và test, mệnh đề), và nhóm trưởng cùng các bạn trình bày đã đọc lại slide và ghi chú thuyết trình. Các phép kiểm bằng máy chạy lại trên macOS tại `7436857` đều đạt. Chưa đặt tag.

## 4. Điểm khác với quyết định trước của nhóm

Góp ý của thầy đi ngược bốn lựa chọn nhóm đã chốt trước đó. Kế hoạch này làm theo góp ý; nhóm trưởng cần xác nhận trước khi làm.

1. **Gỡ 13 PDF khỏi repo** (việc 8). Trước đây nhóm quyết giữ cả 23 file.
2. **Thêm nơi công bố dự kiến và mốc thời gian** vào đề xuất nghiên cứu (việc 9). Trước đây nhóm đã bỏ phần này. Bản mới vẫn không ghi tên thành viên và vẫn ghi hiện chưa có ai đăng ký tiếp tục.
3. **Khôi phục nhật ký mục 140–142** và viết tiếp cho giai đoạn 15–24/12 (mục 8). Ba mục này đã bị gỡ ngày 19/12.
4. **`CONTRIBUTIONS.md` ghi việc thực tế của từng người** (việc 6). Trước đây file chỉ chép bảng phân công.

## 5. Việc bắt buộc (mục 2 của góp ý)

Phần soạn thảo và sửa mã do trợ lý AI thực hiện dưới sự điều phối của nhóm trưởng, như đã ghi trong [AI_USAGE.md](../AI_USAGE.md). Cột "Đề xuất người kiểm" là thành viên đọc và kiểm lại phần đó theo bảng phân công; nhóm trưởng có thể đổi.

| Việc | Làm gì | Xong khi | Đề xuất người kiểm | Ước lượng |
|---|---|---|---|---|
| 1. Bảng báo nhầm ở hai định dạng | Viết script sinh bảng từ `runs/rq1_full` và `runs/rq1_full_humaneval_plus_reparsed` cho cả năm phương pháp, trên 69 và 168 hàm: tỷ lệ mức mệnh đề, số mệnh đề mỗi hàm, tỷ lệ mức hàm, khoảng tin cậy 95%. Đặt bảng vào mục 5.2 của bài chính, cạnh số trên mã gốc. Bản đầy đủ, có thêm điều kiện bỏ docstring, đặt ở phụ lục S5.5. Bảng tương ứng vào chương 5 của báo cáo. Thêm một nhóm số mới vào `verify_claims` và một test. | `emit_all --check` và `verify_claims` chạy lại ra đúng số trong bảng; bài báo, báo cáo và Evidence cùng một số. | Đức | 1,5 giờ |
| 2. Nêu điều kiện định dạng ở mọi câu kết luận | Sửa tóm tắt, tổng kết RQ1, kết luận, README và slide theo bảng ở mục 6. Ghi rõ Bảng 5 đo trên mã sạch giữ định dạng gốc. Thêm dòng mới vào Evidence và ghi điều kiện vào C01, C03, C06, C11. | Tìm "39–66", "39--66", "0.39", "1.4–2.8" trong toàn repo: chỗ nào cũng kèm điều kiện mã gốc. | Đức, Hương | 2 giờ |
| 3. Gửi log và nhãn cho thầy | Đóng gói `Code/data/runs/` và `Code/data/labels/` (khoảng 12 MB) thành một file zip để ngoài repo, kèm hướng dẫn một trang: giải nén vào đâu, lệnh `verify_claims --hashes`, kết quả mong đợi. Thử trên một bản clone mới trước khi gửi. Nhóm trưởng gửi qua kênh riêng với thầy và mang một bản tới buổi bảo vệ. | Bản clone mới cộng gói zip chạy ra "0 differences" và mã SHA-256 khớp; thầy xác nhận đã nhận. | Hương | 30 phút |
| 4. Test trên Linux | Sửa `"paper"` thành `"Paper"`. Chạy toàn bộ test trên Linux từ bản clone mới. Ghi hệ điều hành, số test đạt và số bỏ qua vào `Code/INSTALL.md`; ghi luôn tình trạng trên Windows. Sửa mọi lỗi khác mà lần chạy này lộ ra. | Toàn bộ test đạt trên Linux từ bản clone mới; `INSTALL.md` có số liệu. | Dũng | 1 giờ |
| 5. `emit_all` không báo "ok" cho script bị bỏ qua | Cho `emit_all` coi dòng `SKIP:` do script in ra là bỏ qua, và cho `inputs()` nhận cả đường dẫn lấy từ mô-đun khác. Câu tổng kết chỉ đếm các bảng thật sự được dựng lại. Thêm test chạy trên bản sao không có log. Sửa câu "4 bảng sinh lại khớp từng byte" ở mục 7.2 của kế hoạch trước theo số đếm mới. | Trên bản sao không có log, ba script kia hiện "skip"; trên máy có log, kết quả vẫn như trước. | Dũng | 45 phút |
| 6. `CONTRIBUTIONS.md` ghi việc đã làm | Thêm cho mỗi người: việc thực tế, file hoặc commit chính, phần nào do AI viết và đã kiểm bằng cách nào. Thêm ghi chú và bảng đối chiếu: bản đăng ký trước đánh số RQ khác bài hiện tại. Trợ lý AI chỉ dựng khung bảng; nội dung do từng người tự ghi. | Cả bảy người đã ghi và xác nhận. | Cả nhóm | 20–30 phút mỗi người |
| 7. Tài liệu về judge nhạy với bề ngoài của mã | Đọc toàn văn Moon và cộng sự, "Don't Judge Code by Its Cover" (arXiv 2505.16222, Findings of EACL 2026); xem thêm "Bias in the Loop" (arXiv 2604.16790). Kiểm tên, tác giả, nơi công bố trước khi thêm vào `ref.bib`. Trích ở đoạn bàn về phép thử in lại mã (mục 5.2), ở phần nghiên cứu liên quan, trong `Reference/novelty-matrix.md` và bảng tra của `Reference/`. | Trích dẫn biên dịch được; có ghi chú đọc ngắn; ít nhất một thành viên đã đọc toàn văn. | Lan | 1 giờ |
| 8. PDF trong repo công khai | Gỡ khỏi repo 13 PDF không cho phân phối lại (vẫn giữ trên máy), thay bằng liên kết arXiv và DOI trong `Reference/README.md` và `Reference/related/README.md`. Giữ 10 PDF CC BY 4.0, ghi rõ giấy phép và nguồn. Sửa các link trong `docs/` đang trỏ tới PDF bị gỡ. | Repo không còn PDF nào thiếu quyền phân phối; không có link hỏng. | Lan | 30 phút |
| 9. Đề xuất nghiên cứu | Thêm vào `Research/blueprint.md` một đoạn ngắn: loại hội nghị hoặc tạp chí phù hợp, điều kiện cần có trước khi nộp, mốc cho từng bước. Ghi rõ là dự kiến và chờ thống nhất với thầy. | Đủ bảy ý của mục 2.7 trong thông báo. | Hương | 20 phút |
| 10. Hạn và tag | Sửa hạn thành 24/12 trong kế hoạch trước. Giữ nguyên tag `IT5440-R3-20261220`. Sau lần sửa cuối, đặt tag mới theo tên thầy xác nhận, gửi mã commit và các đường dẫn theo mẫu thông báo. | Tag mới có trên GitHub; thầy nhận được thông báo trước 23h00. | Hương | 15 phút |
| Giải trình | Thêm vào `REVIEW_RESPONSE.md` mục "Góp ý trên bản nộp 20/12", mỗi việc một dòng: đã làm gì, ở đâu, còn thiếu gì. Đưa file góp ý vào `Reference/` như hai bản đánh giá trước. | Mỗi việc và mỗi dòng của mục 3 góp ý có một dòng giải trình. | Hương | 30 phút |

**Ghi chú cho việc 1.** Khoảng tin cậy tính cùng cách với Bảng 4 (bootstrap theo hàm), để hai bảng so được với nhau. Nếu script chính thức cho số khác bảng sơ bộ ở mục 2, ghi số của script và giải thích chỗ lệch.

**Ghi chú cho việc 4.** Có ba cách chạy, chọn một: container Docker trên máy nhóm trưởng (cần bật Docker và cho phép tải ảnh Python); máy Linux của một thành viên; hoặc GitHub Actions trên `ubuntu-latest`. Cách nào cũng phải bắt đầu từ bản clone mới.

**Ghi chú cho việc 8.** PDF đã gỡ vẫn còn trong lịch sử git và trong bản gắn tag ngày 20/12. Thầy yêu cầu giữ nguyên bản đó, nên nhóm không viết lại lịch sử và ghi rõ điều này trong bảng giải trình.

- **Gỡ, thay bằng liên kết (13):** P2 `2610.30725`; `chen2021humaneval`, `austin2021mbpp`, `chen2023codet`, `erata2026fidelity`, `geifman2017selective`, `ferreira2025acceptance`, `jiang2024oracles`, `liu2023evalplus`, `pearce2022copilot`, `tian2025specine`, `tran2018spectral`, `schuster2021autocomplete`.
- **Giữ, CC BY 4.0 (10):** P1 `2605.30777`, P3 `2610.32053`; `he2023sven`, `jiang2024mixtral`, `jin2025verify`, `jin2026overcorrection`, `kim2025correlated`, `piskala2026contract`, `su2026adrviolation`, `zietsman2026qualitygate`.

## 6. Câu chữ và số liệu (mục 3 của góp ý)

Các câu tiếng Anh thầy gợi ý chỉ được dùng sau khi số đã xác nhận từ log. Phần xác nhận sơ bộ ở mục 2; phần chính thức là việc 1.

| # | Vị trí thầy nêu | File cần sửa | Sửa gì |
|---|---|---|---|
| 1 | Bài báo tr. 1, tóm tắt: "Aggregation is where judges fail…" | `Paper/tex/abstract.tex`; câu tương tự ở `bao-cao/chuong/tomtat.tex` | Viết theo câu gợi ý của thầy: 39–66% là trên mã giữ nguyên như được viết; khi in lại, judge mạnh nhất còn 3 trên 41, SpecMirror 4 trên 41. |
| 2 | Tóm tắt và tr. 7: "1.4–2.8× fewer false alarms" | `abstract.tex`, `exp_conformance_detection.tex` (hai chỗ), `supp_results.tex`; báo cáo `ch5_thucnghiem.tex` | Thêm "on code in its original layout". Nêu ngay trong bài chính số trên cả 81 hàm chung (1,3–2,8 lần). |
| 3 | Tr. 9, kết luận | `conclusion.tex`, câu tương tự ở `discussion.tex`; báo cáo `ch7_ketluan.tex` | Tách hai ý. Tính chất phi cục bộ: nên dùng kiểm tra chạy được, bằng chứng vững. Phán quyết được gộp: khuyên đo tỷ lệ báo nhầm mức mệnh đề ở một định dạng cố định rồi so với ngân sách. |
| 4 | Mục 5.4, Bảng 5 | `emit_judge_frontier.py` (đang dùng hằng số 4,9), `exp_the_judges_frontier.tex`, `tab_frontier.tex`, `verify_claims.py` (C11), Evidence C11, tóm tắt ("5.9-fold"), báo cáo chương 5, các file trong `docs/` còn ghi 5,9 lần | Tính số mệnh đề mỗi hàm từ chính tập đo của Bảng 5, rồi tính lại ngân sách và số lần vượt. Giữ 0,0213 cho tập 69 hàm của RQ1 (4,9 mệnh đề mỗi hàm) và nói rõ đây là hai tập khác nhau. Làm rõ các cặp xuất hiện hai lần trong log (xem mục 2). |
| 5 | Phụ lục tr. 4, S2.5 | `supp_proofs.tex`; test của các phản ví dụ | Giới hạn câu "inequality helps below one half…" ở hai ví dụ đang nêu. Thêm phản ví dụ (0,6; 0,6; 0). Thêm điều kiện đủ: với K = 3, nhận định đúng khi trung bình không quá 1/3; kiểm bằng chứng minh ngắn hoặc quét số, có test. |
| 6 | Phụ lục Bảng S12 | `emit_grain_dependence.py`, `tab_graindep.tex`, `supp_results.tex`; các câu "bounds" ở tóm tắt, giới thiệu, chú thích Hình 3, README, slide, Evidence C01, báo cáo | Thêm khoảng tin cậy cho cột đo được. Viết lại "bounds" thành so sánh số đo: ở cả 10 ô, số đo không vượt số dự đoán; trên HumanEval+, khoảng tin cậy của bốn trên năm phương pháp chứa giá trị dự đoán. |
| 7 | README, mục Kết quả chính | `README.md` | Thêm điều kiện mã giữ định dạng gốc và số sau khi in lại. |
| 8 | Slide 4, 9, 15; slide 13 | `Presentation/SpecMirror-HUST-VI.pptx`, xuất lại PDF | Slide 4, 9, 15: thêm một dòng về kết quả sau khi in lại. Slide 13: thêm tỷ lệ báo nhầm cạnh điểm F1. Giữ câu ngắn, dễ hiểu. |
| 9 | Slide 10 | Slide; Evidence C18; `Code/results/README.md` | Sửa 44–57% thành 39–57%, như bài báo và README. |
| 10 | Slide 18 | Slide | Sửa "Mọi kết luận đều tái lập được" thành: tái lập được khi có log và nhãn; hai thứ này chưa công khai, nhóm gửi riêng cho thầy. |

Sau khi sửa, thêm điều kiện mã gốc vào các file trong `docs/` còn nhắc 39–66% hoặc 1,4–2,8 lần (`tu-3-paper-den-specmirror.md`, `vong-lap.md`).

## 7. Bài báo tiếng Anh (mục 4 của góp ý)

- **Tóm tắt:** rút từ 338 từ còn 200–250 từ, theo năm ý thầy nêu: câu hỏi; định luật hạt và giả thiết; kết quả ở hai điều kiện định dạng; kết quả phi cục bộ; giới hạn chính. Tóm tắt của báo cáo sửa theo.
- **Kết quả in lại thành một đoạn riêng có bảng** ở mục 5.2, dùng bảng của việc 1. Ý chính: cùng một đoạn mã, chỉ đổi cách in, tỷ lệ báo nhầm mức hàm của B3 giảm từ 39% xuống khoảng 7%.
- **Bàn hai cách giải thích:** judge nhạy với định dạng, hoặc bước tái dựng sinh ra tập mệnh đề khác (số mệnh đề mỗi hàm giảm từ khoảng 5,0 còn 4,3). Log hiện có cho một phép so thăm dò: trong mỗi điều kiện, cả năm phương pháp chấm cùng một tập mệnh đề; SpecMirror không đọc cách trình bày nên mức giảm của nó (4,5% còn 3,3% mỗi mệnh đề) phản ánh việc tập mệnh đề đổi, còn B3 giảm nhiều hơn hẳn (15,3% còn 4,6%). Ghi rõ đây là một mẫu và chưa tách được hai nguyên nhân.
- **Định luật hạt là công cụ đo:** nó cho biết một judge phải đạt tỷ lệ mức mệnh đề bao nhiêu thì dùng được, ở bất kỳ định dạng nào. Sửa câu ở phần đóng góp và kết luận theo ý này.
- **Số trang:** giữ 10–12 trang (đang 11). Nếu bảng mới làm vượt 12 trang, chuyển bớt chi tiết của mục 5.2 sang phụ lục.
- Bài chưa gửi arXiv hay nơi nào khác; giữ nguyên như vậy cho tới khi thống nhất với thầy.

## 8. Việc nên làm trước buổi bảo vệ (mục 5 của góp ý)

| Việc | Làm gì | Ai | Khi nào |
|---|---|---|---|
| Chạy lại nhân chứng bằng máy (F6 của kế hoạch trước) | Với mỗi nhãn "violated", chạy đầu vào nhân chứng trên mã lỗi và trên lời giải chuẩn, báo tỷ lệ xác nhận được. Không cần người gán, không gọi mô hình. Ghi kết quả cạnh Bảng 3, thêm vào Evidence và `verify_claims`. | Đạt kiểm | Chiều 24/12 nếu kịp trước giờ chốt. Nếu không kịp thì làm trước 26/12 và mang kết quả tới buổi bảo vệ. |
| Nhật ký 15–24/12 | Khôi phục mục 140–142 từ lịch sử git. Viết tiếp các mục về: phân tích không đồng nhất, `verify_claims`, `shape_check`, rút bài báo còn 11 trang, đợt tự rà ngày 20/12, đợt sửa theo góp ý này. | Hương | Chiều 24/12 |
| `AI_USAGE.md` | Thêm phần "ai đã kiểm phần nào do AI viết". Một thành viên đếm tay một bảng nhỏ từ log bằng bảng tính, không dùng script của trợ lý. Đề xuất đếm số hàm đúng bị B3 và SpecMirror báo nhầm sau khi in lại (41 hàm). Ghi tên, ngày, kết quả; chỉ ghi sau khi đã làm thật. | Một thành viên | 15h00 ngày 24/12 |
| Chuẩn bị trả lời | Soạn `docs/chuan-bi-bao-ve.md`: câu trả lời ngắn và chỗ có bằng chứng cho năm câu hỏi dưới đây. Mỗi người tập trình bày bài toán chung và mở được file mình phụ trách. | Cả nhóm | Trước 26/12 |

Năm câu hỏi thầy gợi ý, và nơi lấy câu trả lời:

1. Khi in lại mã, tỷ lệ báo nhầm của từng judge là bao nhiêu và vì sao? Bảng của việc 1 và đoạn bàn hai cách giải thích ở mục 7.
2. Định luật hạt sai khi nào, và cận hợp khác gì? Mệnh đề 2, hai phản ví dụ và cận hợp ở phụ lục S2.
3. Truy vấn tĩnh ngang kênh cấu trúc, vậy sinh lại bằng ba mô hình còn đóng góp gì? Mục 5.5 và phần hạn chế của RQ3.
4. Nhãn mệnh đề do AI gán được kiểm tra đến đâu? Hai lượt gán có nhân chứng chạy được, tỷ lệ xác nhận bằng máy (F6), và việc chưa có người gán độc lập.
5. Nếu bỏ mọi kết quả trên mã gốc, bài còn lại những kết luận nào? Định luật hạt và ngân sách như công cụ đo; kết quả phi cục bộ; RQ2; RQ3 trong phạm vi hẹp; RQ4; và chính kết quả in lại mã.

## 9. Sau học phần (mục 6 của góp ý)

Không làm trước hạn 24/12, chỉ ghi nhận vào `Research/blueprint.md` và kế hoạch:

- Trước khi chạy đợt hai, thêm vào nhật ký thay đổi của bản đăng ký trước: tỷ lệ báo nhầm mức hàm là một chỉ số chính của RQ1, có điều kiện bác bỏ và điều kiện tương đương riêng. Phân tích trên log đợt một chỉ tính là thăm dò. Việc này có thể làm ngay nếu người phụ trách RQ1 chốt được ngưỡng.
- Chạy lô thử 50 đơn vị để biết chi phí thật, rồi RQ1 trên benchmark 0.2 với ít nhất 230 hàm ghép cặp và có lỗi tự nhiên.
- Thêm một điều kiện định dạng thứ hai, khác `ast.unparse`, để biết judge nhạy với riêng `ast.unparse` hay với việc đổi định dạng nói chung.
- SpecDrift-Bench 0.3: backdoor không theo khuôn "if so sánh hằng thì trả về hằng"; mã sạch có thêm câu lệnh bảo vệ và chú thích bình thường.
- Khớp mô hình Beta theo số mệnh đề trên log hiện có.

## 10. Thứ tự và lịch

| Khi nào | Việc |
|---|---|
| Tối 23/12 | Nhóm trưởng nhắn thầy về tên tag, báo sáu thành viên việc 6, xác nhận mục 4. Làm việc 4 và việc 5 (sửa mã, thêm test), việc 1 (bảng số), đóng gói log và nhãn cho việc 3. |
| Sáng 24/12, 8h00–12h00 | Gửi thầy gói log và nhãn. Sửa bài báo, phụ lục và báo cáo: việc 2, mục 6, mục 7; Bảng 5, S2.5, Bảng S12; việc 7. |
| Chiều 24/12, 13h00–17h00 | README, Evidence, slide; việc 8, 9, 10; nhật ký, `AI_USAGE.md`, gộp phần từng người vào `CONTRIBUTIONS.md`, bảng giải trình. Chạy test trên Linux. Chạy lại nhân chứng nếu kịp. |
| 17h00–19h00 | Cả nhóm đọc lại bài báo và slide; sửa lần cuối. **19h00: chốt nội dung, không sửa thêm.** |
| 19h00–20h30 | Dựng lại bốn PDF và slide. Chạy toàn bộ kiểm tra và danh sách ở mục 12. Commit, push, clone mới để kiểm lại. |
| 20h30–21h30 | Đặt tag, kiểm tra các đường dẫn, gửi thông báo cho thầy kèm mã commit. |
| 21h30–23h00 | Dự phòng. |

## 11. Nếu không kịp

Làm theo thứ tự ưu tiên dưới đây, và ghi rõ việc nào chưa xong trong `REVIEW_RESPONSE.md`.

1. Việc 1, việc 2 và mục 6: đây là điểm thầy yêu cầu sửa trước hết.
2. Việc 4 và việc 5: lỗi của công cụ, sửa nhanh.
3. Việc 3 và việc 10: gửi log và nhãn, đặt tag, gửi thông báo.
4. Việc 6, 8, 9, 7.
5. Mục 7 (rút tóm tắt, đoạn riêng) và mục 8.

Nếu thầy chưa trả lời về tên tag trước 20h30 ngày 24/12, dùng `IT5440-FINAL-20261224` và nêu rõ trong thông báo. Tối 24/12 nhóm dùng tên này; thư nộp bài nêu rõ và hỏi lại thầy.

## 12. Tự kiểm trước khi nộp (mục 7 của góp ý)

Kết quả kiểm tối 24/12, tại commit `1ef6f63`. Đây là lần kiểm cuối trước khi đặt tag; sau commit đó chỉ còn một commit tài liệu ghi lại chính kết quả này. Lần kiểm trước, tối 23/12, làm tại `15a6c91`.

- ☑ Bảng tỷ lệ báo nhầm ở hai định dạng có trong bài báo, báo cáo và Evidence, số trùng nhau. `verify_claims --hashes`: 22 nhóm số, 0 chỗ lệch. `emit_all --check`: 23 script chạy, mọi bảng khớp.
- ☑ Tìm "39–66", "39--66", "0.39", "1.4–2.8" trong toàn repo: chỗ nào cũng kèm điều kiện mã gốc. Các mục nhật ký cũ giữ nguyên chữ, có lưu ý ở đầu file. Ngày 24/12 rà thêm slide và ghi chú thuyết trình viết đêm 23/12: cũng kèm điều kiện.
- ☑ Toàn bộ test đạt trên Linux từ bản clone mới; số đạt và số bỏ qua đã ghi trong `INSTALL.md`. Clone mới từ GitHub tại `1ef6f63`: 349 đạt, 1 bỏ qua, 0 hỏng, giống lần chạy tại `15a6c91`. Từ `15a6c91`, thư mục `Code/` chỉ đổi hai file hướng dẫn.
- ☑ `emit_all --check` không báo "ok" cho script bị bỏ qua, thử trên bản sao không có log: 1 script chạy, 24 ghi là bỏ qua.
- ☐ Thầy đã nhận log và nhãn; mã SHA-256 khớp. Gói được đóng lại theo tag và gửi cùng thư nộp bài.
- ☑ `CONTRIBUTIONS.md` được cả bảy người xác nhận. Nhóm trưởng ghi nhận ngày 23/12.
- ☑ PDF bài báo, phụ lục, báo cáo và slide được dựng lại sau lần sửa cuối; bài báo trong 10–12 trang. Bài, phụ lục và báo cáo dựng lại tối 23/12 sau phần F6 (12, 19 và 107 trang); từ đó nguồn LaTeX không đổi. Slide dựng lại đêm 23/12 sau lần sửa slide cuối (20 trang).
- ☑ Không còn PDF thiếu quyền phân phối; không link hỏng (122 liên kết); không lộ khóa API (quét 363 file văn bản).
- ☑ `REVIEW_RESPONSE.md` có dòng giải trình cho từng việc.
- ◐ Đã đặt tag và gửi mã commit cho thầy trước 23h00 ngày 24/12. Tag `IT5440-FINAL-20261224` đặt tối 24/12 sau lần kiểm này; nhóm trưởng gửi mã commit trong thư nộp bài.
