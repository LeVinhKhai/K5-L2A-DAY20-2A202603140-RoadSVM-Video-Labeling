#!/usr/bin/env python3
"""Task 2 · Đánh giá pre-label: so file pre-label (trước khi sửa) với file đã sửa,
đếm theo track: giữ (accept) / sửa (edit) / xoá (delete) / bỏ sót (missed).

  - giữ:   track pre-label còn trong bản sửa, hình gần như không đổi
           (IoU >= 0.95 hoặc lệch vạch <= 2px) và thuộc tính không đổi ở mọi frame
  - sửa:   track còn nhưng hình hoặc thuộc tính đã chỉnh, hoặc frame bị cắt/thêm
  - xoá:   track pre-label không ghép được với track nào trong bản sửa
  - bỏ sót: track trong bản sửa không ghép được với track pre-label nào (người vẽ thêm)
  - ID switch trước khi sửa: 1 track bản sửa ghép với >= 2 track pre-label (model bị đứt ID)

Dùng:
    python3 code/prelabel_acceptance.py --pre cvat_export/teamA_c03_prelabel.xml \
        --fixed cvat_export/teamA_c03_ann1.xml --model "YOLOP (lane, drivable) + YOLOv8-COCO (light, sign)"
    python3 code/prelabel_acceptance.py ... --first 10   # chỉ xét 10 track đầu (như đề)
Kết quả: reports/prelabel_<clip>.md và cập nhật reports/prelabel_report.md
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20 import cvat_io  # noqa: E402
from lab20.config import ROOT  # noqa: E402
from lab20.geometry import line_distance, similarity, box_iou, poly_iou  # noqa: E402


def shape_identical(sa, sb):
    if sa.kind == "box":
        return box_iou(sa.bbox, sb.bbox) >= 0.95
    if sa.kind == "polygon":
        return poly_iou(sa.points, sb.points, sa.bbox, sb.bbox) >= 0.95
    return line_distance(sa.points, sb.points) <= 2.0


def track_link(tp, tf):
    """Tỉ lệ frame chung mà 2 track ghép được (cùng label)."""
    if tp.label != tf.label:
        return 0.0
    common = set(tp.shapes) & set(tf.shapes)
    if not common:
        return 0.0
    ok = sum(1 for f in common if similarity(tp.shapes[f], tf.shapes[f])[1])
    return ok / len(common)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pre", required=True)
    ap.add_argument("--fixed", required=True)
    ap.add_argument("--model", default="(ghi tên model)")
    ap.add_argument("--first", type=int, help="chỉ xét N track pre-label đầu tiên")
    a = ap.parse_args()
    pre, fix = cvat_io.load(a.pre), cvat_io.load(a.fixed)

    all_pre_tracks = sorted(pre.tracks.values(), key=lambda t: (min(t.shapes), int(t.id) if t.id.isdigit() else 0))
    pre_tracks = all_pre_tracks[:a.first] if a.first else all_pre_tracks

    links = []
    for tp in all_pre_tracks:
        for tf in fix.tracks.values():
            score = track_link(tp, tf)
            if score >= 0.5:
                links.append((score, tp.id, tf.id))
    links.sort(reverse=True)
    pre_to_fix = {}
    fix_to_pre = defaultdict(list)
    for score, pre_id, fixed_id in links:
        if pre_id in pre_to_fix:
            continue
        pre_to_fix[pre_id] = fixed_id
        fix_to_pre[fixed_id].append(pre_id)

    def summarize_tracks(tracks):
        per_label = defaultdict(Counter)
        statuses = {}
        selected_ids = {t.id for t in tracks}
        for tp in tracks:
            fixed_id = pre_to_fix.get(tp.id)
            if fixed_id is None:
                st = "delete"
            else:
                tf = fix.tracks[fixed_id]
                same_frames = set(tp.shapes) == set(tf.shapes)
                same = same_frames and all(
                    shape_identical(tp.shapes[k], tf.shapes[k]) and tp.shapes[k].attrs == tf.shapes[k].attrs
                    for k in tp.shapes)
                st = "accept" if same else "edit"
            statuses[tp.id] = st
            per_label[tp.label][st] += 1

        # A sampled comparison still matches fixed tracks against all source IDs.
        # This prevents out-of-sample source objects from becoming false misses.
        sample_frames = {frame for t in tracks for frame in t.shapes}
        scope_fix = {k for k, t in fix.tracks.items() if set(t.shapes) & sample_frames}
        missed = [k for k in scope_fix if k not in fix_to_pre]
        for k in missed:
            per_label[fix.tracks[k].label]["missed"] += 1
        idsw = sum(max(0, len([pid for pid in pids if pid in selected_ids]) - 1)
                   for pids in fix_to_pre.values())
        return statuses, per_label, missed, idsw

    status, per_label, missed, idsw = summarize_tracks(pre_tracks)
    full_status, full_per_label, full_missed, full_idsw = summarize_tracks(all_pre_tracks)
    tot = Counter(status.values())
    full_tot = Counter(full_status.values())
    n = len(pre_tracks)
    full_n = len(all_pre_tracks)
    pct = lambda x: f"{100 * x / n:.0f}%" if n else "-"
    clip = Path(a.fixed).stem.split("_")[1] if "_" in Path(a.fixed).stem else Path(a.fixed).stem
    pre_hash = hashlib.sha256(Path(a.pre).read_bytes()).hexdigest()
    fixed_hash = hashlib.sha256(Path(a.fixed).read_bytes()).hexdigest()
    md = [f"# Đánh giá pre-label · clip {clip}", "",
          "Acceptance status: PROVISIONAL", "",
          "> So sánh tự động chỉ là kết quả provisional; không xác nhận human review hay nghiệm thu chính thức.", "",
          f"- Model: {a.model}",
          f"- File pre-label: `{Path(a.pre).name}` · file đã sửa: `{Path(a.fixed).name}`",
          f"- SHA-256 pre-label: `{pre_hash}`",
          f"- SHA-256 fixed: `{fixed_hash}`",
          f"- Số track pre-label xét: {n}" + (f" (10 track đầu)" if a.first == 10 else ""), "",
          "| Kết quả | Số track | Tỉ lệ |", "|---|---|---|",
          f"| Giữ (accept) | {tot['accept']} | {pct(tot['accept'])} |",
          f"| Sửa (edit) | {tot['edit']} | {pct(tot['edit'])} |",
          f"| Xoá (delete) | {tot['delete']} | {pct(tot['delete'])} |",
          f"| Bỏ sót (missed, người vẽ thêm) | {len(missed)} | - |",
          f"| ID switch trước khi sửa | {idsw} | - |", "",
          "| Lớp | Giữ | Sửa | Xoá | Bỏ sót |", "|---|---|---|---|---|"]
    for l, c in sorted(per_label.items()):
        md.append(f"| {l} | {c['accept']} | {c['edit']} | {c['delete']} | {c['missed']} |")
    if a.first:
        md += ["", f"## Whole-clip context ({full_n} source tracks; separate from the sample)",
               f"- Accept: {full_tot['accept']} ? edit: {full_tot['edit']} ? delete: {full_tot['delete']}",
               f"- New/unmatched tracks: {len(full_missed)} ? ID switches: {full_idsw}", ""]
    md += ["", "## 3 chỗ model bỏ sót (điền tay, đưa vào edge_cases.csv)", ""]
    for k in missed[:3]:
        t = fix.tracks[k]
        md.append(f"- {clip} track {k} ({t.label}) frame {min(t.shapes)}–{max(t.shapes)}: <mô tả vì sao model bỏ sót>")
    for _ in range(3 - min(3, len(missed))):
        md.append("- <clip, frame, mô tả>")
    md += ["", "## Chốt pre-label cho Round 1 (2 dòng lý do)", "", "1. ", "2. ", ""]
    if tot["edit"] == 0 and tot["delete"] == 0 and n:
        md.append("> ⚠ Tỉ lệ sửa = 0: thường là chưa xem kỹ từng track (xem cảnh báo ở Task 3).\n")

    rep = ROOT / "reports"
    rep.mkdir(exist_ok=True)
    out = rep / f"prelabel_{clip}.md"
    out.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"-> Đã ghi {out.relative_to(ROOT)} (chép phần cần thiết vào reports/prelabel_report.md)")


if __name__ == "__main__":
    main()
