# DT150 – Cải tiến mô hình đánh giá quản lý an ninh phân cấp

Đồ án môn An toàn bảo mật hệ thống thông tin. Mục tiêu là phát triển mô hình quản lý an ninh 36 quy trình của Liu và cộng sự thành bộ đánh giá 48 quy trình, áp dụng tùy đặc điểm doanh nghiệp và kiểm tra độ bao phủ yêu cầu phòng vệ.

Sản phẩm chính là mô hình dữ liệu trên Excel, không phải website hay công cụ tấn công. Ba hồ sơ A, B, C chỉ là tình huống giả lập. Kết quả độ bao phủ là phép đối chiếu mã NIST, không chứng minh mức độ chống tấn công trong thực tế. Điểm B và C chi tiết được lập minh họa theo điểm tổng hợp có sẵn.

## Cấu trúc thư mục

- `data/DT150_CuoiKy_1.xlsx`: 48 quy trình, 31 đặc điểm, 174 mã NIST, 394 liên kết, tiêu chí và bộ 53 yêu cầu phòng vệ.
- `data/DT150_DuLieu_ThucNghiem_BoSung.xlsx`: bảng chấm chi tiết ba hồ sơ, công thức tính điểm, phép kiểm tra bổ sung và ví dụ thêm DEV.
- `data/nguon_nist/`: các tệp dữ liệu NIST được sử dụng để đối chiếu.
- `src/kiem_tra_mo_hinh.py`: mã Python bổ sung để kiểm tra lại số liệu từ hai bảng tính, không xây dựng phần mềm mới.
- `tai_lieu/`: slide cuối kỳ, dữ liệu bảng biểu và hình minh họa trích từ báo cáo, kết quả kiểm tra.
- `requirements.txt`: thư viện Python cần để chạy mã kiểm tra.

## Chạy kiểm tra

Cần Python 3 và openpyxl. Mở Terminal tại thư mục chứa README, rồi chạy:

```bash
python -m pip install -r requirements.txt
python src/kiem_tra_mo_hinh.py
```

Chương trình đọc hai tệp Excel và dữ liệu NIST gốc; kiểm tra điều kiện chọn quy trình, quy trình kèm, mã cơ bản của biện pháp tăng cường, mã bị rút bỏ, phạm vi từng hồ sơ, cách tính điểm G1–G5, trọng số và số yêu cầu có mã. Khi các số liệu khớp, chương trình in kết quả JSON với trạng thái `KIEM TRA DU LIEU DAT`. Kết quả lần chạy mẫu được lưu trong `tai_lieu/ket_qua_kiem_tra.json`.

Có thể mở Excel trực tiếp để xem các sheet và công thức mà không cần Python. Những điểm trưởng thành chỉ minh họa cách sử dụng mô hình; không dùng các điểm này để xếp hạng mức an toàn giữa doanh nghiệp có phạm vi khác nhau.

## Kết quả đối chiếu

| Hồ sơ | Quy trình | Mã NIST | Yêu cầu có mã/cần xét | Điểm mẫu trước/sau |
|---|---:|---:|---:|---:|
| A | 29 | 119 | 36/36 | 1,140 / 2,140 |
| B | 40 | 148 | 44/44 | 2,154 / 2,959 |
| C | 48 | 174 | 53/53 | 3,005 / 3,736 |

Phép thử bổ sung trên hồ sơ C có 5/6 mã, còn thiếu CM-7(5). Khi thêm DEV vào hồ sơ B, phạm vi thành 41 quy trình, 152 mã NIST và 48/48 yêu cầu phòng vệ có mã.

## Nguồn tham khảo chính

1. Liu et al. (2025), *Toward effective cybersecurity management: a hierarchical process model with performance assessment*. https://doi.org/10.1093/cybsec/tyaf020
2. Yigit Ozkan & Spruit (2023), *Adaptable Security Maturity Assessment and Standardization for Digital SMEs*. https://doi.org/10.1080/08874417.2022.2119442
3. Schmitz et al. (2021), *Maturity Level Assessments of Information Security Controls*. https://doi.org/10.1016/j.cose.2021.102306
4. NIST SP 800-53 Rev. 5: https://doi.org/10.6028/NIST.SP.800-53r5
5. NIST SP 800-53B: https://doi.org/10.6028/NIST.SP.800-53B
6. NIST SP 800-30 Rev. 1: https://doi.org/10.6028/NIST.SP.800-30r1
7. NIST OSCAL: https://github.com/usnistgov/oscal-content
8. MITRE ATT&CK: https://attack.mitre.org/
9. NIST FIPS 199: https://doi.org/10.6028/NIST.FIPS.199

Hình 1.1 trong thư mục tài liệu là hình mô hình gốc, trích Hình 1 của Liu và cộng sự [1], © các tác giả 2025, giấy phép CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Sử dụng nhằm minh họa học thuật phi thương mại và có ghi nguồn. Các tệp NIST giữ nguyên thông tin nguồn; không đăng lại PDF của các bài báo.

Báo cáo Word được nộp riêng vào thư mục Drive của môn học, có đường dẫn trực tiếp đến repository này.
