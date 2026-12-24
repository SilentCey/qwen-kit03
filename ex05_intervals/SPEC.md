# ex05 — Intervalles d'entiers

Fichier à compléter : `intervals.py`

Un intervalle est un tuple `(a, b)` d'entiers avec `a <= b`, qui représente les entiers
`a, a+1, …, b` (bornes incluses). Un intervalle avec `a > b` → `ValueError`.

Une liste « normalisée » est triée, et ses intervalles ne se chevauchent pas et ne se touchent
pas (`(1, 3)` et `(4, 6)` se touchent : ils doivent être fusionnés en `(1, 6)`).

- `merge(intervals) -> list[tuple[int, int]]` : liste quelconque → liste normalisée.
  Ne modifie pas l'entrée.
- `insert(intervals, new) -> list` : `intervals` est normalisée ; renvoie la liste normalisée
  qui contient aussi `new`.
- `subtract(intervals, cut) -> list` : `intervals` est normalisée ; renvoie la liste normalisée
  des entiers couverts par `intervals` mais pas par `cut`.
- `covered(intervals) -> int` : nombre d'entiers distincts couverts (liste quelconque).

Les bornes peuvent être énormes (`10**15`) : on ne peut pas énumérer les entiers.
