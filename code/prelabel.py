#!/usr/bin/env python3
"""Task 2 · Pre-label tự động cho 1 clip 20 frame -> file CVAT for video 1.1
để "Upload annotations" vào task CVAT (local hoặc của lớp).

Model theo Flow mới nhất:
  - Đèn: YOLO11s COCO (mặc định yolo11s.pt).
  - Biển: YOLOv8s OIV7 (mặc định yolov8s-oiv7.pt).
        Có thể chọn --light-model, --sign-model, --imgsz, --conf và --device.
        Track ID qua các frame bằng ByteTrack có sẵn trong Ultralytics.
        traffic_light.color: đoán bằng màu HSV của vùng sáng nhất trong hộp.
        traffic_sign.group : đoán theo màu chủ đạo (đỏ -> prohibitory, xanh dương -> mandatory,
                             vàng -> warning, khác -> other). LUÔN phải người kiểm lại.
  - Vạch làn, vùng xe chạy: YOLOP (hustvl/YOLOP, học trên BDD100K) qua torch.hub
        lane: mask vạch -> tách từng vạch -> polyline từ gần ra xa, position L1/R1/L2/R2 theo vị trí,
              color white/yellow theo màu pixel, style dashed nếu vạch đứt quãng.
        drivable: mask vùng xe chạy -> polygon lớn nhất, area_type=direct.
        Nối vạch giữa các frame theo vị trí chân vạch (gần nhau thì cùng ID).
  - crosswalk: không có model -> người tự vẽ.

Model chỉ là gợi ý: đề yêu cầu người KIỂM VÀ SỬA từng track (giữ/sửa/xoá/bỏ sót).
Model không chạy được: đổi model nhẹ hơn (--light-model yolo11n.pt
--sign-model yolov8n-oiv7.pt), bỏ phần lane (--no-lane),
hoặc gán tay clip đó và ghi rõ trong báo cáo.

Cài (1 lần, trong venv vì Python Homebrew chặn pip cài thẳng):
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r code/requirements-prelabel.txt
Dùng:
    python3 code/prelabel.py --clip c03                      # đọc frames/c03/*.jpg
    python3 code/prelabel.py --frames ~/Downloads/c03 --clip c03
    python3 code/prelabel.py --clip c03 --no-lane            # chỉ đèn + biển (nhanh)
Kết quả: cvat_export/<team>_<clip>_prelabel.xml
  -> CVAT: mở task của clip -> Actions -> Upload annotations -> "CVAT 1.1" -> chọn file .xml
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20 import cvat_io  # noqa: E402
from lab20.config import ROOT, load_config  # noqa: E402
from lab20.cvat_io import Annotation, Shape, Track  # noqa: E402

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit("Thiếu thư viện. Chạy: source .venv/bin/activate  (chưa có thì: python3 -m venv .venv && source .venv/bin/activate && pip install -r code/requirements-prelabel.txt)")

LIGHT_NAMES = {"traffic light"}
SIGN_NAMES = {"traffic sign", "stop sign"}
MIN_BOX_H = 8  # guideline: đèn/biển cao >= 8 px


# ---------------------------------------------------------------- tiện ích
def pick_device(want):
    if want != "auto":
        return want
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"


def hsv_color(crop):
    """Trả 'red'/'yellow'/'green'/'blue'/'white'/'other' theo màu chủ đạo của các pixel sáng, bão hoà."""
    if crop.size == 0:
        return "other", 0.0
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    sat = (s > 90) & (v > 110)
    n = int(sat.sum())
    if n < max(6, 0.02 * h.size):
        bright = v > 200
        return ("white" if bright.mean() > 0.15 else "other"), 0.0
    hh = h[sat]
    bins = {
        "red": int(((hh <= 8) | (hh >= 165)).sum()),
        "yellow": int(((hh > 12) & (hh <= 35)).sum()),
        "green": int(((hh > 40) & (hh <= 95)).sum()),
        "blue": int(((hh > 95) & (hh <= 135)).sum()),
    }
    best = max(bins, key=bins.get)
    return best, bins[best] / max(1, n)


def light_color(crop):
    c, conf = hsv_color(crop)
    if c in ("red", "yellow", "green") and conf > 0.4:
        return c
    return "unknown"


def sign_group(crop):
    c, conf = hsv_color(crop)
    return {"red": "prohibitory", "blue": "mandatory", "yellow": "warning"}.get(c, "other")


def box_shape(f, x1, y1, x2, y2, attrs):
    return Shape(f, "box", [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], attrs=attrs, bbox=(x1, y1, x2, y2))


# ---------------------------------------------------------------- đèn + biển (YOLO + ByteTrack)
def detect_lights_signs(frames, ann, light_model_name, sign_model_name, device, conf, imgsz):
    from ultralytics import YOLO
    next_id = 1000
    idmap = {}
    n_raw = {"traffic_light": 0, "traffic_sign": 0}
    for label, model_name, wanted_names in (
        ("traffic_light", light_model_name, LIGHT_NAMES),
        ("traffic_sign", sign_model_name, SIGN_NAMES),
    ):
        try:
            model = YOLO(model_name)
        except Exception as e:
            print(f"  ! không mở được model {label} {model_name}: {e}")
            continue
        names = {k: v.lower() for k, v in model.names.items()}
        wanted = [k for k, v in names.items() if v in wanted_names]
        if not wanted:
            print(f"  ! {Path(model.ckpt_path or model_name).name} không có lớp {sorted(wanted_names)}")
            continue
        print(f"  YOLO {label}: {Path(model.ckpt_path or model_name).name} · lớp dùng: {[names[k] for k in wanted]} · imgsz={imgsz}")
        accepted = 0
        for f, path in enumerate(frames):
            img = cv2.imread(str(path))
            res = model.track(img, persist=True, classes=wanted, conf=conf, device=device,
                              imgsz=imgsz, verbose=False, tracker="bytetrack.yaml")[0]
            if res.boxes is None:
                continue
            for b in res.boxes:
                x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
                if y2 - y1 < MIN_BOX_H:
                    continue
                accepted += 1
                tid = int(b.id) if b.id is not None else None
                if tid is None:
                    tid = next_id
                    next_id += 1
                key = (label, tid)
                if key not in idmap:
                    idmap[key] = f"{'L' if label == 'traffic_light' else 'S'}{tid}"
                track_id = idmap[key]
                crop = img[int(max(0, y1)):int(y2), int(max(0, x1)):int(x2)]
                attrs = ({"color": light_color(crop), "type": "vehicle", "facing": "front"}
                         if label == "traffic_light" else
                         {"group": sign_group(crop), "facing": "front"})
                t = ann.tracks.setdefault(track_id, Track(track_id, label, "box"))
                t.shapes[f] = box_shape(f, x1, y1, x2, y2, attrs)
        n_raw[label] = accepted
    print(f"  YOLO phát hiện (cộng {len(frames)} frame, conf>={conf}): đèn {n_raw['traffic_light']}, biển {n_raw['traffic_sign']}"
          + ("  -> ít quá? thử --conf 0.15" if sum(n_raw.values()) == 0 else ""))
    # biển: group cố định cả track -> lấy giá trị xuất hiện nhiều nhất
    for t in ann.tracks.values():
        if t.label == "traffic_sign":
            vals = [s.attrs["group"] for s in t.shapes.values()]
            g = max(set(vals), key=vals.count)
            for s in t.shapes.values():
                s.attrs["group"] = g
        if t.label == "traffic_light":
            smooth_light_color(t)


def smooth_light_color(t):
    """Chống flicker: màu chỉ xuất hiện 1 frame kẹp giữa 2 màu giống nhau -> lấy màu bên cạnh;
    'unknown' lẻ -> lấy màu frame trước."""
    fr = t.frames()
    cols = [t.shapes[f].attrs["color"] for f in fr]
    for i in range(1, len(cols) - 1):
        if cols[i] != cols[i - 1] and cols[i - 1] == cols[i + 1]:
            cols[i] = cols[i - 1]
    for i in range(1, len(cols)):
        if cols[i] == "unknown" and cols[i - 1] != "unknown":
            cols[i] = cols[i - 1]
    for f, c in zip(fr, cols):
        t.shapes[f].attrs["color"] = c


# ---------------------------------------------------------------- vạch làn + vùng xe chạy (YOLOP)
def load_yolop(device):
    import torch
    # torch >= 2.6 mặc định torch.load(weights_only=True) -> checkpoint YOLOP cũ không mở được
    orig = torch.load

    def _load(*args, **kw):
        kw.setdefault("weights_only", False)
        return orig(*args, **kw)
    torch.load = _load
    try:
        # skip_validation: tránh lỗi KeyError 'Authorization' của torch.hub khi gọi GitHub API
        model = torch.hub.load("hustvl/yolop", "yolop", pretrained=True, trust_repo=True, skip_validation=True)
    finally:
        torch.load = orig
    model.eval().to(device)
    return model


def yolop_masks(model, img):
    """Trả (drivable_mask, lane_mask) cùng kích thước ảnh gốc (uint8 0/1)."""
    import torch
    H, W = img.shape[:2]
    inp_w, inp_h = 640, 384
    scale = min(inp_w / W, inp_h / H)
    nw, nh = int(round(W * scale)), int(round(H * scale))
    resized = cv2.resize(img, (nw, nh))
    canvas = np.full((inp_h, inp_w, 3), 114, np.uint8)
    top, left = (inp_h - nh) // 2, (inp_w - nw) // 2
    canvas[top:top + nh, left:left + nw] = resized
    x = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
    device = next(model.parameters()).device
    x = torch.from_numpy(x.transpose(2, 0, 1)).float().unsqueeze(0).to(device)
    with torch.no_grad():
        _, da, ll = model(x)
    da = torch.argmax(da, 1)[0].cpu().numpy().astype(np.uint8)[top:top + nh, left:left + nw]
    ll = torch.argmax(ll, 1)[0].cpu().numpy().astype(np.uint8)[top:top + nh, left:left + nw]
    da = cv2.resize(da, (W, H), interpolation=cv2.INTER_NEAREST)
    ll = cv2.resize(ll, (W, H), interpolation=cv2.INTER_NEAREST)
    return da, ll


def drivable_polygon(da):
    cnts, _ = cv2.findContours(da, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.01 * da.size:
        return None
    eps = 0.004 * cv2.arcLength(c, True)
    ap = cv2.approxPolyDP(c, eps, True).reshape(-1, 2)
    return [(float(x), float(y)) for x, y in ap] if len(ap) >= 3 else None


def lane_lines(ll, img, min_rows=25):
    """Tách mask vạch thành từng vạch, mỗi vạch -> polyline gần->xa + thuộc tính."""
    H, W = ll.shape
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 15))
    joined = cv2.morphologyEx(ll, cv2.MORPH_CLOSE, k)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(joined, 8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # --- gộp các vệt thẳng hàng (vạch đứt) thành 1 vạch: union-find theo đường thẳng x = a*y + b
    comps = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < 60:
            continue
        ys, xs = np.where(lab == i)
        a_, b_ = np.polyfit(ys, xs, 1) if np.ptp(ys) > 3 else (0.0, float(xs.mean()))
        comps.append(dict(i=i, y0=y, y1=y + h - 1, a=a_, b=b_))
    parent = list(range(len(comps)))

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u
    for p in range(len(comps)):
        for q in range(p + 1, len(comps)):
            cp, cq = comps[p], comps[q]
            overlap = min(cp["y1"], cq["y1"]) - max(cp["y0"], cq["y0"])
            if overlap > 0.3 * min(cp["y1"] - cp["y0"] + 1, cq["y1"] - cq["y0"] + 1):
                continue  # 2 vệt cùng hàng ngang -> 2 vạch khác nhau
            ym_q, ym_p = (cq["y0"] + cq["y1"]) / 2, (cp["y0"] + cp["y1"]) / 2
            d1 = abs(cp["a"] * ym_q + cp["b"] - (cq["a"] * ym_q + cq["b"]))
            d2 = abs(cq["a"] * ym_p + cq["b"] - (cp["a"] * ym_p + cp["b"]))
            if max(d1, d2) < 20 and abs(math.atan(cp["a"]) - math.atan(cq["a"])) < 0.35:
                parent[find(p)] = find(q)
    groups = {}
    for idx, c in enumerate(comps):
        groups.setdefault(find(idx), []).append(c["i"])
    out = []
    for members in groups.values():
        comp = np.isin(lab, members)
        ys_all = np.where(comp.any(axis=1))[0]
        y, h = int(ys_all.min()), int(ys_all.max() - ys_all.min() + 1)
        if h < min_rows or comp.sum() < 150:
            continue
        pts = []
        for yy in range(y + h - 1, y - 1, -max(4, h // 12)):  # từ dưới (gần xe) lên trên
            xs = np.where(comp[yy])[0]
            if xs.size:
                pts.append((float(xs.mean()), float(yy)))
        if len(pts) < 2:
            continue
        # đứt quãng: tỉ lệ hàng có sơn thật trong khoảng chiều cao của vạch
        raw = (ll > 0) & comp
        filled = np.any(raw[y:y + h], axis=1).mean()
        style = "dashed" if filled < 0.75 else "solid"
        hh = hsv[..., 0][raw]
        ss = hsv[..., 1][raw]
        yellow = ((hh > 12) & (hh < 38) & (ss > 70)).mean() if hh.size else 0
        color = "yellow" if yellow > 0.35 else "white"
        out.append(dict(points=pts, bottom_x=pts[0][0], style=style, color=color))
    # position theo khoảng cách chân vạch tới giữa ảnh
    cx = W / 2
    left = sorted([l for l in out if l["bottom_x"] < cx], key=lambda l: cx - l["bottom_x"])
    right = sorted([l for l in out if l["bottom_x"] >= cx], key=lambda l: l["bottom_x"] - cx)
    for i, l in enumerate(left):
        l["position"] = ["L1", "L2"][i] if i < 2 else "other"
    for i, l in enumerate(right):
        l["position"] = ["R1", "R2"][i] if i < 2 else "other"
    return out


def detect_lanes_drivable(frames, ann, device, max_gap=5, match_px=60):
    model = load_yolop(device)
    print("  YOLOP: hustvl/yolop (BDD100K) · drivable + lane")
    lane_tracks = []  # [{id, last_frame, bottom_x}]
    next_id = 1
    drv = Track("D1", "drivable", "polygon")
    for f, path in enumerate(frames):
        img = cv2.imread(str(path))
        da, ll = yolop_masks(model, img)
        poly = drivable_polygon(da)
        if poly:
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            drv.shapes[f] = Shape(f, "polygon", poly, attrs={"area_type": "direct"},
                                  bbox=(min(xs), min(ys), max(xs), max(ys)))
        used = set()
        for l in lane_lines(ll, img):
            best, bd = None, match_px
            for lt in lane_tracks:
                if lt["id"] in used or f - lt["last"] > max_gap:
                    continue
                d = abs(lt["bx"] - l["bottom_x"])
                if d < bd:
                    best, bd = lt, d
            if best is None:
                best = {"id": f"V{next_id}", "last": f, "bx": l["bottom_x"]}
                next_id += 1
                lane_tracks.append(best)
            used.add(best["id"])
            best["last"], best["bx"] = f, l["bottom_x"]
            t = ann.tracks.setdefault(best["id"], Track(best["id"], "lane", "polyline"))
            xs, ys = [p[0] for p in l["points"]], [p[1] for p in l["points"]]
            t.shapes[f] = Shape(f, "polyline", l["points"],
                                attrs={"position": l["position"], "style": l["style"], "color": l["color"],
                                       "kind": "single"},
                                bbox=(min(xs), min(ys), max(xs), max(ys)))
    if drv.shapes:
        ann.tracks["D1"] = drv
    print(f"  YOLOP: drivable ở {len(drv.shapes)}/{len(frames)} frame · {len(lane_tracks)} track vạch")
    # style/color/kind cố định theo track -> lấy giá trị nhiều nhất
    for t in ann.tracks.values():
        if t.label != "lane":
            continue
        for k in ("style", "color", "kind"):
            vals = [s.attrs[k] for s in t.shapes.values()]
            v = max(set(vals), key=vals.count)
            for s in t.shapes.values():
                s.attrs[k] = v


# ---------------------------------------------------------------- main
def renumber(ann):
    """CVAT cần id track là số."""
    new = {}
    for i, t in enumerate(sorted(ann.tracks.values(), key=lambda t: (t.label, min(t.shapes))), 0):
        t.id = str(i)
        new[t.id] = t
    ann.tracks = new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clip", required=True, help="mã clip, vd c03")
    ap.add_argument("--frames", help="thư mục ảnh (mặc định frames/<clip>)")
    ap.add_argument("--out", help="file ra (mặc định cvat_export/<team>_<clip>_prelabel.xml)")
    ap.add_argument("--light-model", default="yolo11s.pt", help="model COCO cho traffic_light (Flow mới nhất)")
    ap.add_argument("--sign-model", default="yolov8s-oiv7.pt", help="model OIV7 cho traffic_sign (Flow mới nhất)")
    ap.add_argument("--yolo", help="tương thích CLI cũ: dùng cùng model cho cả đèn và biển (ghi đè hai flag model riêng)")
    ap.add_argument("--imgsz", type=int, default=1280, help="kích thước inference YOLO (mặc định 1280)")
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--device", default="auto", help="auto / cpu / mps / cuda")
    ap.add_argument("--no-lane", action="store_true", help="bỏ YOLOP (vạch làn, vùng xe chạy)")
    ap.add_argument("--no-light-sign", action="store_true", help="bỏ YOLO (đèn, biển)")
    a = ap.parse_args()

    cfg = load_config()
    fdir = Path(a.frames).expanduser() if a.frames else ROOT / "frames" / a.clip
    frames = sorted(p for p in fdir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not frames:
        sys.exit(f"Không thấy ảnh trong {fdir}")
    if len(frames) != cfg["frames_per_clip"]:
        print(f"  ! có {len(frames)} ảnh (cần {cfg['frames_per_clip']}) — số frame phải khớp task CVAT")
    h, w = cv2.imread(str(frames[0])).shape[:2]
    device = pick_device(a.device)
    print(f"Pre-label {a.clip}: {len(frames)} frame {w}x{h} · device={device}")

    ann = Annotation(path="", width=w, height=h, n_frames=len(frames))
    if not a.no_light_sign:
        light_model = a.yolo or a.light_model
        sign_model = a.yolo or a.sign_model
        detect_lights_signs(frames, ann, light_model, sign_model, device, a.conf, a.imgsz)
    if not a.no_lane:
        try:
            detect_lanes_drivable(frames, ann, device)
        except Exception as e:
            print(f"  ! YOLOP không chạy được ({e.__class__.__name__}: {e}). "
                  "Bỏ qua vạch/vùng — gán tay và ghi rõ trong báo cáo, hoặc chạy lại với --no-lane.")
    renumber(ann)

    out = Path(a.out) if a.out else ROOT / "cvat_export" / f"{cfg['team']}_{a.clip}_prelabel.xml"
    out.parent.mkdir(exist_ok=True)
    cvat_io.dump(ann, out)
    by = {}
    for t in ann.tracks.values():
        by[t.label] = by.get(t.label, 0) + 1
    print(f"-> {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    print("   số track: " + (", ".join(f"{k} {v}" for k, v in sorted(by.items())) or "0"))
    print("   CVAT: mở task của clip -> Actions -> Upload annotations -> CVAT 1.1 -> chọn file này")
    print("   Sau khi sửa xong: export bản đã sửa rồi chạy code/prelabel_acceptance.py để đếm giữ/sửa/xoá/bỏ sót")


if __name__ == "__main__":
    main()
