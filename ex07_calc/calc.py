"""ex07 — Calculatrice : même valeur et même type que eval() (voir SPEC.md).

Grammaire (mêmes règles de précédence qu'en Python) :
    expr    : mul (('+' | '-') mul)*
    mul     : unary (('*' | '/' | '//' | '%') unary)*
    unary   : ('+' | '-') unary | power
    power   : primary ('**' unary)?
    primary : NUMBER | '(' expr ')'
Le côté droit de `**` est un `unary`, d'où `-2**2 == -4` et `2**-1 == 0.5`.
"""


class CalcError(ValueError):
    def __init__(self, message, pos):
        super().__init__(message)
        self.pos = pos


_DIGITS = "0123456789"
_BINARY = ("+", "-", "*", "/", "//", "%", "**")


def _apply(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / b
    if op == "//":
        return a // b
    if op == "%":
        return a % b
    return a ** b


class _Parser:
    def __init__(self, expr):
        self.expr = expr
        self.tokens = self._tokenize()
        self.i = 0

    def _tokenize(self):
        expr = self.expr
        tokens = []
        i, n = 0, len(expr)
        while i < n:
            ch = expr[i]
            if ch in " \t":
                i += 1
                continue
            if ch in _DIGITS:
                j = i
                while j < n and expr[j] in _DIGITS:
                    j += 1
                if j < n and expr[j] == ".":
                    j += 1
                    while j < n and expr[j] in _DIGITS:
                        j += 1
                text = expr[i:j]
                value = float(text) if "." in text else int(text)
                tokens.append(("num", value, i))
                i = j
                continue
            if ch == ".":
                if i + 1 < n and expr[i + 1] in _DIGITS:
                    j = i + 1
                    while j < n and expr[j] in _DIGITS:
                        j += 1
                    tokens.append(("num", float(expr[i:j]), i))
                    i = j
                    continue
                raise CalcError("caractère invalide", i)
            if ch == "*" and i + 1 < n and expr[i + 1] == "*":
                tokens.append(("op", "**", i))
                i += 2
                continue
            if ch == "/" and i + 1 < n and expr[i + 1] == "/":
                tokens.append(("op", "//", i))
                i += 2
                continue
            if ch in "+-*/%":
                tokens.append(("op", ch, i))
                i += 1
                continue
            if ch == "(":
                tokens.append(("lp", "(", i))
                i += 1
                continue
            if ch == ")":
                tokens.append(("rp", ")", i))
                i += 1
                continue
            raise CalcError("caractère invalide", i)
        return tokens

    def _peek(self):
        if self.i < len(self.tokens):
            return self.tokens[self.i]
        return None

    def _take(self):
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def parse(self):
        if not self.tokens:
            raise CalcError("fin de texte inattendue", len(self.expr))
        value = self._expr()
        tok = self._peek()
        if tok is not None:
            raise CalcError("élément inattendu", tok[2])
        return value

    def _expr(self):
        value = self._mul()
        while True:
            tok = self._peek()
            if tok is not None and tok[0] == "op" and tok[1] in ("+", "-"):
                self._take()
                value = _apply(tok[1], value, self._mul())
            else:
                return value

    def _mul(self):
        value = self._unary()
        while True:
            tok = self._peek()
            if tok is not None and tok[0] == "op" and tok[1] in ("*", "/", "//", "%"):
                self._take()
                value = _apply(tok[1], value, self._unary())
            else:
                return value

    def _unary(self):
        tok = self._peek()
        if tok is not None and tok[0] == "op" and tok[1] in ("+", "-"):
            self._take()
            value = self._unary()
            return -value if tok[1] == "-" else +value
        return self._power()

    def _power(self):
        base = self._primary()
        tok = self._peek()
        if tok is not None and tok[0] == "op" and tok[1] == "**":
            self._take()
            return _apply("**", base, self._unary())
        return base

    def _primary(self):
        tok = self._peek()
        if tok is None:
            raise CalcError("fin de texte inattendue", len(self.expr))
        if tok[0] == "num":
            self._take()
            return tok[1]
        if tok[0] == "lp":
            self._take()
            value = self._expr()
            tok = self._peek()
            if tok is None or tok[0] != "rp":
                if tok is None:
                    raise CalcError("fin de texte inattendue", len(self.expr))
                raise CalcError("élément inattendu", tok[2])
            self._take()
            return value
        raise CalcError("élément inattendu", tok[2])


def evaluate(expr):
    """Évalue une expression du sous-ensemble supporté (voir SPEC.md)."""
    if not isinstance(expr, str):
        raise ValueError("expr doit être une str")
    return _Parser(expr).parse()
