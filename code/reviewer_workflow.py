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
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from lab20 import cvat_io  # noqa: E402
from lab20.geometry import greedy_match, similarity  # noqa: E402


def clip_id(path):
    m = re.search(r"_(c\d{2})_", Path(path).stem)
    return m.group(1) if m else Path(path).stem


def source_role(path):
    """Separate candidates, annotator exports, gold, and backups by filename."""
    stem = Path(path).stem.lower()
    if "backup" in stem or "bak" in stem:
        return "backup"
    if "gold" in stem:
        return "gold"
    if "prelabel" in stem or "candidate" in stem:
        return "ai_generated"
    if re.search(r"_(ann|annotator)[a-z0-9-]*$", stem):
        return "annotator_export_unverified"
    return "unknown"


def read_annotations(paths):
    paths = [Path(p) for p in paths]
    clips = {clip_id(p) for p in paths}
    if len(clips) != 1:
        raise SystemExit(f"Refusing cross-clip comparison: {sorted(clips)}")
    roles = {source_role(p) for p in paths}
    if len(roles) != 1 or "unknown" in roles or "backup" in roles or "gold" in roles or "ai_generated" in roles:
        raise SystemExit(f"Compare only like-for-like annotator exports; source roles={sorted(roles)}")
    loaded = [(p, cvat_io.load(p)) for p in paths]
    sizes = {(a.n_frames, a.width, a.height) for _, a in loaded}
    if len(sizes) != 1:
        raise SystemExit(f"Inconsistent frame indexing or image dimensions: {sorted(sizes)}")
    for path, ann in loaded:
        validate_annotation(path, ann)
    return loaded


def _segments_intersect(a, b, c, d):
    def orient(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    o1, o2, o3, o4 = orient(a,b,c), orient(a,b,d), orient(c,d,a), orient(c,d,b)
    return o1 * o2 < 0 and o3 * o4 < 0


def validate_annotation(path, ann):
    errors = []
    known_labels = {"lane", "drivable", "traffic_light", "traffic_sign", "crosswalk",
                    "road_curb", "stop_line", "road_arrow", "road_text"}
    for track in ann.tracks.values():
        if track.label not in known_labels:
            errors.append(f"track {track.id}: unknown label {track.label}")
        for frame, shape in track.shapes.items():
            if not (0 <= frame < ann.n_frames):
                errors.append(f"track {track.id}: frame {frame} outside [0,{ann.n_frames})")
            if len(shape.points) < (3 if shape.kind == "polygon" else 2):
                errors.append(f"track {track.id} frame {frame}: too few points")
            for x, y in shape.points:
                if not (0 <= x <= ann.width and 0 <= y <= ann.height):
                    errors.append(f"track {track.id} frame {frame}: point outside image ({x:.1f},{y:.1f})")
            if track.label == "lane":
                allowed = {"position": {"L1", "R1", "L2", "R2", "other"},
                           "style": {"solid", "dashed"}, "color": {"white", "yellow", "other"},
                           "kind": {"single", "double"}}
                for name, values in allowed.items():
                    if shape.attrs.get(name) not in values:
                        errors.append(f"track {track.id} frame {frame}: invalid lane {name}={shape.attrs.get(name)!r}")
            elif track.label == "drivable" and shape.attrs.get("area_type") not in {"direct", "alternative"}:
                errors.append(f"track {track.id} frame {frame}: invalid area_type")
            if track.label == "traffic_light":
                allowed = {"color": {"red", "yellow", "green", "off", "unknown"},
                           "type": {"vehicle", "pedestrian", "beacon"},
                           "facing": {"front", "side", "back"}}
                for name, values in allowed.items():
                    if shape.attrs.get(name) not in values:
                        errors.append(f"track {track.id} frame {frame}: invalid traffic_light {name}")
            if track.label == "traffic_sign":
                if shape.attrs.get("group") not in {"prohibitory", "mandatory", "warning", "information", "supplementary", "other"} or shape.attrs.get("facing") not in {"front", "side", "back"}:
                    errors.append(f"track {track.id} frame {frame}: invalid traffic_sign attributes")
            if shape.kind == "polygon" and len(shape.points) >= 3:
                edges = list(zip(shape.points, shape.points[1:] + shape.points[:1]))
                n = len(edges)
                if any(_segments_intersect(a,b,c,d) for i,(a,b) in enumerate(edges)
                       for j,(c,d) in enumerate(edges) if abs(i-j) > 1 and not (i == 0 and j == n-1)):
                    errors.append(f"track {track.id} frame {frame}: self-intersecting polygon")
    if errors:
        raise SystemExit(f"Invalid annotation {Path(path).name}: " + "; ".join(errors[:12]))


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
            if sa.kind in ("box", "polygon"):
                score, _ok, _dist = similarity(sa, sb)
                if score < 0.999:
                    has_disagreement = True
                    rows.append((label, "geometry", f"{ta.id}/{tb.id}: IoU {score:.3f}", 2 if score < 0.70 else 1))
            elif dist is not None and dist > 5:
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
    if not paths:
        raise SystemExit("QC sampling requires at least one annotator-reviewed XML source.")
    if any(source_role(p) != "annotator_export_unverified" for p in paths):
        raise SystemExit("QC sampling excludes AI candidates, gold, backups, and unknown XML sources.")
    loaded = [(Path(p), cvat_io.load(p)) for p in paths]
    per_clip_sizes = defaultdict(set)
    for path, ann in loaded:
        validate_annotation(path, ann)
        per_clip_sizes[clip_id(path)].add((ann.n_frames, ann.width, ann.height))
    inconsistent = {clip: dims for clip, dims in per_clip_sizes.items() if len(dims) != 1}
    if inconsistent:
        raise SystemExit(f"Inconsistent indexing/dimensions within clips: {inconsistent}")
    buckets = defaultdict(list)
    seen = set()
    for path, ann in loaded:
        clip = clip_id(path)
        for track in ann.tracks.values():
            for frame in track.frames():
                key = (str(path.resolve()).casefold(), frame, track.id)
                if key in seen:
                    continue
                seen.add(key)
                buckets[(clip, track.label)].append((clip, frame + 1, track.id, track.label, str(path.resolve())))
    pool_size = sum(map(len, buckets.values()))
    if pool_size < count:
        raise SystemExit(f"Only {pool_size} distinct annotation instances available; need {count}.")
    rng = random.Random(seed)
    for items in buckets.values():
        rng.shuffle(items)
    chosen = []
    keys = sorted(buckets)
    while len(chosen) < count:
        progressed = False
        for key in keys:
            if buckets[key] and len(chosen) < count:
                chosen.append(buckets[key].pop())
                progressed = True
        if not progressed:
            break
    fields = ["sample_id", "clip", "frame", "track_id", "label", "source_xml", "review_origin", "error_code", "severity", "note", "checked_by"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for i, (clip, frame, tid, label, src) in enumerate(chosen, 1):
            w.writerow({"sample_id": f"QC-{i:03d}", "clip": clip, "frame": frame,
                        "track_id": tid, "label": label, "source_xml": src,
                        "review_origin": "annotator export; human-review status unverified", "error_code": "", "severity": "",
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
