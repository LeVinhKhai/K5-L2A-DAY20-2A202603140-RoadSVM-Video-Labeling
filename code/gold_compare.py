#!/usr/bin/env python3
"""Task 6 · So bản của từng người gán nhãn với team-gold trên overlap clip,
quy ra điểm "chất lượng nhãn" (13đ theo F1) và gợi ý Release / Hold / Rework.

File gold đặt tên: cvat_export/<team>_<clip>_gold.xml

Dùng:
    python3 code/gold_compare.py --clips c01 c02
Kết quả: reports/gold_compare.md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20 import cvat_io  # noqa: E402
from lab20.config import ROOT, load_config  # noqa: E402
from lab20.decision import decide, read_pending, read_qc  # noqa: E402
from lab20.metrics import compare, label_quality_points  # noqa: E402


def fmt(x, nd=3):
    return "-" if x is None else f"{x:.{nd}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", nargs="+", required=True)
    a = ap.parse_args()
    cfg = load_config()
    team = cfg["team"]
    exp = ROOT / "cvat_export"
    md = ["# So với team-gold", "",
          "| Clip | Người gán | F1 | Precision | Recall | Kappa TB | ID switch |", "|---|---|---|---|---|---|---|"]
    f1s = []
    for c in a.clips:
        gold_p = exp / f"{team}_{c}_gold.xml"
        if not gold_p.exists():
            sys.exit(f"Chưa có {gold_p.relative_to(ROOT)} — Reviewer chốt team-gold trước")
        gold = cvat_io.load(gold_p)
        for f in sorted(exp.glob(f"{team}_{c}_ann*.xml")):
            r = compare(cvat_io.load(f), gold)
            kv = [v["kappa"] for v in r["kappa"].values() if v["kappa"] is not None]
            o = r["overall"]
            f1s.append(o["f1"])
            md.append(f"| {c} | {f.stem.split('_')[-1]} | {fmt(o['f1'])} | {fmt(o['precision'])} | {fmt(o['recall'])} | "
                      f"{fmt(sum(kv) / len(kv) if kv else None)} | {r['id_switch']['total']} |")
    f1m = sum(f1s) / len(f1s) if f1s else None
    md += ["", f"- **F1 trung bình so với team-gold:** {fmt(f1m)}",
           f"- **Điểm F1 (13đ):** {label_quality_points(f1m)} (≤0,50 → 0đ; ≥0,85 → 13đ; ở giữa tính tỉ lệ)", ""]

    qc_path = ROOT / "reports" / "qc2_sheet.csv"
    if qc_path.exists():
        verdict, reason, s = decide(read_qc(qc_path), read_pending(ROOT / "reports" / "cr_forms.csv"))
        md += ["## Gợi ý quyết định (theo qc2_sheet.csv)", "",
               f"- Mẫu kiểm: {s['n']} nhãn · lỗi nặng {s['heavy']} · lỗi chính {s['major_pct']:.1f}% · lỗi nhẹ {s['minor']} · form chờ duyệt {s['pending']}",
               f"- Điểm lỗi chính ≤ 5% (9đ): {'đạt' if s['major_pct'] <= 5 else 'chưa đạt'}",
               f"- **{verdict}** — {reason}", ""]
    else:
        md += ["(Chưa có reports/qc2_sheet.csv nên chưa gợi ý quyết định.)", ""]
    (ROOT / "reports" / "gold_compare.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print("-> Đã ghi reports/gold_compare.md")


if __name__ == "__main__":
    main()
