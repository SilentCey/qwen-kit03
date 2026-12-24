"""ex17 — Moteur d'expressions régulières (voir SPEC.md)."""

_MEMO_CAP = 32768


def _parse_class(p, i):
    """p[i] == '[' ; renvoie (nœud, index après ']')."""
    i += 1
    neg = False
    if i < len(p) and p[i] == "^":
        neg = True
        i += 1
    chars = set()
    while i < len(p):
        c = p[i]
        if c == "]":
            i += 1
            return ("cls", neg, frozenset(chars)), i
        if c == "\\" and i + 1 < len(p):
            ch = p[i + 1]
            i += 2
        else:
            ch = c
            i += 1
        if i + 1 < len(p) and p[i] == "-" and p[i + 1] != "]":
            hi = p[i + 1]
            i += 2
            if ord(hi) < ord(ch):
                raise ValueError("intervalle de classe invalide")
            for o in range(ord(ch), ord(hi) + 1):
                chars.add(chr(o))
        else:
            chars.add(ch)
    raise ValueError("classe non fermée")


def _parse_seq(p, i):
    nodes = []
    while i < len(p):
        c = p[i]
        if c in "|)":
            break
        if c in "*+?":
            raise ValueError("quantificateur sans rien à quantifier")
        node, i = _parse_atom(p, i)
        if i < len(p) and p[i] in "*+?":
            if node[0] in ("s", "e"):
                raise ValueError("quantificateur sans rien à quantifier")
            q = p[i]
            if q == "*":
                node = ("star", node)
            elif q == "+":
                node = ("plus", node)
            else:
                node = ("opt", node)
            i += 1
            if i < len(p) and p[i] in "*+?":
                raise ValueError("deux quantificateurs de suite")
        nodes.append(node)
    return nodes, i


def _parse_group(p, i):
    """p[i] == '(' ; renvoie (nœud, index après ')')."""
    i += 1
    first, i = _parse_seq(p, i)
    if i < len(p) and p[i] == "|":
        alts = [tuple(first)]
        while i < len(p) and p[i] == "|":
            i += 1
            s, i = _parse_seq(p, i)
            alts.append(tuple(s))
        node = ("alt", tuple(alts))
    else:
        node = ("seq", tuple(first))
    if i >= len(p):
        raise ValueError("parenthèse non fermée")
    return node, i + 1


def _parse_atom(p, i):
    c = p[i]
    if c == "(":
        return _parse_group(p, i)
    if c == ".":
        return ("any",), i + 1
    if c == "[":
        return _parse_class(p, i)
    if c == "^":
        return ("s",), i + 1
    if c == "$":
        return ("e",), i + 1
    if c == "\\":
        if i + 1 >= len(p):
            raise ValueError("backslash final")
        return ("lit", p[i + 1]), i + 2
    return ("lit", c), i + 1


def _parse(pattern):
    if not isinstance(pattern, str):
        raise ValueError("motif invalide")
    p = pattern
    first, i = _parse_seq(p, 0)
    if i < len(p) and p[i] == "|":
        alts = [tuple(first)]
        while i < len(p) and p[i] == "|":
            i += 1
            s, i = _parse_seq(p, i)
            alts.append(tuple(s))
        if i < len(p):
            raise ValueError("parenthèse en trop")
        return ("alt", tuple(alts))
    if i < len(p):
        raise ValueError("parenthèse en trop")
    if not first:
        return ("seq", ())
    if len(first) == 1:
        return first[0]
    return ("seq", tuple(first))


def _ends_seq(seq, pos, text, n, memo):
    cur = [pos]
    for node in seq:
        nxt = []
        for ppos in cur:
            for e in _ends(node, ppos, text, n, memo):
                if e not in nxt:
                    nxt.append(e)
        cur = nxt
        if not cur:
            break
    return cur


def _star_like(child, starts, text, n, memo):
    """Fins de `child*` (ou `child+` si starts ≠ [pos]) en ordre glouton.

    DFS itératif : un état s'explore entièrement (sa descendance, puis lui-même)
    avant le frère suivant ; un état déjà entièrement exploré est sauté à la
    ré-entrée (ses résultats ont déjà été émis, même continuation)."""
    out = []
    emitted = set()
    black = set()
    stack = []
    for ppos in reversed(dict.fromkeys(starts)):
        stack.append((ppos, False))
    while stack:
        ppos, emit = stack.pop()
        if emit:
            if ppos not in emitted:
                emitted.add(ppos)
                out.append(ppos)
            black.add(ppos)
            continue
        if ppos in black:
            continue
        stack.append((ppos, True))
        for e in reversed(_ends(child, ppos, text, n, memo)):
            if e != ppos:  # un enfant vide dans une répétition : sémantique sre
                stack.append((e, False))
    return out


def _ends(node, pos, text, n, memo):
    key = (id(node), pos)
    cached = memo.get(key)
    if cached is not None:
        return cached
    kind = node[0]
    if kind == "lit":
        r = [pos + 1] if pos < n and text[pos] == node[1] else []
    elif kind == "any":
        r = [pos + 1] if pos < n and text[pos] != "\n" else []
    elif kind == "cls":
        neg, s = node[1], node[2]
        if pos < n and (text[pos] in s) != neg:
            r = [pos + 1]
        else:
            r = []
    elif kind == "s":
        r = [pos] if pos == 0 else []
    elif kind == "e":
        # re : fin de texte, ou juste avant le \n final
        r = [pos] if (pos == n or (pos == n - 1 and n > 0 and text[n - 1] == "\n")) else []
    elif kind == "star":
        r = _star_like(node[1], (pos,), text, n, memo)
    elif kind == "plus":
        r = _star_like(node[1], tuple(_ends(node[1], pos, text, n, memo)),
                       text, n, memo)
    elif kind == "opt":
        es = _ends(node[1], pos, text, n, memo)
        r = es + ([pos] if pos not in es else [])
    elif kind == "alt":
        r = []
        for seq in node[1]:
            for e in _ends_seq(seq, pos, text, n, memo):
                if e not in r:
                    r.append(e)
    else:  # seq
        r = _ends_seq(node[1], pos, text, n, memo)
    if len(r) <= _MEMO_CAP:
        memo[key] = r
    return r


def search(pattern, text):
    """Première correspondance de pattern dans text (voir SPEC.md)."""
    top = _parse(pattern)
    n = len(text)
    memo = {}
    for start in range(n + 1):
        r = _ends(top, start, text, n, memo)
        if r:
            return (start, r[0])
    return None


def fullmatch(pattern, text):
    """True si pattern correspond à tout text (voir SPEC.md)."""
    top = _parse(pattern)
    n = len(text)
    memo = {}
    return n in _ends(top, 0, text, n, memo)
