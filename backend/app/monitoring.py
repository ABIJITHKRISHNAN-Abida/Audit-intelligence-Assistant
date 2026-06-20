import time
from functools import wraps

def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        res = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"[METRIC] {func.__name__}_latency={elapsed:.3f}s")
        return res
    return wrapper
