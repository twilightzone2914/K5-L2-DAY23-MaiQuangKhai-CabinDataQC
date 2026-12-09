# Quy tắc nhờ trợ lý AI viết — `ear_vs_nhan` (TODO-4 · DMS × Bài 3)

## 1. Prompt 4 phần gửi trợ lý AI

1. **Dữ liệu vào**:
   - `dms/frames.csv`: cột `clip`, `frame`, `eye` (`open`, `half`, `closed`, `occluded`), tốc độ 30 fps.
   - `dms/face_points.csv`: cột `clip`, `frame`, `point_id`, `x`, `y`, `occluded`, `outside` (chỉ dùng điểm có `x != ""` và `outside == "0"`).
   - Quy ước điểm mắt theo Bài 3 (trái/phải tính theo ảnh):
     - `mattrai` (14–21): khoé `(14, 18)`, cặp đứng `(15, 21)` và `(17, 19)`.
     - `matphai` (22–29): khoé `(22, 26)`, cặp đứng `(23, 29)` và `(25, 27)`.
     - `EAR = (kc(c1_a, c1_b) + kc(c2_a, c2_b)) / (2 * kc(khoe_a, khoe_b))`.
2. **Quy tắc** *(chép từ guideline Day 21 & Day 23)*:
   - Mức mắt mở của mỗi clip = **trung vị EAR** của các frame có `eye == "open"` trong **chính clip đó** (không dùng ngưỡng cứng `0.2` vì người đeo kính có EAR lúc mở thấp hơn).
   - Xét riêng từng mắt (`mattrai`, `matphai`): cờ mọi đoạn liên tiếp **≥ 5 frame** mà `eye == "open"` nhưng `EAR < 0.45 * trung_vi_EAR_mo_cua_clip`.
3. **Kết quả ra**:
   - Ghi nhận cờ theo định dạng `ket-qua/report_CAB-B01.csv` với các cột: `phan="dms"`, `doi_tuong=<clip>`, `vi_tri="<start>-<end>"` (tính cả hai đầu), `quy_tac="ear_vs_nhan"`, `muc="tb"`, `bai="DMS × Bài 3"`, `chi_tiet`.
4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (`math`, `statistics`, `csv`), hàm ngắn gọn (dưới 15 dòng cho phần kiểm chính), không đọc ảnh/video.
   - Không dán ảnh mặt hay video vào trợ lý AI; chỉ dùng tên cột và dữ liệu giả lập ẩn danh.

---

## 2. Đoạn code quy tắc và chỗ đã chỉnh sửa

```python
def kiem_ear_clip(frames_eye, frames_pts):
    flags = []
    for mat in ("mattrai", "matphai"):
        ears = [ear_mat(frames_pts[f], mat) if frames_eye[f] == "open" else None
                for f in range(len(frames_eye))]
        valid = [e for e in ears if e is not None]
        if not valid:
            continue
        med = statistics.median(valid)
        for s, e in runs([x is not None and x < 0.45 * med for x in ears]):
            if e - s + 1 >= 5:
                flags.append((mat, s, e))
    return flags
```

**Chỗ đã sửa so với bản AI sinh lần đầu:**
- Bản AI ban đầu dùng ngưỡng cứng `EAR < 0.20` cho mọi clip → sửa lại thành `0.45 * statistics.median(valid)` theo từng clip để không cờ nhầm người đeo kính.
- Bản AI ban đầu gộp chung EAR hai mắt trước khi đếm đoạn → sửa lại xét riêng `mattrai` và `matphai`, bỏ qua frame thiếu điểm (`ear_mat(...) is None`) thay vì ép về `0.0`.
- Chuẩn hoá `vi_tri` theo khoảng `start-end` tính cả hai đầu (tương thích `runs()` trong `src/cabin_chuan.py` và `cham_report.py`).

---

## 3. Kết quả thử trước khi tin (5 ca SAI + 5 ca ĐÚNG)

### Bộ 5 ca SAI cố ý (kỳ vọng: đủ 5/5 ca ra cờ)

| STT | Kịch bản kiểm thử giả lập | Số cờ ra | Khoảng frame cờ | Kết luận |
| --- | --- | ---: | --- | --- |
| S1 | `mattrai` nhắm 6 frame (10–15, EAR ≈ 0.025) nhưng `eye=open` | 1 | `10-15` | Đạt |
| S2 | `matphai` nhắm đúng ngưỡng 5 frame (5–9, EAR ≈ 0.0375) nhưng `eye=open` | 1 | `5-9` | Đạt |
| S3 | Người đeo kính (trung vị EAR mở = 0.15), 6 frame (8–13) tụt còn 0.04 (`< 0.45 × 0.15`) khi `eye=open` | 1 | `8-13` | Đạt |
| S4 | Loá điểm mắt `mattrai` 7 frame cuối clip (13–19, EAR = 0.02) khi `eye=open` | 1 | `13-19` | Đạt |
| S5 | `mattrai` có EAR = 0.05 trong 5 frame (2–6) khi `eye=open` | 1 | `2-6` | Đạt |

→ **Tổng bộ SAI:** **5/5 ca ra cờ** (5 cờ).

### Bộ 5 ca ĐÚNG hợp lệ (kỳ vọng: 0/5 ca ra cờ)

| STT | Kịch bản kiểm thử giả lập | Số cờ ra | Kết luận |
| --- | --- | ---: | --- |
| D1 | Mắt mở bình thường toàn clip 20 frame (`eye=open`, EAR = 0.30) | 0 | Đạt |
| D2 | Chớp mắt ngắn 3 frame (`< 5` frame) có EAR thấp khi `eye=open` | 0 | Đạt |
| D3 | Người đeo kính có EAR mở thấp ổn định cả clip (EAR = 0.15, `eye=open`) | 0 | Đạt |
| D4 | Nhắm mắt thật 8 frame (EAR = 0.025) và nhãn `eye=closed` gán đúng | 0 | Đạt |
| D5 | Thiếu điểm (`outside=1`) trong 6 frame liên tiếp khi `eye=open` (không ép EAR = 0) | 0 | Đạt |

→ **Tổng bộ ĐÚNG:** **0/5 ca ra cờ** (0 cờ nhầm).
