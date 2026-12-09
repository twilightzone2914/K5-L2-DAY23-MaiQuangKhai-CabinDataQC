# Báo cáo cá nhân · Day 23

- MSSV: 2A202603228
- Họ và tên: Đoàn Quang Minh
- Tên nhóm: MaiQuangKhai (K5 - L2)

## Phần việc và bằng chứng

**1. TODO-6: kiểm mặt nạ dây an toàn (Bài 2).** Hàm `todo6_bai2_mat_na` trong `src/kiem_cabin.py` có ba quy tắc. Mặt nạ được vẽ ra ảnh nhị phân bằng `PIL.ImageDraw.polygon`, sau đó so pixel bằng numpy.

| Quy tắc | Điều kiện cờ |
| --- | --- |
| `thieu_mat_na` | person `belt=fastened` nhưng ghế đó không có mặt nạ `part=diagonal` |
| `mat_na_phu_tay` | cổ tay 10 hoặc 11 Visible nằm trong mặt nạ dây chéo (guideline: chỉ tô pixel nhìn thấy) |
| `mat_na_trung` | hai mặt nạ trùng nhau hơn 30% diện tích mặt nạ nhỏ hơn |

**2. TODO-7: kiểm pose 17 điểm (Bài 4).** Hàm `todo7_bai4_pose` gồm bốn quy tắc:
- `thieu_pose`: person không có skeleton.
- `pose_occ_out`: có điểm vừa occluded vừa outside.
- `pose_thieu_scope`: dưới 6 điểm Visible, vẫn còn mốc đầu 1–5, mà không ghi `UNCERTAIN_SCOPE`.
- `pose_dao_lr`: L không nằm bên trái ảnh. Chỉ so vai 6/7 và hông 12/13, không so cổ tay vì khoanh tay là hợp lệ.

**3. Kết quả trên lô luyện CAB-L01.** Cả bốn lỗi OMS bắt buộc thuộc Bài 2 và Bài 4 đều bị bắt (`that_day_khong_mask`, `mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`), không có cờ nhầm. Sau khi gộp với TODO-1/2 của nhóm, phần bắt buộc đạt precision 100% và recall 76,9% (20/26), theo `cham_report.py`.

**4. Xác nhận cờ OMS trên lô chấm CAB-B01.** Tôi mở bằng `xem.py` toàn bộ 10 cờ OMS do script nhóm tạo ra, gồm đủ các cờ mức `cao`. Ảnh được lưu trong `ket-qua/issue/xem_oms_<image_id>.png`. Kết quả ghi trong `ket-qua/issue_list.csv`, từ dòng I-001 đến I-011:
- Lỗi thật (10 dòng, I-001 → I-010):
  - Bài 1: I-001 `trung_ghe` (ann 18 ngồi S4 nhưng gán S5), I-002 `tre_ghe_lai`, I-003 `thieu_thuoc_tinh`.
  - Bài 2: I-004 `thieu_mat_na`, I-005 `mat_na_trung` (ann 131 và 132 cùng bbox), I-006 `mat_na_phu_tay`.
  - Bài 4: I-007 `pose_dao_lr`, I-008 `pose_occ_out`, I-009 `pose_thieu_scope`, I-010 `thieu_pose`.
- Mẫu đối chứng ngoài cờ (I-011): ann 198, ảnh 29. Người bị ghế trẻ em che, chỉ 5/17 điểm Visible, nhưng đã ghi `UNCERTAIN_SCOPE`. Đây là ca hợp lệ, script không cờ là đúng.

**5. Phần tuỳ chọn OMS nâng cao (điểm cộng).** Hàm `tuychon_oms_nang_cao` có bốn quy tắc:
- `seat_theo_hong`: trung điểm hông 12–13 nằm ở vùng ghế khác seat, vùng ghế lấy từ `so_do_ghe.json`.
- `belt_khong_can_cu`: `belt=fastened` nhưng hai vai không Visible và không có mặt nạ dây chéo nào trên người.
- `ghe_tre_lech`: trẻ nằm trong box ghế trẻ em nhưng khác seat.
- `ghe_tre_khong_tre`: ghế trẻ em không có trẻ. Để tách ghế trống (hợp lệ) với ghế có trẻ nhưng thiếu nhãn, script đo độ lệch chuẩn độ sáng trong lòng ghế: ghế trống khoảng 5, ghế có trẻ khoảng 23–27. Chỉ cờ khi giá trị này lớn hơn 15.

Kết quả trên lô luyện: phần OMS nâng cao bắt đủ 3/3 lỗi (`seat_theo_dau`, `belt_doan`, `thieu_tre`) và không cờ nhầm hai ca hợp lệ (ghế trống ở ảnh 16, ca bị che nhưng thấy dây ở ann 77). Precision điểm cộng đạt 100%. Trên CAB-B01, bốn cờ đã xác nhận bằng ảnh là I-028 → I-031.

**6. Kiểm chéo.** Tôi chạy `python -m unittest discover -s tests` sau khi gộp nhánh của Khánh: 8/8 test đạt. Tôi tạo và merge PR #2 vào `main` sau khi xác nhận không có conflict.

## Điều rút ra

**Ca "cờ đúng nhưng sửa khác chỗ": `thieu_mat_na`.** Bản đầu của quy tắc chỉ kiểm "belt=fastened mà ghế không có mặt nạ diagonal". Trên lô luyện, bản này ra 3 cờ, trong đó 2 cờ không khớp đáp án. Mở ảnh thì thấy cả hai đều có lỗi thật, nhưng không phải thiếu mặt nạ:

- **Ảnh 3, ann 19:** mặt nạ dây chéo vẫn có (ann 20) và nằm trong box người, chỉ là nó mang seat=S5 còn người bị gán S4. Hông người nằm ở vùng S5, nên lỗi thật là **seat của người**. Việc cần làm là sửa seat, không vẽ thêm mặt nạ.
- **Ảnh 13, ann 73:** hai vai đều bị che (`occluded=1`), nên không ai nhìn thấy dây để vẽ mặt nạ. Lỗi thật là **belt=fastened không có căn cứ**, phải đổi thành `unknown`.

Tôi thêm hai điều kiện loại trừ vào quy tắc. Thứ nhất, bỏ qua khi có mặt nạ diagonal nằm trong box người. Thứ hai, bỏ qua khi cả hai vai không Visible. Sau khi sửa, quy tắc không còn cờ nhầm trên lô luyện, và vẫn bắt đúng ca thiếu mặt nạ thật (ảnh 8, ann 43).

**Phần có thể bỏ lọt.** Hai ca bị loại trừ ở trên không còn bị cờ `thieu_mat_na` nữa. Vì vậy tôi đã viết `seat_theo_hong` và `belt_khong_can_cu` trong phần tuỳ chọn để bắt lại đúng loại lỗi (lô chấm: I-029, I-031). Vẫn còn hai chỗ có thể lọt:
- Ngưỡng trùng 30% của `mat_na_trung` có thể bỏ sót hai mặt nạ chỉ trùng một phần nhỏ.
- Ngưỡng độ sáng của `ghe_tre_khong_tre` có thể bỏ sót trẻ bị chăn che kín trong ghế.

Cờ của quy tắc này để mức `thap` và phải mở ảnh trước khi kết luận. Từ ca này tôi rút ra: mỗi cờ là một câu hỏi, phải mở ảnh xem trước khi chọn cách sửa. Cờ báo "thiếu mặt nạ" không có nghĩa là việc cần làm luôn là vẽ thêm mặt nạ.
