# ex03 — Fréquence des mots

Fichier à compléter : `wordfreq.py`

`top_words(text, k) -> list[tuple[str, int]]`

- Un mot est une suite maximale de lettres (`str.isalpha()`), qui peut contenir une apostrophe
  (`'` ou `’`) **entre deux lettres** : `aujourd'hui` et `don't` sont un seul mot.
- Une apostrophe qui n'est pas entre deux lettres sépare : `'hello'` → `hello` ;
  `rock''n` → `rock`, `n` ; `l'` → `l`.
- Tout le reste sépare aussi (espaces, ponctuation, tirets, chiffres, `_`) :
  `peut-être` → `peut`, `être` ; `abc123def` → `abc`, `def`.
- Normalisation : mot en minuscules (`str.lower()`), `’` remplacé par `'`.
- Tri : nombre d'occurrences décroissant, puis ordre alphabétique (ordre par défaut des `str`).
- Renvoie les `k` premiers ; `k <= 0` → `[]` ; `k` plus grand que le nombre de mots distincts → tous.
