"""ex12 — Parseur JSON strict (RFC 8259) sans json/ast/eval (voir SPEC.md)."""

import sys

_WS = " \t\n\r"
_DIGITS = "0123456789"
_HEX = "0123456789abcdefABCDEF"


class JSONError(ValueError):
    def __init__(self, message, pos):
        super().__init__(f"{message} (pos {pos})")
        self.pos = pos


def _is_hex4(s):
    return len(s) == 4 and all(c in _HEX for c in s)


class _Parser:
    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    def error(self, message, pos=None):
        raise JSONError(message, self.i if pos is None else pos)

    def skip_ws(self):
        s, n = self.s, self.n
        i = self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def parse(self):
        self.skip_ws()
        if self.i >= self.n:
            self.error("fin de texte inattendue")
        value = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            self.error("contenu en trop après la valeur")
        return value

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            self.error("fin de texte inattendue")
        ch = self.s[self.i]
        if ch == "{":
            return self.parse_object()
        if ch == "[":
            return self.parse_array()
        if ch == '"':
            return self.parse_string()
        if ch == "t":
            return self.parse_literal("true", True)
        if ch == "f":
            return self.parse_literal("false", False)
        if ch == "n":
            return self.parse_literal("null", None)
        if ch in "-0123456789":
            return self.parse_number()
        self.error("caractère inattendu")

    def parse_literal(self, word, value):
        if self.s.startswith(word, self.i):
            self.i += len(word)
            return value
        self.error("littéral invalide", self.i)

    def parse_string(self):
        s, n = self.s, self.n
        i = self.i + 1
        out = []
        while True:
            if i >= n:
                self.error("chaîne non terminée", n)
            ch = s[i]
            if ch == '"':
                self.i = i + 1
                return "".join(out)
            if ch == "\\":
                bs = i
                i += 1
                if i >= n:
                    self.error("échappement invalide", bs)
                esc = s[i]
                if esc == '"':
                    out.append('"')
                    i += 1
                elif esc == "\\":
                    out.append("\\")
                    i += 1
                elif esc == "/":
                    out.append("/")
                    i += 1
                elif esc == "b":
                    out.append("\b")
                    i += 1
                elif esc == "f":
                    out.append("\f")
                    i += 1
                elif esc == "n":
                    out.append("\n")
                    i += 1
                elif esc == "r":
                    out.append("\r")
                    i += 1
                elif esc == "t":
                    out.append("\t")
                    i += 1
                elif esc == "u":
                    hx = i + 1
                    if hx + 4 > n or not _is_hex4(s[hx : hx + 4]):
                        self.error("échappement invalide", bs)
                    cp = int(s[hx : hx + 4], 16)
                    # paire de substitution : high suivi de \uDC00-DFFF
                    if (
                        0xD800 <= cp <= 0xDBFF
                        and hx + 10 <= n
                        and s[hx + 4 : hx + 6] == "\\u"
                        and _is_hex4(s[hx + 6 : hx + 10])
                    ):
                        cp2 = int(s[hx + 6 : hx + 10], 16)
                        if 0xDC00 <= cp2 <= 0xDFFF:
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                            i = hx + 10
                            out.append(chr(cp))
                            continue
                    i = hx + 4
                    out.append(chr(cp))  # substitution isolée : gardée telle quelle
                    continue
                else:
                    self.error("échappement invalide", bs)
            elif ord(ch) < 0x20:
                self.error("caractère de contrôle non échappé", i)
            else:
                out.append(ch)
                i += 1

    def parse_number(self):
        s, n = self.s, self.n
        i = self.i
        if s[i] == "-":
            i += 1
        if i >= n or s[i] not in _DIGITS:
            self.error("nombre invalide", i)
        if s[i] == "0":
            i += 1
        else:
            while i < n and s[i] in _DIGITS:
                i += 1
        is_float = False
        if i < n and s[i] == ".":
            is_float = True
            i += 1
            if i >= n or s[i] not in _DIGITS:
                self.error("nombre invalide", i)
            while i < n and s[i] in _DIGITS:
                i += 1
        if i < n and s[i] in "eE":
            is_float = True
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            if i >= n or s[i] not in _DIGITS:
                self.error("nombre invalide", i)
            while i < n and s[i] in _DIGITS:
                i += 1
        tok = s[self.i : i]
        self.i = i
        return float(tok) if is_float else int(tok)

    def parse_object(self):
        s, n = self.s, self.n
        self.i += 1  # après '{'
        obj = {}
        self.skip_ws()
        if self.i >= n:
            self.error("fin de texte inattendue")
        if s[self.i] == "}":
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            if self.i >= n:
                self.error("fin de texte inattendue")
            if s[self.i] != '"':
                self.error("clé (chaîne) attendue")
            key = self.parse_string()
            self.skip_ws()
            if self.i >= n or s[self.i] != ":":
                self.error("':' attendu")
            self.i += 1
            obj[key] = self.parse_value()  # clé dupliquée : la dernière gagne
            self.skip_ws()
            if self.i >= n:
                self.error("fin de texte inattendue")
            ch = s[self.i]
            if ch == ",":
                self.i += 1
            elif ch == "}":
                self.i += 1
                return obj
            else:
                self.error("',' ou '}' attendu")

    def parse_array(self):
        s, n = self.s, self.n
        self.i += 1  # après '['
        self.skip_ws()
        if self.i >= n:
            self.error("fin de texte inattendue")
        if s[self.i] == "]":
            self.i += 1
            return []
        out = []
        while True:
            out.append(self.parse_value())
            self.skip_ws()
            if self.i >= n:
                self.error("fin de texte inattendue")
            ch = s[self.i]
            if ch == ",":
                self.i += 1
            elif ch == "]":
                self.i += 1
                return out
            else:
                self.error("',' ou ']' attendu")


def loads(s):
    """Analyse s (JSON strict) et renvoie l'objet Python ; JSONError(pos) sinon."""
    if not isinstance(s, str):
        raise JSONError("le texte doit être une str", 0)
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * len(s) + 1000))
    try:
        return _Parser(s).parse()
    finally:
        sys.setrecursionlimit(old)
