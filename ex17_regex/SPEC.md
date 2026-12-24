# ex17 — Moteur d'expressions régulières

Fichier à compléter : `miniregex.py`. Interdits : les modules `re`, `regex`, `fnmatch`.

- `search(pattern, text) -> tuple[int, int] | None` : même résultat que
  `re.search(pattern, text).span()` (ou `None` si pas de correspondance).
- `fullmatch(pattern, text) -> bool` : même résultat que `re.fullmatch(pattern, text) is not None`.

## Syntaxe supportée (sous-ensemble de Python `re`)

- caractères littéraux ; `.` (tout caractère sauf `\n`) ;
- classes `[abc]`, intervalles `[a-z0-9]`, négation `[^...]` (dans les tests, `]`, `^` et `-` n'apparaissent
  jamais comme littéraux dans une classe) ;
- quantificateurs gloutons `*`, `+`, `?` (jamais deux quantificateurs de suite) ;
- groupes `( … )` (pas besoin de capturer) et alternative `|` (une alternative peut être vide :
  `(a|)`) ;
- ancres `^` (début du texte) et `$` (fin du texte ; les tests n'utilisent jamais `$` avec un texte
  qui contient `\n`) ;
- échappement : `\` suivi d'un caractère désigne ce caractère littéral (`\.`, `\*`, `\(`, `\\`…).

## Sémantique

Celle de `re` : on essaie les positions de départ de gauche à droite ; à une position donnée,
backtracking avec quantificateurs gloutons et alternatives essayées dans l'ordre. La première
correspondance trouvée gagne (ce n'est donc pas toujours la plus longue).

Dans les tests, un quantificateur ne s'applique jamais à un groupe qui peut correspondre à la
chaîne vide.

Motif invalide (parenthèse non fermée ou en trop, quantificateur sans rien à quantifier, classe
non fermée, `\` final) → `ValueError`.
