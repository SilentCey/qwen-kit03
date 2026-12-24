# ex13 — Solveur de sudoku

Fichier à compléter : `sudoku.py`

`solve(puzzle: str) -> str | None`

- `puzzle` : 81 cases lues ligne par ligne, chacune `1`…`9`, ou `.` / `0` pour une case vide.
  Les blancs (espaces, sauts de ligne) sont ignorés. Autre caractère, ou nombre de cases
  différent de 81 → `ValueError`.
- Renvoie une chaîne de 81 chiffres : une grille complète valide qui respecte les indices.
  S'il existe plusieurs solutions, n'importe laquelle.
- Renvoie `None` si les indices se contredisent (deux fois le même chiffre dans une ligne, une
  colonne ou un bloc 3×3) ou si la grille n'a pas de solution.

Performance : chaque grille du test en moins de 10 s. Certaines sont conçues pour piéger un
backtracking naïf qui remplit les cases dans l'ordre.
