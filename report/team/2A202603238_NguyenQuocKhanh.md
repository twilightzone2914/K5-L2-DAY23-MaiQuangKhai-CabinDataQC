# Báo cáo cá nhân · Day 23

- MSSV: `2A202603238`
- Họ và tên: Nguyễn Quốc Khánh
- Tên nhóm: MaiQuangKhai (K5 - L2)

## Phần việc và bằng chứng

- **Hoàn thành `TODO-1` và `TODO-2` trong `src/kiem_cabin.py` (PR #1, nhánh `khanh`):**
  - `todo1_hoso_phieu`: chỉ kiểm phiếu với `source == "real"`, bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`, kiểm tra đủ 4 nhóm lỗi `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi` và `phieu_khong_hop_le` (trạng thái `da_rut`, `nguoi_tick != "nguoi_tham_gia"`, thiếu bất kỳ ô nào trong 6 ô tick).
  - `todo2_hoso_chia_tap_ma_tran`: bắt `synth_trong_test` (`source != "real"` ở `test`), `ro_ri_nguoi` (cùng `person_id` xuất hiện ở cả `train` và `test`), và đếm clip thật theo `(phu_kien, light)` để báo `o_thieu` theo `muc_tieu.json`.
  - Cải thiện `hoso_danh_tinh_co_ban` (tách `danh_tinh_ten` / `danh_tinh_gps`, tránh cờ nhầm `"GPS tắt"`) và bổ sung phần điểm cộng `tuychon_danh_tinh_nang_cao` (`danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`).
- **Kiểm thử tự động & xác nhận trên lô:**
  - Bổ sung 3 unit test mới trong `tests/test_qc.py` (`11/11` test pass).
  - Chạy `src/cham_report.py` trên `luyen/CAB-L01`: toàn bộ lỗi `hoso` bắt buộc đạt **100% recall** và **0 cờ nhầm**.
  - Đối chiếu dữ liệu `lo/CAB-B01/hoso/` và ghi 16 dòng `I-001`–`I-016` đã xác nhận vào `ket-qua/issue_list.csv`, đồng thời kiểm tra mẫu ngoài cờ (`cab_2019.mp4` với ghi chú `"GPS tắt khi thu"`, hợp lệ).

## Điều rút ra

- **Cờ cần kiểm tay / tránh bẫy:** Ở checker cơ bản, bất kỳ dòng nào có chữ `GPS` đều bị gắn cờ, dẫn đến báo nhầm các ghi chú hợp lệ như `"GPS tắt"` (`CAB-L01`) hoặc `"GPS tắt khi thu"` (`cab_2019.mp4` ở `CAB-B01`), cũng như các ảnh synthetic vốn không cần `consent_id`. Khi viết quy tắc, cần kiểm tra **cấu trúc dữ liệu thật sự gây lộ thông tin** (chữ `GPS` đi kèm cặp toạ độ số thực) thay vì khớp từ khoá đơn lẻ, và luôn đối chiếu lại bảng nguồn (`manifest.csv`, `phieu_dong_y.csv`) trước khi kết luận.
- **Lỗi có thể bỏ lọt:** Các quy tắc regex cho phần ghi chú tự do (`ghi_chu`) chỉ bắt được các mẫu phổ biến (tên theo họ Việt chuẩn, toạ độ thập phân, biển số `30A-512.34`); tên viết tắt không dấu hoặc địa chỉ văn bản tự do vẫn có thể lọt nên cần kết hợp rà soát mẫu ngoài cờ bằng mắt.
