"""`collect_run` records. Each collection appends one line. Nothing is changed or deleted."""
import json
from pathlib import Path

from safeboard import config

FILE_NAME = "collect_run.jsonl"


def save(record, data_dir=None):
    folder = Path(data_dir or config.DATA_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / FILE_NAME, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def latest(data_dir=None):
    """The last finished collection, or None. The page reads this record."""
    try:
        lines = (Path(data_dir or config.DATA_DIR) / FILE_NAME).read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            return json.loads(line)
        except ValueError:
            continue
    return None
