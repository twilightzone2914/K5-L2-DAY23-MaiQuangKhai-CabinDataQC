# Báo cáo cá nhân · Day 23

- MSSV: `2A202603204`
- Họ và tên: Mai Quang Khải
- Tên nhóm: MaiQuangKhai

## Phần việc và bằng chứng

- **Cập nhật phân công nhóm (`TEAM.md`):** Hoàn thiện danh sách MSSV, vai trò và ma trận kiểm chéo cho 4 thành viên.
- **Quy tắc nhờ AI viết (`ket-qua/prompt_ai.md`):** Soạn prompt 4 phần cho quy tắc `ear_vs_nhan` (TODO-4 · DMS × Bài 3), ghi nhận các điểm chỉnh sửa từ bản AI đầu tiên (bỏ ngưỡng cứng `0.20`, dùng `0.45 * median(EAR lúc mở)` theo từng clip; tách riêng `mattrai`/`matphai`) và kiểm thử đạt **5/5 ca SAI** ra cờ, **0/5 ca ĐÚNG** ra cờ nhầm.
- **Soát và tái tạo kết quả trên nhánh `main`:**
  - Chạy `python3 -m unittest discover -s tests -v`: đạt **23/23 tests OK**.
  - Chạy `src/kiem_cabin.py` trên `luyen/CAB-L01` và đối chiếu bằng `src/cham_report.py`: phần bắt buộc đạt **precision 100.0%, recall 100.0% (26/26)**, phần điểm cộng đạt **precision 100.0%, recall 60.0% (3/5)**.
  - Chạy lại `python3 src/kiem_cabin.py lo/CAB-B01 --out ...`: ra **60 cờ**, khớp hoàn toàn với `ket-qua/report_CAB-B01.csv`; kiểm tra `ket-qua/issue_list.csv` đã có **31 dòng** (`I-001` đến `I-031`) kèm ảnh đối chứng trong `ket-qua/issue/`.

## Điều rút ra

- **Cờ cần kiểm tay (`ear_vs_nhan`):** Khi `eye=open` nhưng `EAR < 0.45 × trung vị EAR lúc mở của clip` trong ≥ 5 frame liên tiếp, cờ chưa kết luận ngay là lỗi nhãn `eye` hay lỗi landmark Bài 3 (ví dụ: người đeo kính bị loá khiến điểm mắt tụt dù mắt vẫn mở). Cần mở frame/video bằng `src/xem.py dms` và `src/xem.py ear` để xác nhận đúng nguyên nhân trước khi sửa.
- **Lỗi có thể bỏ lọt:** Trên lô luyện `CAB-L01`, 2 lỗi nâng cao của Bài 3 (`diem_ngoai_hop` và `nhay_diem` trong `tuychon_bai3_vi_tri`) chưa được kích hoạt nên đạt 3/5 điểm cộng; ngoài ra các lỗi ngữ cảnh như box lỏng hoặc thiếu nhãn toàn bộ vẫn cần mẫu kiểm tay ngoài cờ ghi rõ trong Ô 4 (`report/team/group_report.md`).
