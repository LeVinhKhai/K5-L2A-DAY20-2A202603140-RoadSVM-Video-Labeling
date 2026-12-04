#!/usr/bin/env python3
"""Task 6 · Áp quy tắc Release / Hold / Rework từ Phiếu QC 2 và viết nháp memo 5 dòng.

Đọc:
  reports/qc2_sheet.csv   (mỗi dòng 1 nhãn đã kiểm; severity: ok / nhẹ / chính / nặng)
  reports/cr_forms.csv    (form đề xuất; status rỗng / Need info = còn chờ duyệt)
  reports/iaa_v0.csv, reports/iaa_v1.csv (nếu có, để điền dòng đồng thuận)
  sources.csv              (đếm clip tự quay / Creative Commons)
Ghi: reports/decision.md (memo 5 dòng, sửa phần "Rủi ro còn lại" bằng tay)

Dùng:
    python3 code/decide.py
"""
from __future__ import annotations

import csv
import datetime as dt
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.config import ROOT, load_config  # noqa: E402
from lab20.decision import decide, read_pending, read_qc  # noqa: E402


def iaa_total(tag):
    p = ROOT / "reports" / f"iaa_{tag}.csv"
    if not p.exists():
        return {}
    return {r["metric"]: r["value"] for r in csv.DictReader(open(p, encoding="utf-8")) if r["clip"] == "TOTAL"}


def num(x, nd=2):
    try:
        return f"{float(x):.{nd}f}"
    except (TypeError, ValueError):
        return "…"


def main():
    cfg = load_config()
    qc_path = ROOT / "reports" / "qc2_sheet.csv"
    if not qc_path.exists():
        sys.exit("Chưa có reports/qc2_sheet.csv")
    qc = read_qc(qc_path)
    pending = read_pending(ROOT / "reports" / "cr_forms.csv")
    verdict, reason, s = decide(qc, pending)

    src = list(csv.DictReader(open(ROOT / "sources.csv", encoding="utf-8-sig"))) if (ROOT / "sources.csv").exists() else []
    src = [r for r in src if (r.get("clip_id") or "").strip()]
    types = Counter((r.get("source_type") or "").strip() for r in src)
    frames = sum(len(list((ROOT / "frames" / r["clip_id"]).glob("*.jpg"))) for r in src if (ROOT / "frames" / r["clip_id"]).exists())
    v0, v1 = iaa_total("v0"), iaa_total("v1")
    codes = Counter(r["error_code"] for r in qc if r["severity"] != "ok" and r["error_code"])

    memo = [
        f"Nhóm: {cfg['team']}  Guideline: v1  Ngày: {dt.date.today():%d/%m/%Y}  Dữ liệu: {len(src)} clip / {frames} frame "
        f"({types.get('tu_quay', 0)} tự quay, {types.get('dashcam_nguoi_than', 0)} dashcam người thân, {types.get('creative_commons', 0)} Creative Commons)",
        f"Mẫu kiểm: {s['n']} nhãn (≥ 60) · lỗi nặng: {s['heavy']} · lỗi chính: {s['major_pct']:.1f}% ({s['major']}) · "
        f"lỗi nhẹ: {s['minor']} · lỗi dữ liệu (QCD): {s['data_errors']}",
        f"Đồng thuận (2 overlap clip): F1 {num(v0.get('f1'))} → {num(v1.get('f1'))}, kappa {num(v0.get('kappa_mean'))} → "
        f"{num(v1.get('kappa_mean'))}, ID switch {num(v0.get('id_switch'), 0)} → {num(v1.get('id_switch'), 0)}",
        f"Quyết định: {verdict} — lý do: {reason}",
        "Rủi ro còn lại: <điền tay: ví dụ cảnh đêm/mưa chưa có, lớp nào kappa còn < 0,8, form nào còn Need info>",
    ]
    md = ["# Memo quyết định", "", "```", *memo, "```", "", "## Lỗi theo mã", ""]
    md += [f"- {k}: {v}" for k, v in sorted(codes.items())] or ["- Không có"]
    (ROOT / "reports" / "decision.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print("-> Đã ghi reports/decision.md (nhớ điền dòng 'Rủi ro còn lại')")


if __name__ == "__main__":
    main()
