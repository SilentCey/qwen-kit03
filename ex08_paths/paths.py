"""ex08 — Plus court chemin sur grille (voir SPEC.md)."""

import heapq


def _validate(grid):
    """Renvoie (rows, n_rows, n_cols, start, goal) ou lève ValueError."""
    if grid is None or isinstance(grid, (str, bytes)):
        raise ValueError("grille invalide")
    try:
        rows = list(grid)
    except TypeError:
        raise ValueError("grille invalide") from None
    if not rows:
        raise ValueError("grille vide")
    n_cols = None
    start = goal = None
    n_s = n_e = 0
    for r, row in enumerate(rows):
        if not isinstance(row, str):
            raise ValueError("ligne invalide")
        if n_cols is None:
            n_cols = len(row)
            if n_cols == 0:
                raise ValueError("grille vide")
        elif len(row) != n_cols:
            raise ValueError("grille non rectangulaire")
        for c, ch in enumerate(row):
            if ch == "S":
                n_s += 1
                start = (r, c)
            elif ch == "E":
                n_e += 1
                goal = (r, c)
            elif ch == "#" or ch == "." or "1" <= ch <= "9":
                pass
            else:
                raise ValueError("caractère inconnu")
    if n_s != 1 or n_e != 1:
        raise ValueError("S ou E absent ou en double")
    return rows, len(rows), n_cols, start, goal


def shortest_path(grid):
    """(coût minimal, chemin [(ligne, col), …]) ou None si E inaccessible."""
    rows, n_rows, n_cols, start, goal = _validate(grid)
    s_r, s_c = start
    g_r, g_c = goal
    s_idx = s_r * n_cols + s_c
    g_idx = g_r * n_cols + g_c

    # Coût d'entrée de chaque case (0 = mur), précalculé à plat.
    cost = [0] * (n_rows * n_cols)
    for r, row in enumerate(rows):
        base = r * n_cols
        for c, ch in enumerate(row):
            if ch != "#":
                cost[base + c] = 1 if ch in ".ES" else ord(ch) - 48

    INF = float("inf")
    dist = [INF] * (n_rows * n_cols)
    prev = [-1] * (n_rows * n_cols)
    dist[s_idx] = 0
    pq = [(0, s_idx)]
    found = False
    while pq:
        d, idx = heapq.heappop(pq)
        if d > dist[idx]:
            continue
        if idx == g_idx:
            found = True
            break
        r = idx // n_cols
        c = idx - r * n_cols
        if r > 0:
            nb = idx - n_cols
            w = cost[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = idx
                    heapq.heappush(pq, (nd, nb))
        if r + 1 < n_rows:
            nb = idx + n_cols
            w = cost[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = idx
                    heapq.heappush(pq, (nd, nb))
        if c > 0:
            nb = idx - 1
            w = cost[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = idx
                    heapq.heappush(pq, (nd, nb))
        if c + 1 < n_cols:
            nb = idx + 1
            w = cost[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = idx
                    heapq.heappush(pq, (nd, nb))
    if not found:
        return None

    path = []
    cur = g_idx
    while cur != -1:
        r, c = divmod(cur, n_cols)
        path.append((r, c))
        cur = prev[cur]
    path.reverse()
    return dist[g_idx], path
