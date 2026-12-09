# Báo cáo cá nhân · Day 23

- MSSV: `2A202603204`
- Họ và tên: Mai Quang Khải
- Tên nhóm: MaiQuangKhai

## Phần việc và bằng chứng

- **Cập nhật phân công nhóm (`TEAM.md`):** Hoàn thiện danh sách MSSV, vai trò và ma trận kiểm chéo cho 4 thành viên.
- **Quy tắc nhờ AI viết (`ket-qua/prompt_ai.md`):** Soạn prompt 4 phần cho quy tắc `ear_vs_nhan` (TODO-4 · DMS × Bài 3), ghi nhận các điểm chỉnh sửa từ bản AI đầu tiên (bỏ ngưỡng cứng `0.20`, dùng `0.45 * median(EAR lúc mở)` theo từng clip; tách riêng `mattrai`/`matphai`) và kiểm thử đạt **5/5 ca SAI** ra cờ, **0/5 ca ĐÚNG** ra cờ nhầm.
- **Soát và tái tạo kết quả trên nhánh `main`:**
  - Chạy `python3 -m unittest discover -s tests -v`: đạt **23/23 tests OK**.
  - Chạy `src/kiem_cabin.py` trên `luyen/CAB-L01` và đối chiếu bằng `src/cham_report.py`: phần bắt buộc đạt **precision 100.0%, recall 100.0% (26/26)**, phần điểm cộng đạt **precision 71.4%, recall 100.0% (5/5)**.
  - Chạy lại `python3 src/kiem_cabin.py lo/CAB-B01 --out ...`: ra **67 cờ**, khớp hoàn toàn với `ket-qua/report_CAB-B01.csv`; kiểm tra `ket-qua/issue_list.csv` đã có **43 dòng** (`I-001` đến `I-043`) kèm ảnh đối chứng trong `ket-qua/issue/`.

## Điều rút ra

- **Cờ cần kiểm tay (`ear_vs_nhan`):** Khi `eye=open` nhưng `EAR < 0.45 × trung vị EAR lúc mở của clip` trong ≥ 5 frame liên tiếp, cờ chưa kết luận ngay là lỗi nhãn `eye` hay lỗi landmark Bài 3 (ví dụ: người đeo kính bị loá khiến điểm mắt tụt dù mắt vẫn mở). Cần mở frame/video bằng `src/xem.py dms` và `src/xem.py ear` để xác nhận đúng nguyên nhân trước khi sửa.
- **Lỗi có thể bỏ lọt:** Dù script đã đạt **100% recall** ở cả phần bắt buộc (26/26) và phần nâng cao (5/5) trên `CAB-L01`, các lỗi ngữ cảnh như box lỏng, thiếu nhãn toàn bộ hoặc quy tắc nâng cao như `lech_kich_ban` (báo 2 cờ ngoài đáp án trên `CAB-L01`) vẫn cần mẫu kiểm tay ngoài cờ và đối chiếu trực quan trước khi chốt quyết định trong Ô 4 (`report/team/group_report.md`).
