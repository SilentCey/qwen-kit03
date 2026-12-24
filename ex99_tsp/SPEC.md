# ex99 — Voyageur de commerce (amélioration sans fin)

Fichier à compléter : `tsp.py`

`solve(points: list[tuple[int, int]], time_limit: float) -> list[int]`

- Renvoie un tour fermé : une permutation de `range(len(points))` (on revient au point de départ).
- Doit rendre la main avant `time_limit` secondes (mesurées par l'appelant).
- Bibliothèque standard uniquement.

Le score est calculé par `bench_tsp.py` (lancé par `tools/try.py ex99`) : longueur euclidienne
du tour sur une instance fixe de 2 000 points pseudo-aléatoires, avec `time_limit = 20`.
`try.py` lance le bench plusieurs fois (3 par défaut) et garde la médiane.
**Plus petit = meilleur.** Si une seule exécution donne un tour invalide ou en retard (plus de
2 s de dépassement), la tentative ne marque pas.

Cet exercice n'a pas de fin : après une première version correcte, améliore le score
tentative après tentative (heuristiques de construction, recherche locale, structures de
données plus rapides, meilleure gestion du temps…).
