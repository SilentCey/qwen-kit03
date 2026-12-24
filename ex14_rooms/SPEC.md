# ex14 — Planification de réunions

Fichier à compléter : `rooms.py`

Une réunion `(start, end)` est un intervalle semi-ouvert `[start, end)` d'entiers, `start < end`
(sinon `ValueError`). Deux réunions se chevauchent si elles partagent un instant :
`(1, 3)` et `(3, 5)` ne se chevauchent pas.

- `assign_rooms(meetings) -> list[int]` : une salle par réunion, dans l'ordre de l'entrée.
  Deux réunions qui se chevauchent n'ont jamais la même salle, les salles utilisées sont
  exactement `0, 1, …, k-1`, et `k` est le minimum possible.
- `best_schedule(meetings) -> tuple[int, list[int]]` : `meetings` est une liste de
  `(start, end, value)` avec `value` entier ≥ 0 (sinon `ValueError`). Choisir des réunions
  deux à deux sans chevauchement qui maximisent la somme des `value`. Renvoie
  `(somme, indices choisis triés par ordre croissant)`. En cas d'égalité, n'importe quel choix optimal.

Performance : 100 000 réunions en moins de 3 s pour chaque fonction.
