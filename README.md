# IT5440 · Nhóm 12KHMT · Đề tài 7KH

**When Does Grounding Beat an LLM Judge? Aggregation, Non-Locality and Absence in Auditing LLM-Generated Code**

Tiểu luận môn IT5440 – Nguyên lý và kỹ thuật phân tích chương trình (Đại học Bách khoa Hà Nội, kỳ 2026.1), Đề tài 7 – Chương 15: *Phân tích chương trình cho mã nguồn do AI sinh ra*, hướng nghiên cứu khoa học. GVHD: PGS.TS. Huỳnh Quyết Thắng.

Nhóm: Trần Xuân Hương, Bùi Thị Hoàng Lan, Phạm Việt Dũng, Lê Văn Đức, Nguyễn Thành Đạt, Bùi Mạnh Cường, Lê Duy Cương.

## Kết quả chính

Câu hỏi của bài: khi nào nên chạy kiểm tra thật trên mã, thay vì hỏi một LLM xem mã có đúng không (LLM judge)? Mỗi hàm được tách thành khoảng 5 yêu cầu nhỏ (mệnh đề). Chỉ cần một yêu cầu bị báo lỗi là cả hàm bị báo lỗi.

- **Báo nhầm nhỏ cộng dồn thành lớn (định luật hạt).** Trên mã giữ nguyên định dạng gốc, LLM judge báo nhầm 15–23% ở mỗi yêu cầu, nên báo nhầm tới 39–66% số hàm đúng; SpecMirror là 17%. Con số này phụ thuộc cách trình bày mã: khi in lại chính các hàm đó theo một định dạng thống nhất, judge mạnh nhất (B3) chỉ báo nhầm 3 trên 41 hàm đúng, SpecMirror 4 trên 41, ba judge còn lại vẫn khoảng 30%. Với f là tỷ lệ báo nhầm mỗi yêu cầu và k là số yêu cầu, tỷ lệ báo nhầm mức hàm đo được không vượt giá trị 1 − (1 − f)^k ở cả 10 phép đo (5 phương pháp, 2 bộ dữ liệu). Đây là so sánh hai con số đo: trên HumanEval+ chỉ có 41 hàm đúng, và khoảng tin cậy 95% của số đo chứa giá trị dự đoán ở 4 trên 5 phương pháp.
- **Chưa cấu hình judge nào đạt mức cho phép (đo trên mã giữ định dạng gốc).** Muốn báo nhầm không quá 10% số hàm thì mỗi yêu cầu chỉ được báo nhầm khoảng 2%. Cấu hình tốt nhất trong 6 cấu hình đã thử là 12,5%, gấp 6,2 lần mức cho phép. SpecMirror là 4,5%, cũng chưa chắc đạt.
- **Tính chất phải nhìn cả hệ thống**, ví dụ mọi truy cập cơ sở dữ liệu phải qua một tầng chung: kiểm tra trên đồ thị gọi hàm đúng 100%, judge còn 67% khi có 120 hàm.
- **Điểm F1 mức hàm: chưa phân thắng bại.** SpecMirror đạt 0,83, các judge 0,66–0,76, nhưng chênh lệch với judge tốt nhất (B3) chưa có ý nghĩa thống kê (p = 0,19). Khi in lại mã nguồn, B3 cao hơn: 0,925 so với 0,872 trên 168 hàm (p = 0,077).
- **Bỏ ngỏ yêu cầu không kiểm tra được** làm giảm rủi ro kết luận sai 13–18% theo nhãn mức hàm, 39–57% theo nhãn từng yêu cầu.
- **Backdoor: có tác dụng trong phạm vi hẹp.** So cấu trúc mã với các bản do mô hình khác viết lại thì tìm được hết hai loại khó đã biết mẫu, nhưng 0/64 với mẫu mới. Một truy vấn tĩnh dùng cùng mẫu làm tốt bằng hoặc hơn.
- **Mỗi loại lỗi chỉ do một bộ kiểm tra quyết định;** bỏ bộ đó là lọt lỗi.

**Giới hạn:** lỗi và backdoor trong dữ liệu là do nhóm tiêm vào; nhãn từng yêu cầu có AI hỗ trợ, chưa có người kiểm độc lập. Từng con số kèm dữ liệu nguồn và script: [Evidence/](Evidence/README.md).

## Sản phẩm chính thức

| Sản phẩm | Đường dẫn |
|---|---|
| **Bài báo** | [PDF](pdf/SpecMirror_paper.pdf) · [phụ lục](pdf/SpecMirror_supplement.pdf) · [LaTeX](Paper/) |
| **Báo cáo đầy đủ** | [PDF](pdf/BaoCao_DayDu_SpecMirror.pdf) · [LaTeX](bao-cao/) |
| **Slide** | [PPTX](Presentation/SpecMirror-HUST-VI.pptx) · [PDF](Presentation/SpecMirror-HUST-VI.pdf) · [bản tiến độ](Presentation/SpecMirror-KetQuaSoBo-VI.pptx) · [ghi chú thuyết trình](Presentation/ghi-chu-thuyet-trinh.md) |
| **Công cụ** | [Mã nguồn](Code/) · [cài đặt](Code/INSTALL.md) · [tái lập](Code/REPRODUCE.md) · [hướng dẫn sử dụng](pdf/HuongDan_SpecMirror.pdf) |
| **Bằng chứng** | [Bảng khẳng định → dữ liệu → script](Evidence/README.md) |
| **Tài liệu tham khảo** | [Ba bài được giao và tài liệu liên quan](Reference/) · [đối chiếu tính mới](Reference/novelty-matrix.md) |
| **Giải trình nhận xét** | [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) |
| **Nghiên cứu tiếp theo** | [Research/blueprint.md](Research/blueprint.md) · [bản đăng ký trước](PREREGISTRATION.md) |
| **Phân công, AI** | [CONTRIBUTIONS.md](CONTRIBUTIONS.md) · [AI_USAGE.md](AI_USAGE.md) |
| **Quá trình làm việc** | [docs/](docs/): nhật ký, ghi chú đọc bài, [kế hoạch](docs/ke-hoach-hoan-thien-theo-danh-gia.md) |

## Biên dịch

Yêu cầu: TeX Live hoặc MacTeX (có `pdflatex`, `bibtex`, `xelatex`, `latexmk`), `pdfinfo` của poppler (dùng trong `Paper/build.sh`), và các phông Times New Roman, Arial, Courier New (trên Linux: gói `ttf-mscorefonts`). Chạy mã cần Python 3.11 trở lên (đã thử với 3.12) và `uv`.

```bash
(cd Paper && ./build.sh)                                  # bài báo + phụ lục (pdflatex + bibtex)
(cd bao-cao && latexmk -xelatex main.tex)                 # báo cáo đầy đủ
(cd bao-cao && latexmk -xelatex huong-dan.tex)            # hướng dẫn sử dụng
python3 bao-cao/check_format.py                           # kiểm tra quy cách
```

## Chạy mã

```bash
cd Code
uv sync --extra dev --extra cpg --extra corpus
uv run pytest
```

Thí nghiệm có gọi mô hình cần khóa API trong `Code/.env` (không commit). Vì đây là repo công khai, nhóm không đưa log từng trường hợp và nhãn lên. Nếu thầy cần, nhóm sẽ gửi riêng cho thầy. Mã băm để đối chiếu ở [`Evidence/SHA256SUMS`](Evidence/SHA256SUMS). Ba mức tái lập, cấu hình mô hình và các kho mã cần clone: [Code/REPRODUCE.md](Code/REPRODUCE.md).

## Lưu ý

- Bộ dữ liệu có chứa mẫu backdoor được tiêm vào để đánh giá; chỉ dùng cho mục đích phòng thủ.
