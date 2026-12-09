"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)

    def test_todo1_hoso_phieu(self):
        phieu_ok = {
            "person_id": "P001", "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
            "rut_lai": "1", "lien_he": "1", "don_vi": "1",
            "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc",
        }
        L = {
            "manifest": [
                {"file": "syn.png", "person_id": "SYN-1", "source": "synth", "consent_id": ""},
                {"file": "ok.mp4", "person_id": "P001", "source": "real", "consent_id": "C001"},
                {"file": "no_id.mp4", "person_id": "P001", "source": "real", "consent_id": ""},
                {"file": "missing.mp4", "person_id": "P001", "source": "real", "consent_id": "C999"},
                {"file": "wrong_person.mp4", "person_id": "P002", "source": "real", "consent_id": "C001"},
                {"file": "withdrawn.mp4", "person_id": "P003", "source": "real", "consent_id": "C003"},
                {"file": "incomplete.mp4", "person_id": "P004", "source": "real", "consent_id": "C004"},
            ],
            "phieu": {
                "C001": phieu_ok,
                "C003": {**phieu_ok, "person_id": "P003", "trang_thai": "da_rut"},
                "C004": {**phieu_ok, "person_id": "P004", "lien_he": "0", "nguoi_tick": "khac"},
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(L)
            got = {(f["doi_tuong"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("no_id.mp4", "thieu_phieu"),
                ("missing.mp4", "phieu_khong_ton_tai"),
                ("wrong_person.mp4", "phieu_sai_nguoi"),
                ("withdrawn.mp4", "phieu_khong_hop_le"),
                ("incomplete.mp4", "phieu_khong_hop_le"),
            })

    def test_todo2_hoso_chia_tap_ma_tran(self):
        L = {
            "manifest": [
                {"file": "s1.png", "person_id": "SYN-1", "source": "synth", "light": "ngay"},
                {"file": "r1.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "r2.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
            ],
            "chia_tap": {"s1.png": "test", "r1.mp4": "train", "r2.mp4": "test"},
            "nguoi": {"P001": {"phu_kien": "khong"}},
            "muc_tieu": {"muc_tieu_moi_o": 2, "hang": ["khong", "kinh"], "cot": ["ngay"]},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(L)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("s1.png", "split", "synth_trong_test"),
                ("P001", "split", "ro_ri_nguoi"),
                ("ma_tran", "kinh|ngay", "o_thieu"),
            })

    def test_hoso_danh_tinh_co_ban_va_nang_cao(self):
        L = {
            "manifest": [
                {"file": "Le_Thi_Hoa_dms02.mp4", "ghi_chu": ""},
                {"file": "cab_2006.mp4", "ghi_chu": "GPS 10.7769,106.7009"},
                {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt"},
                {"file": "tran.thi.binh_01.mp4", "ghi_chu": "10.7769,106.7009"},
                {"file": "cab_3000.mp4", "ghi_chu": "xe 30A-512.34"},
            ]
        }
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(L)
            qc.tuychon_danh_tinh_nang_cao(L)
            got = {(f["doi_tuong"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("Le_Thi_Hoa_dms02.mp4", "danh_tinh_ten"),
                ("cab_2006.mp4", "danh_tinh_gps"),
                ("tran.thi.binh_01.mp4", "danh_tinh_ten_nang_cao"),
                ("tran.thi.binh_01.mp4", "danh_tinh_gps_nang_cao"),
                ("cab_3000.mp4", "danh_tinh_bien_so"),
            })


class DmsRulesTest(unittest.TestCase):
    def collect(self, checker, **data):
        with patch.object(qc, "FLAGS", []):
            checker(data)
            return deepcopy(qc.FLAGS)

    def frame(self, number, **labels):
        return {"frame": str(number), "eye": "open", "mouth": "closed",
                "head": "front", "gaze": "road", **labels}

    def event(self, number, start, end, kind="yawn"):
        return {"row": str(number), "start": str(start), "end": str(end), "event": kind}

    def test_event_frame_half_threshold_and_short_event(self):
        for count, expected in ((15, 0), (14, 1)):
            frames = [self.frame(i, mouth="yawn" if i < count else "closed") for i in range(30)]
            flags = self.collect(qc.todo3_dms_su_kien_vs_frame,
                                 frames={"A": frames}, events={"A": [self.event(1, 0, 29)]})
            self.assertEqual(sum(f["quy_tac"] == "su_kien_vs_frame" for f in flags), expected)
        flags = self.collect(qc.todo3_dms_su_kien_vs_frame,
                             frames={"A": [self.frame(i) for i in range(6)]},
                             events={"A": [self.event(1, 0, 5, "eyes_closed")]})
        self.assertEqual(flags, [])

    def test_missing_event_duration_coverage_and_reversed_interval(self):
        for length, covered, expected in ((29, 0, 0), (30, 15, 0), (30, 14, 1)):
            with self.subTest(length=length, covered=covered):
                events = [self.event(1, 100, 99 + covered)] if covered else []
                flags = self.collect(qc.todo3_dms_su_kien_vs_frame,
                                     frames={"A": [self.frame(i, mouth="yawn")
                                                   for i in range(100, 100 + length)]},
                                     events={"A": events})
                self.assertEqual(sum(f["quy_tac"] == "frame_thieu_su_kien" for f in flags), expected)
        flags = self.collect(qc.todo3_dms_su_kien_vs_frame,
                             frames={"A": [self.frame(i, gaze="phone") for i in range(100, 130)]},
                             events={"A": [self.event(1, 129, 100, "phone")]})
        self.assertEqual(flags, [])

    def test_invalid_labels_group_without_bridging_valid_frame(self):
        rows = [self.frame(0, eye="OPEN"), self.frame(1, eye="OPEN"), self.frame(2),
                self.frame(3, eye="OPEN"), self.frame(4), self.frame(5, gaze="")]
        flags = self.collect(qc.todo3_dms_su_kien_vs_frame, frames={"A": rows}, events={})
        self.assertEqual({f["vi_tri"] for f in flags}, {"0-1", "3-3", "5-5"})
        self.assertTrue(all(f["quy_tac"] == "gia_tri_khong_hop_le" for f in flags))

    def test_overlaps_respect_endpoints_type_clip_and_invalid_interval(self):
        cases = [
            ({"A": [self.event(1, 10, 50), self.event(2, 40, 80)]}, ["40-50"]),
            ({"A": [self.event(1, 10, 40), self.event(2, 40, 70)]}, ["40-40"]),
            ({"A": [self.event(1, 10, 100), self.event(2, 30, 60)]}, ["30-60"]),
            ({"A": [self.event(1, 10, 40), self.event(2, 41, 80)]}, []),
            ({"A": [self.event(1, 10, 50), self.event(2, 10, 50, "phone")]}, []),
            ({"A": [self.event(1, 10, 50)], "B": [self.event(2, 10, 50)]}, []),
            ({"A": [self.event(1, 50, 10), self.event(2, 20, 60)]}, []),
        ]
        for events, expected in cases:
            with self.subTest(events=events):
                flags = self.collect(qc.todo3_dms_su_kien_vs_frame, frames={}, events=events)
                self.assertEqual([f["vi_tri"] for f in flags], expected)

    def ear_data(self, base=0.30, low=0.025, start=2, end=6,
                 side="mattrai", eye="open", missing=False):
        data = {"frames": {"A": []}, "diem": defaultdict(list)}
        for frame in range(20):
            active = start <= frame <= end
            data["frames"]["A"].append(self.frame(frame, eye=eye if active else "open"))
            for name, offset in (("mattrai", 100), ("matphai", 200)):
                value = low if active and name == side else base
                cfg = qc.EAR_DIEM[name]
                coords = {cfg["khoe"][0]: (offset, 100), cfg["khoe"][1]: (offset + 10, 100)}
                for x, (upper, lower) in zip((3, 7), cfg["cap"]):
                    coords[upper] = (offset + x, 100 - 5 * value)
                    coords[lower] = (offset + x, 100 + 5 * value)
                for point, (x, y) in coords.items():
                    data["diem"][("A", frame)].append({
                        "point_id": str(point), "x": str(x), "y": str(y), "occluded": "0",
                        "outside": "1" if active and missing and name == side else "0"})
        return data

    def test_ear_five_incorrect_cases(self):
        cases = [
            (dict(start=10, end=15), "10-15", "mattrai"),
            (dict(start=5, end=9, side="matphai", low=0.0375), "5-9", "matphai"),
            (dict(base=0.15, low=0.04, start=8, end=13), "8-13", "mattrai"),
            (dict(low=0.02, start=13, end=19), "13-19", "mattrai"),
            (dict(low=0.05, start=2, end=6), "2-6", "mattrai"),
        ]
        for args, position, side in cases:
            with self.subTest(args=args):
                flags = self.collect(qc.todo4_dms_ear, **self.ear_data(**args))
                self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags],
                                 [("ear_vs_nhan", position)])
                self.assertTrue(flags[0]["chi_tiet"].startswith(side + ":"))

    def test_ear_five_valid_cases(self):
        for args in (dict(low=0.30), dict(start=2, end=4), dict(base=0.15, low=0.15),
                     dict(start=2, end=9, eye="closed"), dict(start=2, end=7, missing=True)):
            with self.subTest(args=args):
                self.assertEqual(self.collect(qc.todo4_dms_ear, **self.ear_data(**args)), [])

    def test_ear_missing_frame_breaks_run_and_clips_have_separate_baselines(self):
        data = self.ear_data(start=2, end=7)
        data["frames"]["A"] = [r for r in data["frames"]["A"] if r["frame"] != "4"]
        self.assertEqual(self.collect(qc.todo4_dms_ear, **data), [])
        data = self.ear_data(low=0.30)
        other = self.ear_data(base=0.05, low=0.05)
        data["frames"]["B"] = other["frames"]["A"]
        data["diem"].update({("B", f): rows for (_, f), rows in other["diem"].items()})
        self.assertEqual(self.collect(qc.todo4_dms_ear, **data), [])

    def face_points(self, group="F1"):
        points = []
        for name, ids in qc.SKELETON.items():
            x = 10 if name.endswith("trai") else 100 if name.endswith("phai") else 50
            points.extend({"group": group, "skeleton": name, "point_id": str(p),
                           "x": str(x), "y": "100", "occluded": "0", "outside": "0"} for p in ids)
        return points

    def structure_flags(self, points, frames=(0,)):
        return self.collect(qc.todo5_bai3_cau_truc,
                            frames={"A": [self.frame(f) for f in frames]},
                            diem={("A", f): deepcopy(points) for f in frames})

    def test_structure_duplicate_id_is_scoped_to_group(self):
        points = self.face_points()
        self.assertEqual(self.structure_flags(points + self.face_points("F2")), [])
        flags = self.structure_flags(points + [deepcopy(points[20])], frames=(0, 1, 3))
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags],
                         [("trung_point_id", "0-1"), ("trung_point_id", "3-3")])

    def test_structure_missing_skeleton_and_entire_frame(self):
        points = [p for p in self.face_points() if p["skeleton"] != "longmayphai"]
        flags = self.structure_flags(points)
        self.assertEqual([f["quy_tac"] for f in flags], ["thieu_skeleton"])
        flags = self.collect(qc.todo5_bai3_cau_truc, frames={"A": [self.frame(0)]}, diem={})
        self.assertEqual(len(flags), len(qc.SKELETON))
        self.assertTrue(all(f["quy_tac"] == "thieu_skeleton" for f in flags))

    def test_structure_outside_points_exist_and_conflicting_states_are_flagged(self):
        points = self.face_points()
        for p in points:
            if p["skeleton"] in ("moingoai", "moitrong"):
                p.update(x="", y="", outside="1")
        self.assertEqual(self.structure_flags(points), [])
        points[27].update(occluded="1", outside="1")
        flags = self.structure_flags(points)
        self.assertEqual([f["quy_tac"] for f in flags], ["occ_va_out"])

    def test_structure_missing_one_point_is_not_missing_whole_skeleton(self):
        points = [p for p in self.face_points() if p["point_id"] != "21"]
        self.assertEqual(self.structure_flags(points), [])

    def test_structure_left_right_pairs(self):
        for pair in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            with self.subTest(pair=pair):
                points = self.face_points()
                for p in points:
                    if p["skeleton"] == pair[0]:
                        p["x"] = "110"
                    elif p["skeleton"] == pair[1]:
                        p["x"] = "10"
                flags = self.structure_flags(points, frames=(0, 1))
                self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags],
                                 [("dao_trai_phai", "0-1")])


if __name__ == "__main__":
    unittest.main()
