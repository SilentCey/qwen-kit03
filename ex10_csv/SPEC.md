# ex10 — CSV

Fichier à compléter : `csvparse.py`. Interdit : le module `csv`.

## `parse_csv(text, delimiter=",") -> list[list[str]]`

- Fin de ligne : `"\n"` ou `"\r\n"`. Un `"\r"` seul (hors guillemets) est un caractère ordinaire.
- Un champ entre guillemets commence par `"` en début de ligne ou juste après un délimiteur.
  À l'intérieur, `""` vaut un guillemet ; délimiteurs et sauts de ligne y sont conservés tels quels
  (`\r\n` compris).
- Après le guillemet fermant, seuls un délimiteur, une fin de ligne ou la fin du texte sont permis.
- Un `"` dans un champ non entre guillemets est une erreur. Un guillemet jamais fermé aussi.
- `""` (texte vide) → `[]`. Un saut de ligne final ne crée pas de ligne supplémentaire.
  Une ligne vide au milieu du texte donne `[""]`.
- Erreur → `CSVError` (à définir, sous-classe de `ValueError`) avec un attribut `line` : numéro
  (à partir de 1) de la ligne physique du caractère fautif ; pour un guillemet jamais fermé, la
  ligne où le champ commence. Les sauts de ligne à l'intérieur des guillemets comptent.

## `write_csv(rows, delimiter=",") -> str`

- Chaque ligne se termine par `"\n"` (la dernière aussi). `[]` → `""`.
- Un champ est mis entre guillemets s'il contient le délimiteur, `"`, `\n` ou `\r` ;
  ses `"` sont alors doublés. Les autres champs sont écrits tels quels.
- Une ligne sans aucun champ (`[]`) → `ValueError`.

## Commun

- `delimiter` : un seul caractère, différent de `"`, `\r` et `\n`, sinon `ValueError`.
- Propriété attendue : `parse_csv(write_csv(rows, d), d) == rows` pour toute liste de lignes
  non vides de `str`.
