"""ex13 — Solveur de sudoku (voir SPEC.md)."""

_ALL = 0b111111111  # bits 0..8 = chiffres 1..9


def _cells(puzzle):
    if not isinstance(puzzle, str):
        raise ValueError("puzzle invalide")
    cells = []
    for c in puzzle:
        if c.isspace():
            continue
        if c in "0123456789.":
            cells.append(c)
        else:
            raise ValueError("caractère invalide")
    if len(cells) != 81:
        raise ValueError("nombre de cases différent de 81")
    return [0 if c in ".0" else int(c) for c in cells]


def _used(grid, i):
    """Masque des chiffres déjà placés dans la ligne, colonne et bloc de i."""
    r, c = divmod(i, 9)
    b = (r // 3) * 3 + c // 3
    used = 0
    for j in range(9):
        d = grid[r * 9 + j]
        if d:
            used |= 1 << (d - 1)
        d = grid[j * 9 + c]
        if d:
            used |= 1 << (d - 1)
    br, bc = (b // 3) * 3, (b % 3) * 3
    for dr in range(3):
        for dc in range(3):
            d = grid[(br + dr) * 9 + (bc + dc)]
            if d:
                used |= 1 << (d - 1)
    return used


def _popcount(x):
    return bin(x).count("1")


def _solve(grid):
    """Remplit grid in place ; renvoie grid (complet) ou None."""
    best_i = -1
    best_dom = 0
    best_count = 10
    for i in range(81):
        if grid[i]:
            continue
        dom = _ALL & ~_used(grid, i)
        cnt = _popcount(dom)
        if cnt == 0:
            return None
        if cnt < best_count:
            best_count = cnt
            best_i = i
            best_dom = dom
            if cnt == 1:
                break
    if best_i == -1:
        return grid
    d = best_dom
    while d:
        bit = d & -d
        d -= bit
        grid[best_i] = bit.bit_length()
        if _solve(grid) is not None:
            return grid
    grid[best_i] = 0
    return None


def solve(puzzle):
    """Résout le sudoku (81 cases) ; str de 81 chiffres, None si impossible."""
    grid = _cells(puzzle)
    rows = [0] * 9
    cols = [0] * 9
    blocks = [0] * 9
    for i, d in enumerate(grid):
        if not d:
            continue
        r, c = divmod(i, 9)
        b = (r // 3) * 3 + c // 3
        bit = 1 << (d - 1)
        if rows[r] & bit or cols[c] & bit or blocks[b] & bit:
            return None
        rows[r] |= bit
        cols[c] |= bit
        blocks[b] |= bit
    solved = _solve(grid)
    if solved is None:
        return None
    return "".join(str(d) for d in solved)
