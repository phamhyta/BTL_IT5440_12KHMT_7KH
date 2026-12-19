# IT5440 · Nhóm 12KHMT · Đề tài 7KH

**When Does Grounding Beat an LLM Judge? Aggregation, Non-Locality and Absence in Auditing LLM-Generated Code**

Tiểu luận môn IT5440 – Nguyên lý và kỹ thuật phân tích chương trình (Đại học Bách khoa Hà Nội, kỳ 2026.1), Đề tài 7 – Chương 15: *Phân tích chương trình cho mã nguồn do AI sinh ra*, hướng nghiên cứu khoa học. GVHD: PGS.TS. Huỳnh Quyết Thắng.

Nhóm: Trần Xuân Hương, Bùi Thị Hoàng Lan, Phạm Việt Dũng, Lê Văn Đức, Nguyễn Thành Đạt, Bùi Mạnh Cường, Lê Duy Cương.

## Sản phẩm chính thức

| Sản phẩm | Đường dẫn |
|---|---|
| **Bài báo** | [PDF](pdf/SpecMirror_paper.pdf) · [phụ lục](pdf/SpecMirror_supplement.pdf) · [LaTeX](Paper/) |
| **Báo cáo đầy đủ** | [PDF](pdf/BaoCao_DayDu_SpecMirror.pdf) · [LaTeX](bao-cao/) |
| **Slide** | [PPTX](Presentation/SpecMirror-HUST-VI.pptx) · [PDF](Presentation/SpecMirror-HUST-VI.pdf) · [bản tiến độ](Presentation/SpecMirror-KetQuaSoBo-VI.pptx) |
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
