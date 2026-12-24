"""ex07 — voir SPEC.md."""


class CalcError(ValueError):
    def __init__(self, message, pos):
        super().__init__(message)
        self.pos = pos


def evaluate(expr):
    raise NotImplementedError
