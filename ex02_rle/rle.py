"""ex02 — Run-length encoding (voir SPEC.md).

« Chiffre » = uniquement les caractères ASCII 0 à 9.
"""

import re

_DIGITS = frozenset("0123456789")
# Séquence de groupes : compte ≥ 1 sans zéro initial, puis un caractère non chiffre.
_GROUP = re.compile(r"^([1-9]\d*[^\d])*$", re.ASCII)


def encode(s):
    """Suites identiques → <nombre><caractère> (nombre toujours écrit)."""
    if not isinstance(s, str):
        raise ValueError("s doit être une str")
    out = []
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if ch in _DIGITS:
            raise ValueError("chiffre interdit en entrée")
        j = i + 1
        while j < n and s[j] == ch:
            j += 1
        out.append(f"{j - i}{ch}")
        i = j
    return "".join(out)


def decode(s):
    """<nombre><caractère>… → texte d'origine (strict)."""
    if not isinstance(s, str):
        raise ValueError("s doit être une str")
    if not _GROUP.match(s):
        raise ValueError("entrée mal formée")
    out = []
    i, n = 0, len(s)
    while i < n:
        j = i
        while j < n and s[j] in _DIGITS:
            j += 1
        count = int(s[i:j])
        out.append(s[j] * count)
        i = j + 1
    return "".join(out)
