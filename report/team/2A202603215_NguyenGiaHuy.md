# Báo cáo cá nhân · Day 23

- MSSV: **2A202603215**
- Họ và tên: **Nguyễn Gia Huy**
- Tên nhóm: **MaiQuangKhai**, lớp **K5 - L2**
- Ngày cập nhật: **09/12/2026**
- Người kiểm chéo được phân công: **Đoàn Quang Minh**

## Phần việc và bằng chứng

Trong bài lab này, em phụ trách cài đặt môi trường, hoàn thành TODO-3/4/5 và tích hợp script QC theo phân công trong [TEAM.md](../../TEAM.md). Sau khi đồng bộ code của nhóm, em chạy lại kiểm thử, xuất report CAB-B01 và bổ sung các issue DMS có bằng chứng.

### 1. Cài đặt và hoàn thành TODO-3/4/5

Môi trường sử dụng Python 3.11.9 và các thư viện trong `requirements.txt`. Công cụ `src/xem.py` đã chạy được cả ba chế độ EAR, DMS và OMS.

Các phần đã hoàn thành trong [src/kiem_cabin.py](../../src/kiem_cabin.py):

- **TODO-3:** đối chiếu sự kiện với nhãn từng frame; phát hiện đoạn hành vi thiếu sự kiện, giá trị nhãn không hợp lệ và sự kiện cùng loại chồng nhau. Khoảng frame tính cả hai đầu. Sự kiện quá ngắn được checker cơ bản báo riêng; khoảng nhập đảo được sắp hai đầu khi kiểm độ phủ để tránh báo thêm lỗi thiếu sự kiện.
- **TODO-4:** tính EAR riêng từng mắt, lấy trung vị của các frame `eye=open` trong chính clip làm tham chiếu. Gắn cờ khi EAR thấp hơn 45% mức tham chiếu trong ít nhất 5 frame liên tiếp. Frame thiếu điểm không bị ép EAR về 0 và không nối hai đoạn lỗi qua nhau.
- **TODO-5:** kiểm Point ID trùng trong từng group, thiếu toàn bộ skeleton, điểm vừa Occluded vừa Outside và đảo trái/phải của mắt hoặc lông mày theo ảnh. Các frame lỗi liên tiếp được gộp thành đoạn; dòng điểm Outside vẫn được tính là có mặt khi kiểm thiếu skeleton.

Đã tích hợp TODO-1/2, TODO-6/7 cùng phần danh tính và OMS nâng cao của các thành viên. Trong `main()`, lời gọi `hoso_thieu_phieu_co_ban` đã được bỏ theo yêu cầu README. Dữ liệu đầu vào, grader và quy ước trong `src/cabin_chuan.py` được giữ nguyên.

### 2. Kiểm thử và lô luyện CAB-L01

Bộ kiểm thử trong [tests/test_qc.py](../../tests/test_qc.py) hiện có **23 bài kiểm thử, tất cả đều đạt**. Trong đó, 12 bài bổ sung cho phần DMS/Bài 3 kiểm tra các trường hợp như đúng 50% độ phủ, đúng 5 frame EAR, đoạn cuối clip, thiếu điểm, nhiều group và chồng sự kiện tại đầu mút. Bộ thử EAR gồm 5 ca sai được phát hiện và 5 ca hợp lệ không bị gắn cờ.

Kết quả đối chiếu report với `luyen/dap_an_CAB-L01.csv`:

| Chỉ số | Bản gốc | Riêng TODO-3/4/5 | Sau tích hợp bản main |
| --- | ---: | ---: | ---: |
| Số cờ | 30 | 40 | 41 |
| Lỗi bắt buộc trúng riêng biệt | 8 | 14 | 26 |
| Lỗi nâng cao trúng riêng biệt | 0 | 0 | 3 |
| Cờ trùng | 0 | 4 | 12 |
| Cờ nhầm | 22 | 22 | 0 |
| Precision bắt buộc | 26,7% | 38,9% | 100% |
| Recall bắt buộc | 30,8% | 53,8% | 100% |
| Điểm script lô luyện | 0/40 | 10/40 | 40/40 |

Bản tích hợp bắt đủ **26/26 lỗi bắt buộc**, trong đó có **8/8 lỗi DMS**, và đạt mục tiêu luyện của bài lab. Phần nâng cao bắt được 3/5 lỗi, còn thiếu hai lỗi vị trí điểm Bài 3. Kết quả 40/40 chỉ là điểm script trên lô luyện, chưa phải điểm chấm CAB-B01 hay điểm tổng bài.

### 3. Lô chấm CAB-B01 và kiểm tay

[Report CAB-B01](../../ket-qua/report_CAB-B01.csv) gồm **60 cờ: 17 DMS, 29 hồ sơ và 14 OMS**. Riêng DMS có 8 clip với 2.880 frame. Khi chạy lại script, report tái tạo khớp hoàn toàn với tệp đã lưu.

Em đã kiểm tra 5 cờ DMS, đối chiếu frame mẫu với các bảng CSV và lưu 6 ảnh bằng chứng trong [ket-qua/issue/](../../ket-qua/issue/). Sau khi xử lý conflict lúc merge, 5 dòng HUY-001 đến HUY-005 đã được bổ sung lại vào [issue_list.csv](../../ket-qua/issue_list.csv), giữ nguyên 31 dòng của các thành viên khác.

| Issue | Vị trí | Kiểm tra và hướng xử lý |
| --- | --- | --- |
| HUY-001 | cab_1001, 286–348 | Sự kiện ngáp chỉ có 3/63 frame `mouth=yawn`. Frame 310 miệng đóng, còn frame 250 trong đoạn 226–288 đang ngáp. Cần rà lại và dời sự kiện về đoạn ngáp thật. |
| HUY-002 | cab_1003, 154–171 | Frame 160 vẫn thấy mắt mở nhưng các điểm mí mắt trái gần dẹt trong vùng lóa kính. Cần kiểm lại điểm mắt, giữ `eye=open` tại frame đã xem và rà toàn đoạn trước khi sửa. |
| HUY-003 | cab_1002, 30–60 | Frame 45 có các nhóm điểm trái nằm bên phải ảnh và ngược lại ở cả mắt lẫn lông mày. Cần rà và đổi lại Point ID theo trái/phải ảnh. |
| HUY-004 | cab_1006, 20–80 | Frame 50 thiếu cả 5 dòng điểm `longmayphai`. Cần bổ sung skeleton và xác định trạng thái từng điểm theo ảnh. |
| HUY-005 | cab_1006, 220–230 | Frame 225 có point 27 đồng thời `occluded=1` và `outside=1`. Cần chọn lại trạng thái phù hợp sau khi kiểm tra điểm trên ảnh. |

Các kết luận trên dựa vào frame mẫu và dữ liệu đối chiếu. Trước khi chỉnh nhãn, cần kiểm tra toàn bộ đoạn liên quan và nhận kiểm chéo từ Minh. CAB-B01 không có đáp án công khai nên chưa xác định được precision/recall của lô này.

### 4. Kiểm chéo phần Mai Quang Khải và bàn giao tích hợp

- Đã đối chiếu [prompt_ai.md](../../ket-qua/prompt_ai.md) với quy tắc EAR, kiểm tra đủ bốn phần prompt và chạy lại 5 ca sai, 5 ca hợp lệ bằng hàm TODO-4 thực tế. Kết quả khớp bảng thử.
- Đã kiểm tra bản tích hợp đủ TODO-1 đến TODO-7, chạy lại kiểm thử và xác nhận report CAB-B01 tái tạo được.
- Danh sách issue hiện có 36 dòng, gồm 5 issue DMS của em và 31 dòng của đồng đội. Các cờ OMS mức cao đã có trong danh sách của Minh.
- [Ô 4 của nhóm](group_report.md) hiện vẫn là mẫu; cần chuyển số liệu report và các issue đã kiểm cho Khánh để hoàn thiện. Thư mục báo cáo đã có bài của Huy, Minh và Khánh, còn thiếu báo cáo cá nhân của Khải.
- Ô 5 được lưu tại `local/tu_cham_2A202603215.csv` để nộp riêng trên LMS. Các quy tắc tùy chọn MAR/kịch bản và vị trí Bài 3 của em chưa triển khai.

## Điều rút ra

Qua HUY-002, em nhận thấy EAR thấp chưa đủ để kết luận mắt đang nhắm. Ở frame 160 của `cab_1003`, hình ảnh vẫn thể hiện mắt mở nhưng điểm mí mắt trái nằm quá gần nhau trong vùng lóa kính. Hướng xử lý là kiểm lại điểm khuôn mặt trước khi đổi nhãn mắt. Một frame mẫu cũng chưa đủ để kết luận cho toàn bộ đoạn.

Một lỗi có thể được nhiều quy tắc phát hiện. TODO-3 và TODO-4 cùng tìm thấy lỗi nhãn mắt, hai mắt cũng có thể sinh hai cờ cho cùng lỗi. Vì vậy, cần xem số lỗi riêng biệt và precision/recall thay vì chỉ dựa vào tổng số cờ.

Script vẫn có giới hạn: EAR phụ thuộc chất lượng điểm và nhãn tham chiếu; kiểm cấu trúc chưa đánh giá hết độ chính xác của tọa độ; một số tư thế đầu có thể ảnh hưởng phép so sánh trái/phải. Do đó, kết quả quét cần được kết hợp với kiểm tay và đối chiếu guideline trước khi quyết định chất lượng lô.
