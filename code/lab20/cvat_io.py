"""Đọc file CVAT for video 1.1 (và CVAT for images 1.1) thành cấu trúc track.

Chỉ dùng thư viện chuẩn của Python.

Cấu trúc trả về:
    Annotation(width, height, n_frames, tracks={track_id: Track})
    Track(id, label, kind, shapes={frame: Shape})
    Shape(frame, kind, points=[(x, y), ...], occluded, outside, keyframe, attrs={name: value})

kind là một trong: box, polygon, polyline, points.
Box được lưu dưới dạng 4 điểm (xtl,ytl),(xbr,ytl),(xbr,ybr),(xtl,ybr) cộng thêm
trường bbox để tính IoU nhanh.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

SHAPE_TAGS = ("box", "polygon", "polyline", "points")


@dataclass
class Shape:
    frame: int
    kind: str
    points: list
    occluded: bool = False
    outside: bool = False
    keyframe: bool = True
    attrs: dict = field(default_factory=dict)
    bbox: tuple | None = None  # (x1, y1, x2, y2)


@dataclass
class Track:
    id: str
    label: str
    kind: str
    shapes: dict = field(default_factory=dict)  # frame -> Shape (chỉ shape không outside)
    track_attrs: dict = field(default_factory=dict)

    def frames(self):
        return sorted(self.shapes)


@dataclass
class Annotation:
    path: str
    width: int = 0
    height: int = 0
    n_frames: int = 0
    tracks: dict = field(default_factory=dict)

    def by_frame(self):
        """frame -> list[(track, shape)]"""
        out: dict = {}
        for t in self.tracks.values():
            for f, s in t.shapes.items():
                out.setdefault(f, []).append((t, s))
        return out

    def labels(self):
        return sorted({t.label for t in self.tracks.values()})


def _parse_points(txt: str):
    pts = []
    for p in txt.strip().split(";"):
        if not p:
            continue
        x, y = p.split(",")
        pts.append((float(x), float(y)))
    return pts


def _shape_from_el(el, frame: int) -> Shape:
    kind = el.tag
    attrs = {a.get("name"): (a.text or "").strip() for a in el.findall("attribute")}
    occluded = el.get("occluded", "0") == "1"
    outside = el.get("outside", "0") == "1"
    keyframe = el.get("keyframe", "1") == "1"
    if kind == "box":
        x1, y1 = float(el.get("xtl")), float(el.get("ytl"))
        x2, y2 = float(el.get("xbr")), float(el.get("ybr"))
        pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        return Shape(frame, kind, pts, occluded, outside, keyframe, attrs, (x1, y1, x2, y2))
    pts = _parse_points(el.get("points", ""))
    if pts:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        bbox = (min(xs), min(ys), max(xs), max(ys))
    else:
        bbox = None
    return Shape(frame, kind, pts, occluded, outside, keyframe, attrs, bbox)


def load(path: str | Path) -> Annotation:
    path = str(path)
    root = ET.parse(path).getroot()
    ann = Annotation(path=path)

    # kích thước ảnh
    meta = root.find("meta")
    if meta is not None:
        osz = meta.find(".//original_size")
        if osz is not None:
            ann.width = int(float(osz.findtext("width", "0")))
            ann.height = int(float(osz.findtext("height", "0")))
        size = meta.findtext(".//task/size") or meta.findtext(".//job/size")
        if size:
            ann.n_frames = int(size)

    # dạng video: <track>
    for tr in root.findall("track"):
        tid = tr.get("id")
        label = tr.get("label")
        shapes = [c for c in tr if c.tag in SHAPE_TAGS]
        if not shapes:
            continue
        t = Track(id=str(tid), label=label, kind=shapes[0].tag)
        for el in shapes:
            s = _shape_from_el(el, int(el.get("frame")))
            if not s.outside:
                t.shapes[s.frame] = s
        if t.shapes:
            ann.tracks[t.id] = t

    # dạng ảnh: <image><box .../></image> -> mỗi shape là 1 track 1 frame
    for img in root.findall("image"):
        fid = int(img.get("id"))
        if not ann.width and img.get("width"):
            ann.width, ann.height = int(img.get("width")), int(img.get("height"))
        for k, el in enumerate(c for c in img if c.tag in SHAPE_TAGS):
            s = _shape_from_el(el, fid)
            tid = el.get("track_id") or f"img{fid}_{k}"
            t = ann.tracks.setdefault(str(tid), Track(id=str(tid), label=el.get("label"), kind=el.tag))
            t.shapes[fid] = s

    if not ann.n_frames:
        all_f = [f for t in ann.tracks.values() for f in t.shapes]
        ann.n_frames = (max(all_f) + 1) if all_f else 0
    return ann


# ----------------------------------------------------------------------------
# Ghi file CVAT for video 1.1 (dùng cho selftest và để chốt team-gold)
# ----------------------------------------------------------------------------

def dump(ann: Annotation, path: str | Path):
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "size").text = str(ann.n_frames)
    osz = ET.SubElement(task, "original_size")
    ET.SubElement(osz, "width").text = str(ann.width)
    ET.SubElement(osz, "height").text = str(ann.height)
    for t in ann.tracks.values():
        tr = ET.SubElement(root, "track", id=str(t.id), label=t.label, source="manual")
        frames = t.frames()
        for i, f in enumerate(frames):
            s = t.shapes[f]
            common = dict(frame=str(f), outside="0", occluded="1" if s.occluded else "0",
                          keyframe="1" if s.keyframe else "0", z_order="0")
            if s.kind == "box":
                x1, y1, x2, y2 = s.bbox
                el = ET.SubElement(tr, "box", xtl=f"{x1:.2f}", ytl=f"{y1:.2f}",
                                   xbr=f"{x2:.2f}", ybr=f"{y2:.2f}", **common)
            else:
                pts = ";".join(f"{x:.2f},{y:.2f}" for x, y in s.points)
                el = ET.SubElement(tr, s.kind, points=pts, **common)
            for k, v in s.attrs.items():
                ET.SubElement(el, "attribute", name=k).text = v
            # đóng track bằng outside=1 ở frame ngay sau mỗi đoạn liên tục (cuối track hoặc trước khoảng trống)
            nxt = frames[i + 1] if i + 1 < len(frames) else None
            if (nxt is None or nxt > f + 1) and f + 1 < ann.n_frames:
                close = dict(common, frame=str(f + 1), outside="1")
                if s.kind == "box":
                    ET.SubElement(tr, "box", xtl=f"{x1:.2f}", ytl=f"{y1:.2f}",
                                  xbr=f"{x2:.2f}", ybr=f"{y2:.2f}", **close)
                else:
                    ET.SubElement(tr, s.kind, points=pts, **close)
    ET.indent(root)
    ET.ElementTree(root).write(str(path), encoding="utf-8", xml_declaration=True)
