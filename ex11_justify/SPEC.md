# ex11 — Justification de texte

Fichier à compléter : `justify.py`

`justify(text, width) -> list[str]`

- `width` : `int` ≥ 1, sinon `ValueError`.
- Mots : suites de caractères non blancs (comme `str.split()`).
- Paragraphes : séparés par une ou plusieurs lignes vides (ne contenant que des blancs).
  Dans un paragraphe, un saut de ligne simple compte comme une espace.
- Un mot plus long que `width` est découpé en morceaux de `width` caractères (le dernier peut
  être plus court) ; chaque morceau est ensuite traité comme un mot.
- Remplissage glouton : chaque ligne prend autant de mots que possible, séparés par au moins
  une espace, sans dépasser `width`.
- Chaque ligne d'un paragraphe sauf la dernière fait exactement `width` caractères : les espaces
  supplémentaires sont réparties entre les mots, les intervalles de gauche en reçoivent une de
  plus quand la répartition ne tombe pas juste. Une telle ligne qui n'a qu'un mot est complétée
  par des espaces à droite.
- Dernière ligne d'un paragraphe : mots séparés par une seule espace, sans espace à la fin.
- Une ligne `""` sépare deux paragraphes dans le résultat. Texte sans aucun mot → `[]`.
