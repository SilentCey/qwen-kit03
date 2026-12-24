# ex02 — Run-length encoding

Fichier à compléter : `rle.py`

Dans cet exercice, « chiffre » désigne uniquement les caractères ASCII `0` à `9`.

- `encode(s) -> str` : chaque suite de caractères identiques devient `<nombre><caractère>`,
  le nombre est toujours écrit : `"aaabcc"` → `"3a1b2c"`, `"abc"` → `"1a1b1c"`, `""` → `""`.
  Tout caractère est permis (espace, saut de ligne, Unicode…) sauf les chiffres :
  une entrée contenant un chiffre → `ValueError`.
- `decode(s) -> str` : l'inverse. Les nombres peuvent avoir plusieurs chiffres (`"12a"`),
  sont ≥ 1 et sans zéro initial. Deux groupes consécutifs du même caractère sont permis
  (`"2a3a"` → `"aaaaa"`). Entrée mal formée (`"a"`, `"3"`, `"0a"`, `"03a"`, `"12"`…) → `ValueError`.
