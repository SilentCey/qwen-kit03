"""ex05 — Intervalles d'entiers (voir SPEC.md)."""


def _validate(iv):
    """Valide un intervalle (a, b) avec a <= b entiers ; renvoie la copie (a, b)."""
    if not isinstance(iv, (tuple, list)) or len(iv) != 2:
        raise ValueError("intervalle invalide")
    a, b = iv
    if not (isinstance(a, int) and isinstance(b, int)):
        raise ValueError("bornes non entières")
    if a > b:
        raise ValueError("a > b")
    return (a, b)


def merge(intervals):
    """Liste quelconque → liste normalisée (triée, disjointes, non adjacentes fusionnées)."""
    if not intervals:
        return []
    valid = sorted((_validate(iv) for iv in intervals), key=lambda t: (t[0], t[1]))
    out = [valid[0]]
    for a, b in valid[1:]:
        pa, pb = out[-1]
        if a <= pb + 1:  # chevauche ou touche
            out[-1] = (pa, max(pb, b))
        else:
            out.append((a, b))
    return out


def insert(intervals, new):
    """intervals normalisée + un intervalle new → liste normalisée."""
    a, b = _validate(new)
    out = []
    i, n = 0, len(intervals)
    # intervalles strictement avant (sans toucher)
    while i < n and intervals[i][1] + 1 < a:
        out.append(intervals[i])
        i += 1
    # fusion de tout ce qui touche ou chevauche [a, b]
    cur_a, cur_b = a, b
    while i < n and intervals[i][0] <= cur_b + 1:
        cur_a = min(cur_a, intervals[i][0])
        cur_b = max(cur_b, intervals[i][1])
        i += 1
    out.append((cur_a, cur_b))
    while i < n:
        out.append(intervals[i])
        i += 1
    return out


def _as_interval_list(x):
    """Accepte un intervalle simple (tuple) ou une liste d'intervalles → liste normalisée."""
    if isinstance(x, list):
        return merge([_validate(iv) for iv in x])
    return [_validate(x)]


def _subtract_one(a, b, cut_list):
    """Les entiers de [a, b] non couverts par cut_list (normalisée)."""
    res = []
    cur = a
    for ca, cb in cut_list:
        if cur > b:
            break
        if cb < cur:
            continue
        if ca > b:
            break
        if ca > cur:
            res.append((cur, ca - 1))
            cur = ca + 1
        if cb + 1 > cur:
            cur = cb + 1
    if cur <= b:
        res.append((cur, b))
    return res


def subtract(intervals, cut):
    """Entiers couverts par intervals mais pas par cut → liste normalisée."""
    cut_list = _as_interval_list(cut)
    pieces = []
    for iv in intervals:
        a, b = _validate(iv)
        pieces.extend(_subtract_one(a, b, cut_list))
    return merge(pieces)


def covered(intervals):
    """Nombre d'entiers distincts couverts (liste quelconque)."""
    return sum(b - a + 1 for a, b in merge(intervals))
