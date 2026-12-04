"""Chỉ số đồng thuận cho nhãn video: F1 theo lớp, độ lệch đường vạch,
Cohen's kappa theo thuộc tính, ID switch, flicker."""
from __future__ import annotations

from collections import Counter, defaultdict

from .geometry import LINE_OK_PX, greedy_match

IGNORE_ATTRS = {"occluded", "track_id"}


def cohen_kappa(pairs):
    """pairs: list[(a, b)] nhãn phân loại của 2 người cho cùng vật."""
    n = len(pairs)
    if n == 0:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1 - pe)


def compare(ann_a, ann_b, frames=None):
    """So 2 bản nhãn của cùng một clip.

    frames: tập frame được tính (None = tất cả).
    Trả dict:
      per_class: {label: {tp, n_a, n_b, precision, recall, f1, line_dist_mean, line_ok}}
      kappa: {(label, attr): {kappa, n, agree}}
      id_switch: số lần ánh xạ track A->B đổi giữa các frame (tính 2 chiều, cộng lại)
      matches: list (frame, ta, tb, sa, sb)
    """
    fa, fb = ann_a.by_frame(), ann_b.by_frame()
    all_frames = sorted(set(fa) | set(fb))
    if frames is not None:
        all_frames = [f for f in all_frames if f in frames]

    tp = Counter()
    na = Counter()
    nb = Counter()
    line_d = defaultdict(list)
    attr_pairs = defaultdict(list)
    matches = []

    for f in all_frames:
        ia = fa.get(f, [])
        ib = fb.get(f, [])
        labels = {t.label for t, _ in ia} | {t.label for t, _ in ib}
        for lab in labels:
            la = [x for x in ia if x[0].label == lab]
            lb = [x for x in ib if x[0].label == lab]
            na[lab] += len(la)
            nb[lab] += len(lb)
            for i, j, sc, d in greedy_match(la, lb):
                tp[lab] += 1
                (ta, sa), (tb, sb) = la[i], lb[j]
                matches.append((f, ta, tb, sa, sb))
                if d is not None:
                    line_d[lab].append(d)
                for k in set(sa.attrs) | set(sb.attrs):
                    if k in IGNORE_ATTRS:
                        continue
                    attr_pairs[(lab, k)].append((sa.attrs.get(k, ""), sb.attrs.get(k, "")))
                attr_pairs[(lab, "occluded")].append((str(sa.occluded), str(sb.occluded)))

    per_class = {}
    for lab in sorted(set(na) | set(nb)):
        p = tp[lab] / na[lab] if na[lab] else 0.0
        r = tp[lab] / nb[lab] if nb[lab] else 0.0
        f1 = 2 * tp[lab] / (na[lab] + nb[lab]) if (na[lab] + nb[lab]) else 0.0
        ld = line_d.get(lab)
        per_class[lab] = dict(tp=tp[lab], n_a=na[lab], n_b=nb[lab], precision=p, recall=r, f1=f1,
                              line_dist_mean=(sum(ld) / len(ld)) if ld else None,
                              line_ok=(sum(ld) / len(ld) <= LINE_OK_PX) if ld else None)

    tot_tp, tot_a, tot_b = sum(tp.values()), sum(na.values()), sum(nb.values())
    overall = dict(tp=tot_tp, n_a=tot_a, n_b=tot_b,
                   precision=tot_tp / tot_a if tot_a else 0.0,
                   recall=tot_tp / tot_b if tot_b else 0.0,
                   f1=2 * tot_tp / (tot_a + tot_b) if (tot_a + tot_b) else 0.0)
    all_ld = [d for v in line_d.values() for d in v]
    overall["line_dist_mean"] = sum(all_ld) / len(all_ld) if all_ld else None

    kappa = {}
    for key, pairs in sorted(attr_pairs.items()):
        if key[1] == "occluded" and all(a == b == "False" for a, b in pairs):
            continue
        kappa[key] = dict(kappa=cohen_kappa(pairs), n=len(pairs),
                          agree=sum(1 for a, b in pairs if a == b) / len(pairs))

    id_switch = count_id_switch(matches)
    return dict(per_class=per_class, overall=overall, kappa=kappa,
                id_switch=id_switch, matches=matches)


def count_id_switch(matches):
    """Đếm lần đổi ID: với mỗi track của A, theo dõi track B được ghép theo thời gian;
    mỗi lần đổi sang track B khác là 1 switch. Làm 2 chiều rồi cộng."""
    def one_way(key_self, key_other):
        last = {}
        sw = 0
        for f, ta, tb, *_ in sorted(matches, key=lambda m: m[0]):
            me, other = (ta, tb) if key_self == "a" else (tb, ta)
            if me.id in last and last[me.id] != other.id:
                sw += 1
            last[me.id] = other.id
        return sw
    return dict(a_to_b=one_way("a", "b"), b_to_a=one_way("b", "a"),
                total=one_way("a", "b") + one_way("b", "a"))


def attribute_changes(ann, max_run=1):
    """Thuộc tính đổi theo thời gian trong 1 file.

    changes: tổng số lần thuộc tính đổi giữa 2 frame liền nhau của cùng track.
    flicker: số đoạn giá trị dài <= max_run frame (mặc định 1 frame = 0,2 s) bị kẹp
             giữa 2 đoạn có CÙNG giá trị, ví dụ đỏ -> xanh -> đỏ.
             Ở 5 fps, đèn/biển/vạch thật không đổi rồi đổi lại trong 0,2 s.
    Trả (changes, flicker, details[list])."""
    changes = 0
    flicker = 0
    details = []
    for t in ann.tracks.values():
        frames = t.frames()
        keys = set()
        for f in frames:
            keys |= set(t.shapes[f].attrs)
        for k in keys:
            seq = [(f, t.shapes[f].attrs.get(k, "")) for f in frames]
            # gom thành các đoạn liên tục cùng giá trị: [giá trị, frame đầu, frame cuối]
            runs = []
            for f, v in seq:
                if runs and runs[-1][0] == v and runs[-1][2] == f - 1:
                    runs[-1][2] = f
                else:
                    if runs and runs[-1][2] == f - 1:
                        changes += 1
                    runs.append([v, f, f])
            for i in range(1, len(runs) - 1):
                prev, cur, nxt = runs[i - 1], runs[i], runs[i + 1]
                contiguous = prev[2] == cur[1] - 1 and cur[2] == nxt[1] - 1
                if contiguous and prev[0] == nxt[0] and cur[2] - cur[1] + 1 <= max_run:
                    flicker += 1
                    details.append(dict(track=t.id, label=t.label, attr=k, frame=cur[1],
                                        seq=f"{prev[0]}->{cur[0]}->{nxt[0]}"))
    return changes, flicker, details


def label_quality_points(f1):
    """Điểm chất lượng nhãn (13đ) theo F1 so với team-gold: <=0.50 -> 0, >=0.85 -> 13."""
    if f1 is None:
        return None
    if f1 <= 0.50:
        return 0.0
    if f1 >= 0.85:
        return 13.0
    return round(13.0 * (f1 - 0.50) / 0.35, 2)
