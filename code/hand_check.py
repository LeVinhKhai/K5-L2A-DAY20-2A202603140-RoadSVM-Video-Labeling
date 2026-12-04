#!/usr/bin/env python3
"""Kiểm code bằng ví dụ TÍNH TAY nhỏ (đề yêu cầu làm trước khi chạy dữ liệu thật).

Mỗi ví dụ in: cách tính tay -> kết quả tay -> kết quả code -> ĐÚNG/SAI.

Dùng:
    python3 code/hand_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.cvat_io import Annotation, Shape, Track  # noqa: E402
from lab20.geometry import box_iou  # noqa: E402
from lab20.metrics import attribute_changes, cohen_kappa, compare  # noqa: E402

ok_all = True


def show(title, hand, code_val, how):
    global ok_all
    ok = abs(hand - code_val) < 1e-6
    ok_all &= ok
    print(f"[{'ĐÚNG' if ok else 'SAI '}] {title}")
    print(f"       tính tay: {how} = {hand:.4f} · code: {code_val:.4f}\n")


def bx(f, x1, y1, x2, y2, **attrs):
    return Shape(f, "box", [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], attrs=attrs, bbox=(x1, y1, x2, y2))


def ann(tracks):
    a = Annotation(path="", width=1280, height=720, n_frames=7)
    for t in tracks:
        a.tracks[t.id] = t
    return a


# 1. IoU hai khung
# A = (0,0)-(10,10) diện tích 100; B = (5,0)-(15,10) diện tích 100; giao = 5x10 = 50; hợp = 150
show("IoU 2 khung", 50 / 150, box_iou((0, 0, 10, 10), (5, 0, 15, 10)), "giao 50 / hợp (100+100-50)")

# 2. F1 từ số nhãn khớp (giống câu exit ticket)
# Frame 0: người A vẽ 5 biển, người B vẽ 4 biển; 3 cặp chồng nhau IoU >= 0.5
A, B = [], []
for k in range(3):  # 3 cặp khớp (lệch 2px -> IoU cao)
    A.append(Track(f"a{k}", "traffic_sign", "box", {0: bx(0, 100 * k, 0, 100 * k + 50, 50, group="cam")}))
    B.append(Track(f"b{k}", "traffic_sign", "box", {0: bx(0, 100 * k + 2, 0, 100 * k + 52, 50, group="cam")}))
A.append(Track("a3", "traffic_sign", "box", {0: bx(0, 600, 0, 650, 50, group="cam")}))   # chỉ A vẽ
A.append(Track("a4", "traffic_sign", "box", {0: bx(0, 700, 0, 750, 50, group="cam")}))   # chỉ A vẽ
B.append(Track("b3", "traffic_sign", "box", {0: bx(0, 900, 0, 950, 50, group="cam")}))   # chỉ B vẽ
r = compare(ann(A), ann(B))
pc = r["per_class"]["traffic_sign"]
show("Precision (A so với B)", 3 / 5, pc["precision"], "khớp 3 / A vẽ 5")
show("Recall", 3 / 4, pc["recall"], "khớp 3 / B vẽ 4")
show("F1", 2 * 3 / (5 + 4), pc["f1"], "2×khớp / (A + B) = 6/9")

# 3. Flicker trên một chuỗi frame
# màu đèn theo frame 0..6: đỏ đỏ xanh đỏ đỏ xanh xanh
seq = ["red", "red", "green", "red", "red", "green", "green"]
t = Track("L", "traffic_light", "box", {f: bx(f, 0, 0, 20, 50, color=c) for f, c in enumerate(seq)})
changes, flicker, _ = attribute_changes(ann([t]))
show("Số lần đổi màu giữa 2 frame liền nhau", 3, changes, "f1→f2 (đỏ→xanh), f2→f3 (xanh→đỏ), f4→f5 (đỏ→xanh)")
show("Flicker (đổi rồi quay lại ≤ 2 frame)", 1, flicker, "chỉ đỏ→xanh→đỏ ở f1–f3; f4→f5 là đổi thật")

# 4. Cohen's kappa
# 10 cặp màu đèn: 8 giống (5 red-red, 3 green-green), 2 khác (red-green, green-red)
pairs = [("red", "red")] * 5 + [("green", "green")] * 3 + [("red", "green"), ("green", "red")]
po = 8 / 10
pe = (6 / 10) * (6 / 10) + (4 / 10) * (4 / 10)  # A: 6 red 4 green; B: 6 red 4 green
show("Cohen's kappa", (po - pe) / (1 - pe), cohen_kappa(pairs), "(po 0.8 − pe 0.52) / (1 − 0.52)")

# 5. ID switch
# Cùng 1 vạch: A giữ ID 1 suốt 4 frame; B dùng ID 7 ở f0–f1 rồi đổi sang ID 8 ở f2–f3
def ln(f):
    return Shape(f, "polyline", [(100, 700), (300, 400)], bbox=(100, 400, 300, 700))
ta = Track("1", "lane", "polyline", {f: ln(f) for f in range(4)})
tb7 = Track("7", "lane", "polyline", {f: ln(f) for f in (0, 1)})
tb8 = Track("8", "lane", "polyline", {f: ln(f) for f in (2, 3)})
r = compare(ann([ta]), ann([tb7, tb8]))
show("ID switch", 1, r["id_switch"]["total"], "track A=1 ghép với B=7 rồi B=8 → đổi 1 lần")

print("KẾT QUẢ:", "TẤT CẢ ĐÚNG" if ok_all else "CÓ CHỖ SAI")
sys.exit(0 if ok_all else 1)
