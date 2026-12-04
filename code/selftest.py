#!/usr/bin/env python3
"""Tự kiểm các script bằng dữ liệu giả (không đụng tới dữ liệu thật của nhóm).

Tạo 1 repo tạm, sinh frame giả + file CVAT giả, rồi chạy lần lượt:
check_dataset, prelabel_acceptance, iaa_video (v0, v1, compare), check_tracks,
gold_compare, decide. In PASS/FAIL cho từng bước.

Dùng:
    python3 code/selftest.py
"""
from __future__ import annotations

import csv
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lab20 import cvat_io  # noqa: E402
from lab20.cvat_io import Annotation, Shape, Track  # noqa: E402

W, H, N = 1280, 720, 20


def lane(x0, x1, f, jitter=0.0, rnd=None):
    j = (lambda: rnd.uniform(-jitter, jitter)) if rnd else (lambda: 0.0)
    pts = [(x0 + f * 2 + j(), 720 + j()), (x1 + f * 1 + j(), 420 + j())]
    return Shape(f, "polyline", pts, attrs={"type": "dashed", "color": "white"},
                 bbox=(min(p[0] for p in pts), 420, max(p[0] for p in pts), 720))


def box(x, y, w, h, f, attrs, jitter=0.0, rnd=None, occ=False):
    j = (lambda: rnd.uniform(-jitter, jitter)) if rnd else (lambda: 0.0)
    x1, y1 = x + f * 3 + j(), y + j()
    bb = (x1, y1, x1 + w, y1 + h)
    return Shape(f, "box", [(bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])],
                 occluded=occ, attrs=dict(attrs), bbox=bb)


def poly(f, jitter=0.0, rnd=None):
    j = (lambda: rnd.uniform(-jitter, jitter)) if rnd else (lambda: 0.0)
    pts = [(200 + j(), 720), (560 + j(), 430 + j()), (720 + j(), 430 + j()), (1100 + j(), 720)]
    return Shape(f, "polygon", pts, bbox=(200, 430, 1100, 720))


def make(variant, seed):
    rnd = random.Random(seed)
    a = Annotation(path="", width=W, height=H, n_frames=N)
    jit = 0.0 if variant in ("gold", "pre") else 2.0
    t = Track("1", "lane", "polyline")
    for f in range(N):
        t.shapes[f] = lane(300, 600, f, jit, rnd)
    a.tracks["1"] = t
    t = Track("2", "lane", "polyline")
    for f in range(N):
        t.shapes[f] = lane(1000, 700, f, jit, rnd)
    if variant == "ann2":  # ID switch: vạch bị chia làm 2 track
        t2 = Track("22", "lane", "polyline")
        for f in range(10, N):
            t2.shapes[f] = t.shapes.pop(f)
        a.tracks["22"] = t2
    a.tracks["2"] = t
    t = Track("3", "traffic_light", "box")
    for f in range(N):
        color = "red" if f < 12 else "green"
        if variant == "ann1" and f == 6:
            color = "green"  # flicker red->green->red
        if variant == "ann2" and f >= 12:
            color = "yellow"  # bất đồng thuộc tính
        t.shapes[f] = box(900, 150, 30, 70, f, {"color": color}, jit, rnd)
    a.tracks["3"] = t
    t = Track("4", "drivable", "polygon")
    for f in range(N):
        t.shapes[f] = poly(f, jit * 3, rnd)
    a.tracks["4"] = t
    if variant != "pre":
        t = Track("5", "traffic_sign", "box")  # model bỏ sót biển này
        for f in range(4, N):
            t.shapes[f] = box(150, 200, 40, 40, f, {"group": "cam"}, jit, rnd)
        a.tracks["5"] = t
    if variant == "pre":
        t = Track("9", "traffic_sign", "box")  # model nhận nhầm -> bị xoá
        for f in range(N):
            t.shapes[f] = box(600, 100, 50, 50, f, {"group": "chi_dan"})
        a.tracks["9"] = t
    return a


def run(root, args):
    r = subprocess.run([sys.executable, str(root / "code" / args[0]), *args[1:]],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=root)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    tmp = Path(tempfile.mkdtemp(prefix="lab20_selftest_"))
    root = tmp / "repo"
    shutil.copytree(HERE.parent / "code", root / "code", ignore=shutil.ignore_patterns("__pycache__"))
    (root / "team.json").write_text('{"team": "teamT"}', encoding="utf-8")
    exp = root / "cvat_export"
    exp.mkdir()
    rep = root / "reports"
    rep.mkdir()
    ok_all = True

    def step(name, cond, out=""):
        nonlocal ok_all
        ok_all &= cond
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")
        if not cond:
            print(out[-2000:])

    # dữ liệu
    scenes = ["giao lộ có đèn", "giao lộ có đèn", "vạch rõ", "vạch rõ", "hẻm", "vạch mờ",
              "nhiều biển", "nhiều biển", "vạch rõ", "giao lộ có đèn"]
    with open(root / "sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent", "recorded_date",
                    "location", "start_time", "scene", "conditions", "overlap", "note"])
        for i in range(10):
            w.writerow([f"c{i + 1:02d}", f"v{i + 1:02d}.mp4", "tu_quay", "NVA", "nhóm tự quay", "2026-12-01",
                        "Q1, TP.HCM", "00:00:10", scenes[i], "ngày", "yes" if i < 2 else "", ""])
    have_ffmpeg = shutil.which("ffmpeg") is not None
    if have_ffmpeg:
        for i in range(10):
            d = root / "frames" / f"c{i + 1:02d}"
            d.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                            f"testsrc=size=1280x720:rate=5:duration=4", "-frames:v", "20", "-q:v", "3",
                            str(d / f"teamT_c{i + 1:02d}_%03d.jpg")], check=True)
        code, out = run(root, ["check_dataset.py"])
        step("check_dataset: 10 clip hợp lệ -> không lỗi", code == 0, out)
        (root / "frames" / "c03" / "teamT_c03_020.jpg").unlink()
        code, out = run(root, ["check_dataset.py"])
        step("check_dataset: phát hiện clip thiếu frame (QCD-27)", code == 1 and "c03: có 19 frame" in out, out)
    else:
        print("[SKIP] check_dataset (không có ffmpeg)")

    for clip in ("c01", "c02"):
        for v, seed in (("ann1", 1), ("ann2", 2), ("ann3", 3)):
            cvat_io.dump(make(v, seed + (10 if clip == "c02" else 0)), exp / f"teamT_{clip}_{v}.xml")
        cvat_io.dump(make("gold", 0), exp / f"teamT_{clip}_gold.xml")
    cvat_io.dump(make("pre", 0), exp / "teamT_c03_prelabel.xml")
    cvat_io.dump(make("ann1", 5), exp / "teamT_c03_ann1.xml")

    # đọc/ghi
    a = cvat_io.load(exp / "teamT_c01_ann2.xml")
    step("cvat_io: đọc file CVAT for video 1.1", len(a.tracks) == 6 and a.n_frames == 20)

    code, out = run(root, ["prelabel_acceptance.py", "--pre", "cvat_export/teamT_c03_prelabel.xml",
                           "--fixed", "cvat_export/teamT_c03_ann1.xml", "--model", "test"])
    step("prelabel_acceptance: đếm giữ/sửa/xoá/bỏ sót", code == 0 and "| Xoá (delete) | 1 |" in out
         and "| Bỏ sót (missed, người vẽ thêm) | 1 |" in out, out)
    code, out = run(root, ["prelabel_acceptance.py", "--pre", "cvat_export/teamT_c03_prelabel.xml",
                           "--fixed", "cvat_export/teamT_c03_ann1.xml", "--model", "test", "--first", "1"])
    step("prelabel_acceptance --first scopes sample and whole clip separately",
         code == 0 and "| Bỏ sót (missed, người vẽ thêm) | 1 |" in out
         and "Whole-clip context (5 source tracks" in out and "New/unmatched tracks: 1" in out, out)

    code, out = run(root, ["iaa_video.py", "--clips", "c01", "c02", "--tag", "v0"])
    step("iaa_video v0: chạy và ghi báo cáo", code == 0 and (rep / "iaa_v0.csv").exists(), out)
    step("iaa_video: phát hiện ID switch", "ID switch (giữa các người):** 0" not in out, out)
    step("iaa_video: phát hiện flicker", "ann1=1" in out, out)
    step("iaa_video: kappa thuộc tính màu đèn < 1", "traffic_light · color" in out, out)
    code, out = run(root, ["iaa_video.py", "--clips", "c01", "c02", "--tag", "v1", "--sample", "5"])
    step("iaa_video v1 (--sample 5)", code == 0, out)
    code, out = run(root, ["iaa_video.py", "--compare", "v0", "v1"])
    step("iaa_video --compare v0 v1 -> iaa_report.md", code == 0 and (rep / "iaa_report.md").exists(), out)

    code, out = run(root, ["check_tracks.py", "cvat_export/teamT_c01_ann1.xml", "cvat_export/teamT_c01_ann2.xml"])
    step("check_tracks: phát hiện QCV-22 flicker và QCV-21 nối tiếp", code == 0 and "QCV-22" in out and "QCV-21" in out, out)

    # QC sheet: 60 nhãn, 2 lỗi chính, 1 nhẹ
    with open(rep / "qc2_sheet.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "clip", "frame", "track_id", "label", "error_code", "severity", "note", "checked_by"])
        for i in range(60):
            code_, sev = ("OK", "ok")
            if i in (3, 9):
                code_, sev = "QCV-22", "chính"
            if i == 20:
                code_, sev = "QCV-23", "nhẹ"
            w.writerow([i + 1, "c05", i % 20, i, "lane", code_, sev, "Reviewed against synthetic fixture", "Reviewer R"])
    with open(rep / "cr_forms.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cr_id", "team", "proposer", "evidence", "current_rule", "problem", "proposed_rule", "impact", "status", "coach_note"])
        w.writerow(["CR-T-1", "teamT", "A", "c01 f03", "x", "y", "z", "lane 3 track", "Approve", ""])
    code, out = run(root, ["gold_compare.py", "--clips", "c01", "c02"])
    step("gold_compare: F1 so với gold + điểm 13đ", code == 0 and "Điểm F1 (13đ)" in out, out)
    code, out = run(root, ["decide.py"])
    step("decide: 60 nhãn, 3.3% lỗi chính -> Release", code == 0 and "Quyết định: Release" in out, out)
    with open(rep / "cr_forms.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["CR-T-2", "teamT", "B", "c02 f05", "x", "y", "z", "light", "Need info", ""])
    code, out = run(root, ["decide.py"])
    step("decide: còn form Need info -> Hold", "Quyết định: Hold" in out, out)

    code, out = run(root, ["report.py"])
    step("report summary and decision", code == 0 and "QUY\u1ebeT \u0110\u1ecaNH: Hold" in out and "\u0110\u1ea0T" in out, out)
    code, out = run(root, ["hand_check.py"])
    step("hand_check: ví dụ tính tay khớp code", code == 0, out)

    print("\nKẾT QUẢ:", "TẤT CẢ ĐẠT" if ok_all else "CÓ BƯỚC LỖI")
    print(f"(thư mục tạm: {tmp})")
    shutil.rmtree(tmp, ignore_errors=True) if ok_all else None
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
