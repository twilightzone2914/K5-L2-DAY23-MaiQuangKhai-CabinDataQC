# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: MaiQuangKhai
- Level/lớp: K5 - L2
- URL fork public: https://github.com/twilightzone2914/K5-L2-DAY23-MaiQuangKhai-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| `2A202603215` | Nguyễn Gia Huy | Cài đặt & tích hợp script QC (`src/kiem_cabin.py`); hoàn thành **TODO-3, TODO-4, TODO-5** (DMS & Bài 3) và phần tuỳ chọn DMS/Bài 3 nếu kịp; chạy kiểm thử trên `luyen/CAB-L01` và xuất `ket-qua/report_CAB-B01.csv` | Đoàn Quang Minh |
| `2A202603228` | Đoàn Quang Minh | Hoàn thành **TODO-6, TODO-7** (OMS Bài 2 mặt nạ dây & Bài 4 pose) và phần tuỳ chọn OMS; dùng `src/xem.py` xác nhận toàn bộ cờ OMS mức `cao`, lưu ảnh cắt vào `ket-qua/issue/` và điền các dòng OMS vào `ket-qua/issue_list.csv` | Nguyễn Quốc Khánh |
| `2A202603238` | Nguyễn Quốc Khánh | Hoàn thành **TODO-1, TODO-2** (Hồ sơ: phiếu đồng ý, chia tập, ma trận phủ), bỏ `hoso_thieu_phieu_co_ban`; đối chiếu mẫu cờ DMS/Hồ sơ & mẫu ngoài cờ để đủ ≥20 dòng `ket-qua/issue_list.csv`; tổng hợp **Ô 4** và quyết định lô (`report/team/group_report.md`) | Mai Quang Khải |
| `2A202603204` | Mai Quang Khải | Thực hiện `ket-qua/prompt_ai.md` theo mẫu 4 phần (prompt, 5 ca sai, 5 ca đúng, kết quả thử); kiểm tra định dạng bảng/mã quy tắc, chạy lại lệnh tái tạo report & unit test, soát đầy đủ hồ sơ trên fork (`TEAM.md`, báo cáo cá nhân, `git status`) trước khi nộp | Nguyễn Gia Huy |

> **Lưu ý chung cho cả 4 thành viên:** Mỗi cá nhân tự hoàn thành báo cáo cá nhân tại `report/team/<MSSV>_<HoTen>.md`, tự điền Ô 5 (`local/tu_cham_<MSSV>.csv`) để nộp riêng trên LMS và tự nộp URL fork public trên LMS đúng hạn.

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Gia Huy | `src/kiem_cabin.py` (TODO-1…7 tích hợp), kết quả `cham_report.py` trên `luyen/CAB-L01` đạt mục tiêu, `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Đoàn Quang Minh, Nguyễn Quốc Khánh | `ket-qua/issue_list.csv` (≥20 dòng đủ 4 trường, gồm đủ cờ OMS mức `cao`) và ảnh cắt trong `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Quốc Khánh | `report/team/group_report.md` khớp số liệu report, nêu rõ mẫu kiểm ngoài cờ, rủi ro và quyết định Release / Hold / Rework |
| Quy tắc AI & Soát fork, hồ sơ nộp | Mai Quang Khải | `ket-qua/prompt_ai.md` (prompt + 5 ca sai + 5 ca đúng), `git status --short` sạch, đủ `report/team/<MSSV>_<HoTen>.md` |
