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
import os
import subprocess
import sys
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
    return [r for r in csv.DictReader(open(p, encoding="utf-8-sig")) if any((v or "").strip() for v in r.values())]


def iaa(tag):
    p = ROOT / "reports" / f"iaa_{tag}.csv"
    if not p.exists():
        return None
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    tot = {r["metric"]: r["value"] for r in rows if r["clip"] == "TOTAL"}
    kap = [(r["key"], r["value"]) for r in rows if r["metric"] == "kappa" and r["value"] not in ("", None)]
    return tot, kap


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
    r = subprocess.run([sys.executable, str(ROOT / "code" / "check_dataset.py")], capture_output=True, text=True)
    out = r.stdout
    src = csv_rows("sources.csv")
    nclip = len([x for x in src if (x.get("clip_id") or "").strip()])
    nframes = sum(len(list((ROOT / "frames" / x["clip_id"]).glob("*.jpg"))) for x in src
                  if (ROOT / "frames" / x.get("clip_id", "")).exists())
    line("ok" if nclip >= cfg["n_clips"] else "fail", "Số clip trong sources.csv", f"{nclip}/{cfg['n_clips']}", "10; ≥8 vẫn làm tiếp")
    line("ok" if nframes == nclip * cfg["frames_per_clip"] and nclip else "fail", "Tổng số frame", f"{nframes}", f"{nclip}×{cfg['frames_per_clip']}")
    errs = [l[2:] for l in out.split("## Lỗi")[1].split("## Cảnh báo")[0].strip().splitlines() if l.startswith("- ") and l != "- Không có"] if "## Lỗi" in out else []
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
    line("ok" if (g / "guideline_v0.pdf").exists() else ("info" if (g / "guideline_v0.md").exists() else "na"),
         "guideline_v0.pdf", "có" if (g / "guideline_v0.pdf").exists() else "mới có .md, nhớ xuất PDF")
    line("ok" if (g / "guideline_v1.pdf").exists() else "na", "guideline_v1.pdf", "có" if (g / "guideline_v1.pdf").exists() else "chưa")
    cl = (g / "changelog.md").read_text(encoding="utf-8") if (g / "changelog.md").exists() else ""
    ncl = sum(1 for l in cl.splitlines() if l.startswith("|") and "CR-" in l and "| CR-" in l and not l.startswith("| |"))
    line("ok" if ncl >= 1 else "na", "changelog có dòng ghi mã form", f"{ncl} dòng", "≥1")

    # 3. Pre-label
    section("Pre-label (Task 2)")
    pre = list((ROOT / "reports").glob("prelabel_c*.md"))
    line("ok" if pre else "na", "Đã chạy prelabel_acceptance", ", ".join(p.stem for p in pre) or "chưa")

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
    ec = csv_rows("reports/edge_cases.csv")
    forms = [x for x in csv_rows("reports/cr_forms.csv") if (x.get("cr_id") or "").strip()]
    appr = [x for x in forms if (x.get("status") or "").strip().lower() == "approve"]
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
    if qc_p.exists() and csv_rows("reports/qc2_sheet.csv"):
        qc = read_qc(qc_p)
        pending = read_pending(ROOT / "reports" / "cr_forms.csv")
        verdict, reason, s = decide(qc, pending)
        line("ok" if s["n"] >= MIN_SAMPLE else "fail", "Mẫu kiểm (nhãn)", f"{s['n']}", f"≥{MIN_SAMPLE}")
        line("ok" if s["heavy"] == 0 else "fail", "Lỗi nặng", f"{s['heavy']}", "0")
        line("ok" if s["major_pct"] <= 5 else "fail", "Lỗi chính", f"{s['major_pct']:.1f}% ({s['major']})", "≤5%  → 9đ")
        line("info", "Lỗi nhẹ", f"{s['minor']}")
        line("info", "Lỗi dữ liệu (QCD)", f"{s['data_errors']}")
        line("ok" if s["pending"] == 0 else "fail", "Form còn chờ coach duyệt", f"{s['pending']}", "0")
    else:
        line("na", "Phiếu QC 2", "reports/qc2_sheet.csv trống", "≥60 nhãn")
    gold = sorted((ROOT / "cvat_export").glob(f"{team}_*_gold.xml"))
    gc = ROOT / "reports" / "gold_compare.md"
    if gc.exists():
        txt = gc.read_text(encoding="utf-8")
        for l in txt.splitlines():
            if "F1 trung bình so với team-gold" in l or "Điểm F1 (13đ)" in l:
                val = l.split(":**")[-1].strip()
                line("info", l.split("**")[1].rstrip(":"), val)
    else:
        line("na", "So với team-gold", f"{len(gold)} file gold", "make gold")
    dm = ROOT / "reports" / "decision.md"
    dm_txt = dm.read_text(encoding="utf-8") if dm.exists() else ""
    done = bool(dm_txt) and "Tạo tự động" not in dm_txt and "<điền tay" not in dm_txt
    line("ok" if done else "na", "Memo 5 dòng (decision.md)",
         "đã điền đủ" if done else ("còn dòng 'Rủi ro còn lại' chưa điền" if "<điền tay" in dm_txt else "chưa tạo"), "make decide")

    # 7. Slide
    section("6. Slide present (10đ)")
    line("ok" if (ROOT / "present" / "present.pdf").exists() or (ROOT / "present.pdf").exists() else "na", "present.pdf", "")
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
