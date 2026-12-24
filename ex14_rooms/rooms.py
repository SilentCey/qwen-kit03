"""ex14 — Planification de réunions (voir SPEC.md)."""

import bisect
import heapq


def _check_meeting(m, n_fields, with_value=False):
    if not isinstance(m, (tuple, list)) or len(m) != n_fields:
        raise ValueError("réunion invalide")
    for x in m:
        if not isinstance(x, int):
            raise ValueError("réunion invalide")
    if m[0] >= m[1]:
        raise ValueError("réunion invalide")
    if with_value and m[2] < 0:
        raise ValueError("réunion invalide")
    return tuple(m)


def assign_rooms(meetings):
    """Salle minimale par réunion (dans l'ordre de l'entrée) : 0..k-1, k minimal."""
    if not isinstance(meetings, (list, tuple)):
        raise ValueError("meetings doit être une liste")
    checked = []
    for idx, m in enumerate(meetings):
        s, e = _check_meeting(m, 2)
        checked.append((s, e, idx))
    result = [0] * len(checked)
    if not checked:
        return result
    order = sorted(checked, key=lambda t: t[0])
    heap = []  # (fin, salle), trié par fin
    next_room = 0
    for s, e, idx in order:
        if heap and heap[0][0] <= s:
            _, room = heapq.heappop(heap)  # la plus tôt disponible est libre
        else:
            room = next_room
            next_room += 1
        heapq.heappush(heap, (e, room))
        result[idx] = room
    return result


def best_schedule(meetings):
    """(valeur max, indices choisis triés) — réunions sans chevauchement, valeur max."""
    if not isinstance(meetings, (list, tuple)):
        raise ValueError("meetings doit être une liste")
    items = []
    for idx, m in enumerate(meetings):
        s, e, v = _check_meeting(m, 3, with_value=True)
        items.append((s, e, v, idx))
    items.sort(key=lambda t: t[1])  # par fin croissante
    n = len(items)
    ends = [t[1] for t in items]
    dp = [0] * (n + 1)  # dp[i] = max sur les i premiers (triés par fin)
    for i in range(1, n + 1):
        s, e, v, _ = items[i - 1]
        j = bisect.bisect_right(ends, s)  # intervalles compatibles parmi les i-1 premiers
        take = v + dp[j]
        skip = dp[i - 1]
        dp[i] = take if take > skip else skip
    total = dp[n]
    chosen = []
    i = n
    while i > 0:
        s, e, v, idx = items[i - 1]
        j = bisect.bisect_right(ends, s)
        if v + dp[j] > dp[i - 1]:
            chosen.append(idx)
            i = j
        else:
            i -= 1
    return (total, sorted(chosen))
