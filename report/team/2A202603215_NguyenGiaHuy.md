# Báo cáo cá nhân · Day 23

- MSSV: **2A202603215**
- Họ và tên: **Nguyễn Gia Huy**
- Tên nhóm: **MaiQuangKhai**, lớp **K5 - L2**
- Ngày cập nhật: **09/12/2026**
- Người kiểm chéo được phân công: **Đoàn Quang Minh**; chưa ghi nhận xác nhận kiểm chéo của Minh.

## Phần việc và bằng chứng

Thực hiện theo phân công trong [TEAM.md](../../TEAM.md), có trợ lý AI hỗ trợ viết và kiểm tra code. Đã hoàn thành DMS/Bài 3, tích hợp phần hồ sơ/OMS từ bản `kiem_cabin.py` do người dùng cung cấp là bản trên nhánh main, chạy kiểm thử và chuẩn bị kết quả bàn giao. Chưa thực hiện commit hoặc push.

### 1. Cài đặt và hoàn thành TODO-3/4/5

- Môi trường Python 3.11.9, `.venv`, các thư viện từ `requirements.txt`. Đã chạy được ba chế độ EAR, DMS và OMS của `src/xem.py`.
- [TODO-3](../../src/kiem_cabin.py): đối chiếu sự kiện với frame; phát hiện đoạn hành vi thiếu sự kiện; kiểm giá trị nhãn; kiểm chồng sự kiện cùng loại. Khoảng sự kiện tính cả hai đầu. Sự kiện quá ngắn được checker cơ bản báo riêng. Khi kiểm độ phủ, sắp hai đầu khoảng đảo để tránh báo thêm thiếu sự kiện chỉ vì nhập đảo; dữ liệu nguồn giữ nguyên.
- [TODO-4](../../src/kiem_cabin.py): EAR riêng từng mắt, trung vị tham chiếu trên các frame `eye=open` của chính clip, ngưỡng 45%, đoạn liên tục ít nhất 5 frame. Bỏ qua EAR không tính được và không nối đoạn qua frame thiếu điểm.
- [TODO-5](../../src/kiem_cabin.py): Point ID trùng trong từng group; thiếu toàn bộ skeleton; Occluded đồng thời Outside; đảo trái/phải của mắt/lông mày theo ảnh. Dòng điểm Outside vẫn được tính là tồn tại khi kiểm thiếu skeleton. Các frame lỗi liên tiếp được gộp theo clip, group và hiện tượng.
- Tích hợp TODO-1/2, TODO-6/7, các quy tắc danh tính và OMS nâng cao từ file main được cung cấp; giữ nguyên ba hàm TODO-3/4/5 đã kiểm thử. `main()` đã bỏ lời gọi `hoso_thieu_phieu_co_ban` và truyền đường dẫn lô cho phần OMS nâng cao.
- Giữ nguyên dữ liệu đầu vào, grader và các quy ước trong `src/cabin_chuan.py`.

### 2. Kiểm thử và lô luyện CAB-L01

Kiểm thử được lưu trong [tests/test_qc.py](../../tests/test_qc.py), sử dụng thư viện chuẩn `unittest`:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
```

Kết quả: **20 test methods PASS**, gồm 8 test có sẵn và 12 test bổ sung cho TODO-3/4/5. Các test có thêm nhiều ca con: đúng 50% độ phủ, đúng 5 frame EAR, cuối clip, hai mắt, 5 ca EAR sai và 5 ca hợp lệ, ngưỡng riêng từng clip, khoảng trống frame, nhiều group, thiếu một điểm so với thiếu cả skeleton, điểm Outside và chồng sự kiện tại đầu mút.

Chạy và chấm lô luyện:

```powershell
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
```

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

Phần DMS bắt buộc trong đáp án luyện: **8/8 lỗi đã được bắt**, không có cờ DMS không khớp đáp án. Điểm này chỉ mô tả kết quả CAB-L01, không suy ra chất lượng trên CAB-B01 chưa có đáp án.

Sau tích hợp, **đã đạt mục tiêu luyện** recall ≥80% và precision ≥70%: bắt đủ 26/26 lỗi bắt buộc, không có cờ nhầm. Phần nâng cao đạt precision 100%, recall 60% (3/5); còn lọt hai lỗi vị trí Bài 3 tùy chọn. 40/40 là điểm script trên lô luyện, không phải điểm chấm CAB-B01 hoặc điểm tổng bài lab.

### 3. Lô chấm CAB-B01 và kiểm tay

Đã tạo [ket-qua/report_CAB-B01.csv](../../ket-qua/report_CAB-B01.csv) bằng:

```powershell
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

Phiên bản tích hợp quét 8 clip / 2.880 frame DMS và sinh **60 cờ: 17 DMS, 29 hồ sơ, 14 OMS**. Report đã được sinh lại từ code cuối; chưa có đáp án CAB-B01 nên không suy ra precision/recall của lô chấm từ kết quả CAB-L01.

Đã xem 5 cờ DMS trong [issue_list.csv](../../ket-qua/issue_list.csv), có 6 ảnh bằng chứng trong [ket-qua/issue/](../../ket-qua/issue/). Các nhận định dưới đây dựa trên frame mẫu và đối chiếu bảng; cần người kiểm chéo rà lại toàn đoạn trước khi sửa nhãn:

| Issue | Vị trí | Kiểm tra và hướng xử lý |
| --- | --- | --- |
| HUY-001 | cab_1001, 286–348 | Sự kiện ngáp chỉ có 3/63 frame `mouth=yawn`. Frame 310 miệng đóng; frame 250 trong đoạn 226–288 miệng ngáp. Rà lại và dời sự kiện theo đoạn ngáp thật. |
| HUY-002 | cab_1003, 154–171 | Frame 160 vẫn thấy mắt mở, có lóa kính, trong khi điểm mắt trái gần dẹt. Kiểm lại điểm mắt; giữ nhãn `eye=open` ở frame đã xem, không tự đổi cả đoạn theo EAR. |
| HUY-003 | cab_1002, 30–60 | Frame 45: nhóm điểm trái nằm bên phải ảnh và ngược lại, xuất hiện ở mắt và lông mày. Rà và đổi lại ID theo ảnh. |
| HUY-004 | cab_1006, 20–80 | Frame 50 thiếu cả 5 dòng điểm `longmayphai`; cần bổ sung skeleton và xác định trạng thái từng điểm theo mức nhìn thấy. |
| HUY-005 | cab_1006, 220–230 | Frame 225: point 27 có `occluded=1` và `outside=1` đồng thời. Kiểm lại điểm và chọn trạng thái đúng theo guideline. |

### 4. Kiểm chéo phần Mai Quang Khải và bàn giao tích hợp

- Đã đọc [ket-qua/prompt_ai.md](../../ket-qua/prompt_ai.md): có bốn phần prompt, định nghĩa EAR và bảng 5 ca sai / 5 ca đúng. Kết quả 5+5 ca được tái hiện bằng hàm TODO-4 thực tế trong unit test.
- Code minh họa `kiem_ear_clip` trong prompt khác hình thức hàm `todo4_dms_ear` thực tế. Khải cần rà lại mô tả lịch sử sửa code AI và ràng buộc số dòng trước khi chốt; không coi lịch sử ghi trong tài liệu là bằng chứng đã được xác minh.
- Chưa đủ báo cáo cá nhân của cả nhóm, issue list ≥20 dòng và Ô 4. Khải cần soát lại bộ hồ sơ cuối sau khi các thành viên bàn giao.
- Đã tích hợp TODO-1/2 của Khánh và TODO-6/7 của Minh từ file main được người dùng gửi; không còn TODO bắt buộc nào là `pass`. Lời gọi `hoso_thieu_phieu_co_ban` đã được bỏ theo README.
- Đã chạy lại test, chấm CAB-L01 và tái tạo CAB-B01. 5 issue hiện tại là phần bàn giao DMS; Khánh/Minh cần đối chiếu với hồ sơ mới nhất trên main và bổ sung để đạt tổng ≥20, gồm đủ tất cả cờ OMS mức cao. Ô 4 cần dùng số liệu report tích hợp này.
- Lần tải GitHub từ môi trường trợ lý không kết nối được; phần tích hợp dựa trên file do người dùng cung cấp, không xác nhận được SHA mới của main. Nhánh Git local và lịch sử commit chưa được cập nhật bằng pull/merge; khi đồng bộ Git cần giữ phần TODO-3/4/5 và đối chiếu cả các file hồ sơ khác trên main.
- Ô 5 được chuẩn bị ở `local/tu_cham_2A202603215.csv`, được Git bỏ qua và cần nộp riêng LMS. Điểm là bản tự chấm dự thảo theo bằng chứng hiện có, cần cá nhân rà lại trước khi nộp.
- Phần tùy chọn MAR/kịch bản DMS và vị trí Bài 3 của Huy chưa triển khai; các quy tắc danh tính và OMS nâng cao đã có trong bản main được tích hợp.

## Điều rút ra

**Cờ đúng có thể cần sửa ở chỗ khác với nhãn đang đối chiếu.** HUY-002 cho thấy EAR thấp có thể do điểm khuôn mặt lệch trong vùng lóa kính, trong khi mắt vẫn mở trên frame. Cần mở ảnh trước khi quyết định sửa nhãn mắt hay sửa điểm; một frame mẫu cũng chưa xác nhận được toàn bộ đoạn.

**Bắt đúng bằng nhiều checker không làm tăng số lỗi riêng biệt.** TODO-3 và TODO-4 cùng phát hiện một lỗi nhãn; hai mắt cũng có thể tạo hai cờ cho cùng lỗi. Grader tách cờ trùng, nên cần đọc số lỗi riêng biệt và precision/recall thay vì chỉ đếm số cờ.

Giới hạn còn lại: EAR phụ thuộc chất lượng điểm và các nhãn `eye=open` làm tham chiếu; kiểm trung bình x chưa giải thích được mọi tư thế đầu; kiểm cấu trúc không đảm bảo tọa độ điểm đúng; các quy tắc vị trí điểm nâng cao chưa triển khai. Kết quả toàn nhóm chỉ có thể chốt sau khi hoàn tất kiểm tay hồ sơ/OMS, issue list và Ô 4 theo yêu cầu lab.
