# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Quốc Khánh (tổng hợp từ kết quả kiểm nhóm MaiQuangKhai)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 17 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 14 | 8 |
| **Tổng cộng (`ket-qua/report_CAB-B01.csv`)** | — | **60** | **48** |

## 2. Người xem gì
- **Đã mở ảnh / video / bảng gốc:** **35 cờ** trong `ket-qua/report_CAB-B01.csv` (ghi trong `ket-qua/issue_list.csv`), gồm toàn bộ **14 cờ OMS** (trong đó đủ **8/8 cờ OMS mức `cao`**, 4 cờ OMS nâng cao và 2 cờ OMS mức `tb`), **16 dòng Hồ sơ** đại diện cho toàn bộ 29 cờ Hồ sơ (3 phiếu `C021`/`C026`/`C045` lặp trên nhiều clip), và **5 cờ DMS** kèm 6 ảnh cắt bằng chứng (`HUY-001`–`HUY-005`).
- **Trong số 35 cờ đã mở:** **35 lỗi thật**, **0 cờ nhầm hợp lệ** → **precision ước lượng = 100%** (lưu ý `HUY-002` / `cab_1003` frame 154–171 là cờ đúng cần xử lý nhưng lỗi nằm ở điểm mắt trái Bài 3 bị lệch do lóa kính chứ không phải nhãn `eye=open`).
- **Mẫu kiểm tay ngoài cờ (ảnh/dòng KHÔNG bị cờ):** **5 mục** (`I-011` ảnh OMS 29 `ann=198` có `5/17` điểm Visible đã ghi `UNCERTAIN_SCOPE`; `cab_2019.mp4` ghi chú `"GPS tắt khi thu"`; 2 dòng manifest sạch `cab_1001.mp4`, `cab_1002.mp4`; 1 ảnh OMS sạch khác), thấy **0 lỗi** trên các quy tắc đã kiểm → ước lượng tỷ lệ lỗi lọt thấp đối với các quy tắc đã viết checker, nhưng vẫn còn khả năng lọt ở các dạng lỗi chưa có checker (mục 3).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Sai lệch hình học chi tiết chưa có quy tắc tự động: box lỏng/chặt chưa chuẩn, thiếu hẳn nhãn `person` không đi kèm `child_seat`, vị trí từng điểm Bài 3 tinh vi (2 quy tắc tuỳ chọn DMS chưa triển khai: `MAR/kịch bản` và `vị trí Bài 3` gồm điểm ngoài hộp mặt, nhảy điểm giữa 2 frame, thứ tự dọc).
  - Thông tin định danh viết tự do bằng văn bản ngoài mẫu regex trong `ghi_chu` (ví dụ tên viết tắt không dấu hoặc địa chỉ cụ thể).
- **Quy tắc còn dễ báo nhầm hoặc cần người kiểm quyết định:**
  - `ear_vs_nhan` (`HUY-002`): không phân biệt được mắt nhắm thật hay điểm mắt Bài 3 bị lệch do lóa kính nếu không mở video/frame xem.
  - `ghe_tre_khong_tre` (`I-030`, mức `thap`): dùng độ lệch chuẩn vùng ảnh nên chỉ là gợi ý, bắt buộc phải mở ảnh phân biệt ghế trẻ em trống với trường hợp thiếu nhãn `person age=child`.
  - `o_thieu` (`I-025`–`I-027`): phụ thuộc ngưỡng `muc_tieu_moi_o = 10` trong `muc_tieu.json`, cần đối chiếu kế hoạch thu thập trước khi kết luận thiếu.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Rework** (tạm giữ lô, **không Release**).
- **Lý do (dẫn mã issue):**
  1. **Vi phạm quyền riêng tư & pháp lý (mức chặn phát hành):** lộ tên thật (`I-012`, `I-013`), lộ toạ độ GPS (`I-014`, `I-015`), lộ biển số (`I-016`); clip thật thiếu phiếu (`I-017`, `I-018`), sai người (`I-019`); đặc biệt **5 clip của `P021` đã rút đồng ý** (`I-020`), phiếu thiếu tick `rut_lai` (`I-021`) và nhân viên tick hộ (`I-022`).
  2. **Rò rỉ tập đánh giá & thiếu độ phủ:** 3 ảnh synthetic nằm ở `test` (`I-023`), rò rỉ `P002` giữa `train` và `test` (`I-024`), và ma trận phủ thiếu 3 ô khẩu trang, trong đó `khau_trang|nang_gat` có `0/10` clip thật (`I-025`–`I-027`).
  3. **Lỗi nhãn DMS & OMS mức cao:** sự kiện ngáp lệch (`HUY-001`), đảo trái/phải điểm mặt (`HUY-003`), thiếu skeleton (`HUY-004`), Occluded+Outside (`HUY-005`), điểm mắt lệch do lóa kính (`HUY-002`); trùng ghế, trẻ ở ghế lái, thiếu thuộc tính, thiếu mặt nạ dây chéo, mặt nạ trùng, mặt nạ phủ tay, đảo L/R pose, thiếu pose (`I-001`–`I-010`, `I-028`–`I-031`).
- **Việc phải xong trước khi gửi khách:**
  1. **Xử lý pháp lý & ẩn danh ngay:** xóa vĩnh viễn 5 clip và nhãn của `P021` (`I-020`), tạm giữ các clip thiếu/lỗi phiếu (`I-017`–`I-019`, `I-021`, `I-022`), đổi tên file và xóa toàn bộ metadata định danh (`I-012`–`I-016`).
  2. **Chỉnh lại chia tập & bổ sung thu thập:** chuyển `syn_0001..0003.png` về `train` (`I-023`), gom toàn bộ 6 clip của `P002` về một tập (`I-024`), thu bù clip thật cho các ô ma trận thiếu (`I-025`–`I-027`).
  3. **Sửa toàn bộ nhãn DMS & OMS lỗi (`I-001`–`I-010`, `I-028`–`I-031`, `HUY-001`–`HUY-005`)** theo `ket-qua/issue_list.csv`.
  4. **Chạy lại `src/kiem_cabin.py` trên bản đã sửa** để xác nhận còn 0 cờ mức `cao` trước khi bàn giao.
