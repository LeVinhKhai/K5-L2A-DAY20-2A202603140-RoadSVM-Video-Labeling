#!/usr/bin/env python3
"""Turn check_tracks output into a human-review queue without declaring alerts to be errors."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def classify(row):
    code, note = row["code"], row["note"]
    if code == "QCV-23":
        return (
            "geometry/model; possible camera motion",
            "The >10 px median-motion deviation is a heuristic; camera motion or segmentation boundary changes can trigger it.",
            "Inspect this frame and adjacent frames at full size; correct geometry only if it departs from the visible lane/road boundary.",
        )
    if "nối tiếp" in note:
        return (
            "possible ID switch",
            "Adjacent same-class tracks occupy similar positions; visual identity continuity has not been established.",
            "Compare both tracks and intervening frames; merge/renumber only if they depict the same physical object.",
        )
    if "mất từ" in note or "trùng nhau" in note:
        return (
            "possible lifecycle / occlusion / duplicate ID",
            "The checker found a gap or geometric overlap; occlusion and object identity require visual confirmation.",
            "Review the full track timeline and nearby objects; preserve occluded objects per guideline and split only on identity evidence.",
        )
    return (
        "possible lifecycle / model false positive",
        "A short or interior-start/end track may be a real appearance, occlusion, or model fragment.",
        "Review the track start/end and neighboring frames; retain, extend, mark occluded, or remove only with image evidence.",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="reports/check_tracks.csv")
    ap.add_argument("--output", default="reports/c07_warning_audit.csv")
    a = ap.parse_args()
    src, dst = ROOT / a.input, ROOT / a.output
    rows = list(csv.DictReader(src.open(encoding="utf-8-sig", newline="")))
    fields = ["warning_id", "clip", "frame", "track_id", "label", "warning_type", "evidence",
              "root_cause", "proposed_fix", "status"]
    out = []
    for n, row in enumerate(rows, 1):
        clip = row["file"].split("_")[-1]
        clip = "c07" if clip == "prelabel" else clip
        frame = int(row["frame"])
        category, cause, fix = classify(row)
        image = ROOT / "frames" / clip / f"teamA_{clip}_{frame + 1:03d}.jpg"
        evidence = f"{image.relative_to(ROOT).as_posix()} (0-based frame {frame}); {row['note']}; overlay: .tmp_sheet/prelabel_c07_overlay.jpg"
        out.append({
            "warning_id": f"{clip}-W{n:03d}", "clip": clip, "frame": frame,
            "track_id": row["track"], "label": row["label"],
            "warning_type": f"{row['code']}: {category}", "evidence": evidence,
            "root_cause": cause, "proposed_fix": fix,
            "status": "HUMAN REVIEW REQUIRED; no edit justified from checker output alone",
        })
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"Wrote {len(out)} review rows to {dst.relative_to(ROOT)}")
    print("No warning has been classified as a confirmed annotation error.")


if __name__ == "__main__":
    main()
