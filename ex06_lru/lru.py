"""ex06 — Cache LRU (voir SPEC.md)."""

from collections import OrderedDict


def _check_capacity(capacity):
    if not isinstance(capacity, int) or capacity < 1:
        raise ValueError("capacity doit être un int >= 1")


class LRUCache:
    def __init__(self, capacity, on_evict=None):
        _check_capacity(capacity)
        self._capacity = capacity
        self._on_evict = on_evict
        self._data = OrderedDict()  # clé la moins récente en premier
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def _evict_lru(self):
        key, value = self._data.popitem(last=False)
        self._evictions += 1
        if self._on_evict is not None:
            self._on_evict(key, value)

    def get(self, key, default=None):
        if key in self._data:
            self._data.move_to_end(key)
            self._hits += 1
            return self._data[key]
        self._misses += 1
        return default

    def put(self, key, value):
        if key in self._data:
            self._data[key] = value
            self._data.move_to_end(key)
        else:
            self._data[key] = value
            if len(self._data) > self._capacity:
                self._evict_lru()

    def delete(self, key):
        if key in self._data:
            del self._data[key]
            return True
        return False

    def peek(self, key, default=None):
        return self._data.get(key, default)

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return key in self._data

    def keys(self):
        return list(self._data.keys())

    def resize(self, capacity):
        _check_capacity(capacity)
        self._capacity = capacity
        while len(self._data) > self._capacity:
            self._evict_lru()

    def stats(self):
        return {"hits": self._hits, "misses": self._misses, "evictions": self._evictions}
