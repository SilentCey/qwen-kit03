"""ex99 — voyageur de commerce, amélioration sans fin (voir SPEC.md).

Stratégie :
  1. matrice des distances plate (si la taille/budget le permettent),
  2. construction : plusieurs tours gloutons « plus proche voisin »,
  3. recherche locale 2-opt / Or-opt entrelacés (deltas O(1) via la matrice),
  4. ILS en chaîne : double-bridge aléatoire + 2-opt, acceptation « meilleur
     que l'état courant », le meilleur global est toujours retenu.
Le meilleur tour trouvé est toujours renvoyé avant `time_limit`.
"""

import math
import random
import time
from array import array

_SEED = 20240523


def _nn_tour(xs, ys, n, start, D, deadline=None):
    """Tour glouton du plus proche voisin depuis `start`.

    Si le délai est dépassé en cours de route, complète les villes restantes
    dans l'ordre de l'abscisse (le tour doit rester une permutation entière)."""
    vis = bytearray(n)
    tour = [start]
    vis[start] = 1
    cur = start
    order = sorted(range(n), key=lambda i: (xs[i], ys[i]))
    if D is not None:
        for step in range(n - 1):
            if deadline is not None and step & 1023 == 0 and time.monotonic() > deadline:
                for j in order:
                    if not vis[j]:
                        tour.append(j)
                        vis[j] = 1
                return tour
            base = cur * n
            best = -1
            bestd = math.inf
            for j in range(n):
                if not vis[j]:
                    d = D[base + j]
                    if d < bestd:
                        bestd = d
                        best = j
            tour.append(best)
            vis[best] = 1
            cur = best
    else:
        for step in range(n - 1):
            if deadline is not None and step & 1023 == 0 and time.monotonic() > deadline:
                for j in order:
                    if not vis[j]:
                        tour.append(j)
                        vis[j] = 1
                return tour
            xi = xs[cur]
            yi = ys[cur]
            best = -1
            bestd = math.inf
            for j in range(n):
                if not vis[j]:
                    dx = xi - xs[j]
                    dy = yi - ys[j]
                    d = math.sqrt(dx * dx + dy * dy)
                    if d < bestd:
                        bestd = d
                        best = j
            tour.append(best)
            vis[best] = 1
            cur = best
    return tour


def _two_opt_pass(D, xs, ys, n, tour, deadline):
    """Une passe 2-opt premier-améliorant. Retourne (nb_améliorations, coupé)."""
    t = tour
    t2 = t + [t[0]]
    improved = 0
    if D is not None:
        for i in range(n - 1):
            a = t[i]
            b = t[i + 1]
            an = a * n
            bn = b * n
            dab = D[an + b]
            for j in range(i + 2, n):
                c = t[j]
                d = t2[j + 1]
                cn = c * n
                if D[an + c] + D[bn + d] - dab - D[cn + d] < -1e-9:
                    lo = i + 1
                    hi = j
                    seg = t[lo:hi + 1]
                    seg.reverse()
                    t[lo:hi + 1] = seg
                    seg2 = t2[lo:hi + 1]
                    seg2.reverse()
                    t2[lo:hi + 1] = seg2
                    improved += 1
                    b = t[i + 1]
                    bn = b * n
                    dab = D[an + b]
                    if (improved & 255) == 0 and time.monotonic() > deadline:
                        return improved, True
    else:
        for i in range(n - 1):
            a = t[i]
            b = t[i + 1]
            ax = xs[a]
            ay = ys[a]
            bx = xs[b]
            by = ys[b]
            dab = math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)
            for j in range(i + 2, n):
                c = t[j]
                cd = t2[j + 1]
                cx = xs[c]
                cy = ys[c]
                dcx = ax - cx
                dcy = ay - cy
                dac = math.sqrt(dcx * dcx + dcy * dcy)
                if dac <= dab:  # borne : d(b,d) >= 0 et d(c,d) >= 0
                    dd_x = bx - xs[cd]
                    dd_y = by - ys[cd]
                    dbd = math.sqrt(dd_x * dd_x + dd_y * dd_y)
                    cd_x = cx - xs[cd]
                    cd_y = cy - ys[cd]
                    dcd = math.sqrt(cd_x * cd_x + cd_y * cd_y)
                    if dac + dbd - dab - dcd < -1e-9:
                        lo = i + 1
                        hi = j
                        seg = t[lo:hi + 1]
                        seg.reverse()
                        t[lo:hi + 1] = seg
                        seg2 = t2[lo:hi + 1]
                        seg2.reverse()
                        t2[lo:hi + 1] = seg2
                        improved += 1
                        b = t[i + 1]
                        bx = xs[b]
                        by = ys[b]
                        dab = math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)
                        if (improved & 255) == 0 and time.monotonic() > deadline:
                            return improved, True
    return improved, False


def _or_opt_pass(D, n, tour, L, deadline):
    """Une passe Or-opt premier-améliorant : segments de longueur L.

    Pour L > 1, le segment est aussi tenté inversé. Retourne (nb, coupé)."""
    t = tour
    improved = 0
    for i in range(n):
        a = t[(i - 1) % n]
        b = t[(i + L) % n]
        if i + L <= n:
            seg = t[i:i + L]
        else:
            seg = t[i:] + t[:i + L - n]
        s1 = seg[0]
        sL = seg[-1]
        const = D[a * n + b]
        const -= D[a * n + s1]
        for k in range(L - 1):
            const -= D[seg[k] * n + seg[k + 1]]
        const -= D[sL * n + b]
        variants = ((s1, sL), (sL, s1)) if L > 1 else ((s1, sL),)
        applied = False
        for j in range(n):
            if (j - i) % n <= L:
                continue  # insertion adjacente au segment : dégénérée
            x = t[(j - 1) % n]
            y = t[j]
            xy = D[x * n + y]
            for rev, (f, g) in enumerate(variants):
                if const + D[f * n + x] + D[g * n + y] - xy < -1e-9:
                    # appliquer : retirer le segment, l'insérer avant y
                    if i + L <= n:
                        del t[i:i + L]
                        pos = j - L if j >= i else j
                    else:
                        k = n - i
                        del t[i:]
                        del t[0:L - k]
                        pos = j - L if j >= i else j - (L - k)
                    if rev:
                        t[pos:pos] = seg[::-1]
                    else:
                        t[pos:pos] = seg
                    improved += 1
                    applied = True
                    break
            if applied:
                break  # la tour a changé : reprendre au prochain i
        if (improved & 255) == 0 and time.monotonic() > deadline:
            return improved, True
    return improved, False


def _held_karp(xs, ys, n, D):
    """Tour optimal exact (petit n) par Held-Karp : 0 fixé au départ."""
    m = n - 1  # villes 1..n-1
    INF = math.inf
    size = 1 << m
    dp = [[INF] * m for _ in range(size)]
    prv = [[-1] * m for _ in range(size)]
    for i in range(m):
        v = i + 1
        dp[1 << i][i] = D[v]  # d(0, v)
    for s in range(size):
        row = dp[s]
        prow = prv[s]
        for i in range(m):
            cur = row[i]
            if cur == INF:
                continue
            base = (i + 1) * n
            rest = (~s) & (size - 1)
            while rest:
                low = rest & (-rest)
                j = low.bit_length() - 1
                ns = s | low
                nrow = dp[ns]
                cand = cur + D[base + j + 1]
                if cand < nrow[j]:
                    nrow[j] = cand
                    prv[ns][j] = i
                rest -= low
    full = size - 1
    frow = dp[full]
    best = INF
    bj = -1
    for j in range(m):
        cand = frow[j] + D[j + 1]
        if cand < best:
            best = cand
            bj = j
    tour = [0]
    s = full
    j = bj
    while j != -1:
        tour.append(j + 1)
        pi = prv[s][j]
        s ^= 1 << j
        j = pi
    tour.reverse()
    return tour


def _random_double_bridge(rng, n, tour):
    cuts = rng.sample(range(1, n), 3)
    p1, p2, p3 = sorted(cuts)
    return tour[:p1] + tour[p2:p3] + tour[p1:p2] + tour[p3:]


def _local_search(D, xs, ys, n, tour, deadline, use_or_opt=True):
    """2-opt / Or-opt entrelacés jusqu'à convergence ou délai."""
    moved = 0
    while time.monotonic() < deadline:
        moved = 0
        for L in ((0, 1, 2, 3) if (use_or_opt and D is not None) else (0,)):
            if L == 0:
                imp, cut = _two_opt_pass(D, xs, ys, n, tour, deadline)
            else:
                imp, cut = _or_opt_pass(D, n, tour, L, deadline)
            moved += imp
            if cut:
                return moved
            if imp > 0:
                break  # après toute amélioration, repartir du 2-opt
        if moved == 0:
            break
    return moved


def solve(points, time_limit):
    n = len(points)
    if n == 0:
        return []
    if n <= 3:
        return list(range(n))

    t0 = time.monotonic()
    budget = max(0.25, float(time_limit) - 2.0)
    deadline = t0 + budget

    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]

    # --- matrice des distances ? (coût ~ n²/4e6 * 2.4 s, 8 octets/entrée) ---
    D = None
    est = n * n / 4e6 * 2.4
    if n <= 3000 and est <= budget * 0.35:
        D = array("d", bytes(8 * n * n))
        for i in range(n):
            xi = xs[i]
            yi = ys[i]
            base = i * n
            for j in range(i + 1, n):
                dx = xi - xs[j]
                dy = yi - ys[j]
                D[base + j] = math.sqrt(dx * dx + dy * dy)
                D[j * n + i] = D[base + j]

    # --- petit n : solution exacte (Held-Karp, ≤ 0,1 s jusqu'à n=13) ---
    if D is not None and n <= 13:
        try:
            hk = _held_karp(xs, ys, n, D)
            if hk is not None and sorted(hk) == list(range(n)):
                return hk
        except Exception:
            pass

    if D is not None:
        def tour_len(tour):
            s = 0.0
            for i in range(n):
                s += D[tour[i] * n + tour[(i + 1) % n]]
            return s
    else:
        def tour_len(tour):
            s = 0.0
            prev = tour[0]
            for k in tour[1:] + [tour[0]]:
                dx = xs[prev] - xs[k]
                dy = ys[prev] - ys[k]
                s += math.sqrt(dx * dx + dy * dy)
                prev = k
            return s

    # --- construction : plusieurs plus-proches-voisins ---
    rng = random.Random(_SEED)
    starts = [0] + [rng.randrange(n) for _ in range(2)]
    best = None
    bestL = math.inf
    for s in starts:
        tour = _nn_tour(xs, ys, n, s, D, t0 + budget - 0.75)
        L = tour_len(tour)
        if L < bestL:
            bestL = L
            best = tour
        if time.monotonic() > deadline - 1.0:
            break

    # --- phase A : recherche locale complète (2-opt / Or-opt) ---
    _local_search(D, xs, ys, n, best, t0 + budget * 0.55)
    bestL = tour_len(best)

    # --- phase B : ILS en chaîne (double-bridge aléatoire + 2-opt) ---
    hard = deadline - 0.25
    if time.monotonic() < hard - 2.5:
        cur = best[:]
        curL = bestL
        while time.monotonic() < hard - 2.0:
            cand = _random_double_bridge(rng, n, cur)
            for _ in range(2):
                _, cut = _two_opt_pass(D, xs, ys, n, cand, hard - 0.5)
                if cut:
                    break
            Lc = tour_len(cand)
            if Lc < curL - 1e-9:
                cur = cand
                curL = Lc
            if Lc < bestL - 1e-9:
                bestL = Lc
                best = cand

    # --- phase C : polissage Or-opt / 2-opt du meilleur ---
    if time.monotonic() < hard:
        _local_search(D, xs, ys, n, best, hard)
    return best
