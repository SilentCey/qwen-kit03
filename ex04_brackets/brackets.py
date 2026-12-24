"""ex04 — Parenthèses équilibrées avec chaînes (voir SPEC.md)."""

_OPENERS = "([{"
_CLOSERS = {")": "(", "]": "[", "}": "{"}


def check(s):
    """None si correct, sinon index de la première erreur (gauche → droite)."""
    stack = []  # paires (caractère ouvrant, index)
    in_string = False
    quote_start = -1
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if in_string:
            if ch == "\\":
                i += 2  # le backslash échappe le caractère suivant
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            quote_start = i
        elif ch in _OPENERS:
            stack.append((ch, i))
        elif ch in _CLOSERS:
            if not stack or stack[-1][0] != _CLOSERS[ch]:
                return i
            stack.pop()
        i += 1
    if in_string:
        return quote_start
    if stack:
        return stack[0][1]
    return None
