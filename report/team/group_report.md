# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Quốc Khánh (tổng hợp từ kết quả kiểm nhóm MaiQuangKhai)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 24 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 14 | 8 |
| **Tổng cộng (`ket-qua/report_CAB-B01.csv`)** | — | **67** | **48** |

## 2. Người xem gì
- **Đã mở ảnh / video / bảng gốc:** **42 cờ** trong `ket-qua/report_CAB-B01.csv` (ghi trong `ket-qua/issue_list.csv`), gồm toàn bộ **14 cờ OMS** (đủ **8/8 cờ OMS mức `cao`**), **16 dòng Hồ sơ** đại diện cho 29 cờ Hồ sơ (3 phiếu `C021`/`C026`/`C045` lặp trên nhiều clip), và **12 cờ DMS** kèm 10 ảnh bằng chứng cùng các khóa bảng (`HUY-001`–`HUY-012`). Tổng danh sách có 43 dòng vì còn một đối chứng ngoài cờ `I-011`.
- **Trong số 42 cờ đã kiểm:** **41 lỗi thật**, **1 trường hợp hợp lệ** → **precision ước lượng = 41/42 ≈ 97,6%**. `HUY-002` / `cab_1003` frame 154–171 cần kiểm điểm mắt trái lệch do lóa kính, không tự đổi nhãn `eye=open`. `HUY-011` / `cab_1006` frame 150 là tư thế ngửa đầu hợp lệ dù bị cờ thứ tự dọc. Kết luận hình ảnh dựa trên frame mẫu; cần rà toàn đoạn trước khi sửa nhãn.
- **Mẫu kiểm tay ngoài cờ (ảnh/dòng KHÔNG bị cờ):** **5 mục** (`I-011` ảnh OMS 29 `ann=198` có `5/17` điểm Visible đã ghi `UNCERTAIN_SCOPE`; `cab_2019.mp4` ghi chú `"GPS tắt khi thu"`; 2 dòng manifest sạch `cab_1001.mp4`, `cab_1002.mp4`; 1 ảnh OMS sạch khác), thấy **0 lỗi** trên các quy tắc đã kiểm → ước lượng tỷ lệ lỗi lọt thấp đối với các quy tắc đã viết checker, nhưng vẫn còn khả năng lọt ở các dạng lỗi chưa có checker (mục 3).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Sai lệch hình học chi tiết: box lỏng/chặt, thiếu nhãn `person` không đi kèm `child_seat`, điểm Bài 3 sai nhưng vẫn trong hộp mặt và không nhảy lớn. Hai hàm tùy chọn MAR/kịch bản và vị trí Bài 3 đã được triển khai; chúng vẫn chỉ tạo hàng chờ kiểm tay.
  - Thông tin định danh viết tự do bằng văn bản ngoài mẫu regex trong `ghi_chu` (ví dụ tên viết tắt không dấu hoặc địa chỉ cụ thể).
- **Quy tắc còn dễ báo nhầm hoặc cần người kiểm quyết định:**
  - `ear_vs_nhan` (`HUY-002`): không phân biệt được mắt nhắm thật hay điểm mắt Bài 3 bị lệch do lóa kính nếu không mở video/frame xem.
  - `mar_vs_nhan` (`HUY-006`): ngưỡng thử nghiệm riêng từng clip là `max(3 × trung vị, trung vị + 6 × MAD)` trên frame closed/talk có đủ điểm Visible. Có thể bỏ lọt khi phần lớn dữ liệu tham chiếu đã sai; cần xem hành vi và điểm môi trước khi sửa.
  - `thu_tu_doc` (`HUY-011`, mức `thap`): ngửa đầu với camera táp-lô có thể làm mắt nằm thấp hơn mũi. Đối chứng frame 150 được giữ nguyên.
  - `lech_kich_ban` (`HUY-007`–`HUY-009`): so sánh số dòng đã gán, chưa xác định được nguyên nhân là thiếu sự kiện, thừa sự kiện hay kịch bản không được thực hiện. Cần đối chiếu video; không tự thêm/xóa sự kiện theo số đếm.
  - `ghe_tre_khong_tre` (`I-030`, mức `thap`): dùng độ lệch chuẩn vùng ảnh nên chỉ là gợi ý, bắt buộc phải mở ảnh phân biệt ghế trẻ em trống với trường hợp thiếu nhãn `person age=child`.
  - `o_thieu` (`I-025`–`I-027`): phụ thuộc ngưỡng `muc_tieu_moi_o = 10` trong `muc_tieu.json`, cần đối chiếu kế hoạch thu thập trước khi kết luận thiếu.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Rework** (tạm giữ lô, **không Release**).
- **Lý do (dẫn mã issue):**
  1. **Vi phạm quyền riêng tư & pháp lý (mức chặn phát hành):** lộ tên thật (`I-012`, `I-013`), lộ toạ độ GPS (`I-014`, `I-015`), lộ biển số (`I-016`); clip thật thiếu phiếu (`I-017`, `I-018`), sai người (`I-019`); đặc biệt **5 clip của `P021` đã rút đồng ý** (`I-020`), phiếu thiếu tick `rut_lai` (`I-021`) và nhân viên tick hộ (`I-022`).
  2. **Rò rỉ tập đánh giá & thiếu độ phủ:** 3 ảnh synthetic nằm ở `test` (`I-023`), rò rỉ `P002` giữa `train` và `test` (`I-024`), và ma trận phủ thiếu 3 ô khẩu trang, trong đó `khau_trang|nang_gat` có `0/10` clip thật (`I-025`–`I-027`).
  3. **Lỗi nhãn DMS & OMS:** sự kiện ngáp lệch (`HUY-001`), đảo trái/phải điểm mặt (`HUY-003`), thiếu skeleton (`HUY-004`), Occluded+Outside (`HUY-005`), điểm mắt lệch do lóa kính (`HUY-002`); trùng ghế, trẻ ở ghế lái, thiếu thuộc tính, thiếu mặt nạ dây chéo, mặt nạ trùng, mặt nạ phủ tay, đảo L/R pose, thiếu pose (`I-001`–`I-010`, `I-028`–`I-031`). Phần tùy chọn bổ sung các ca MAR lệch nhãn, lệch kịch bản, điểm môi nhảy và điểm mũi ngoài hộp (`HUY-006`–`HUY-010`, `HUY-012`).
- **Việc phải xong trước khi gửi khách:**
  1. **Xử lý pháp lý & ẩn danh ngay:** xóa vĩnh viễn 5 clip và nhãn của `P021` (`I-020`), tạm giữ các clip thiếu/lỗi phiếu (`I-017`–`I-019`, `I-021`, `I-022`), đổi tên file và xóa toàn bộ metadata định danh (`I-012`–`I-016`).
  2. **Chỉnh lại chia tập & bổ sung thu thập:** chuyển `syn_0001..0003.png` về `train` (`I-023`), gom toàn bộ 6 clip của `P002` về một tập (`I-024`), thu bù clip thật cho các ô ma trận thiếu (`I-025`–`I-027`).
  3. **Sửa nhãn DMS & OMS lỗi (`I-001`–`I-010`, `I-028`–`I-031`, `HUY-001`–`HUY-010`, `HUY-012`)** sau khi rà toàn đoạn theo `ket-qua/issue_list.csv`. Giữ nguyên đối chứng ngửa đầu `HUY-011` tại frame đã xác nhận.
  4. **Chạy lại `src/kiem_cabin.py` trên bản đã sửa** để xác nhận còn 0 cờ mức `cao` trước khi bàn giao.
