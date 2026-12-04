"""Quy tắc Release / Hold / Rework (mục 7 của đề), xét theo thứ tự:
  1. Mẫu kiểm < 60 nhãn            -> kiểm thêm cho đủ (chưa quyết định)
  2. Có >= 1 lỗi nặng              -> Rework (riêng QCD-25 do thiếu thông tin nguồn -> Hold)
  3. Lỗi chính > 5% số nhãn đã kiểm -> Rework
  4. Còn ca chưa rõ chờ coach duyệt -> Hold
  5. Còn lại                        -> Release
"""
from __future__ import annotations

import csv
from pathlib import Path

MIN_SAMPLE = 60

SEV_ALIASES = {
    "nặng": "nặng", "nang": "nặng", "critical": "nặng", "severe": "nặng",
    "chính": "chính", "chinh": "chính", "major": "chính",
    "nhẹ": "nhẹ", "nhe": "nhẹ", "minor": "nhẹ",
    "": "ok", "ok": "ok", "đạt": "ok", "dat": "ok", "none": "ok",
}


def read_qc(path: Path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    for r in rows:
        r["severity"] = SEV_ALIASES.get((r.get("severity") or "").strip().lower(), (r.get("severity") or "").strip().lower())
        r["error_code"] = (r.get("error_code") or "").strip().upper()
    return rows


def read_pending(path: Path):
    if not path.exists():
        return []
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    return [r for r in rows if (r.get("cr_id") or "").strip()
            and (r.get("status") or "").strip().lower() in ("", "pending", "need info", "chờ", "cho")]


def decide(qc_rows, pending_forms, qcd25_missing_info=None):
    label_rows = [r for r in qc_rows if (r.get("label") or "").strip() and not r["error_code"].startswith("QCD")]
    data_rows = [r for r in qc_rows if r["error_code"].startswith("QCD")]
    n = len(label_rows)
    heavy = [r for r in qc_rows if r["severity"] == "nặng"]
    major = [r for r in label_rows if r["severity"] == "chính"]
    minor = [r for r in qc_rows if r["severity"] == "nhẹ"]
    major_pct = (100.0 * len(major) / n) if n else 0.0
    stats = dict(n=n, heavy=len(heavy), major=len(major), major_pct=major_pct, minor=len(minor),
                 data_errors=len([r for r in data_rows if r["severity"] != "ok"]), pending=len(pending_forms))

    if n < MIN_SAMPLE:
        return "KIỂM THÊM", f"mẫu kiểm mới {n} nhãn (< {MIN_SAMPLE}): kiểm thêm cho đủ rồi chạy lại", stats
    if heavy:
        only_qcd25_info = all(
            r["error_code"] == "QCD-25" and "thiếu" in (r.get("note") or "").lower() for r in heavy)
        if qcd25_missing_info is True or only_qcd25_info:
            return "Hold", f"{len(heavy)} lỗi nặng đều là QCD-25 do thiếu thông tin nguồn: tạm giữ đến khi bổ sung", stats
        codes = ", ".join(sorted({r['error_code'] for r in heavy}))
        return "Rework", f"có {len(heavy)} lỗi nặng ({codes})", stats
    if major_pct > 5.0:
        return "Rework", f"lỗi chính {major_pct:.1f}% > 5% số nhãn đã kiểm", stats
    if pending_forms:
        ids = ", ".join(r["cr_id"] for r in pending_forms)
        return "Hold", f"còn {len(pending_forms)} form chờ coach duyệt ({ids})", stats
    return "Release", f"không có lỗi nặng, lỗi chính {major_pct:.1f}% ≤ 5%, không còn ca chờ duyệt", stats
