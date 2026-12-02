"""In-memory stale-while-revalidate cache, as in the MVP."""
import threading
import time
from concurrent.futures import Future

_cache = {}
_lock = threading.Lock()
_refreshing = set()
_pending = {}


def _is_fresh(stored, ttl):
    stored_at, value, _ = stored
    max_age = ttl(value) if callable(ttl) else ttl
    return time.monotonic() - stored_at < max_age


def cached(key, ttl, fn, *, allow_stale=True, version=None):
    """Cache successful reads. A callable TTL sets the maximum age from the value."""
    if not allow_stale:
        return _read_fresh(key, ttl, fn, version)

    with _lock:
        stored = _cache.get(key)
        hit = stored if stored and stored[2] == version else None
        fresh = hit and _is_fresh(hit, ttl)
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
        if hit and hit[2] == version and _is_fresh(hit, ttl):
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
