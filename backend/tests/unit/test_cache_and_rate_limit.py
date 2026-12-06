from app.core.cache import TTLCache
from app.core.rate_limit import SlidingWindowRateLimiter


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_cache_returns_value_until_it_expires():
    clock = FakeClock()
    cache = TTLCache[str](max_entries=2, ttl_seconds=10, clock=clock)
    cache.set("a", "value")
    assert cache.get("a") == "value"
    clock.now = 11
    assert cache.get("a") is None
    assert len(cache) == 0


def test_cache_evicts_least_recently_used_entry():
    cache = TTLCache[int](max_entries=2, ttl_seconds=60)
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.get("a") == 1
    cache.set("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1 and cache.get("c") == 3


def test_cache_with_zero_ttl_is_disabled():
    cache = TTLCache[int](max_entries=2, ttl_seconds=0)
    cache.set("a", 1)
    assert cache.get("a") is None


def test_rate_limiter_blocks_then_recovers():
    clock = FakeClock()
    limiter = SlidingWindowRateLimiter(limit=2, window_seconds=60, clock=clock)
    assert limiter.check("client") == 0.0
    assert limiter.check("client") == 0.0
    assert limiter.check("client") > 0
    assert limiter.check("other") == 0.0
    clock.now = 61
    assert limiter.check("client") == 0.0


def test_rate_limiter_bounds_tracked_clients():
    limiter = SlidingWindowRateLimiter(limit=1, max_keys=3)
    for index in range(10):
        limiter.check(f"client-{index}")
    assert len(limiter._hits) <= 3
