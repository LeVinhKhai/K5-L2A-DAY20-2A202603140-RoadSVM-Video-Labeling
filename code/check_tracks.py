#!/usr/bin/env python3
"""Task 3 + Task 6 · Tự kiểm một phần lỗi QCV-21…24 trên 1 (hoặc nhiều) file CVAT for video 1.1.

  QCV-21 (chính) ID: track bị đứt giữa chừng rồi xuất hiện lại; hai track cùng lớp
         chồng nhau gần như hoàn toàn trong nhiều frame (nghi 1 vật 2 ID);
         hai track cùng lớp nối tiếp nhau ở cùng vị trí (nghi đổi ID giữa chừng).
  QCV-22 (chính) Flicker: thuộc tính đổi sang giá trị khác chỉ 1 frame rồi quay về.
  QCV-23 (nhẹ)  Hình vẽ giật: điểm/khung nhảy > 10 px giữa 2 frame liền nhau
         khác hẳn chuyển động trung bình của track (cần người xem lại).
  QCV-24 (chính) Vòng đời: track bắt đầu/kết thúc giữa clip khi vật đang ở xa mép hình
         và không đánh dấu occluded (cần người xem lại); track dài 1 frame.
Chỉ là gợi ý để Reviewer xem lại — kết luận cuối cùng do người kiểm.

Dùng:
    python3 code/check_tracks.py cvat_export/teamA_c03_ann1.xml
    python3 code/check_tracks.py cvat_export/*.xml
Kết quả: reports/check_tracks.md và reports/check_tracks.csv (dán vào qc2_sheet nếu đúng là lỗi)
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20 import cvat_io  # noqa: E402
from lab20.config import ROOT  # noqa: E402
from lab20.geometry import similarity  # noqa: E402
from lab20.metrics import attribute_changes  # noqa: E402

JUMP_PX = 10.0
EDGE_MARGIN = 0.08  # 8% kích thước ảnh tính là "gần mép"


def centroid(s):
    xs = [p[0] for p in s.points]
    ys = [p[1] for p in s.points]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def near_edge(s, W, H):
    if not s.bbox or not W:
        return True
    x1, y1, x2, y2 = s.bbox
    return x1 < W * EDGE_MARGIN or y1 < H * EDGE_MARGIN or x2 > W * (1 - EDGE_MARGIN) or y2 > H * (1 - EDGE_MARGIN)


def check(path):
    ann = cvat_io.load(path)
    W, H, N = ann.width, ann.height, ann.n_frames
    issues = []
    name = Path(path).stem

    def add(code, sev, t, frame, msg):
        issues.append(dict(file=name, code=code, severity=sev, track=t.id if t else "", label=t.label if t else "",
                           frame=frame, note=msg))

    tracks = list(ann.tracks.values())
    for t in tracks:
        fr = t.frames()
        # QCV-21 đứt track
        for a, b in zip(fr, fr[1:]):
            if b - a > 1:
                add("QCV-21", "chính", t, a + 1, f"track mất từ frame {a + 1} đến {b - 1} rồi xuất hiện lại "
                    "(nếu bị che: giữ shape + occluded, nếu vật khác: tách track)")
        # QCV-24 vòng đời
        if len(fr) == 1 and N > 1:
            add("QCV-24", "chính", t, fr[0], "track chỉ có 1 frame")
        s0, s1 = t.shapes[fr[0]], t.shapes[fr[-1]]
        if fr[0] > 0 and not near_edge(s0, W, H) and not s0.occluded:
            add("QCV-24", "chính", t, fr[0], "track bắt đầu giữa clip khi vật ở xa mép hình (vật có sẵn từ trước? hay mới hết bị che?)")
        if fr[-1] < N - 1 and not near_edge(s1, W, H) and not s1.occluded:
            add("QCV-24", "chính", t, fr[-1], "track kết thúc giữa clip khi vật ở xa mép hình (vật còn trong cảnh?)")
        # QCV-23 giật hình
        moves = []
        for a, b in zip(fr, fr[1:]):
            if b == a + 1:
                (xa, ya), (xb, yb) = centroid(t.shapes[a]), centroid(t.shapes[b])
                moves.append((b, xb - xa, yb - ya))
        if len(moves) >= 3:
            mx = sorted(m[1] for m in moves)[len(moves) // 2]
            my = sorted(m[2] for m in moves)[len(moves) // 2]
            for f, dx, dy in moves:
                dev = math.hypot(dx - mx, dy - my)
                if dev > JUMP_PX:
                    add("QCV-23", "nhẹ", t, f, f"nhảy {dev:.0f}px so với chuyển động trung bình của track")
    # QCV-22 flicker
    _, _, det = attribute_changes(ann)
    for d in det:
        t = ann.tracks[d["track"]]
        add("QCV-22", "chính", t, d["frame"], f"flicker {d['attr']}: {d['seq']}")
    # QCV-21 hai track chồng nhau / nối tiếp
    for i, ta in enumerate(tracks):
        for tb in tracks[i + 1:]:
            if ta.label != tb.label:
                continue
            common = set(ta.shapes) & set(tb.shapes)
            if common:
                same = sum(1 for f in common if similarity(ta.shapes[f], tb.shapes[f])[0] >= 0.8)
                if same >= max(2, len(common) // 2):
                    add("QCV-21", "chính", ta, min(common), f"track {ta.id} và {tb.id} trùng nhau {same} frame (1 vật 2 ID?)")
            else:
                for first, second in ((ta, tb), (tb, ta)):
                    end, start = max(first.shapes), min(second.shapes)
                    if 0 < start - end <= 3 and similarity(first.shapes[end], second.shapes[start])[1]:
                        add("QCV-21", "chính", second, start, f"track {second.id} nối tiếp track {first.id} ở cùng vị trí (đổi ID giữa chừng?)")
    return ann, issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    all_issues = []
    md = ["# check_tracks (QCV-21…24) — gợi ý để Reviewer xem lại", ""]
    for f in a.files:
        ann, iss = check(f)
        all_issues += iss
        md += [f"## {Path(f).name}", f"{len(ann.tracks)} track · {ann.n_frames} frame · {len(iss)} chỗ cần xem", ""]
        if iss:
            md += ["| Mã | Mức | Track | Lớp | Frame | Ghi chú |", "|---|---|---|---|---|---|"]
            md += [f"| {i['code']} | {i['severity']} | {i['track']} | {i['label']} | {i['frame']} | {i['note']} |" for i in iss]
        md.append("")
    rep = ROOT / "reports"
    rep.mkdir(exist_ok=True)
    (rep / "check_tracks.md").write_text("\n".join(md), encoding="utf-8")
    with open(rep / "check_tracks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "code", "severity", "track", "label", "frame", "note"])
        w.writeheader()
        w.writerows(all_issues)
    print("\n".join(md))
    print("-> Đã ghi reports/check_tracks.md và reports/check_tracks.csv")


if __name__ == "__main__":
    main()
