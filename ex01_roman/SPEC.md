# ex01 — Chiffres romains

Fichier à compléter : `roman.py`

- `to_roman(n) -> str` : entier de 1 à 3999 → forme canonique en majuscules
  (symboles I V X L C D M ; seules soustractions permises : IV IX XL XC CD CM).
  `n` hors bornes, ou qui n'est pas un `int` (un `bool` est refusé) → `ValueError`.
- `from_roman(s) -> int` : l'inverse, strict. Seule la forme canonique en majuscules est
  acceptée : `"IIII"`, `"VX"`, `"IC"`, `"MMMM"`, `""`, `"iv"`, `" X"`… → `ValueError`.
  Un argument qui n'est pas une `str` → `ValueError`.
