"""Local tools for the history database. Run from the backend directory.

    python3 -m safeboard.history check   # open the database and check its triggers
    python3 -m safeboard.history demo    # show the rules on fake data with fixed clocks

`demo` writes only fake rows. It refuses to run on the default data folder, so
set SAFEBOARD_DATA_DIR to an empty folder first.
"""
import datetime as dt
import os
import sqlite3
import sys
from pathlib import Path

from safeboard import config, history
from safeboard.history.db import HistoryError

DEFAULT_DIR = Path.home() / "Library" / "Application Support" / "safeboard"


def _at(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _fake_rows(n):
    issues = [{"issue_id": f"fake-{n}-{k}", "identifier": f"FAKE-{k}", "title": "Sahte iş", "status": "todo",
               "labels_json": [], "source_missing": 0, "last_seen_day": None} for k in range(1, 3)]
    agents = [{"agent_id": "fake-agent", "name": "Team B Sahte Ajan", "status": "idle", "team": "Team B",
               "source_missing": 0}]
    prs = [{"repo": "metafrappe/sahte", "number": 1, "title": "Sahte PR", "state": "OPEN", "checks_state": "NONE",
            "is_revert": 0}]
    return {"issues": issues, "agents": agents, "prs": prs}


def _try(conn, sql, label):
    try:
        conn.execute(sql)
    except sqlite3.DatabaseError as e:
        print(f"  {label}: REDDEDİLDİ ({e})")
        return True
    print(f"  {label}: KABUL EDİLDİ (hata)")
    return False


def demo():
    d = history.data_dir()
    if not os.environ.get("SAFEBOARD_DATA_DIR") or d == DEFAULT_DIR.resolve():
        raise SystemExit("demo: SAFEBOARD_DATA_DIR boş bir klasörü göstermeli.")
    if (d / history.db.DB_NAME).exists() or (d / "backups").exists():
        raise SystemExit(f"demo: klasör boş değil: {d}")
    ok = True
    conn = history.init()
    print(f"1) Veritabanı: {history.db_path()}")
    print(f"   Repo kökü:  {config.ROOT.resolve()}")

    print("4) Gece yarısı sınırı (Europe/Istanbul):")
    for s, want in (("2026-11-27T20:59:00Z", "2026-11-27"), ("2026-11-27T21:01:00Z", "2026-11-28")):
        r = history.take_snapshot(conn, _at(s), **_fake_rows(s))
        local = _at(s).astimezone(history.store.ZoneInfo("Europe/Istanbul")).strftime("%H:%M")
        print(f"   {s} = İstanbul {local} -> gün {r['day']}, created={r['created']}")
        ok &= r["day"] == want and r["created"]

    print("3) Aynı gün ikinci kayıt:")
    before = conn.execute("SELECT count(*) FROM snapshot").fetchone()[0]
    r = history.take_snapshot(conn, _at("2026-11-28T09:00:00Z"), **_fake_rows("ikinci"))
    after = conn.execute("SELECT count(*) FROM snapshot").fetchone()[0]
    rows = conn.execute("SELECT count(*) FROM issue_snapshot WHERE issue_id LIKE 'fake-ikinci-%'").fetchone()[0]
    print(f"   created={r['created']}, snapshotId={r['snapshotId']}, backup={r['backup']}")
    print(f"   görüntü sayısı {before} -> {after}, ikinci kaydın iş satırı: {rows}")
    ok &= (not r["created"]) and before == after and rows == 0 and r["backup"] is None

    print("2) Değişmeyen tablolar:")
    first = conn.execute("SELECT id, day, taken_at FROM snapshot ORDER BY id LIMIT 1").fetchone()
    fid = int(first["id"])
    ok &= _try(conn, f"UPDATE snapshot SET day = '1999-01-01' WHERE id = {fid}", "UPDATE snapshot")
    ok &= _try(conn, f"DELETE FROM snapshot WHERE id = {fid}", "DELETE snapshot")
    ok &= _try(conn, "DELETE FROM issue_snapshot", "DELETE issue_snapshot")
    ok &= _try(conn, f"INSERT OR REPLACE INTO snapshot (id, day, taken_at) VALUES ({fid}, '1999-01-01', 'x')",
               "INSERT OR REPLACE snapshot")
    still = conn.execute("SELECT id, day, taken_at FROM snapshot ORDER BY id LIMIT 1").fetchone()
    print(f"   ilk satır değişmedi: {tuple(first) == tuple(still)} {tuple(still)}")
    ok &= tuple(first) == tuple(still)

    print("5) Yedek ve 30 günlük saklama:")
    start = _at("2026-11-29T09:00:00Z")
    for k in range(32):
        r = history.take_snapshot(conn, start + dt.timedelta(days=k), **_fake_rows(f"gun{k}"))
    files = sorted(p.name for p in (d / "backups").iterdir())
    print(f"   son görüntü: gün {r['day']}, backup={r['backup']}")
    print(f"   yedek sayısı: {len(files)}, en eski: {files[0]}, en yeni: {files[-1]}")
    b = sqlite3.connect(str(d / r["backup"]["file"]))
    n = b.execute("SELECT count(*) FROM snapshot").fetchone()[0]
    b.close()
    print(f"   en yeni yedekteki görüntü sayısı: {n}")
    ok &= len(files) == 30 and files[0] == "safeboard-2026-12-01.db" and files[-1] == "safeboard-2026-12-30.db"
    ok &= n == 34
    conn.close()

    print("2b) Tetikleyicisi bozulmuş veritabanı:")
    for label, sql in (
        ("silinmiş", "DROP TRIGGER snapshot_no_delete"),
        ("içi boşaltılmış", "CREATE TRIGGER snapshot_no_delete BEFORE DELETE ON snapshot BEGIN SELECT 1; END"),
    ):
        raw = sqlite3.connect(str(history.db_path()))
        raw.execute(sql)
        raw.commit()
        raw.close()
        try:
            history.init().close()
            print(f"   {label}: açıldı (hata)")
            ok = False
        except HistoryError as e:
            print(f"   {label}: açılmadı ({e})")

    print("SONUÇ: " + ("GEÇTİ" if ok else "KALDI"))
    return 0 if ok else 1


def check():
    try:
        conn = history.init()
    except HistoryError as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    n = conn.execute("SELECT count(*) FROM snapshot").fetchone()[0]
    print(f"{history.db_path()}: tetikleyiciler tam, {n} görüntü")
    conn.close()
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    sys.exit({"demo": demo, "check": check}.get(cmd, lambda: (print(__doc__), 2)[1])())
