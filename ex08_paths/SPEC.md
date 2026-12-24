# ex08 — Plus court chemin sur grille

Fichier à compléter : `paths.py`

`shortest_path(grid: list[str]) -> tuple[int, list[tuple[int, int]]] | None`

- Cases : `S` départ, `E` arrivée, `#` mur, `.` coût 1, `1`…`9` coût de la case.
- Le coût d'un chemin est la somme des coûts des cases dans lesquelles on **entre** :
  le départ ne coûte rien, entrer dans `E` coûte 1.
- Déplacements : haut, bas, gauche, droite.
- Renvoie `(coût minimal, chemin)` où le chemin est la liste des positions `(ligne, colonne)`
  de `S` à `E` inclus, et a bien ce coût. S'il y a plusieurs chemins optimaux, n'importe lequel.
  `E` inaccessible → `None`.
- Grille non rectangulaire, vide, caractère inconnu, ou `S` / `E` absent ou en plusieurs
  exemplaires → `ValueError`.

Performance : une grille de 400 × 400 en moins de 3 s.
