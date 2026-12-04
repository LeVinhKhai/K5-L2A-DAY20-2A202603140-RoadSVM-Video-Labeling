#!/usr/bin/env python3
"""Task 4 + Task 6 · Đo đồng thuận giữa người gán nhãn trên overlap clip.

Đầu vào: các file CVAT for video 1.1 của cùng 1 clip, mỗi người 1 file.
Chỉ số: F1 theo lớp (IoU >= 0.5; đường vạch ghép theo khoảng cách), độ lệch
đường vạch (px, đạt <= 5), Cohen's kappa theo thuộc tính, ID switch, flicker.
Nhiều hơn 2 người -> tính từng cặp rồi lấy trung bình.

Dùng:
    # cách 1: tự tìm file theo tên  cvat_export/<team>_<clip>_ann*.xml
    python3 code/iaa_video.py --clips c01 c02 --tag v0
    # cách 2: chỉ định file
    python3 code/iaa_video.py --files cvat_export/teamA_c01_ann1.xml cvat_export/teamA_c01_ann2.xml
    # tính tay trên 5 frame cách đều mỗi clip
    python3 code/iaa_video.py --clips c01 c02 --sample 5

Kết quả: in bảng + ghi reports/iaa_<tag>.md và reports/iaa_<tag>.csv
(tag = v0 hoặc v1). Khi đã có cả v0 và v1, chạy thêm:
    python3 code/iaa_video.py --compare v0 v1
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20 import cvat_io  # noqa: E402
from lab20.config import ROOT, load_config  # noqa: E402
from lab20.metrics import attribute_changes, compare  # noqa: E402


def fmt(x, nd=3):
    return "-" if x is None else f"{x:.{nd}f}"


def evaluate_clip(files, sample=None):
    anns = [cvat_io.load(f) for f in files]
    frames = None
    if sample:
        n = max(a.n_frames for a in anns)
        step = max(1, n // sample)
        frames = set(range(0, n, step)[:sample])
    pair_results = []
    for (i, a), (j, b) in itertools.combinations(enumerate(anns), 2):
        r = compare(a, b, frames)
        r["pair"] = (Path(files[i]).stem, Path(files[j]).stem)
        pair_results.append(r)
    flick = []
    for f, a in zip(files, anns):
        ch, fl, det = attribute_changes(a)
        flick.append(dict(file=Path(f).stem, changes=ch, flicker=fl, details=det))
    return anns, pair_results, flick


def summarize(pair_results):
    """Gộp nhiều cặp: trung bình F1 theo lớp, kappa, cộng ID switch."""
    labels = sorted({l for r in pair_results for l in r["per_class"]})
    per_class = {}
    for l in labels:
        vals = [r["per_class"][l] for r in pair_results if l in r["per_class"]]
        f1 = sum(v["f1"] for v in vals) / len(vals)
        lds = [v["line_dist_mean"] for v in vals if v["line_dist_mean"] is not None]
        per_class[l] = dict(f1=f1, n=sum(v["n_a"] + v["n_b"] for v in vals),
                            line_dist=(sum(lds) / len(lds)) if lds else None)
    keys = sorted({k for r in pair_results for k in r["kappa"]})
    kappa = {}
    for k in keys:
        vals = [r["kappa"][k]["kappa"] for r in pair_results if k in r["kappa"] and r["kappa"][k]["kappa"] is not None]
        ns = sum(r["kappa"][k]["n"] for r in pair_results if k in r["kappa"])
        kappa[k] = dict(kappa=(sum(vals) / len(vals)) if vals else None, n=ns)
    f1_all = sum(r["overall"]["f1"] for r in pair_results) / len(pair_results)
    lds = [r["overall"]["line_dist_mean"] for r in pair_results if r["overall"]["line_dist_mean"] is not None]
    kv = [v["kappa"] for v in kappa.values() if v["kappa"] is not None]
    return dict(per_class=per_class, kappa=kappa, f1=f1_all,
                line_dist=(sum(lds) / len(lds)) if lds else None,
                kappa_mean=(sum(kv) / len(kv)) if kv else None,
                id_switch=sum(r["id_switch"]["total"] for r in pair_results))


def find_files(clip, team):
    d = ROOT / "cvat_export"
    fs = sorted(d.glob(f"{team}_{clip}_ann*.xml"))
    return [str(f) for f in fs]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", nargs="*", help="mã overlap clip, vd c01 c02")
    ap.add_argument("--files", nargs="*", help="các file của 1 clip")
    ap.add_argument("--tag", default="v0", help="v0 (Task 4) hoặc v1 (Task 6)")
    ap.add_argument("--sample", type=int, help="chỉ tính N frame cách đều mỗi clip")
    ap.add_argument("--compare", nargs=2, metavar=("V0", "V1"), help="so 2 lần đo đã lưu")
    a = ap.parse_args()
    cfg = load_config()
    rep = ROOT / "reports"
    rep.mkdir(exist_ok=True)

    if a.compare:
        return compare_versions(*a.compare)

    jobs = []
    if a.files:
        jobs.append(("clip", a.files))
    for c in a.clips or []:
        fs = find_files(c, cfg["team"])
        if len(fs) < 2:
            sys.exit(f"{c}: cần >= 2 file cvat_export/{cfg['team']}_{c}_ann*.xml, đang có {len(fs)}")
        jobs.append((c, fs))
    if not jobs:
        ap.error("cần --clips hoặc --files")

    md = [f"# Báo cáo đồng thuận {a.tag}", ""]
    if a.sample:
        md += [f"Tính trên {a.sample} frame cách đều mỗi clip.", ""]
    csv_rows = []
    all_pairs = []
    all_flicker = 0
    for clip, files in jobs:
        anns, pairs, flick = evaluate_clip(files, a.sample)
        all_pairs += pairs
        s = summarize(pairs)
        fl_total = sum(x["flicker"] for x in flick)
        all_flicker += fl_total
        md += [f"## Clip {clip}", "", "Người gán: " + ", ".join(Path(f).stem for f in files), ""]
        md += ["| Lớp | F1 | Số nhãn | Độ lệch vạch (px) | Đạt ≤5px |", "|---|---|---|---|---|"]
        for l, v in s["per_class"].items():
            ok = "-" if v["line_dist"] is None else ("✔" if v["line_dist"] <= 5 else "✘")
            md.append(f"| {l} | {fmt(v['f1'])} | {v['n']} | {fmt(v['line_dist'], 1)} | {ok} |")
            csv_rows.append(dict(tag=a.tag, clip=clip, metric="f1", key=l, value=round(v["f1"], 4)))
            if v["line_dist"] is not None:
                csv_rows.append(dict(tag=a.tag, clip=clip, metric="line_dist_px", key=l, value=round(v["line_dist"], 2)))
        md += ["", "| Lớp · thuộc tính | Cohen's kappa | Số cặp | Đánh giá |", "|---|---|---|---|"]
        for (l, k), v in s["kappa"].items():
            kp = v["kappa"]
            ev = "-" if kp is None else ("tốt (≥0,8)" if kp >= 0.8 else ("cần sửa quy tắc (<0,6)" if kp < 0.6 else "trung bình"))
            md.append(f"| {l} · {k} | {fmt(kp)} | {v['n']} | {ev} |")
            csv_rows.append(dict(tag=a.tag, clip=clip, metric="kappa", key=f"{l}.{k}", value=None if kp is None else round(kp, 4)))
        md += ["", f"- **F1 chung:** {fmt(s['f1'])}", f"- **Độ lệch vạch TB:** {fmt(s['line_dist'], 1)} px",
               f"- **Kappa TB:** {fmt(s['kappa_mean'])}", f"- **ID switch (giữa các người):** {s['id_switch']}",
               f"- **Flicker (A→B→A, B chỉ 1 frame):** " + ", ".join(f"{x['file']}={x['flicker']} (đổi {x['changes']} lần)" for x in flick), ""]
        for x in flick:
            for d in x["details"][:10]:
                md.append(f"  - flicker {x['file']}: track {d['track']} ({d['label']}.{d['attr']}) frame {d['frame']}: {d['seq']}")
        md.append("")
        for k, v in dict(f1=s["f1"], line_dist_px=s["line_dist"], kappa_mean=s["kappa_mean"],
                         id_switch=s["id_switch"], flicker=fl_total).items():
            csv_rows.append(dict(tag=a.tag, clip=clip, metric=k, key="ALL", value=None if v is None else round(v, 4)))

    # 3 chỗ đồng thuận thấp nhất
    low = []
    for r in csv_rows:
        if r["metric"] in ("f1", "kappa") and r["key"] != "ALL" and r["value"] is not None:
            low.append((r["value"], f"{r['clip']} · {r['metric']} · {r['key']}"))
    low.sort()
    md += ["## 3 chỗ đồng thuận thấp nhất (đưa vào Task 5)", ""]
    md += [f"{i}. {name} = {v:.3f}" for i, (v, name) in enumerate(low[:3], 1)] or ["(chưa có)"]
    md.append("")

    tot = summarize(all_pairs)
    md += ["## Tổng 2 overlap clip (điền vào Sheet lớp)", "",
           f"| F1 | Độ lệch vạch (px) | Kappa TB | ID switch | Flicker |", "|---|---|---|---|---|",
           f"| {fmt(tot['f1'])} | {fmt(tot['line_dist'], 1)} | {fmt(tot['kappa_mean'])} | {tot['id_switch']} | {all_flicker} |", ""]
    for k, v in dict(f1=tot["f1"], line_dist_px=tot["line_dist"], kappa_mean=tot["kappa_mean"],
                     id_switch=tot["id_switch"], flicker=all_flicker).items():
        csv_rows.append(dict(tag=a.tag, clip="TOTAL", metric=k, key="ALL", value=None if v is None else round(v, 4)))
    if tot["f1"] > 0.95:
        md.append("> ⚠ F1 > 0,95: đồng thuận cao bất thường — kiểm lại xem cả nhóm có giữ nguyên pre-label hoặc overlap clip quá dễ không.\n")

    (rep / f"iaa_{a.tag}.md").write_text("\n".join(md), encoding="utf-8")
    with open(rep / f"iaa_{a.tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tag", "clip", "metric", "key", "value"])
        w.writeheader()
        w.writerows(csv_rows)
    print("\n".join(md))
    print(f"-> Đã ghi reports/iaa_{a.tag}.md và reports/iaa_{a.tag}.csv")
    print(f"\nKẾT LUẬN {a.tag}:")
    print(f"  F1 chung            {fmt(tot['f1'])}" + ("   ⚠ > 0,95 cao bất thường" if tot['f1'] > 0.95 else ""))
    if tot["line_dist"] is not None:
        print(f"  Độ lệch vạch        {fmt(tot['line_dist'], 1)} px  -> {'ĐẠT' if tot['line_dist'] <= 5 else 'CHƯA ĐẠT'} (≤5 px)")
    if tot["kappa_mean"] is not None:
        k = tot["kappa_mean"]
        print(f"  Kappa TB            {fmt(k)}  -> {'ĐẠT (≥0,8)' if k >= 0.8 else ('CẦN SỬA QUY TẮC (<0,6)' if k < 0.6 else 'TRUNG BÌNH (0,6–0,8)')}")
    print(f"  ID switch           {tot['id_switch']}")
    print(f"  Flicker             {all_flicker}")


def compare_versions(v0, v1):
    rep = ROOT / "reports"

    def load(tag):
        p = rep / f"iaa_{tag}.csv"
        if not p.exists():
            sys.exit(f"Chưa có {p}")
        return {(r["clip"], r["metric"], r["key"]): r["value"] for r in csv.DictReader(open(p, encoding="utf-8"))}
    a, b = load(v0), load(v1)
    md = [f"# Đồng thuận {v0} → {v1}", "", "| Clip | Chỉ số | Mục | " + v0 + " | " + v1 + " | Thay đổi |", "|---|---|---|---|---|---|"]
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        try:
            delta = f"{float(y) - float(x):+.3f}"
        except (TypeError, ValueError):
            delta = "-"
        md.append(f"| {k[0]} | {k[1]} | {k[2]} | {x or '-'} | {y or '-'} | {delta} |")
    (rep / "iaa_report.md").write_text(
        "\n".join(md) + "\n\nChi tiết: [iaa_v0.md](iaa_v0.md), [iaa_v1.md](iaa_v1.md)\n", encoding="utf-8")
    print("\n".join(md))
    print("-> Đã ghi reports/iaa_report.md (nộp file này)")


if __name__ == "__main__":
    main()
