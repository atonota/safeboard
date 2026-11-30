"""Blocker collector settings.

The repository file keeps the values empty. Team SAFe RTE owns the threshold. The
operator writes the real values to `SAFEBOARD_DATA_DIR/blocker_settings.json`.
"""
import json
from pathlib import Path

from safeboard import config

DEFAULT_FILE = Path(__file__).with_name("blocker_settings.json")
LOCAL_NAME = "blocker_settings.json"


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _pick(raw):
    stall = ((raw.get("blockerDetection") or {}).get("readyPrMergeStall") or {}).get("afterMinutes")
    slug = (raw.get("propr") or {}).get("appSlug")
    return stall, slug


def load(data_dir=None):
    stall, slug = _pick(_read(DEFAULT_FILE))
    local_stall, local_slug = _pick(_read(Path(data_dir or config.DATA_DIR) / LOCAL_NAME))
    stall = local_stall if local_stall is not None else stall
    slug = local_slug or slug
    if isinstance(stall, bool) or not isinstance(stall, (int, float)) or stall < 0:
        stall = None
    return {"ready_pr_stall_minutes": stall, "propr_app_slug": slug or None}
