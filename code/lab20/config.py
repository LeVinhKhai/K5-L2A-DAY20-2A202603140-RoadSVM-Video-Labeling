"""Đọc team.json ở gốc repo."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DEFAULTS = {
    "team": "teamA",
    "fps": 5,
    "frames_per_clip": 20,
    "frame_width": 1280,
    "n_clips": 10,
    "min_clips": 8,
}


def load_config():
    cfg = dict(DEFAULTS)
    p = ROOT / "team.json"
    if p.exists():
        cfg.update(json.loads(p.read_text(encoding="utf-8")))
    return cfg
