# ex06 — Cache LRU

Fichier à compléter : `lru.py`

`class LRUCache`

- `LRUCache(capacity, on_evict=None)` : `capacity` est un `int` ≥ 1, sinon `ValueError`.
  `on_evict(key, value)` est appelé à chaque éviction, mais pas lors d'un écrasement ni d'un `delete`.
- `get(key, default=None)` : renvoie la valeur, ou `default` si absente. Une clé trouvée
  devient la plus récemment utilisée. Compte un *hit* ou un *miss*.
- `put(key, value)` : insère ou met à jour. Une mise à jour remplace la valeur, rend la clé la plus
  récente et n'évince rien. Une insertion qui dépasse la capacité évince la clé la moins récemment
  utilisée.
- `delete(key) -> bool` : supprime la clé si elle est présente (sans callback) ; `True` si supprimée.
- `peek(key, default=None)` : comme `get`, mais sans toucher à l'ordre ni aux statistiques.
- `len(cache)`, `key in cache` : sans toucher à l'ordre ni aux statistiques.
- `keys() -> list` : clés de la moins récente à la plus récente.
- `resize(capacity)` : nouvelle capacité (≥ 1, sinon `ValueError`) ; évince les moins récentes
  (avec callback) tant qu'il y a trop d'éléments.
- `stats() -> dict` : `{"hits": int, "misses": int, "evictions": int}`.

Performance : chaque opération en O(1) en moyenne (le test fait 300 000 opérations en moins de 3 s).
