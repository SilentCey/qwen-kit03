"""ex11 — Justification de texte (voir SPEC.md)."""


def justify(text, width):
    """Justifie text sur width colonnes, paragraphes séparés par une ligne ""."""
    if not isinstance(text, str):
        raise ValueError("text doit être une str")
    if not isinstance(width, int) or width < 1:
        raise ValueError("width doit être un int >= 1")
    if not text:
        return []

    # Paragraphes : groupes de lignes non vides (blancs = str.split()).
    paragraphs = []
    current = []
    for ln in text.split("\n"):
        if ln.strip():
            current.append(ln)
        elif current:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)
    if not paragraphs:
        return []

    out = []
    for pidx, para in enumerate(paragraphs):
        words = " ".join(para).split()
        # Un mot plus long que width est découpé en morceaux de width.
        chunks = []
        for w in words:
            if len(w) > width:
                for i in range(0, len(w), width):
                    chunks.append(w[i : i + width])
            else:
                chunks.append(w)
        # Remplissage glouton puis justification.
        i, n = 0, len(chunks)
        while i < n:
            total = len(chunks[i])
            k = 1
            while i + k < n and total + 1 + len(chunks[i + k]) <= width:
                total += 1 + len(chunks[i + k])
                k += 1
            line_words = chunks[i : i + k]
            if i + k == n:
                out.append(" ".join(line_words))
            elif k == 1:
                out.append(line_words[0] + " " * (width - total))
            else:
                rem = width - total  # espaces supplémentaires (au-delà d'1 par intervalle)
                base = 1 + rem // (k - 1)
                extra = rem % (k - 1)  # les intervalles de gauche en reçoivent une de plus
                parts = []
                for j, w in enumerate(line_words):
                    if j:
                        parts.append(" " * (base + (1 if j - 1 < extra else 0)))
                    parts.append(w)
                out.append("".join(parts))
            i += k
        if pidx < len(paragraphs) - 1:
            out.append("")
    return out
