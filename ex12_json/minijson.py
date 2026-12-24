"""ex12 — voir SPEC.md."""


class JSONError(ValueError):
    def __init__(self, message, pos):
        super().__init__(f"{message} (pos {pos})")
        self.pos = pos


def loads(s):
    raise NotImplementedError
