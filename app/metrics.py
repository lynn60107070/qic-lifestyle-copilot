import time
from collections import defaultdict

_metrics = defaultdict(list)

def timed(fn):
    def wrapped(*a, **k):
        t0 = time.time()
        out = fn(*a, **k)
        _metrics["latencies_ms"].append((time.time()-t0)*1000)
        return out
    return wrapped

def log_click(card_id, reward=1.0):
    _metrics["clicks"].append((card_id, reward))

def snapshot():
    lats = [x for x in _metrics["latencies_ms"]]
    p95 = sorted(lats)[int(0.95*len(lats))-1] if lats else 0
    return {
        "calls": len(lats),
        "p95_ms": round(p95,2),
        "clicks": len(_metrics["clicks"])
    }
