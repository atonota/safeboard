"""Routine entry point: `python3 -m safeboard.collect`. Runs one collection and exits."""
import json

from safeboard.collect.service import run_collection

if __name__ == "__main__":
    record = run_collection("routine")
    print(json.dumps({k: record[k] for k in ("collect_run_id", "data_incomplete", "missing", "warnings")}, ensure_ascii=False))
