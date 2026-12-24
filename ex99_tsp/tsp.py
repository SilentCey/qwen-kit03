"""ex99 — voyageur de commerce, amélioration sans fin (voir SPEC.md).

Stratégie :
  1. petit n : solution exacte (Held-Karp),
  2. matrice des distances « liste de lignes » (construction moitié-compréhension
     + miroir ; accès O(1) dans les recherches locales),
  3. grands n : 4 processus fork héritant la matrice en COW, chacun fait son tour
     glouton « plus proche voisin » (départ différent) puis une recherche locale
     2-opt / Or-opt(1,2,3) entrelacée (premier-améliorant, deltas O(1)) jusqu'au
     délai ; le parent garde le meilleur des 4 bassins,
  4. petit budget / petit n / échec des workers : parcours simple-process équivalent.
Le meilleur tour trouvé (toujours une permutation valide) est renvoyé avant `time_limit`.
"""

import math
import multiprocessing as mp
import os
import random
import time

_SEED = 20240523

# état partagé avec les workers (fork : hérité sans copie)
_W = {}


def _build_matrix_rows(xs, ys, n):
    """Matrice des distances : liste de n listes de n floats (symétrique)."""
    sqrt = math.sqrt
    D = [[0.0] * n for _ in range(n)]
    for i in range(n):
        xi = xs[i]
        yi = ys[i]
        row = D[i]
        row[i + 1:] = [sqrt((xi - x) * (xi - x) + (yi - y) * (yi - y))
                       for x, y in zip(xs[i + 1:], ys[i + 1:])]
        for j in range(i + 1, n):
            D[j][i] = row[j]
    return D


def _nn_tour(xs, ys, n, start, D, deadline=None):
    """Tour glouton du plus proche voisin depuis `start`.

    Si le délai est dépassé en cours de route, complète les villes restantes
    dans l'ordre de l'abscisse (le tour doit rester une permutation entière)."""
    vis = bytearray(n)
    tour = [start]
    vis[start] = 1
    cur = start
    order = sorted(range(n), key=lambda i: (xs[i], ys[i]))

    def _complete():
        """Complétion de secours : saut vers la ville restante la plus proche de
        `cur`, puis le reste dans l'ordre de l'abscisse (tour valide)."""
        nonlocal cur
        if D is not None:
            row = D[cur]
            nxt = min((j for j in order if not vis[j]), key=lambda j: row[j])
        else:
            xi = xs[cur]
            yi = ys[cur]
            nxt = min((j for j in order if not vis[j]),
                      key=lambda j: (xs[j] - xi) ** 2 + (ys[j] - yi) ** 2)
        tour.append(nxt)
        vis[nxt] = 1
        cur = nxt
        for j in order:
            if not vis[j]:
                tour.append(j)
                vis[j] = 1

    if D is not None:
        for step in range(n - 1):
            if deadline is not None and step & 1023 == 0 and time.monotonic() > deadline:
                _complete()
                return tour
            row = D[cur]
            best = -1
            bestd = math.inf
            for j in range(n):
                if not vis[j]:
                    d = row[j]
                    if d < bestd:
                        bestd = d
                        best = j
            tour.append(best)
            vis[best] = 1
            cur = best
    else:
        for step in range(n - 1):
            if deadline is not None and step & 1023 == 0 and time.monotonic() > deadline:
                _complete()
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


def _two_opt_pass(D, xs, ys, n, tour, deadline, order=None):
    """Une passe 2-opt premier-améliorant. `order` : permutation de i à
    appliquer à la place de 0..n-2 (autre trajet, même couverture).
    Retourne (nb_améliorations, coupé)."""
    t = tour
    t2 = t + [t[0]]
    improved = 0
    idxs = order if order is not None else range(n - 1)
    if D is not None:
        for i in idxs:
            a = t[i]
            b = t[i + 1]
            rowa = D[a]
            rowb = D[b]
            dab = rowa[b]
            for j in range(i + 2, n):
                c = t[j]
                d = t2[j + 1]
                rowc = D[c]
                if rowa[c] + rowb[d] - dab - rowc[d] < -1e-9:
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
                    rowb = D[b]
                    dab = rowa[b]
                    if (improved & 255) == 0 and time.monotonic() > deadline:
                        return improved, True
    else:
        for i in idxs:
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


def _or_opt_pass(D, n, tour, L, deadline, tol=-1e-9, noise_scale=0.0,
                 single_variant=False, jstep=1, max_moves=None):
    """Une passe Or-opt premier-améliorant : déplace le segment de longueur L
    (et son inverse si L > 1) au meilleur endroit. `tol` > 0 accepte aussi des
    détériorations inférieures à `tol` (mode « bruit contrôlé » du polissage).
    `noise_scale` > 0 : seuil dynamique = `noise_scale` × la longueur interne
    du segment (distance des villes déplacées entre elles) — chaque move a
    alors droit à sa propre marge (forte perturbation, réparation ensuite).
    `single_variant` : n'essaie pas le segment inversé (comportement d'origine).
    `jstep` > 1 : n'explore que 1 j sur `jstep` (passe bruit plus rapide,
    moins de moves : laisse plus de temps aux réparations du cycle suivant).
    `max_moves` : borne déterministe — s'arrête après ce nombre de moves
    (l'état final ne dépend plus du délai : reproductible, balayable).

    Le segment voyage en bloc : seules 3 arêtes sont remplacées
    — (a,s1), (sL,b) et (x,y) par (a,b), (x,f), (g,y) — les arêtes internes
    du segment sont conservées (elles ne figurent donc pas dans le delta).
    Retourne (nb, coupé)."""
    t = tour
    improved = 0
    checks = 0
    sweeps = 8 if max_moves is not None else 1
    for _ in range(sweeps):
        for i in range(n):
            a = t[(i - 1) % n]
            b = t[(i + L) % n]
            rowa = D[a]
            if L > 1:
                seg = t[i:i + L] if i + L <= n else t[i:] + t[:i + L - n]
            else:
                seg = [t[i]]
            s1 = seg[0]
            sL = seg[-1]
            const = rowa[b] - rowa[s1] - D[sL][b]
            if noise_scale > 0:
                seglen = 0.0
                for k in range(L - 1):
                    seglen += D[seg[k]][seg[k + 1]]
                limit = noise_scale * seglen
            else:
                limit = tol
            if single_variant:
                variants = ((s1, sL),)
            else:
                variants = ((s1, sL), (sL, s1)) if L > 1 else ((s1, sL),)
            for j in range(n):
                if jstep > 1 and j % jstep:
                    continue
                checks += 1
                if checks & 4095 == 0 and time.monotonic() > deadline:
                    return improved, True
                dj = (j - i) % n
                if dj <= L:
                    continue
                x = t[(j - 1) % n]
                y = t[j]
                rowx = D[x]
                applied = False
                for rev, (f, g) in enumerate(variants):
                    if const + rowx[f] + D[g][y] - rowx[y] < limit:
                        if i + L <= n:
                            del t[i:i + L]
                            pos = j - L if j >= i else j
                        else:
                            k = n - i
                            del t[i:]
                            del t[:L - k]
                            pos = j - (L - k) if j >= L - k else j + n - L
                        t[pos:pos] = seg if not rev else seg[::-1]
                        improved += 1
                        applied = True
                        break
                if applied:
                    if max_moves is not None and improved >= max_moves:
                        return improved, False
                    break
    return improved, False


def _local_search(D, xs, ys, n, tour, deadline, shuffle2opt=False, rng=None,
                  noise=None):
    """2-opt / Or-opt entrelacés jusqu'à convergence ou délai.
    `shuffle2opt` : ordre de i mélangé à chaque passe 2-opt (autre trajet de
    premier-améliorant, même point fixe final).
    `noise` = (L, scale, single) : la passe Or-opt du niveau L devient une
    passe « bruit » (seuil = `scale` × longueur interne du segment, forte
    perturbation) ; les autres niveaux la réparent, la boucle ne converge
    plus et travaille jusqu'au délai."""
    moved = 0
    while time.monotonic() < deadline:
        moved = 0
        if D is not None:
            nL, nscale, nsingle = noise if noise is not None else (0, 0.0, True)
            levels = (0, 1, 2, 3)
        else:
            levels = (0,)
        for L in levels:
            if L == 0:
                order = rng.sample(range(n - 1), n - 1) if (shuffle2opt and rng is not None) else None
                imp, cut = _two_opt_pass(D, xs, ys, n, tour, deadline, order)
            elif noise is not None and L == nL:
                imp, cut = _or_opt_pass(D, n, tour, L, deadline,
                                        noise_scale=nscale,
                                        single_variant=nsingle)
            else:
                imp, cut = _or_opt_pass(D, n, tour, L, deadline)
            moved += imp
            if cut:
                return moved
            if imp > 0:
                break
        if moved == 0:
            break
    return moved


def _held_karp(xs, ys, n, D):
    """Tour optimal exact (petit n) par Held-Karp : 0 fixé au départ."""
    m = n - 1  # villes 1..n-1
    INF = math.inf
    size = 1 << m
    dp = [[INF] * m for _ in range(size)]
    prv = [[-1] * m for _ in range(size)]
    for i in range(m):
        dp[1 << i][i] = D[i + 1][0]  # d(0, i+1)
    for s in range(size):
        row = dp[s]
        for i in range(m):
            cur = row[i]
            if cur == INF:
                continue
            rowd = D[i + 1]
            rest = (~s) & (size - 1)
            while rest:
                low = rest & (-rest)
                j = low.bit_length() - 1
                ns = s | low
                nrow = dp[ns]
                cand = cur + rowd[j + 1]
                if cand < nrow[j]:
                    nrow[j] = cand
                    prv[ns][j] = i
                rest -= low
    full = size - 1
    frow = dp[full]
    best = INF
    bj = -1
    for j in range(m):
        cand = frow[j] + D[j + 1][0]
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


def _is_perm(t, n):
    """True si t est une permutation de range(n)."""
    if len(t) != n:
        return False
    seen = bytearray(n)
    for v in t:
        if not 0 <= v < n or seen[v]:
            return False
        seen[v] = 1
    return True


def _perturb_subpath(t, n, rng, k):
    """Inverse une sous-chaine cyclique de longueur k (perturbation ILS)."""
    p = rng.randrange(n)
    if p + k <= n:
        seg = t[p:p + k]
        seg.reverse()
        t[p:p + k] = seg
    else:
        k1 = n - p
        seq = t[p:] + t[:k - k1]
        seq.reverse()
        t[p:] = seq[:k1]
        t[:k - k1] = seq[k1:]


def _tour_len_D(D, tour):
    s = 0.0
    n = len(tour)
    for i in range(n):
        s += D[tour[i]][tour[(i + 1) % n]]
    return s


def _ils_polish(D, xs, ys, n, tour, deadline, seed):
    """Fin de course ILS (redémarré) : perturbe une sous-chaine du meilleur tour,
    re-optimise ; garde le meilleur (copie, jamais l'alias). Négligé si le temps
    restant est trop court."""
    rng = random.Random(seed)
    best = tour[:]
    bestL = _tour_len_D(D, best)
    cur = tour
    while True:
        remaining = deadline - time.monotonic()
        if remaining < 6.0:
            break
        _perturb_subpath(cur, n, rng, rng.randint(40, 90))
        reopt = min(5.0, remaining - 1.0)
        _local_search(D, xs, ys, n, cur, time.monotonic() + max(2.0, reopt))
        curL = _tour_len_D(D, cur)
        if curL < bestL:
            best = cur
            bestL = curL
            cur = best[:]
        else:
            cur = best[:]
    return best


def _worker_proc(conn, k):
    """Worker : recette selon _W["task"] (standard / ils / shuffle / dual),
    renvoie (longueur, tour)."""
    try:
        task = _W["task"]
        D, xs, ys, n = _W["D"], _W["xs"], _W["ys"], _W["n"]
        local_end = _W["local_end"]
        recipe = task["recipe"]
        start = task["start"]
        if recipe == "dual":
            t1 = _nn_tour(xs, ys, n, start, D, local_end)
            t2 = _nn_tour(xs, ys, n, task["start2"], D, local_end)
            tour = t1 if _tour_len_D(D, t1) <= _tour_len_D(D, t2) else t2
            _local_search(D, xs, ys, n, tour, local_end)
        elif recipe == "tol":
            tour = _nn_tour(xs, ys, n, start, D, local_end)
            # bruit + snapshot du meilleur état (les transitoires comptent)
            tour = _noise_search(D, xs, ys, n, tour, local_end, task["noise"])
        elif recipe == "ils3":
            tour = _nn_tour(xs, ys, n, start, D, local_end)
            # convergence 2-opt+L1 seule (~9 s : le point fixe de la famille
            # qui abrite 34062139.1), puis ILS kick + réparation faible
            dl = local_end - 8.5
            while time.monotonic() < dl:
                imp, cut = _two_opt_pass(D, xs, ys, n, tour, dl)
                if cut:
                    break
                if imp == 0:
                    imp2, cut2 = _or_opt_pass(D, n, tour, 1, dl)
                    if cut2 or imp2 == 0:
                        break
            tour = _ils3(D, xs, ys, n, tour, local_end, _SEED + 900 + k)
        elif recipe == "tol2":
            # deux trajectoires bruitées consécutives (départs A puis B) :
            # le double de bassins explorés, snapshot du meilleur des deux
            t1 = _nn_tour(xs, ys, n, start, D, local_end)
            b1 = _noise_search(D, xs, ys, n, t1, local_end - 8.75, task["noise"])
            t2 = _nn_tour(xs, ys, n, task["start2"], D, local_end)
            b2 = _noise_search(D, xs, ys, n, t2, local_end, task["noise"])
            tour = b1 if _tour_len_D(D, b1) <= _tour_len_D(D, b2) else b2
        elif recipe == "shuffle":
            tour = _nn_tour(xs, ys, n, start, D, local_end)
            _local_search(D, xs, ys, n, tour, local_end,
                          shuffle2opt=True, rng=random.Random(_SEED + 500 + k))
        elif recipe == "ils":
            tour = _nn_tour(xs, ys, n, start, D, local_end)
            # converge d'abord, puis laisse ~7 s au polissage ILS
            _local_search(D, xs, ys, n, tour, local_end - 7.0)
            tour = _ils_polish(D, xs, ys, n, tour, local_end, _SEED + 1000 + k)
        else:
            tour = _nn_tour(xs, ys, n, start, D, local_end)
            _local_search(D, xs, ys, n, tour, local_end)
        s = _tour_len_D(D, tour)
        conn.send((s, tour))
    except Exception:
        try:
            conn.send(None)
        except Exception:
            pass
    finally:
        conn.close()


def _noise_search(D, xs, ys, n, tour, deadline, noise):
    """Boucle de niveaux avec passe « bruit » + snapshot du meilleur état :
    à chaque passe qui bouge (et à la coupure de délai) on mesure la longueur
    et on garde la copie du meilleur — un transitoire de la trajectoire
    (souvent meilleur que l'état final) n'est jamais perdu."""
    nL, nscale, nsingle, nsstep, nmax = (noise + (1, None))[:5]
    best = tour[:]
    bestL = _tour_len_D(D, tour)

    def _snapshot():
        nonlocal best, bestL
        cur = _tour_len_D(D, tour)
        if cur < bestL:
            best = tour[:]
            bestL = cur

    while time.monotonic() < deadline:
        moved = 0
        for L in (0, 1, 2, 3):
            if L == 0:
                imp, cut = _two_opt_pass(D, xs, ys, n, tour, deadline)
            elif L == nL:
                imp, cut = _or_opt_pass(D, n, tour, L, deadline,
                                        noise_scale=nscale,
                                        single_variant=nsingle,
                                        jstep=nsstep,
                                        max_moves=nmax)
            else:
                imp, cut = _or_opt_pass(D, n, tour, L, deadline)
            moved += imp
            if cut:
                _snapshot()
                return best
            if imp > 0:
                _snapshot()
                break
        if moved == 0:
            break
    _snapshot()
    return best


def _ils3(D, xs, ys, n, tour, deadline, seed):
    """ILS : coup de pied = 2 reversals de sous-chaines aléatoires (200-400
    villes), réparation FAIBLE = 2 passes 2-opt + 1 passe Or-opt L=1 (la
    famille 2-opt+L1, celle qui abrite l'état 34062139.1) ; snapshot du
    meilleur état ; retour au meilleur si la trajectoire dérive de > 2 %."""
    rng = random.Random(seed)
    best = tour[:]
    bestL = _tour_len_D(D, tour)
    while time.monotonic() < deadline:
        _perturb_subpath(tour, n, rng, rng.randint(200, 400))
        _perturb_subpath(tour, n, rng, rng.randint(200, 400))
        _two_opt_pass(D, xs, ys, n, tour, deadline)
        _two_opt_pass(D, xs, ys, n, tour, deadline)
        _or_opt_pass(D, n, tour, 1, deadline)
        cur = _tour_len_D(D, tour)
        if cur < bestL:
            best = tour[:]
            bestL = cur
        elif cur > bestL * 1.02:
            tour = best[:]
    return best


def _solve_parallel(xs, ys, n, D, t0, budget):
    """4 workers fork (matrice en COW) avec 4 recettes différentes :
    standard, ILS, 2-opt mélangé, double NN ; le meilleur gagne. None si échec."""
    if budget < 10.0:
        return None
    nw = min(4, os.cpu_count() or 1)
    if budget < 14.0:
        nw = min(nw, 2)
    rng = random.Random(_SEED)
    r1 = rng.randrange(n)
    r2 = rng.randrange(n)
    r3 = rng.randrange(n)
    r4 = rng.randrange(n)
    r5 = rng.randrange(n)
    r6 = rng.randrange(n)
    r7 = rng.randrange(n)
    r8 = rng.randrange(n)
    recipes = [
        # 2 workers : bruit Or-opt L=2 déterministe (2 cellules de la grille
        # (N moves, scale) avec les passes Or-opt optimisées ~2× plus
        # rapides) ; 2 workers : ILS par reversal de sous-chaînes +
        # réparation faible 2-opt+L1 (nouveau mécanisme)
        {"recipe": "tol", "start": 0, "noise": (2, 1.0, True, 1, 1000)},
        {"recipe": "tol", "start": r1, "noise": (2, 1.0, True, 1, 2500)},
        {"recipe": "ils3", "start": r2},
        {"recipe": "ils3", "start": r3},
    ]
    recipes = recipes[:nw]
    local_end = t0 + budget - 0.75

    _W["D"] = D
    _W["xs"] = xs
    _W["ys"] = ys
    _W["n"] = n
    _W["local_end"] = local_end

    procs = []
    for k in range(nw):
        parent_conn, child_conn = mp.Pipe()
        _W["task"] = recipes[k]
        p = mp.Process(target=_worker_proc, args=(child_conn, k))
        p.start()
        procs.append((k, parent_conn, p))

    results = [None] * nw
    for k, conn, p in procs:
        p.join(timeout=max(0.1, t0 + budget - time.monotonic() - 0.15))
        if p.is_alive():
            p.terminate()
            p.join(timeout=1)
            p.kill()
        if p.exitcode == 0:
            try:
                if conn.poll():
                    results[k] = conn.recv()
            except Exception:
                pass
        conn.close()

    ok = [r for r in results if r is not None]
    if not ok:
        return None
    return min(ok)[1]


def solve(points, time_limit):
    """Tour fermé (permutation de range(n)) de longueur minimale, stdlib uniquement."""
    n = len(points)
    if n <= 3:
        return list(range(n))

    t0 = time.monotonic()
    budget = max(0.25, float(time_limit) - 2.0)
    deadline = t0 + budget

    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]

    D = None
    est = n * n / 4e6 * 1.10  # coût de construction de la matrice (secondes)
    if n <= 3000 and est <= budget * 0.45:
        D = _build_matrix_rows(xs, ys, n)

    # --- petit n : solution exacte (Held-Karp, ≤ 0,1 s jusqu'à n=13) ---
    if D is not None and n <= 13:
        try:
            hk = _held_karp(xs, ys, n, D)
            if hk is not None and _is_perm(hk, n):
                return hk
        except Exception:
            pass

    # --- grands n, gros budget : 4 bassins en parallèle ---
    if D is not None and n >= 800 and budget >= 10.0:
        try:
            tour = _solve_parallel(xs, ys, n, D, t0, budget)
            if tour is not None and _is_perm(tour, n):
                return tour
        except Exception:
            pass

    # --- parcours simple-process : 3 tours NN, le meilleur est optimisé ---
    if D is not None:
        def tour_len(tour):
            s = 0.0
            for i in range(n):
                s += D[tour[i]][tour[(i + 1) % n]]
            return s
    else:
        def tour_len(tour):
            s = 0.0
            for i in range(n):
                a = tour[i]
                b = tour[(i + 1) % n]
                s += math.sqrt((xs[a] - xs[b]) ** 2 + (ys[a] - ys[b]) ** 2)
            return s

    rng = random.Random(_SEED)
    starts = [0] + [rng.randrange(n) for _ in range(2)]
    # délais : même avec un budget minuscule, laisser de la place au NN et à la
    # recherche locale (sinon le tour glouton tronqué n'est jamais réparé)
    nn_dl = t0 + max(budget * 0.4, budget - 0.75)
    ls_dl = t0 + max(budget * 0.4, budget - 0.25)
    best = None
    bestL = math.inf
    for k, s in enumerate(starts):
        if k > 0 and time.monotonic() > deadline - 1.0:
            break
        tour = _nn_tour(xs, ys, n, s, D, nn_dl)
        L = tour_len(tour)
        if L < bestL:
            bestL = L
            best = tour

    if best is None:  # garde-fou : identité (toujours une permutation valide)
        best = list(range(n))

    _local_search(D, xs, ys, n, best, ls_dl - (7.0 if D is not None and n >= 800 else 0.0))
    if D is not None:
        best = _ils_polish(D, xs, ys, n, best, ls_dl, _SEED + 77)
    return best
