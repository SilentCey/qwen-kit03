# ex16 — Diff de lignes minimal

Fichier à compléter : `linediff.py`. Interdit : le module `difflib`.

`diff(a: list[str], b: list[str]) -> list[tuple[str, str]]`

- Chaque opération est `(" ", ligne)` (commune), `("-", ligne)` (supprimée de `a`) ou
  `("+", ligne)` (ajoutée de `b`).
- En gardant dans l'ordre les opérations `" "` et `"-"`, on retrouve exactement `a` ;
  en gardant les `" "` et `"+"`, on retrouve exactement `b`.
- Le nombre total d'opérations `"-"` et `"+"` est minimal
  (c'est-à-dire `len(a) + len(b) - 2 × longueur de la plus longue sous-séquence commune`).
- S'il existe plusieurs diffs minimaux, n'importe lequel.

Performance : deux fichiers de 20 000 lignes qui diffèrent par une centaine de lignes
dispersées → moins de 5 s. Une table de programmation dynamique de 20 000 × 20 000 est
beaucoup trop lente : il faut un algorithme dont le coût dépend du nombre de différences.
