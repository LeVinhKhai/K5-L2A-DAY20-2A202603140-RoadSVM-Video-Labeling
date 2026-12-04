#!/usr/bin/env python3
"""Reviewer aids for annotation disagreement queues and reproducible QC sampling.

Compare mode is advisory: it creates visual review overlays and never edits XML.
QC mode creates a blank sheet of sampled annotation instances; a person fills in findings.
"""
from __future__ import annotations

import argparse
import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from lab20 import cvat_io  # noqa: E402
from lab20.geometry import greedy_match  # noqa: E402


def clip_id(path):
    m = re.search(r"_(c\d{2})_", Path(path).stem)
    return m.group(1) if m else Path(path).stem


def read_annotations(paths):
    return [(Path(p), cvat_io.load(p)) for p in paths]


def pair_frame(ann_a, ann_b, frame):
    fa, fb = ann_a.by_frame().get(frame, []), ann_b.by_frame().get(frame, [])
    labels = sorted({t.label for t, _ in fa} | {t.label for t, _ in fb})
    rows, has_disagreement = [], False
    for label in labels:
        aa = [(t, s) for t, s in fa if t.label == label]
        bb = [(t, s) for t, s in fb if t.label == label]
        matches = greedy_match(aa, bb)
        unmatched_a = set(range(len(aa))) - {i for i, *_ in matches}
        unmatched_b = set(range(len(bb))) - {j for _, j, *_ in matches}
        if unmatched_a or unmatched_b:
            has_disagreement = True
            rows.append((label, "missing/extra", f"unmatched {Path(ann_a.path).stem}={len(unmatched_a)}, {Path(ann_b.path).stem}={len(unmatched_b)}", 3))
        for i, j, _score, dist in matches:
            ta, sa = aa[i]; tb, sb = bb[j]
            diffs = sorted(k for k in set(sa.attrs) | set(sb.attrs) if sa.attrs.get(k, "") != sb.attrs.get(k, ""))
            if sa.occluded != sb.occluded:
                diffs.append("occluded")
            if diffs:
                has_disagreement = True
                rows.append((label, "attribute", f"{ta.id}/{tb.id}: {','.join(diffs)}", 2))
            if dist is not None and dist > 5:
                has_disagreement = True
                rows.append((label, "geometry", f"{ta.id}/{tb.id}: line distance {dist:.1f}px", 2 if dist > 20 else 1))
    return rows, has_disagreement


def draw_overlay(image_path, anns, frame, out_path):
    try:
        import cv2
        import numpy as np
    except ImportError as e:
        raise SystemExit("compare overlays require opencv-python and numpy") from e
    img = cv2.imread(str(image_path))
    if img is None:
        return False
    colors = [(40, 80, 255), (50, 220, 60), (255, 140, 20), (220, 40, 220)]
    for index, (path, ann) in enumerate(anns):
        color = colors[index % len(colors)]
        for track, shape in ann.by_frame().get(frame, []):
            pts = np.array([[round(x), round(y)] for x, y in shape.points], dtype=np.int32)
            if len(pts) >= 2:
                cv2.polylines(img, [pts], shape.kind == "polygon", color, 2, cv2.LINE_AA)
                x, y = pts[0]
                cv2.putText(img, f"{path.stem}:{track.id} {track.label}", (x, max(18, y - 4)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img)
    return True


def compare_mode(paths, image_dir, out_dir):
    if len(paths) < 2:
        raise SystemExit("comparison requires at least two annotation XML files")
    anns = read_annotations(paths)
    clip = clip_id(paths[0])
    frames = sorted({f for _, ann in anns for f in ann.by_frame()})
    out_dir.mkdir(parents=True, exist_ok=True)
    queue = []
    for frame in frames:
        frame_rows, pairs_disagree = [], False
        for i in range(len(anns)):
            for j in range(i + 1, len(anns)):
                details, disagree = pair_frame(anns[i][1], anns[j][1], frame)
                pairs_disagree |= disagree
                for label, kind, note, severity in details:
                    frame_rows.append((label, kind, f"{anns[i][0].stem} vs {anns[j][0].stem}: {note}", severity))
        if not pairs_disagree:
            continue
        for label, kind, note, severity in frame_rows:
            queue.append({"clip": clip, "frame": frame + 1, "label": label, "disagreement": kind,
                          "severity_rank": severity, "annotators": note,
                          "status": "HUMAN REVIEW REQUIRED"})
        candidates = sorted(image_dir.glob(f"*{frame + 1:03d}*.jpg"))
        if candidates:
            draw_overlay(candidates[0], anns, frame, out_dir / f"{clip}_frame_{frame + 1:03d}.jpg")
    queue.sort(key=lambda r: (-r["severity_rank"], r["frame"], r["label"], r["disagreement"]))
    target = out_dir / f"{clip}_review_queue.csv"
    fields = ["clip", "frame", "label", "disagreement", "severity_rank", "annotators", "status"]
    with target.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(queue)
    print(f"{len(queue)} disagreement rows; overlays in {out_dir}; queue: {target}")


def qc_mode(paths, count, seed, output):
    pool = []
    for path, ann in read_annotations(paths):
        clip = clip_id(path)
        for track in ann.tracks.values():
            for frame in track.frames():
                pool.append((clip, frame + 1, track.id, track.label, path.name))
    if len(pool) < count:
        raise SystemExit(f"Only {len(pool)} annotation instances available; need {count} (data errors are not labels).")
    chosen = random.Random(seed).sample(pool, count)
    fields = ["sample_id", "clip", "frame", "track_id", "label", "error_code", "severity", "note", "checked_by"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for i, (clip, frame, tid, label, _src) in enumerate(chosen, 1):
            w.writerow({"sample_id": f"QC-{i:03d}", "clip": clip, "frame": frame,
                        "track_id": tid, "label": label, "error_code": "", "severity": "",
                        "note": "", "checked_by": ""})
    print(f"Created {count} blank review rows (seed={seed}) at {output}")
    print("No checked_by, QC outcome, or accuracy result was filled in.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="mode", required=True)
    comp = sub.add_parser("compare", help="make disagreement queue and image overlays")
    comp.add_argument("--files", nargs="+", required=True)
    comp.add_argument("--frames", required=True, help="directory of corresponding clip frames")
    comp.add_argument("--out", default=".tmp_sheet/reviewer")
    qc = sub.add_parser("qc-sample", help="create a seeded, blank label review sheet")
    qc.add_argument("--files", nargs="+", required=True, help="eligible independently annotated XML files")
    qc.add_argument("--count", type=int, default=60)
    qc.add_argument("--seed", type=int, default=2026)
    qc.add_argument("--out", default="reports/qc2_sample_sheet.csv")
    args = ap.parse_args()
    if args.mode == "compare":
        compare_mode(args.files, Path(args.frames), ROOT / args.out)
    else:
        qc_mode(args.files, args.count, args.seed, ROOT / args.out)


if __name__ == "__main__":
    main()
