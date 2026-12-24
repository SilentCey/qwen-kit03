# ex04 — Parenthèses équilibrées

Fichier à compléter : `brackets.py`

`check(s) -> int | None`

- Paires : `()`, `[]`, `{}`. Les autres caractères sont ignorés.
- Chaînes : entre guillemets doubles `"`, les parenthèses sont ignorées. Dans une chaîne,
  un backslash échappe le caractère suivant (`\"` ne ferme pas la chaîne, `\\` est un backslash).
  Hors chaîne, le backslash est un caractère ordinaire.
- Renvoie `None` si tout est correct, sinon l'index de la **première** erreur rencontrée
  en lisant de gauche à droite :
  - parenthèse fermante sans ouvrante, ou de mauvais type → index de cette fermante ;
  - fin du texte dans une chaîne non fermée → index du guillemet ouvrant (prioritaire sur
    les parenthèses non fermées) ;
  - fin du texte avec des parenthèses non fermées → index de la plus ancienne ouvrante
    restée non fermée.
