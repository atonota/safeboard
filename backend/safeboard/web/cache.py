"""In-memory stale-while-revalidate cache, as in the MVP."""
import threading
import time
from concurrent.futures import Future

_cache = {}
_lock = threading.Lock()
_refreshing = set()
_pending = {}


def cached(key, ttl, fn, *, allow_stale=True, version=None):
    """Cache successful reads and optionally refresh expired values in the background."""
    if not allow_stale:
        return _read_fresh(key, ttl, fn, version)

    with _lock:
        stored = _cache.get(key)
        hit = stored if stored and stored[2] == version else None
        fresh = hit and time.monotonic() - hit[0] < ttl
        start_bg = hit and not fresh and key not in _refreshing
        if start_bg:
            _refreshing.add(key)
    if fresh:
        return hit[1]
    if hit:
        if start_bg:
            def bg():
                try:
                    val = fn()
                    with _lock:
                        _cache[key] = (time.monotonic(), val, version)
                except Exception:
                    pass
                finally:
                    with _lock:
                        _refreshing.discard(key)
            threading.Thread(target=bg, daemon=True).start()
        return hit[1]
    val = fn()
    with _lock:
        _cache[key] = (time.monotonic(), val, version)
    return val


def _read_fresh(key, ttl, fn, version):
    flight_key = (key, version)
    with _lock:
        hit = _cache.get(key)
        if hit and hit[2] == version and time.monotonic() - hit[0] < ttl:
            return hit[1]
        pending = _pending.get(flight_key)
        owner = pending is None
        if owner:
            pending = _pending[flight_key] = Future()

    if not owner:
        return pending.result()

    try:
        value = fn()
        with _lock:
            _cache[key] = (time.monotonic(), value, version)
        pending.set_result(value)
        return value
    except BaseException as error:
        pending.set_exception(error)
        raise
    finally:
        with _lock:
            del _pending[flight_key]


def drop(prefix):
    with _lock:
        for k in [k for k in _cache if k.startswith(prefix)]:
            del _cache[k]


def drop_expired(prefix, ttl):
    cutoff = time.monotonic() - ttl
    with _lock:
        for key in [key for key, entry in _cache.items()
                    if key.startswith(prefix) and entry[0] <= cutoff]:
            del _cache[key]
