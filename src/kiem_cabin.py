"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
O_TICK_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
_TEN_CO_BAN_RE = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
_GPS_CO_CHU_RE = re.compile(r"(?i)\bgps\b[^0-9\-+]*-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
_TEN_NANG_CAO_RE = re.compile(
    r"(?<![A-Za-z0-9])"
    r"(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)"
    r"(?:[._][a-z]{2,}){2}"
    r"(?![A-Za-z])"
)
_TOA_DO_RE = re.compile(r"-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
_BIEN_SO_RE = re.compile(r"\b\d{2}[A-Z]\d?-\d{3}\.?\d{2}\b")


def _cot_khop(row, pattern):
    """Trả về tên cột ('file', 'ghi_chu' hoặc 'file+ghi_chu') có khớp pattern."""
    cols = [col for col in ("file", "ghi_chu") if pattern.search(row[col])]
    return "+".join(cols)


def hoso_danh_tinh_co_ban(L):
    """Kiểm tra tên thật dạng Ho_Ten và toạ độ có chữ GPS (tránh cờ nhầm 'GPS tắt')."""
    for r in L["manifest"]:
        if col := _cot_khop(r, _TEN_CO_BAN_RE):
            flag("hoso", r["file"], col, "danh_tinh_ten", "cao", "Ô 2", "tên thật trong metadata")
        if col := _cot_khop(r, _GPS_CO_CHU_RE):
            flag("hoso", r["file"], col, "danh_tinh_gps", "cao", "Ô 2", "toạ độ GPS trong metadata")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Kiểm tra phiếu đồng ý cho toàn bộ clip source=real."""
    for r in L["manifest"]:
        if r["source"].strip() != "real":
            continue
        fname = r["file"].strip()
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", fname, "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", fname, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"không thấy phiếu {cid} trong phieu_dong_y.csv")
            continue
        if p["person_id"].strip() != r["person_id"].strip():
            flag("hoso", fname, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']} != {r['person_id']}")
        ly_do = []
        if p["trang_thai"].strip() != "hieu_luc":
            ly_do.append(f"trang_thai={p['trang_thai']}")
        if p["nguoi_tick"].strip() != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        thieu_tick = [o for o in O_TICK_PHIEU if p[o].strip() != "1"]
        if thieu_tick:
            ly_do.append("thiếu tick " + ",".join(thieu_tick))
        if ly_do:
            flag("hoso", fname, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3). Kiểm tra chia tập (synthetic ở test, rò rỉ người) và ma trận phủ."""
    person_splits = defaultdict(set)
    dem = Counter()
    for r in L["manifest"]:
        fname = r["file"].strip()
        pid = r["person_id"].strip()
        src = r["source"].strip()
        sp = L["chia_tap"].get(fname, "").strip()
        if sp:
            if src != "real" and sp == "test":
                flag("hoso", fname, "split", "synth_trong_test", "cao", "Ô 3",
                     f"dữ liệu {src} nằm ở tập test")
            if pid:
                person_splits[pid].add(sp)
        if src == "real" and pid in L["nguoi"]:
            dem[(L["nguoi"][pid]["phu_kien"].strip(), r["light"].strip())] += 1

    for pid, sps in sorted(person_splits.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở cả train và test")

    muc_tieu = L["muc_tieu"]
    target = int(muc_tieu["muc_tieu_moi_o"])
    for pk in muc_tieu["hang"]:
        for lg in muc_tieu["cot"]:
            so_clip = dem[(pk, lg)]
            if so_clip < target:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lg}: {so_clip} clip thật < mục tiêu {target}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # a) Đối chiếu nhãn frame trong từng sự kiện, tính cả start và end.
    nhan_su_kien = {"eyes_closed": ("eye", "closed"),
                    "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, evs in L["events"].items():
        frames = L["frames"].get(clip, [])
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or ten not in nhan_su_kien:
                continue
            # Sự kiện quá ngắn đã được dms_bang_su_kien báo riêng.
            if t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue
            doan = [r for r in frames if s <= int(r["frame"]) <= t]
            if not doan:
                continue
            cot, nhan = nhan_su_kien[ten]
            if ten == "eyes_closed":
                so_mo = sum(r["eye"] == "open" for r in doan)
                lech = so_mo > 0
                chi_tiet = f"dòng {e['row']}: eyes_closed có {so_mo} frame eye=open"
            else:
                so_khop = sum(r[cot] == nhan for r in doan)
                so_frame = t - s + 1
                lech = 2 * so_khop < so_frame
                chi_tiet = (f"dòng {e['row']}: {ten} có {so_khop}/{so_frame} frame "
                            f"{cot}={nhan}, cần ít nhất một nửa")
            if lech:
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", chi_tiet)

    # b) Tìm đoạn nhãn liên tục theo số frame thực, không nối qua frame bị thiếu.
    for clip, frames in L["frames"].items():
        for ten, (cot, nhan) in nhan_su_kien.items():
            cac_frame = [int(r["frame"]) for r in frames if r[cot] == nhan]
            for s, t in gop_frame(cac_frame):
                so_frame = t - s + 1
                if so_frame < SO_FRAME_TOI_THIEU[ten]:
                    continue
                do_phu = 0
                for e in L["events"].get(clip, []):
                    if e["event"] != ten:
                        continue
                    # Chỉ sắp hai đầu để đối chiếu; khoảng đảo vẫn được báo riêng.
                    a, b = sorted((int(e["start"]), int(e["end"])))
                    giao = max(0, min(t, b) - max(s, a) + 1)
                    do_phu = max(do_phu, giao)
                if 2 * do_phu < so_frame:
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={nhan} liên tục {so_frame} frame; sự kiện {ten} "
                         f"phủ nhiều nhất {do_phu}/{so_frame} frame, cần ít nhất một nửa")

    # c) Nhãn frame phải thuộc tập giá trị quy định trong cabin_chuan.py.
    for clip, frames in L["frames"].items():
        nhan_sai = defaultdict(list)
        for r in frames:
            for cot, hop_le in GIA_TRI.items():
                if r[cot] not in hop_le:
                    nhan_sai[(cot, r[cot])].append(int(r["frame"]))
        for (cot, gia_tri), cac_frame in nhan_sai.items():
            for s, t in gop_frame(cac_frame):
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot}={gia_tri!r} ngoài tập hợp lệ: {', '.join(GIA_TRI[cot])}")

    # d) Mỗi cặp sự kiện cùng loại trong cùng clip chỉ được so sánh một lần.
    for clip, evs in L["events"].items():
        for i, e1 in enumerate(evs):
            s1, t1 = int(e1["start"]), int(e1["end"])
            if t1 < s1:
                continue
            for e2 in evs[i + 1:]:
                if e1["event"] != e2["event"]:
                    continue
                s2, t2 = int(e2["start"]), int(e2["end"])
                if t2 < s2:
                    continue
                s, t = max(s1, s2), min(t1, t2)
                if s <= t:
                    flag("dms", clip, f"{s}-{t}", "chong_lan", "cao", "DMS",
                         f"dòng {e1['row']} và {e2['row']}: hai sự kiện {e1['event']} "
                         f"chồng nhau tại frame {s}-{t}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        diem_mo = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"]))
                   for r in frames if r["eye"] == "open"}
        for mat in ("mattrai", "matphai"):
            ear_mo = {f: ear_mat(diem, mat) for f, diem in diem_mo.items()}
            hop_le = [ear for ear in ear_mo.values() if ear is not None]
            if not hop_le:
                continue
            muc_mo = statistics.median(hop_le)
            if muc_mo <= 0:
                continue
            nguong = 0.45 * muc_mo
            frame_thap = [f for f, ear in ear_mo.items()
                          if ear is not None and ear < nguong]
            for s, t in gop_frame(frame_thap):
                if t - s + 1 >= 5:
                    flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR < {nguong:.4f} trong {t-s+1} frame; "
                         f"trung vị EAR mở của mắt này trong clip là {muc_mo:.4f}; "
                         "cần xem video để phân biệt nhãn mắt sai và điểm mắt sai")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(list)
    cac_frame = set(L["diem"]) | {
        (clip, int(r["frame"])) for clip, frames in L["frames"].items() for r in frames
    }
    for clip, frame in sorted(cac_frame):
        nhom = defaultdict(list)
        for p in L["diem"].get((clip, frame), []):
            nhom[p["group"]].append(p)
        if not nhom:
            nhom["(không có dòng điểm)"] = []
        for group, points in nhom.items():
            dem = Counter(int(p["point_id"]) for p in points)
            for point_id, so_lan in sorted(dem.items()):
                if so_lan > 1:
                    loi[(clip, group, "trung_point_id",
                         f"Point ID {point_id} xuất hiện {so_lan} lần")].append(frame)
            for skeleton, ids in SKELETON.items():
                if not any(point_id in dem for point_id in ids):
                    loi[(clip, group, "thieu_skeleton",
                         f"thiếu toàn bộ skeleton {skeleton}")].append(frame)
            for p in points:
                if p["occluded"] == "1" and p["outside"] == "1":
                    loi[(clip, group, "occ_va_out",
                         f"Point ID {p['point_id']} vừa occluded=1 vừa outside=1")].append(frame)
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                xs = [[float(p["x"]) for p in points
                       if int(p["point_id"]) in SKELETON[ten]
                       and p["x"] != "" and p["outside"] == "0"] for ten in (trai, phai)]
                if xs[0] and xs[1] and statistics.mean(xs[0]) >= statistics.mean(xs[1]):
                    loi[(clip, group, "dao_trai_phai",
                         f"{trai}/{phai}: trung bình x bên trái >= bên phải ảnh")].append(frame)
    for (clip, group, quy_tac, chi_tiet), frames in loi.items():
        for s, t in gop_frame(frames):
            flag("dms", clip, f"{s}-{t}", quy_tac, "cao", "Bài 3", f"group {group}: {chi_tiet}")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def ve_mat_na(a, wh):
        img = Image.new("1", wh, 0)
        d = ImageDraw.Draw(img)
        for poly in a.get("segmentation") or []:
            if len(poly) >= 6:
                d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
        return np.array(img, dtype=bool)

    for img, anns in L["anh"].items():
        wh = kich_thuoc.get(img, (1280, 800))
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        mn = {a["id"]: ve_mat_na(a, wh) for a in day}
        cheo = [a for a in day if a.get("attributes", {}).get("part") == "diagonal"]
        ghe_cheo = {a.get("attributes", {}).get("seat") for a in cheo}

        # a) thắt dây mà ghế không có mặt nạ dây chéo.
        #    Bỏ qua khi: có mặt nạ chéo nằm trong box người (lỗi là seat, không phải thiếu mặt nạ);
        #    hai vai đều không Visible (không thấy dây thì không vẽ được -> lỗi là belt không căn cứ).
        def tam_trong_box(m, p):
            mx, my, mw, mh = m["bbox"]; x, y, w, h = p["bbox"]
            cx, cy = mx + mw / 2, my + mh / 2
            return x <= cx <= x + w and y <= cy <= y + h

        def vai_thay(p):
            pose = L["pose"].get(p["id"], {})
            return any(pose.get(so) and pose[so]["x"] != "" and pose[so]["occluded"] == "0"
                       and pose[so]["outside"] == "0" for so in (6, 7))

        for p in nguoi:
            at = p.get("attributes", {})
            if (at.get("belt") == "fastened" and at.get("seat") and at["seat"] not in ghe_cheo
                    and not any(tam_trong_box(m, p) for m in cheo)
                    and (p["id"] not in L["pose"] or vai_thay(p))):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{at['seat']} belt=fastened nhưng không có mặt nạ diagonal")

        # b) cổ tay Visible nằm trong mặt nạ dây chéo
        for p in nguoi:
            pose = L["pose"].get(p["id"], {})
            for m in cheo:
                for so in (10, 11):
                    r = pose.get(so)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    x, y = int(float(r["x"])), int(float(r["y"]))
                    M = mn[m["id"]]
                    if 0 <= y < M.shape[0] and 0 <= x < M.shape[1] and M[y, x]:
                        flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {so} của person {p['id']} nằm trong mặt nạ dây chéo {m['id']}")
                        break
                else:
                    continue
                break

        # c) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(day)):
            for j in range(i + 1, len(day)):
                A, B = mn[day[i]["id"]], mn[day[j]["id"]]
                nho = min(A.sum(), B.sum())
                if nho and (A & B).sum() / nho > 0.30:
                    flag("oms", img, f"ann={day[i]['id']};{day[j]['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"trùng {(A & B).sum() / nho:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]

    def thay(r):
        return r is not None and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pid = p["id"]
            pose = L["pose"].get(pid)
            if not pose:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            oo = sorted(so for so, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1")
            if oo:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "tb", "Bài 4",
                     "điểm vừa occluded vừa outside: " + ",".join(map(str, oo)))
            vis = [so for so, r in pose.items() if thay(r)]
            scope = {r.get("scope", "") for r in pose.values()}
            if (len(vis) < NGUONG_POSE_VISIBLE and any(so in vis for so in MOC_DAU)
                    and "UNCERTAIN_SCOPE" not in scope):
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {len(vis)}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")
            dao = []
            for r_so, l_so in ((6, 7), (12, 13)):
                R, Lp = pose.get(r_so), pose.get(l_so)
                if R and Lp and R["x"] != "" and Lp["x"] != "" and R["outside"] == "0" and Lp["outside"] == "0":
                    if float(Lp["x"]) >= float(R["x"]):
                        dao.append(f"{l_so}/{r_so}")
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "L (lẻ) không nằm bên trái ảnh: " + ",".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt tên chữ thường/chấm, toạ độ trần không có chữ GPS và biển số xe."""
    for r in L["manifest"]:
        if col := _cot_khop(r, _TEN_NANG_CAO_RE):
            flag("hoso", r["file"], col, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                 "tên dạng chữ thường/chấm trong metadata")
        gps_cols = [col for col in ("file", "ghi_chu")
                    if _TOA_DO_RE.search(r[col]) and not _GPS_CO_CHU_RE.search(r[col])]
        if gps_cols:
            flag("hoso", r["file"], "+".join(gps_cols), "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                 "toạ độ trần không có chữ GPS")
        if col := _cot_khop(r, _BIEN_SO_RE):
            flag("hoso", r["file"], col, "danh_tinh_bien_so", "cao", "Ô 2",
                 "biển số xe trong metadata")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống).

    Repo không quy định ngưỡng MAR tuyệt đối. Ngưỡng thử nghiệm theo từng clip:
    max(3 * trung vị MAR, trung vị MAR + 6 * MAD), trên frame closed/talk có điểm Visible.
    Đây là hàng chờ kiểm tay; có thể lọt nếu phần lớn nhãn tham chiếu đã sai.
    """
    for clip, frames in L["frames"].items():
        values = {}
        for r in frames:
            if r["mouth"] not in ("closed", "talk"):
                continue
            frame = int(r["frame"])
            points = {int(p["point_id"]): (float(p["x"]), float(p["y"]))
                      for p in L["diem"].get((clip, frame), [])
                      if p["outside"] == "0" and p["occluded"] == "0"
                      and p["x"] != "" and p["y"] != ""}
            value = mar(points)
            if value is not None and math.isfinite(value):
                values[frame] = value
        if values:
            median = statistics.median(values.values())
            mad = statistics.median(abs(value - median) for value in values.values())
            threshold = max(3 * median, median + 6 * mad)
            for s, t in gop_frame([frame for frame, value in values.items() if value > threshold]):
                if t - s + 1 >= 10:
                    flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                         f"mouth không phải yawn nhưng MAR > {threshold:.4f} trong {t-s+1} frame; "
                         "ngưỡng thử nghiệm theo clip, cần xem miệng và điểm môi trước khi sửa")

    scenarios = defaultdict(set)
    for r in L["manifest"]:
        clip = os.path.splitext(os.path.basename(r["file"]))[0]
        if clip in L["frames"]:
            scenarios[clip].add(r["scenario"])
    for clip, names in scenarios.items():
        if len(names) != 1:
            continue  # Chưa có một kịch bản duy nhất để đối chiếu.
        scenario = next(iter(names))
        script = L["kich_ban"].get(scenario)
        if not script:
            continue
        text = script["su_kien_ky_vong"].strip()
        if not text:
            continue  # Trống là chưa khai báo, dấu '-' mới có nghĩa là không có sự kiện.
        expected = Counter({kind: 0 for kind in SU_KIEN})
        if text != "-":
            parts = [re.fullmatch(r"(yawn|eyes_closed|phone)\s*=\s*(\d+)", part.strip())
                     for part in text.split(";")]
            if not all(parts) or len({part[1] for part in parts}) != len(parts):
                continue
            expected.update({part[1]: int(part[2]) for part in parts})
        actual = Counter(e["event"] for e in L["events"].get(clip, []))
        differences = [f"{kind}: đã gán {actual[kind]}, kỳ vọng {expected[kind]}"
                       for kind in sorted(set(expected) | set(actual)) if actual[kind] != expected[kind]]
        if differences:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"kịch bản {scenario}: " + "; ".join(differences))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    import numpy as np
    from PIL import Image
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    ten_file = {im["id"]: im["file_name"] for im in L["coco"]["images"]}

    def thay(r):
        return r is not None and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def tam(b):
        return b[0] + b[2] / 2, b[1] + b[3] / 2

    def trong(pt, b):
        return b[0] <= pt[0] <= b[0] + b[2] and b[1] <= pt[1] <= b[1] + b[3]

    def ghe_cua(x, y):
        for s, (x1, y1, x2, y2) in vung.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return s
        return None

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        cheo = [a for a in anns if ten[a["category_id"]] == "seatbelt"
                and a.get("attributes", {}).get("part") == "diagonal"]

        # ann đã có cờ trung_ghe ở ảnh này: lỗi seat đã được hỏi, không cờ trùng
        da_co = {int(i) for f in FLAGS if f["phan"] == "oms" and f["doi_tuong"] == str(img)
                 and f["quy_tac"] == "trung_ghe" for i in f["vi_tri"][4:].split(";")}

        for p in nguoi:
            at = p.get("attributes", {})
            pose = L["pose"].get(p["id"], {})
            # seat theo hông: trung điểm 12–13 (có toạ độ, không Outside) nằm ở vùng ghế khác seat.
            # Bỏ qua trẻ trong box ghế trẻ em (đã do ghe_tre_lech hỏi) và ann đã có cờ trung_ghe.
            h = [pose.get(12), pose.get(13)]
            trong_ghe_tre = at.get("age") == "child" and any(trong(tam(p["bbox"]), g["bbox"]) for g in ghe_tre)
            if (at.get("seat") and p["id"] not in da_co and not trong_ghe_tre
                    and all(r and r["x"] != "" and r["outside"] == "0" for r in h)):
                hx = (float(h[0]["x"]) + float(h[1]["x"])) / 2
                hy = (float(h[0]["y"]) + float(h[1]["y"])) / 2
                s = ghe_cua(hx, hy)
                if s and s != at["seat"]:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng trung điểm hông ({hx:.0f};{hy:.0f}) ở vùng {s}")
            # belt=fastened mà hai vai không Visible và không thấy dây chéo nào trên người
            if (at.get("belt") == "fastened" and pose and not thay(pose.get(6)) and not thay(pose.get(7))
                    and not any(trong(tam(m["bbox"]), p["bbox"]) for m in cheo)):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai không Visible, không thấy dây (nên là unknown)")

        for g in ghe_tre:
            sg = g.get("attributes", {}).get("seat")
            tre = [p for p in nguoi if p.get("attributes", {}).get("age") == "child"
                   and trong(tam(p["bbox"]), g["bbox"])]
            # trẻ nằm trong box ghế trẻ em nhưng khác seat
            for p in tre:
                sp = p.get("attributes", {}).get("seat")
                if sp and sg and sp != sg:
                    flag("oms", img, f"ann={g['id']};{p['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"trẻ {p['id']} seat={sp} nằm trong ghế trẻ em {g['id']} seat={sg}")
            # ghế trẻ em không có trẻ: chỉ cờ khi lòng ghế có vật (độ lệch sáng cao), ghế trống thì bỏ qua
            if not tre and img in ten_file and L.get("lo"):
                duong_dan = os.path.join(L["lo"], "oms", "anh", ten_file[img])
                if os.path.exists(duong_dan):
                    x, y, w, hh = g["bbox"]
                    im = np.asarray(Image.open(duong_dan).convert("L"), dtype=float)
                    long_ghe = im[int(y + hh * 0.15):int(y + hh * 0.85), int(x + w * 0.2):int(x + w * 0.8)]
                    if long_ghe.size and long_ghe.std() > 15:
                        flag("oms", img, f"ann={g['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                             f"ghế trẻ em {sg} có vật bên trong (std={long_ghe.std():.0f}) nhưng không có person child: thiếu nhãn trẻ?")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ).
    Đo tâm các điểm Visible chung của cùng skeleton/group trong tọa độ chuẩn hóa theo hộp mặt.
    """
    loi = defaultdict(list)

    def tam(points):
        return tuple(statistics.mean(p[i] for p in points) for i in (0, 1))

    for clip, frames in L["frames"].items():
        truoc = {}
        for r in sorted(frames, key=lambda row: int(row["frame"])):
            frame = int(r["frame"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            if x2 <= x1 or y2 <= y1:
                continue
            nhom = defaultdict(list)
            for p in L["diem"].get((clip, frame), []):
                nhom[p["group"]].append(p)
            for group, rows in nhom.items():
                dem = Counter(int(p["point_id"]) for p in rows)
                # ID lặp không có tọa độ duy nhất để đo vị trí/dịch chuyển.
                dung_duoc = {int(p["point_id"]): (float(p["x"]), float(p["y"])) for p in rows
                             if dem[int(p["point_id"])] == 1 and p["outside"] == "0"
                             and p["x"] != "" and p["y"] != ""}
                trong_hop = {i: pt for i, pt in dung_duoc.items()
                             if x1 <= pt[0] <= x2 and y1 <= pt[1] <= y2}
                for point_id in dung_duoc.keys() - trong_hop.keys():
                    loi[(clip, group, "diem_ngoai_hop", f"Point ID {point_id} nằm ngoài hộp mặt")].append(frame)
                visible = {int(p["point_id"]) for p in rows if p["occluded"] == "0"}
                points = {i: pt for i, pt in trong_hop.items() if i in visible}
                # Đo trong hệ tọa độ hộp mặt để không nhầm cả khuôn mặt di chuyển với điểm nhảy.
                relative = {i: ((pt[0] - x1) / (x2 - x1), (pt[1] - y1) / (x2 - x1))
                            for i, pt in points.items()}
                centers = {name: tam([points[i] for i in ids if i in points])
                           for name, ids in SKELETON.items() if any(i in points for i in ids)}
                dao = set()
                for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                    if trai in centers and phai in centers and centers[trai][0] >= centers[phai][0]:
                        dao.update((trai, phai))
                prev = truoc.get(group)
                if prev and frame == prev[0] + 1:
                    for name, ids in SKELETON.items():
                        # Không gọi đổi ID trái/phải hay điểm ngoài hộp là skeleton nhảy.
                        chung = [i for i in ids if i in relative and i in prev[1]]
                        if not chung or name in dao or name in prev[2]:
                            continue
                        a, b = tam([prev[1][i] for i in chung]), tam([relative[i] for i in chung])
                        if math.dist(a, b) > 0.10 + 1e-12:  # Dung sai số thực tại biên đúng 10%.
                            loi[(clip, group, "nhay_diem",
                                 f"skeleton {name} dịch chuyển >10% bề rộng mặt giữa hai frame liên tiếp")].append(frame)
                truoc[group] = (frame, relative, dao)
                eyes = [pt for i, pt in points.items() if i in SKELETON["mattrai"] + SKELETON["matphai"]]
                nose = [points[i] for i in SKELETON["songmui"] if i in points]
                mouth = [points[i] for i in SKELETON["moingoai"] if i in points]
                if eyes and nose and mouth and not (tam(eyes)[1] < tam(nose)[1] < tam(mouth)[1]):
                    loi[(clip, group, "thu_tu_doc",
                         "thứ tự dọc mắt < mũi < miệng không thỏa; cần xem tư thế đầu, mặt ngửa có thể hợp lệ")].append(frame)
    for (clip, group, quy_tac, chi_tiet), frames in loi.items():
        for s, t in gop_frame(frames):
            flag("dms", clip, f"{s}-{t}", quy_tac, "thap" if quy_tac == "thu_tu_doc" else "tb",
                 "Bài 3", f"group {group}: {chi_tiet}")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    L["lo"] = a.lo                                     # tuychon_oms_nang_cao cần mở ảnh oms/anh/
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
