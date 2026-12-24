"""ex16 — Diff de lignes minimal (voir SPEC.md)."""

from array import array


def _dp(a, b):
    """LCS complet par table (petites entrées), O(N*M)."""
    N, M = len(a), len(b)
    prev = array("i", bytes(4 * (M + 1)))
    rows = []
    for i in range(1, N + 1):
        cur = array("i", bytes(4 * (M + 1)))
        ai = a[i - 1]
        p = prev
        c = cur
        for j in range(1, M + 1):
            if ai == b[j - 1]:
                c[j] = p[j - 1] + 1
            elif p[j] >= c[j - 1]:
                c[j] = p[j]
            else:
                c[j] = c[j - 1]
        rows.append(cur)
        prev = cur
    ops = []
    i, j = N, M
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            ops.append((" ", a[i - 1]))
            i -= 1
            j -= 1
        else:
            up = rows[i - 2][j] if i >= 2 else 0
            left = rows[i - 1][j - 1]
            if up >= left:
                ops.append(("-", a[i - 1]))
                i -= 1
            else:
                ops.append(("+", b[j - 1]))
                j -= 1
    while i > 0:
        ops.append(("-", a[i - 1]))
        i -= 1
    while j > 0:
        ops.append(("+", b[j - 1]))
        j -= 1
    ops.reverse()
    return ops


def _myers(a, b):
    """Algorithme de Myers, coût O((N+M)*D), D = nombre de différences."""
    N, M = len(a), len(b)
    max_d = N + M
    off = max_d
    v = [0] * (2 * max_d + 1)
    v[off + 1] = 0
    trace = []
    d = 0
    D = -1
    while D < 0:
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v[off + k - 1] < v[off + k + 1]):
                x = v[off + k + 1]
            else:
                x = v[off + k - 1] + 1
            y = x - k
            while x < N and y < M and a[x] == b[y]:
                x += 1
                y += 1
            v[off + k] = x
            if x >= N and y >= M:
                D = d
                break
        trace.append(v[off - d: off + d + 1])
        d += 1
    # reconstitution en partant de (N, M)
    ops = []
    x, y = N, M
    dd = D
    while dd > 0:
        vprev = trace[dd - 1]
        base = dd - 1
        k = x - y
        if k == -dd:
            prev_k = k + 1
        elif k == dd:
            prev_k = k - 1
        elif vprev[k - 1 + base] < vprev[k + 1 + base]:
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = vprev[prev_k + base]
        if prev_k == k + 1:
            sx = prev_x
            sy = prev_x - k
            while x > sx:
                ops.append((" ", a[x - 1]))
                x -= 1
                y -= 1
            ops.append(("+", b[y - 1]))
            y -= 1
        else:
            sx = prev_x + 1
            sy = prev_x - prev_k
            while x > sx:
                ops.append((" ", a[x - 1]))
                x -= 1
                y -= 1
            ops.append(("-", a[x - 1]))
            x -= 1
        dd -= 1
    while x > 0 and y > 0:
        ops.append((" ", a[x - 1]))
        x -= 1
        y -= 1
    ops.reverse()
    return ops


def diff(a, b):
    """Diff minimal de deux listes de lignes (voir SPEC.md)."""
    a = list(a)
    b = list(b)
    N, M = len(a), len(b)
    if N == 0:
        return [("+", x) for x in b]
    if M == 0:
        return [("-", x) for x in a]
    if not set(a) & set(b):
        return [("-", x) for x in a] + [("+", x) for x in b]
    if N * M <= 1_000_000:
        return _dp(a, b)
    return _myers(a, b)
