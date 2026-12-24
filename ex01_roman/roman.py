"""ex01 — Chiffres romains en forme canonique (voir SPEC.md)."""

import re

# Tâbles de conversion, par valeur décroissante.
_TABLE = (
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)

# Forme canonique stricte : MMCCCXCIX au plus, groupes indépendants.
_CANON = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")

_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def to_roman(n):
    """Entier de 1 à 3999 → chaîne canonique en majuscules."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("n doit être un int")
    if not 1 <= n <= 3999:
        raise ValueError("n doit être dans [1, 3999]")
    parts = []
    for value, symbol in _TABLE:
        while n >= value:
            parts.append(symbol)
            n -= value
    return "".join(parts)


def from_roman(s):
    """Chaîne canonique en majuscules → entier (strict)."""
    if not isinstance(s, str):
        raise ValueError("s doit être une str")
    if not s:
        raise ValueError("chaîne vide")
    if not _CANON.match(s):
        raise ValueError("forme non canonique")
    total = 0
    prev = 0
    for ch in reversed(s):
        v = _VALUES[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    return total
