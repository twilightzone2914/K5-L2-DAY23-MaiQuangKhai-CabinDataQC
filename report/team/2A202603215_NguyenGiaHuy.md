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
- **Phần tùy chọn:** kiểm MAR và số sự kiện theo kịch bản; phát hiện điểm ngoài hộp mặt, skeleton nhảy và sai thứ tự dọc mắt–mũi–miệng. MAR dùng ngưỡng thử nghiệm riêng từng clip: lớn hơn giữa 3 lần trung vị và trung vị cộng 6 lần MAD, lấy từ các frame closed/talk có đủ điểm Visible. Quy tắc nhảy điểm đo các ID chung trong tọa độ hộp mặt để tránh nhầm chuyển động cả khuôn mặt. Cờ thứ tự dọc được giữ ở mức thấp để kiểm tra tư thế đầu.

Đã tích hợp TODO-1/2, TODO-6/7 cùng phần danh tính và OMS nâng cao của các thành viên. Trong `main()`, lời gọi `hoso_thieu_phieu_co_ban` đã được bỏ theo yêu cầu README. Dữ liệu đầu vào, grader và quy ước trong `src/cabin_chuan.py` được giữ nguyên.

### 2. Kiểm thử và lô luyện CAB-L01

Bộ kiểm thử có sẵn trong [tests/test_qc.py](../../tests/test_qc.py) gồm **23 bài kiểm thử, tất cả đều đạt**. Phần DMS/Bài 3 kiểm tra các trường hợp như đúng 50% độ phủ, đúng 5 frame EAR, đoạn cuối clip, thiếu điểm, nhiều group và chồng sự kiện tại đầu mút. Hai hàm tùy chọn đã được thử riêng bằng dữ liệu giả lập về ngưỡng MAR, đoạn 9/10 frame, kịch bản, biên hộp mặt, ngưỡng nhảy 10% và tư thế ngửa đầu. Bộ thử EAR gồm 5 ca sai được phát hiện và 5 ca hợp lệ không bị gắn cờ.

Kết quả đối chiếu report với `luyen/dap_an_CAB-L01.csv`:

| Chỉ số | Bản gốc | Riêng TODO-3/4/5 | Sau tích hợp bản main |
| --- | ---: | ---: | ---: |
| Số cờ | 30 | 40 | 45 |
| Lỗi bắt buộc trúng riêng biệt | 8 | 14 | 26 |
| Lỗi nâng cao trúng riêng biệt | 0 | 0 | 5 |
| Cờ trùng | 0 | 4 | 12 |
| Cờ nhầm | 22 | 22 | 2 |
| Precision bắt buộc | 26,7% | 38,9% | 100% |
| Recall bắt buộc | 30,8% | 53,8% | 100% |
| Điểm script lô luyện | 0/40 | 10/40 | 40/40 |

Bản hoàn chỉnh bắt đủ **26/26 lỗi bắt buộc**, trong đó có **8/8 lỗi DMS**, và đạt mục tiêu luyện của bài lab. Phần nâng cao bắt đủ **5/5 lỗi**, recall 100% và precision 71,4%. Hai cờ lệch kịch bản của cab_9002 và cab_9004 không có mục khớp trong đáp án luyện nên grader tính vào cờ nhầm nâng cao; bảng kịch bản và số dòng sự kiện vẫn có chênh lệch cần kiểm tra. Kết quả 40/40 chỉ là điểm script bắt buộc trên lô luyện, chưa phải điểm chấm CAB-B01 hay điểm tổng bài.

### 3. Lô chấm CAB-B01 và kiểm tay

[Report CAB-B01](../../ket-qua/report_CAB-B01.csv) gồm **67 cờ: 24 DMS, 29 hồ sơ và 14 OMS**. Riêng DMS có 8 clip với 2.880 frame. Khi chạy lại script, report tái tạo khớp hoàn toàn với tệp đã lưu.

Em đã kiểm tra 12 cờ DMS bằng frame mẫu và các bảng CSV, gồm 11 lỗi cần xử lý và 1 trường hợp ngửa đầu hợp lệ. Có 10 ảnh bằng chứng trong [ket-qua/issue/](../../ket-qua/issue/). Các dòng HUY-001 đến HUY-012 được lưu trong [issue_list.csv](../../ket-qua/issue_list.csv), giữ nguyên 31 dòng của các thành viên khác.

| Issue | Vị trí | Kiểm tra và hướng xử lý |
| --- | --- | --- |
| HUY-001 | cab_1001, 286–348 | Sự kiện ngáp chỉ có 3/63 frame `mouth=yawn`. Frame 310 miệng đóng, còn frame 250 trong đoạn 226–288 đang ngáp. Cần rà lại và dời sự kiện về đoạn ngáp thật. |
| HUY-002 | cab_1003, 154–171 | Frame 160 vẫn thấy mắt mở nhưng các điểm mí mắt trái gần dẹt trong vùng lóa kính. Cần kiểm lại điểm mắt, giữ `eye=open` tại frame đã xem và rà toàn đoạn trước khi sửa. |
| HUY-003 | cab_1002, 30–60 | Frame 45 có các nhóm điểm trái nằm bên phải ảnh và ngược lại ở cả mắt lẫn lông mày. Cần rà và đổi lại Point ID theo trái/phải ảnh. |
| HUY-004 | cab_1006, 20–80 | Frame 50 thiếu cả 5 dòng điểm `longmayphai`. Cần bổ sung skeleton và xác định trạng thái từng điểm theo ảnh. |
| HUY-005 | cab_1006, 220–230 | Frame 225 có point 27 đồng thời `occluded=1` và `outside=1`. Cần chọn lại trạng thái phù hợp sau khi kiểm tra điểm trên ảnh. |
| HUY-006 | cab_1008, 122–177 | Frame 140 có miệng mở rộng dạng ngáp nhưng nhãn là talk, MAR 1,0753 cao hơn ngưỡng 0,2204. Cần rà cả đoạn và sửa nhãn hoặc điểm môi theo video. |
| HUY-007 | cab_1003, cấp clip | Kịch bản yêu cầu 2 sự kiện nhắm mắt nhưng chỉ có 1 dòng. Cần kiểm tra đoạn 230–277 đang thiếu sự kiện. |
| HUY-008 | cab_1005, cấp clip | Kịch bản không yêu cầu sự kiện nhưng bảng có một eyes_closed dài 6 frame. Cần rà và loại nhãn sự kiện chớp mắt quá ngắn sau khi xác nhận. |
| HUY-009 | cab_1007, cấp clip | Kịch bản yêu cầu 1 eyes_closed nhưng có 2 dòng chồng nhau. Cần đối chiếu video để chỉnh số sự kiện và khoảng thời gian. |
| HUY-010 | cab_1001, 180–181 | Các điểm môi ngoài lệch khỏi hình miệng ở frame 180. Cần rà frame 179–181 và chỉnh lại các điểm lệch. |
| HUY-011 | cab_1006, 122–188 | Frame 150 có head=up, thứ tự dọc thay đổi do ngửa đầu. Đây là đối chứng hợp lệ; giữ nguyên tại frame đã xem. |
| HUY-012 | cab_1007, 90 | Point 11 ở x=851,9 vượt biên phải hộp mặt x=773,6. Cần đặt lại điểm theo sống mũi trên ảnh. |

Các kết luận trên dựa vào frame mẫu và dữ liệu đối chiếu. Trước khi chỉnh nhãn, cần kiểm tra toàn bộ đoạn liên quan và nhận kiểm chéo từ Minh. CAB-B01 không có đáp án công khai nên chưa xác định được precision/recall của lô này.

### 4. Kiểm chéo phần Mai Quang Khải và bàn giao tích hợp

- Đã đối chiếu [prompt_ai.md](../../ket-qua/prompt_ai.md) với quy tắc EAR, kiểm tra đủ bốn phần prompt và chạy lại 5 ca sai, 5 ca hợp lệ bằng hàm TODO-4 thực tế. Kết quả khớp bảng thử.
- Đã kiểm tra bản tích hợp đủ TODO-1 đến TODO-7, chạy lại kiểm thử và xác nhận report CAB-B01 tái tạo được.
- Danh sách issue hiện có 43 dòng, gồm 12 issue DMS của em và 31 dòng của đồng đội. Đủ toàn bộ 8 cờ OMS mức cao; HUY-011 ghi rõ trường hợp hợp lệ bị gắn cờ.
- [Ô 4 của nhóm](group_report.md) đã được cập nhật theo report mới. Thư mục báo cáo có đủ bài của cả bốn thành viên; quyết định lô vẫn là Rework theo các lỗi đã xác nhận.
- Ô 5 được lưu tại `local/tu_cham_2A202603215.csv` và đưa lên repo theo hướng dẫn mới của Coach Huỳnh Văn Nghĩa. Em nộp URL repo trên LMS. Cả hai hàm tùy chọn DMS và vị trí Bài 3 đã được hoàn thành và kiểm thử.

## Điều rút ra

Qua HUY-002, em nhận thấy EAR thấp chưa đủ để kết luận mắt đang nhắm. Ở frame 160 của `cab_1003`, hình ảnh vẫn thể hiện mắt mở nhưng điểm mí mắt trái nằm quá gần nhau trong vùng lóa kính. Hướng xử lý là kiểm lại điểm khuôn mặt trước khi đổi nhãn mắt. Một frame mẫu cũng chưa đủ để kết luận cho toàn bộ đoạn.

Một lỗi có thể được nhiều quy tắc phát hiện. TODO-3 và TODO-4 cùng tìm thấy lỗi nhãn mắt, hai mắt cũng có thể sinh hai cờ cho cùng lỗi. Vì vậy, cần xem số lỗi riêng biệt và precision/recall thay vì chỉ dựa vào tổng số cờ.

Script vẫn có giới hạn: EAR và MAR phụ thuộc chất lượng điểm và nhãn tham chiếu; ngưỡng MAR thử nghiệm có thể bỏ lọt nếu phần lớn nhãn tham chiếu đã sai; điểm sai nhưng còn trong hộp mặt và không nhảy lớn vẫn có thể lọt. HUY-011 cũng cho thấy thứ tự dọc thay đổi khi ngửa đầu là hợp lệ. Vì vậy, kết quả quét cần kết hợp với kiểm tay và guideline trước khi quyết định chất lượng lô.
