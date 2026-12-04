#!/usr/bin/env python3
"""Bảng tổng hợp cuối buổi in ra TERMINAL: từng tiêu chí ĐẠT / CHƯA ĐẠT + số liệu
+ quyết định Release / Hold / Rework, để chép vào report.

Đọc những gì đã có (thiếu thì báo "chưa có"):
  sources.csv, frames/, guideline/, reports/iaa_v0.csv, reports/iaa_v1.csv,
  reports/prelabel_report.md, reports/edge_cases.csv, reports/cr_forms.csv,
  reports/qc2_sheet.csv, cvat_export/*_gold.xml, present/
Ghi thêm bản markdown: reports/summary.md

Dùng:
    python3 code/report.py          # hoặc: make report
"""
from __future__ import annotations

import csv
import io
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.config import ROOT, load_config  # noqa: E402
from lab20.decision import MIN_SAMPLE, decide, read_pending, read_qc  # noqa: E402

COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
G, R, Y, B, X = ("\033[32m", "\033[31m", "\033[33m", "\033[1m", "\033[0m") if COLOR else ("",) * 5

rows_md = []


def line(status, name, value, need=""):
    tag = {"ok": f"{G}ĐẠT      {X}", "fail": f"{R}CHƯA ĐẠT {X}", "na": f"{Y}CHƯA CÓ  {X}", "info": "         "}[status]
    plain = {"ok": "ĐẠT", "fail": "CHƯA ĐẠT", "na": "CHƯA CÓ", "info": ""}[status]
    print(f"  {tag} {name:<38} {value:<30} {('(' + need + ')') if need else ''}")
    rows_md.append(f"| {plain} | {name} | {value} | {need} |")


def section(title):
    print(f"\n{B}{title}{X}")
    rows_md.append(f"| | **{title}** | | |")


def csv_rows(p):
    p = ROOT / p
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig", newline="") as fobj:
        return [r for r in csv.DictReader(fobj) if any((v or "").strip() for v in r.values())]


def iaa(tag):
    p = ROOT / "reports" / f"iaa_{tag}.csv"
    if not p.exists():
        return None
    with p.open(encoding="utf-8", newline="") as fobj:
        rows = list(csv.DictReader(fobj))
    if not rows or not {"tag", "clip", "metric", "key", "value"}.issubset(rows[0]):
        return None
    clip_rows = [r for r in rows if r.get("clip") in {"c02", "c04"} and r.get("tag") == tag]
    clips = {r.get("clip") for r in clip_rows}
    totals = [r for r in rows if r.get("clip") == "TOTAL" and r.get("tag") == tag]
    metrics = {r.get("metric"): r.get("value") for r in totals}
    if not {"c02", "c04"}.issubset(clips) or not {"f1", "id_switch", "flicker"}.issubset(metrics):
        return None
    try:
        if any(not metrics[k] or not _is_number(metrics[k]) for k in ("f1", "id_switch", "flicker")):
            return None
        if not all(any(r.get("metric") == "f1" and r.get("value") and _is_number(r["value"]) for r in clip_rows if r.get("clip") == clip)
                   for clip in ("c02", "c04")):
            return None
        if not 0.0 <= float(metrics["f1"]) <= 1.0 or float(metrics["id_switch"]) < 0 or float(metrics["flicker"]) < 0:
            return None
    except (TypeError, ValueError):
        return None
    tot = {r["metric"]: r["value"] for r in rows if r["clip"] == "TOTAL"}
    kap = [(r["key"], r["value"]) for r in rows if r["metric"] == "kappa" and r["value"] not in ("", None)]
    return tot, kap


def _is_number(value):
    return math.isfinite(float(value))


def _xml_evidence(path):
    """Return (track count, frame count) only for a populated CVAT video 1.1 XML."""
    try:
        root = ET.parse(path).getroot()
        if root.tag != "annotations" or (root.findtext("version") or "").strip() != "1.1":
            return None
        size = int(root.findtext("meta/task/size") or "0")
        tracks = root.findall("track")
        if size <= 0 or not tracks:
            return None
        for track in tracks:
            for shape in track:
                frame = shape.get("frame")
                if frame is not None and not (0 <= int(frame) < size):
                    return None
        return len(tracks), size
    except (ET.ParseError, OSError, TypeError, ValueError):
        return None


def prelabel_acceptance_evidence(root=ROOT, clip="c07"):
    """Validate report metadata and both referenced XMLs; never infer acceptance from a filename."""
    report = root / "reports" / f"prelabel_{clip}.md"
    text = report.read_text(encoding="utf-8") if report.is_file() else ""
    status_match = re.search(r"^Acceptance status:\s*(PROVISIONAL|OFFICIAL)\s*$", text, re.I | re.M)
    if not status_match:
        return "none", "không có trạng thái acceptance có cấu trúc"
    status = status_match.group(1).lower()
    source = root / "cvat_export" / f"teamA_{clip}_prelabel.xml"
    fixed_ref = re.search(r"^-\s*File pre-label:.*?`([^`]+)`\s*$", text, re.I | re.M)
    if not fixed_ref:
        return "none", "thiếu đường dẫn XML đã sửa trong báo cáo"
    fixed_name = Path(fixed_ref.group(1)).name
    fixed = root / "cvat_export" / fixed_name
    if not fixed.is_file():
        fixed = root / "cvat_export" / "candidates" / fixed_name
    source_meta, fixed_meta = _xml_evidence(source), _xml_evidence(fixed)
    if not source_meta or not fixed_meta:
        return "none", "thiếu XML nguồn hoặc XML fixed hợp lệ, có annotation"
    if not re.search(rf"File pre-label:\s*`{re.escape(source.name)}`", text) or fixed.name != fixed_name:
        return "none", "báo cáo không khớp chính xác hai XML được kiểm tra"
    if not re.search(r"^- Model:\s*\S+", text, re.M):
        return "none", "thiếu model inference"
    model = re.search(r"^- Model:\s*(.+)$", text, re.M).group(1).strip().lower()
    if any(token in model for token in ("___", "<", "todo", "unknown", "ghi tên")):
        return "none", "model chỉ là placeholder"
    hashes = re.findall(r"(?i)SHA-256\s+(?:pre-label|fixed):\s*`?([0-9a-f]{64})`?", text)
    if len(hashes) < 2:
        return "none", "thiếu hash để ràng buộc báo cáo với XML"
    import hashlib
    actual = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, fixed)]
    if [h.lower() for h in hashes[:2]] != actual:
        return "none", "hash XML không khớp báo cáo"
    required_rows = ("Giữ (accept)", "Sửa (edit)", "Xoá (delete)", "Bỏ sót (missed", "ID switch trước khi sửa")
    if not all(label in text for label in required_rows):
        return "none", "thiếu bảng kết quả so sánh pre-label"
    examined = re.search(r"Số track pre-label xét:\s*(\d+)", text)
    counts = [re.search(rf"^\| {re.escape(label)}[^|]*\|\s*(\d+)\s*\|", text, re.M) for label in required_rows[:3]]
    missed = re.search(r"^\| Bỏ sót \(missed[^|]*\|\s*(\d+)\s*\|", text, re.M)
    switches = re.search(r"^\| ID switch trước khi sửa \|\s*(\d+)\s*\|", text, re.M)
    if not examined or not all(counts) or not missed or not switches:
        return "none", "bảng acceptance thiếu số liệu đếm hợp lệ"
    n = int(examined.group(1))
    if n <= 0 or n > source_meta[0] or sum(int(m.group(1)) for m in counts) != n:
        return "none", "số track trong báo cáo không khớp XML nguồn"
    if status == "official":
        if not re.search(r"^Human review:\s*COMPLETE\s*$", text, re.I | re.M):
            return "none", "official acceptance thiếu xác nhận human review"
        if not re.search(r"^Reviewed by:\s*\S+", text, re.M) or not re.search(
            r"^Review date:\s*\d{4}-\d{2}-\d{2}\s*$", text, re.M
        ):
            return "none", "official acceptance thiếu người duyệt hoặc ngày duyệt"
        return "official", f"{source_meta[0]}→{fixed_meta[0]} track; hash/model/report khớp"
    return "provisional", f"{source_meta[0]}→{fixed_meta[0]} track; cần human review"


def qc_rows_complete(rows):
    """Only fully attributed, human-checked label rows can enter the QC decision."""
    required = ("sample_id", "clip", "frame", "track_id", "label", "error_code", "severity", "note", "checked_by")
    if not rows:
        return False, "không có dòng QC"
    seen = set()
    for i, row in enumerate(rows, 1):
        missing = [k for k in required if not (row.get(k) or "").strip()]
        if missing:
            return False, f"dòng {i} thiếu {', '.join(missing)}"
        if row["checked_by"].strip().lower() in {"ai", "agent", "codex", "model", "unknown", "todo", "tbd"}:
            return False, f"dòng {i} không có người kiểm xác định"
        identity = tuple(row[k].strip() for k in ("clip", "frame", "track_id", "label"))
        if identity in seen:
            return False, f"dòng {i} lặp nhãn đã lấy mẫu"
        seen.add(identity)
        severity = row["severity"].strip().lower()
        if severity not in {"nặng", "nang", "critical", "severe", "chính", "chinh", "major", "nhẹ", "nhe", "minor", "ok", "đạt", "dat", "none"}:
            return False, f"dòng {i} có severity không hợp lệ"
    return True, ""


def reviewed_edge_cases(rows):
    """Keep only evidence-backed cases with a documented resolution."""
    required = ("case_id", "clip", "frame", "description", "resolution")
    return [r for r in rows if all((r.get(k) or "").strip() for k in required)]


def submitted_change_requests(rows):
    """Count complete change-request submissions, not placeholder IDs or blank rows."""
    required = ("cr_id", "team", "proposer", "evidence", "current_rule", "problem",
                "proposed_rule", "impact", "status")
    return [r for r in rows if all((r.get(k) or "").strip() for k in required)]


def _complete_memo(text):
    fields = ("Nhóm:", "Mẫu kiểm:", "Đồng thuận", "Quyết định:", "Rủi ro còn lại:")
    if any(field not in text for field in fields):
        return False
    lowered = text.lower()
    return not any(token in lowered for token in ("tạo tự động", "<điền tay", "…", "...", "___", "todo", "tbd"))


def _valid_pdf(path):
    try:
        if path.stat().st_size < 1000:
            return False
        with path.open("rb") as fobj:
            head = fobj.read(8)
            fobj.seek(-2048, 2)
            tail = fobj.read()
        return head.startswith(b"%PDF-") and b"%%EOF" in tail
    except OSError:
        return False


def _gold_evidence(root, team):
    gold = [root / "cvat_export" / f"{team}_{clip}_gold.xml" for clip in ("c02", "c04")]
    if not all(_xml_evidence(p) for p in gold):
        return None
    report = root / "reports" / "gold_compare.md"
    if not report.is_file():
        return None
    text = report.read_text(encoding="utf-8")
    match = re.search(r"F1 trung bình so với team-gold[^\n]*?\*\*([0-9]+(?:\.[0-9]+)?)\*\*", text, re.I)
    if not match or not 0 <= float(match.group(1)) <= 1:
        return None
    return text


def f(x, nd=3):
    try:
        return f"{float(x):.{nd}f}"
    except (TypeError, ValueError):
        return "-"


def main():
    cfg = load_config()
    team = cfg["team"]
    print(f"{B}=== BÁO CÁO TỔNG HỢP LAB DAY 20 · nhóm {team} ==={X}")

    # 1. Dữ liệu
    section("1. Thu thập dữ liệu (10đ)")
    buf = io.StringIO()
    r = subprocess.run(
        [sys.executable, str(ROOT / "code" / "check_dataset.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    out = r.stdout or ""
    src = csv_rows("sources.csv")
    nclip = len([x for x in src if (x.get("clip_id") or "").strip()])
    nframes = sum(len(list((ROOT / "frames" / x["clip_id"]).glob("*.jpg"))) for x in src
                  if (ROOT / "frames" / x.get("clip_id", "")).exists())
    line("ok" if nclip >= cfg["n_clips"] else "fail", "Số clip trong sources.csv", f"{nclip}/{cfg['n_clips']}", "10; ≥8 vẫn làm tiếp")
    line("ok" if nframes == nclip * cfg["frames_per_clip"] and nclip else "fail", "Tổng số frame", f"{nframes}", f"{nclip}×{cfg['frames_per_clip']}")
    errs = [l[2:] for l in out.split("## Lỗi")[1].split("## Cảnh báo")[0].strip().splitlines() if l.startswith("- ") and l != "- Không có"] if "## Lỗi" in out else []
    if r.returncode and not errs:
        errs.append(f"check_dataset.py thoát mã {r.returncode}; không có kết quả kiểm tra hợp lệ")
    qcd25 = [e for e in errs if "QCD-25" in e]
    qcd27 = [e for e in errs if "QCD-27" in e]
    scene = [e for e in errs if "Loại cảnh" in e]
    ovl = [e for e in errs if "overlap" in e]
    line("fail" if qcd25 else "ok", "QCD-25 nguồn & giấy phép", f"{len(qcd25)} lỗi", "0 lỗi")
    line("fail" if qcd27 else "ok", "QCD-27 quy cách frame", f"{len(qcd27)} lỗi", "0 lỗi")
    line("fail" if scene else "ok", "Đủ 4 loại cảnh (mỗi loại ≥2)", "thiếu " + str(len(scene)) + " loại" if scene else "đủ", "≥2 mỗi loại")
    line("fail" if ovl else "ok", "Đúng 2 overlap clip", "sai" if ovl else "2", "2")
    for e in errs[:8]:
        print(f"             - {e}")

    # 2. Guideline
    section("2. Guideline v0 → v1 (10đ)")
    g = ROOT / "guideline"
    v0_pdf = g / "guideline_v0.pdf"
    v1_pdf = g / "guideline_v1.pdf"
    line("ok" if _valid_pdf(v0_pdf) else ("info" if (g / "guideline_v0.md").is_file() else "na"),
         "guideline_v0.pdf", "PDF hợp lệ" if _valid_pdf(v0_pdf) else "mới có .md hoặc PDF rỗng/lỗi")
    line("ok" if _valid_pdf(v1_pdf) else "na", "guideline_v1.pdf", "PDF hợp lệ" if _valid_pdf(v1_pdf) else "chưa có PDF hợp lệ")
    cl = (g / "changelog.md").read_text(encoding="utf-8") if (g / "changelog.md").exists() else ""
    ncl = sum(1 for l in cl.splitlines() if l.startswith("|") and "CR-" in l and "| CR-" in l and not l.startswith("| |"))
    line("ok" if ncl >= 1 else "na", "changelog có dòng ghi mã form", f"{ncl} dòng", "≥1")

    # 3. Pre-label
    section("Pre-label (Task 2)")
    pre_state, pre_detail = prelabel_acceptance_evidence(ROOT, "c07")
    if pre_state == "official":
        line("ok", "Acceptance pre-label chính thức", pre_detail)
    elif pre_state == "provisional":
        line("info", "So sánh pre-label provisional", pre_detail, "chưa phải human acceptance")
    else:
        line("na", "Acceptance pre-label", pre_detail)

    # 4. Đồng thuận
    section("3. Đo đồng thuận (12đ)")
    v0, v1 = iaa("v0"), iaa("v1")
    for tag, v in (("v0", v0), ("v1", v1)):
        if not v:
            line("na", f"Đồng thuận {tag}", "chưa chạy", f"make iaa-{tag}")
            continue
        tot, kap = v
        line("info", f"F1 chung {tag}", f(tot.get("f1")))
        ld = tot.get("line_dist_px")
        line("na" if ld in (None, "") else ("ok" if float(ld) <= 5 else "fail"), f"Độ lệch đường vạch {tag}", f"{f(ld, 1)} px", "≤5 px")
        km = tot.get("kappa_mean")
        line("na" if km in (None, "") else ("ok" if float(km) >= 0.8 else "fail"), f"Kappa TB {tag}", f(km), "≥0,8 tốt; <0,6 sửa quy tắc")
        line("info", f"ID switch {tag}", f(tot.get("id_switch"), 0))
        line("info", f"Flicker {tag}", f(tot.get("flicker"), 0))
        if tot.get("f1") not in (None, "") and float(tot["f1"]) > 0.95:
            print(f"             {Y}⚠ F1 > 0,95: cao bất thường (giữ nguyên pre-label? overlap quá dễ?){X}")
    if v0 and v1:
        d = float(v1[0].get("f1") or 0) - float(v0[0].get("f1") or 0)
        line("info", "F1 v0 → v1", f"{f(v0[0].get('f1'))} → {f(v1[0].get('f1'))} ({d:+.3f})")
    line("ok" if v0 and v1 else "fail", "Có cả v0 và v1", "có" if v0 and v1 else "thiếu", "v0 + v1")

    # 5. Edge case & form
    section("4. Edge case và form (13đ)")
    ec = reviewed_edge_cases(csv_rows("reports/edge_cases.csv"))
    forms = submitted_change_requests(csv_rows("reports/cr_forms.csv"))
    appr = [x for x in forms if (x.get("status") or "").strip().lower() in {"approve", "approved"}
            and (x.get("coach_note") or "").strip()]
    line("ok" if len(ec) >= 5 else "fail", "Edge case có bằng chứng", f"{len(ec)} ca", "≥5")
    line("ok" if len(forms) >= 3 else "fail", "Form đề xuất đã gửi", f"{len(forms)} form", "≥3")
    line("ok" if appr else "fail", "Form được Approve", f"{len(appr)} form", "≥1")
    types = {}
    for x in ec:
        t = (x.get("type_ABCD") or "?").strip().upper() or "?"
        types[t] = types.get(t, 0) + 1
    if types:
        line("info", "Phân loại bất đồng", " · ".join(f"{k}:{v}" for k, v in sorted(types.items())))

    # 6. QC & quyết định
    section("5. Kiểm tra và quyết định (13đ) + Chất lượng nhãn (22đ)")
    qc_p = ROOT / "reports" / "qc2_sheet.csv"
    verdict = None
    qc_rows = csv_rows("reports/qc2_sheet.csv")
    qc_valid, qc_problem = qc_rows_complete(qc_rows)
    if qc_p.exists() and qc_rows and qc_valid:
        qc = read_qc(qc_p)
        pending = read_pending(ROOT / "reports" / "cr_forms.csv")
        verdict, reason, s = decide(qc, pending)
        line("ok" if s["n"] >= MIN_SAMPLE else "fail", "Mẫu kiểm (nhãn)", f"{s['n']}", f"≥{MIN_SAMPLE}")
        line("ok" if s["heavy"] == 0 else "fail", "Lỗi nặng", f"{s['heavy']}", "0")
        line("ok" if s["major_pct"] <= 5 else "fail", "Lỗi chính", f"{s['major_pct']:.1f}% ({s['major']})", "≤5%  → 9đ")
        line("info", "Lỗi nhẹ", f"{s['minor']}")
        line("info", "Lỗi dữ liệu (QCD)", f"{s['data_errors']}")
        line("ok" if s["pending"] == 0 else "fail", "Form còn chờ coach duyệt", f"{s['pending']}", "0")
    elif qc_rows:
        line("na", "Phiếu QC 2", f"chưa đủ provenance: {qc_problem}", "cần người kiểm, severity và note")
    else:
        line("na", "Phiếu QC 2", "reports/qc2_sheet.csv trống", "≥60 nhãn")
    txt = _gold_evidence(ROOT, team)
    if txt:
        for l in txt.splitlines():
            if "F1 trung bình so với team-gold" in l or "Điểm F1 (13đ)" in l:
                val = l.split(":**")[-1].strip()
                line("info", l.split("**")[1].rstrip(":"), val)
    else:
        line("na", "So với team-gold", "thiếu gold XML c02/c04 hoặc report có metric", "gold + gold_compare")
    dm = ROOT / "reports" / "decision.md"
    dm_txt = dm.read_text(encoding="utf-8") if dm.exists() else ""
    done = _complete_memo(dm_txt)
    line("ok" if done else "na", "Memo 5 dòng (decision.md)",
         "đã điền đủ" if done else ("còn dòng 'Rủi ro còn lại' chưa điền" if "<điền tay" in dm_txt else "chưa tạo"), "make decide")

    # 7. Slide
    section("6. Slide present (10đ)")
    slide_pdf = ROOT / "present" / "present.pdf"
    if not slide_pdf.is_file():
        slide_pdf = ROOT / "present.pdf"
    line("ok" if _valid_pdf(slide_pdf) else "na", "present.pdf", "PDF hợp lệ" if _valid_pdf(slide_pdf) else "chưa có nội dung PDF hợp lệ")
    line("ok" if (ROOT / "code").exists() else "fail", "Thư mục code/ (nộp kèm)", "có")

    # Quyết định
    print()
    if verdict:
        col = {"Release": G, "Hold": Y, "Rework": R}.get(verdict, Y)
        print(f"{B}QUYẾT ĐỊNH: {col}{verdict}{X}{B} — {reason}{X}")
        rows_md.append(f"\n**QUYẾT ĐỊNH: {verdict}** — {reason}")
    else:
        print(f"{B}QUYẾT ĐỊNH: {Y}CHƯA ĐỦ DỮ LIỆU{X} — điền reports/qc2_sheet.csv (≥60 nhãn) rồi chạy lại")
        rows_md.append("\n**QUYẾT ĐỊNH: chưa đủ dữ liệu** (chưa có qc2_sheet.csv)")

    md = ["# Tổng hợp", "", "| Trạng thái | Tiêu chí | Số liệu | Yêu cầu |", "|---|---|---|---|"] + rows_md
    (ROOT / "reports" / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("-> Đã ghi reports/summary.md")


if __name__ == "__main__":
    main()
