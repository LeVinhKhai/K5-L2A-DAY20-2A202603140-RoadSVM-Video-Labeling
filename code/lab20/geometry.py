"""Hình học: IoU khung, IoU polygon (raster), khoảng cách đường vạch, ghép cặp.

Quy ước trong bài lab:
  - box, polygon: ghép khi IoU >= 0.5
  - polyline (lane, road_curb, stop_line...): ghép khi khoảng cách trung bình
    đối xứng <= LINE_MATCH_PX; "độ lệch đường vạch" là khoảng cách trung bình
    đó trên các cặp đã ghép (đạt khi <= 5 px, quy ước Day 11).
"""
from __future__ import annotations

import math

IOU_THR = 0.5
LINE_MATCH_PX = 20.0   # ngưỡng ghép 2 đường vạch là "cùng một vạch"
LINE_OK_PX = 5.0       # ngưỡng đạt của độ lệch đường vạch
RASTER_STEP = 2.0      # độ phân giải raster cho polygon (px)


def box_iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    ua = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / ua if ua > 0 else 0.0


def _point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xc = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < xc:
                inside = not inside
        j = i
    return inside


def _raster(poly, x1, y1, x2, y2, step):
    cells = set()
    yy = y1 + step / 2
    r = 0
    while yy < y2:
        xx = x1 + step / 2
        c = 0
        while xx < x2:
            if _point_in_poly(xx, yy, poly):
                cells.add((r, c))
            xx += step
            c += 1
        yy += step
        r += 1
    return cells


def poly_iou(pa, pb, bba, bbb, step=RASTER_STEP):
    if len(pa) < 3 or len(pb) < 3:
        return 0.0
    if box_iou(bba, bbb) == 0:
        return 0.0
    x1, y1 = min(bba[0], bbb[0]), min(bba[1], bbb[1])
    x2, y2 = max(bba[2], bbb[2]), max(bba[3], bbb[3])
    # tăng step nếu vùng quá lớn để chạy nhanh
    area = (x2 - x1) * (y2 - y1)
    while area / (step * step) > 250_000:
        step *= 1.5
    ca = _raster(pa, x1, y1, x2, y2, step)
    cb = _raster(pb, x1, y1, x2, y2, step)
    u = len(ca | cb)
    return len(ca & cb) / u if u else 0.0


def _resample(line, n=30):
    if len(line) == 1:
        return line * n
    segs = []
    total = 0.0
    for (x1, y1), (x2, y2) in zip(line, line[1:]):
        d = math.hypot(x2 - x1, y2 - y1)
        segs.append(d)
        total += d
    if total == 0:
        return [line[0]] * n
    out = []
    for k in range(n):
        target = total * k / (n - 1)
        acc = 0.0
        for i, d in enumerate(segs):
            if acc + d >= target or i == len(segs) - 1:
                t = 0 if d == 0 else min(1.0, (target - acc) / d)
                (xa, ya), (xb, yb) = line[i], line[i + 1]
                out.append((xa + t * (xb - xa), ya + t * (yb - ya)))
                break
            acc += d
    return out


def _pt_seg(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _pt_line(p, line):
    if len(line) == 1:
        return math.hypot(p[0] - line[0][0], p[1] - line[0][1])
    return min(_pt_seg(p, a, b) for a, b in zip(line, line[1:]))


def line_distance(la, lb):
    """Khoảng cách trung bình đối xứng (px) giữa 2 đường vạch."""
    if not la or not lb:
        return float("inf")
    ra, rb = _resample(la), _resample(lb)
    da = sum(_pt_line(p, lb) for p in ra) / len(ra)
    db = sum(_pt_line(p, la) for p in rb) / len(rb)
    return (da + db) / 2


def similarity(sa, sb):
    """Trả (score, ok, line_dist). score càng lớn càng giống."""
    if sa.kind != sb.kind:
        return 0.0, False, None
    if sa.kind == "box":
        v = box_iou(sa.bbox, sb.bbox)
        return v, v >= IOU_THR, None
    if sa.kind == "polygon":
        v = poly_iou(sa.points, sb.points, sa.bbox, sb.bbox)
        return v, v >= IOU_THR, None
    # polyline / points
    d = line_distance(sa.points, sb.points)
    return 1.0 / (1.0 + d), d <= LINE_MATCH_PX, d


def greedy_match(items_a, items_b):
    """items: list[(track, shape)] cùng label trong 1 frame.
    Trả về list[(ia, ib, score, line_dist)] các cặp đạt ngưỡng."""
    cand = []
    for i, (_, sa) in enumerate(items_a):
        for j, (_, sb) in enumerate(items_b):
            sc, ok, d = similarity(sa, sb)
            if ok:
                cand.append((sc, i, j, d))
    cand.sort(reverse=True)
    used_a, used_b, out = set(), set(), []
    for sc, i, j, d in cand:
        if i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        out.append((i, j, sc, d))
    return out
