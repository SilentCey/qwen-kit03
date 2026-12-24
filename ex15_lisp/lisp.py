"""ex15 — Interpréteur Lisp (voir SPEC.md)."""

import re
import sys

sys.setrecursionlimit(max(sys.getrecursionlimit(), 30000))


class LispError(Exception):
    pass


class _Tail:
    """Appel en position terminale : expression à évaluer dans un nouvel environnement."""

    __slots__ = ("expr", "env")

    def __init__(self, expr, env):
        self.expr = expr
        self.env = env


class Proc:
    __slots__ = ("params", "body", "env")

    def __init__(self, params, body, env):
        self.params = params
        self.body = body
        self.env = env


class Prim:
    __slots__ = ("name", "fn")

    def __init__(self, name, fn):
        self.name = name
        self.fn = fn


class Env:
    __slots__ = ("vars", "parent")

    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise LispError(f"symbole non lié: {name}")

    def set(self, name, value):
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise LispError(f"symbole non lié: {name}")

    def define(self, name, value):
        self.vars[name] = value


# ---------------------------------------------------------------- lecture

_INT_RE = re.compile(r"-?[0-9]+\Z")
_CLOSE = object()


def _tokenize(src):
    tokens = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
        elif c == ";":
            while i < n and src[i] != "\n":
                i += 1
        elif c == "(":
            tokens.append("(")
            i += 1
        elif c == ")":
            tokens.append(")")
            i += 1
        elif c == "'":
            tokens.append("'")
            i += 1
        else:
            j = i
            while j < n and not src[j].isspace() and src[j] not in "();":
                j += 1
            word = src[i:j]
            if word == "#t":
                tokens.append(True)
            elif word == "#f":
                tokens.append(False)
            elif _INT_RE.fullmatch(word):
                tokens.append(int(word))
            else:
                tokens.append(word)
            i = j
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.n = len(tokens)

    def _peek(self):
        if self.i < self.n:
            return self.tokens[self.i]
        return None

    def parse(self):
        """Une expression, None en fin de texte, _CLOSE sur ')'."""
        tok = self._peek()
        if tok is None:
            return None
        if tok == ")":
            self.i += 1
            return _CLOSE
        if tok == "(":
            self.i += 1
            items = []
            while True:
                sub = self.parse()
                if sub is None:
                    raise LispError("parenthèse non fermée")
                if sub is _CLOSE:
                    return items
                items.append(sub)
        if tok == "'":
            self.i += 1
            nxt = self._peek()
            if nxt is None or nxt == ")":
                raise LispError("' sans expression")
            return ["quote", self.parse()]
        self.i += 1
        return tok

    def rest(self):
        """Les expressions restantes (liste)."""
        exprs = []
        while True:
            e = self.parse()
            if e is None:
                return exprs
            if e is _CLOSE:
                raise LispError("')' en trop")
            exprs.append(e)


# ------------------------------------------------------------- évaluation

def _truthy(x):
    return x is not False


def eval_expr(expr, env):
    while True:
        if isinstance(expr, _Tail):
            expr, env = expr.expr, expr.env
            continue
        v = _eval_once(expr, env)
        if isinstance(v, _Tail):
            expr, env = v.expr, v.env
            continue
        return v


def _body_tail(body, env):
    if not body:
        return None
    if len(body) == 1:
        return _Tail(body[0], env)
    return _Tail(["begin"] + list(body), env)


def _eval_once(expr, env):
    if isinstance(expr, bool) or isinstance(expr, int):
        return expr
    if expr is None:
        return None
    if isinstance(expr, str):
        return env.get(expr)
    if isinstance(expr, Proc):
        return expr
    if not isinstance(expr, list) or not expr:
        raise LispError("appel de non-procédure")
    head = expr[0]
    if isinstance(head, str):
        if head == "quote":
            if len(expr) != 2:
                raise LispError("forme mal formée: quote")
            return expr[1]
        if head == "if":
            if len(expr) not in (3, 4):
                raise LispError("forme mal formée: if")
            t = eval_expr(expr[1], env)
            if _truthy(t):
                return _Tail(expr[2], env)
            if len(expr) == 4:
                return _Tail(expr[3], env)
            return []
        if head == "define":
            if len(expr) != 3:
                raise LispError("forme mal formée: define")
            name = expr[1]
            if isinstance(name, str):
                env.define(name, eval_expr(expr[2], env))
                return None
            if isinstance(name, list) and name and all(isinstance(p, str) for p in name):
                env.define(name[0], Proc(name[1:], expr[2:], env))
                return None
            raise LispError("forme mal formée: define")
        if head == "set!":
            if len(expr) != 3 or not isinstance(expr[1], str):
                raise LispError("forme mal formée: set!")
            env.set(expr[1], eval_expr(expr[2], env))
            return None
        if head == "lambda":
            if len(expr) < 2 or not isinstance(expr[1], list) or not all(
                isinstance(p, str) for p in expr[1]
            ):
                raise LispError("forme mal formée: lambda")
            return Proc(expr[1], expr[2:], env)
        if head == "let":
            if len(expr) < 2 or not isinstance(expr[1], list):
                raise LispError("forme mal formée: let")
            newenv = Env(env)
            for pair in expr[1]:
                if (
                    not isinstance(pair, list)
                    or len(pair) != 2
                    or not isinstance(pair[0], str)
                ):
                    raise LispError("forme mal formée: let")
                newenv.define(pair[0], eval_expr(pair[1], env))
            return _body_tail(expr[2:], newenv)
        if head == "begin":
            body = expr[1:]
            if not body:
                return []
            for e in body[:-1]:
                eval_expr(e, env)
            return _Tail(body[-1], env)
        if head == "cond":
            clauses = expr[1:]
            for cl in clauses:
                if not isinstance(cl, list) or not cl:
                    raise LispError("forme mal formée: cond")
                if cl[0] == "else":
                    return _body_tail(cl[1:], env)
                tv = eval_expr(cl[0], env)
                if _truthy(tv):
                    body = cl[1:]
                    if not body:
                        return tv
                    return _body_tail(body, env)
            return []
        if head == "and":
            args = expr[1:]
            if not args:
                return True
            for e in args[:-1]:
                v = eval_expr(e, env)
                if not _truthy(v):
                    return v
            return _Tail(args[-1], env)
        if head == "or":
            args = expr[1:]
            if not args:
                return False
            for e in args[:-1]:
                v = eval_expr(e, env)
                if _truthy(v):
                    return v
            return _Tail(args[-1], env)
    proc = eval_expr(head, env)
    if not isinstance(proc, (Proc, Prim)):
        raise LispError("appel de non-procédure")
    args = [eval_expr(a, env) for a in expr[1:]]
    if isinstance(proc, Prim):
        return proc.fn(args)
    if len(args) != len(proc.params):
        raise LispError(f"nombre d'arguments inattendu pour la procédure")
    newenv = Env(proc.env)
    for p, a in zip(proc.params, args):
        newenv.define(p, a)
    return _body_tail(proc.body, newenv)


# ------------------------------------------------------------- primitives

def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _check_ints(args, name):
    for a in args:
        if not _is_int(a):
            raise LispError(f"{name}: argument non entier")
    return args


def _arity(args, n, name):
    if len(args) != n:
        raise LispError(f"{name}: nombre d'arguments inattendu")
    return args


def _prim_add(args):
    _check_ints(args, "+")
    return sum(args)


def _prim_mul(args):
    _check_ints(args, "*")
    r = 1
    for a in args:
        r *= a
    return r


def _prim_sub(args):
    if not args:
        raise LispError("-: nombre d'arguments inattendu")
    _check_ints(args, "-")
    if len(args) == 1:
        return -args[0]
    r = args[0]
    for a in args[1:]:
        r -= a
    return r


def _prim_quotient(args):
    _arity(args, 2, "quotient")
    _check_ints(args, "quotient")
    a, b = args
    if b == 0:
        raise LispError("division par zéro")
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def _prim_remainder(args):
    _arity(args, 2, "remainder")
    _check_ints(args, "remainder")
    a, b = args
    if b == 0:
        raise LispError("division par zéro")
    return a - _prim_quotient([a, b]) * b


def _cmp(name, op):
    def f(args):
        if len(args) < 2:
            raise LispError(f"{name}: nombre d'arguments inattendu")
        _check_ints(args, name)
        for i in range(len(args) - 1):
            if not op(args[i], args[i + 1]):
                return False
        return True

    return f


def _prim_not(args):
    _arity(args, 1, "not")
    return not _truthy(args[0])


def _prim_list(args):
    return list(args)


def _prim_cons(args):
    if len(args) != 2 or not isinstance(args[1], list):
        raise LispError("cons: le 2e argument doit être une liste")
    return [args[0]] + args[1]


def _prim_car(args):
    _arity(args, 1, "car")
    if not isinstance(args[0], list) or not args[0]:
        raise LispError("car: liste vide")
    return args[0][0]


def _prim_cdr(args):
    _arity(args, 1, "cdr")
    if not isinstance(args[0], list) or not args[0]:
        raise LispError("cdr: liste vide")
    return args[0][1:]


def _prim_null(args):
    _arity(args, 1, "null?")
    return args[0] is None or (isinstance(args[0], list) and not args[0])


def _prim_pair(args):
    _arity(args, 1, "pair?")
    return isinstance(args[0], list) and len(args[0]) > 0


def _prim_length(args):
    _arity(args, 1, "length")
    if not isinstance(args[0], list):
        raise LispError("length: argument non liste")
    return len(args[0])


def _prim_eq(args):
    _arity(args, 2, "eq?")
    a, b = args
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if _is_int(a) and _is_int(b):
        return a == b
    if isinstance(a, str) and isinstance(b, str):
        return a == b
    if a is None and b is None:
        return True
    if isinstance(a, list) and isinstance(b, list) and not a and not b:
        return True
    return a is b


_PRIMS = {
    "+": _prim_add,
    "*": _prim_mul,
    "-": _prim_sub,
    "quotient": _prim_quotient,
    "remainder": _prim_remainder,
    "=": _cmp("=", lambda x, y: x == y),
    "<": _cmp("<", lambda x, y: x < y),
    ">": _cmp(">", lambda x, y: x > y),
    "<=": _cmp("<=", lambda x, y: x <= y),
    ">=": _cmp(">=", lambda x, y: x >= y),
    "not": _prim_not,
    "list": _prim_list,
    "cons": _prim_cons,
    "car": _prim_car,
    "cdr": _prim_cdr,
    "null?": _prim_null,
    "pair?": _prim_pair,
    "length": _prim_length,
    "eq?": _prim_eq,
}


# ------------------------------------------------------------------ public

def run(source):
    """Évalue toutes les expressions de source (environnement neuf)."""
    if not isinstance(source, str):
        raise LispError("source doit être une chaîne")
    exprs = _Parser(_tokenize(source)).rest()
    env = Env()
    for name, fn in _PRIMS.items():
        env.define(name, Prim(name, fn))
    last = None
    for e in exprs:
        last = eval_expr(e, env)
    return last


def to_str(value):
    """Représentation d'une valeur."""
    if value is True:
        return "#t"
    if value is False:
        return "#f"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if value is None:
        return "()"
    if isinstance(value, list):
        return "(" + " ".join(to_str(x) for x in value) + ")"
    if isinstance(value, (Proc, Prim)):
        return "#<procedure>"
    raise LispError("valeur inconnue")
