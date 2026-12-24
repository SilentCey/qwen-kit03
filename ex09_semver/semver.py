"""ex09 — Versions sémantiques (SemVer 2.0.0) et plages (voir SPEC.md)."""

import re

_NUM = r"(?:0|[1-9][0-9]*)"
_IDENT = r"[0-9A-Za-z-]+"
_VER_RE = re.compile(
    rf"^({_NUM})\.({_NUM})\.({_NUM})"
    rf"(?:-({_IDENT}(?:\.{_IDENT})*))?"
    rf"(?:\+({_IDENT}(?:\.{_IDENT})*))?$"
)
_INT_RE = re.compile(r"[0-9]+$")
_PART1_RE = re.compile(rf"({_NUM})$")
_PART2_RE = re.compile(rf"({_NUM})\.({_NUM})$")
_HYPHEN_RE = re.compile(r"(\S+)\s+-\s+(\S+)")


def parse(s):
    """(majeur, mineur, correctif, prerelease, build) — lève ValueError sinon."""
    if not isinstance(s, str):
        raise ValueError("version invalide")
    m = _VER_RE.match(s)
    if not m:
        raise ValueError("version invalide")
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    pre = ()
    if m.group(4) is not None:
        pre = []
        for ident in m.group(4).split("."):
            if _INT_RE.fullmatch(ident):
                if len(ident) > 1 and ident[0] == "0":
                    raise ValueError("zéro initial dans identifiant numérique")
                pre.append(int(ident))
            else:
                pre.append(ident)
        pre = tuple(pre)
    build = tuple(m.group(5).split(".")) if m.group(5) is not None else ()
    return (major, minor, patch, pre, build)


def _coerce(v):
    if isinstance(v, str):
        return parse(v)
    if (
        isinstance(v, tuple)
        and len(v) == 5
        and all(isinstance(x, int) for x in v[:3])
    ):
        return v
    raise ValueError("version invalide")


def _cmp_pre(pa, pb):
    for xa, xb in zip(pa, pb):
        if isinstance(xa, int) and isinstance(xb, int):
            if xa != xb:
                return -1 if xa < xb else 1
        elif isinstance(xa, int):
            return -1  # numérique < alphanumérique
        elif isinstance(xb, int):
            return 1
        elif xa != xb:
            return -1 if xa < xb else 1
    if len(pa) != len(pb):
        return -1 if len(pa) < len(pb) else 1
    return 0


def compare(a, b):
    """-1, 0 ou 1 selon la précédence SemVer (build ignoré)."""
    va, vb = _coerce(a), _coerce(b)
    for x, y in zip(va[:3], vb[:3]):
        if x < y:
            return -1
        if x > y:
            return 1
    pa, pb = va[3], vb[3]
    if not pa and not pb:
        return 0
    if not pa:
        return 1
    if not pb:
        return -1
    return _cmp_pre(pa, pb)


def _tilde_caret(op, partial):
    """Renvoie la liste de contraintes (op, version) pour ~ ou ^."""
    m = _PART1_RE.fullmatch(partial)
    if m:
        n = int(m.group(1))
        lower = f"{n}.0.0"
        if op == "~" or n > 0:
            upper = f"{n + 1}.0.0"
        else:  # ^0
            upper = "1.0.0"
        return [(">=", lower), ("<", upper)]
    m = _PART2_RE.fullmatch(partial)
    if m:
        n, p = int(m.group(1)), int(m.group(2))
        lower = f"{n}.{p}.0"
        if op == "~":
            upper = f"{n}.{p + 1}.0"
        else:  # ^
            upper = f"{n + 1}.0.0" if n > 0 else f"0.{p + 1}.0"
        return [(">=", lower), ("<", upper)]
    v = parse(partial)  # version complète ou ValueError
    n, p, t = v[:3]
    lower = partial
    if op == "~":
        upper = f"{n}.{p + 1}.0"
    else:
        if n > 0:
            upper = f"{n + 1}.0.0"
        elif p > 0:
            upper = f"0.{p + 1}.0"
        else:
            upper = f"0.0.{t + 1}"
    return [(">=", lower), ("<", upper)]


_WILD = ("x", "X", "*")


def _bare(tok):
    """Comparateur sans opérateur : version complète ou joker partiel."""
    try:
        parse(tok)
        return [("=", tok)]
    except ValueError:
        pass
    parts = tok.split(".")
    if len(parts) > 3:
        raise ValueError("plage invalide")
    vals = []
    for p in parts:
        m = re.fullmatch(_NUM, p)
        if m:
            vals.append(int(p))
        elif p in _WILD:
            vals.append(None)
        else:
            raise ValueError("plage invalide")
    # les nombres doivent précéder les jokers
    for i, x in enumerate(vals):
        if x is not None and any(y is None for y in vals[:i]):
            raise ValueError("plage invalide")
    if len(vals) == 1:
        if vals[0] is None:
            return []
        n = vals[0]
        return [(">=", f"{n}.0.0"), ("<", f"{n + 1}.0.0")]
    if vals[0] is None:
        raise ValueError("plage invalide")
    n = vals[0]
    if len(vals) == 2:
        if vals[1] is None:
            return [(">=", f"{n}.0.0"), ("<", f"{n + 1}.0.0")]
        p = vals[1]
        return [(">=", f"{n}.{p}.0"), ("<", f"{n}.{p + 1}.0")]
    if vals[1] is None:
        raise ValueError("plage invalide")
    p = vals[1]
    return [(">=", f"{n}.{p}.0"), ("<", f"{n}.{p + 1}.0")]


def _parse_comparator(tok):
    if not tok:
        raise ValueError("plage invalide")
    if tok[0] in "~^":
        if len(tok) == 1:
            raise ValueError("plage invalide")
        return _tilde_caret(tok[0], tok[1:])
    if tok[0] in "=<>":
        if tok.startswith(">=") or tok.startswith("<="):
            op, rest = tok[:2], tok[2:]
        else:
            op, rest = tok[0], tok[1:]
        if not rest:
            raise ValueError("plage invalide")
        parse(rest)  # version complète exigée
        return [(op, rest)]
    return _bare(tok)


def _parse_set(set_str):
    s = set_str.strip()
    if not s:
        return []
    m = _HYPHEN_RE.fullmatch(s)
    if m:
        a = parse(m.group(1))  # ValueError si incomplet
        b = parse(m.group(2))
        return [(">=", m.group(1)), ("<=", m.group(2))]
    constraints = []
    for tok in s.split():
        constraints.extend(_parse_comparator(tok))
    return constraints


_OPS = {
    "=": lambda c: c == 0,
    ">": lambda c: c > 0,
    ">=": lambda c: c >= 0,
    "<": lambda c: c < 0,
    "<=": lambda c: c <= 0,
}


def satisfies(version, rng):
    """True si version (str SemVer) satisfait la plage rng (str)."""
    v = parse(version)
    if not isinstance(rng, str):
        raise ValueError("plage invalide")
    sets = [_parse_set(s) for s in rng.split("||")]
    for constraints in sets:
        if all(_OPS[op](compare(v, t)) for op, t in constraints):
            return True
    return False
