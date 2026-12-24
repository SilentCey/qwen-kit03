"""ex03 — Fréquence des mots (voir SPEC.md)."""


def top_words(text, k):
    """Les k mots les plus fréquents : [(mot, nb), …] (nb décroissant, puis alpha)."""
    if k <= 0:
        return []
    counts = {}
    word = []
    n = len(text)

    def flush():
        if word:
            w = "".join(word).lower()
            counts[w] = counts.get(w, 0) + 1
            word.clear()

    for i, ch in enumerate(text):
        if ch.isalpha():
            word.append(ch)
        elif ch in "’'" and word and i + 1 < n and text[i + 1].isalpha():
            # apostrophe entre deux lettres : elle fait partie du mot
            word.append("'")
        else:
            flush()
    flush()
    items = sorted(counts.items(), key=lambda t: (-t[1], t[0]))
    return items[:k]
