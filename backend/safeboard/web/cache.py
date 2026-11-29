"""In-memory stale-while-revalidate cache, as in the MVP."""
import threading
import time

_cache = {}
_lock = threading.Lock()
_refreshing = set()


def cached(key, ttl, fn, *, allow_stale=True):
    """Cache successful reads and optionally refresh expired values in the background."""
    with _lock:
        hit = _cache.get(key)
        fresh = hit and time.monotonic() - hit[0] < ttl
        start_bg = allow_stale and hit and not fresh and key not in _refreshing
        if start_bg:
            _refreshing.add(key)
    if fresh:
        return hit[1]
    if hit and allow_stale:
        if start_bg:
            def bg():
                try:
                    val = fn()
                    with _lock:
                        _cache[key] = (time.monotonic(), val)
                except Exception:
                    pass
                finally:
                    with _lock:
                        _refreshing.discard(key)
            threading.Thread(target=bg, daemon=True).start()
        return hit[1]
    val = fn()
    with _lock:
        _cache[key] = (time.monotonic(), val)
    return val


def drop(prefix):
    with _lock:
        for k in [k for k in _cache if k.startswith(prefix)]:
            del _cache[k]
