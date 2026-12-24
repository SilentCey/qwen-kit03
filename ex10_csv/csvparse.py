"""ex10 — CSV sans le module csv (voir SPEC.md)."""


class CSVError(ValueError):
    def __init__(self, message, line):
        super().__init__(f"ligne {line}: {message}")
        self.line = line


def _check_delimiter(delimiter):
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in '"\r\n':
        raise ValueError("délimiteur invalide")


def _is_eol(text, i):
    return text[i] == "\n" or (text[i] == "\r" and i + 1 < len(text) and text[i + 1] == "\n")


def _eol_len(text, i):
    return 2 if text[i] == "\r" and text[i + 1] == "\n" else 1


def parse_csv(text, delimiter=","):
    """Texte CSV → liste de lignes (listes de str) ; CSVError(line) en cas d'erreur."""
    if not isinstance(text, str):
        raise ValueError("text doit être une str")
    _check_delimiter(delimiter)
    n = len(text)
    i = 0
    line = 1
    rows = []
    while i < n:
        row = []
        while True:
            if i >= n:  # délimiteur final : champ vide
                row.append("")
                break
            if text[i] == '"':
                # champ entre guillemets (début de ligne ou juste après un délimiteur)
                field_line = line
                i += 1
                buf = []
                closed = False
                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    elif _is_eol(text, i):
                        buf.append(text[i : i + _eol_len(text, i)])
                        i += _eol_len(text, i)
                        line += 1
                    else:
                        buf.append(ch)
                        i += 1
                if not closed:
                    raise CSVError("guillemet jamais fermé", field_line)
                row.append("".join(buf))
                if i >= n:
                    break
                if text[i] == delimiter:
                    i += 1
                    continue
                if _is_eol(text, i):
                    i += _eol_len(text, i)
                    line += 1
                    break
                raise CSVError("caractère inattendu après le guillemet fermant", line)
            # champ non entre guillemets
            start = i
            while i < n and text[i] != delimiter and not _is_eol(text, i):
                if text[i] == '"':
                    raise CSVError("guillemet dans un champ non entre guillemets", line)
                i += 1
            row.append(text[start:i])
            if i >= n:
                break
            if text[i] == delimiter:
                i += 1
                continue
            i += _eol_len(text, i)
            line += 1
            break
        rows.append(row)
    return rows


def write_csv(rows, delimiter=","):
    """Liste de lignes → texte CSV (chaque ligne terminée par \n) ; ValueError si ligne vide."""
    _check_delimiter(delimiter)
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows doit être une liste de lignes")
    out = []
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) == 0:
            raise ValueError("ligne sans aucun champ")
        fields = []
        for f in row:
            if not isinstance(f, str):
                raise ValueError("champ non str")
            if delimiter in f or '"' in f or "\n" in f or "\r" in f:
                fields.append('"' + f.replace('"', '""') + '"')
            else:
                fields.append(f)
        out.append(delimiter.join(fields) + "\n")
    return "".join(out)
