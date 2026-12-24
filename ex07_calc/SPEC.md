# ex07 — Calculatrice

Fichier à compléter : `calc.py`

`evaluate(expr: str) -> int | float`

Sous-ensemble d'expressions Python, avec **exactement** la même valeur et le même type que
`eval()` de Python :

- nombres : entiers `123`, décimaux `1.5`, `.5`, `5.` (pas d'exposant, pas de `_`) ;
- opérateurs binaires `+ - * / // % **`, opérateurs unaires `+ -`, parenthèses ;
- espaces et tabulations autorisés entre les éléments ;
- précédence et associativité de Python : `**` (associatif à droite, plus prioritaire que
  l'unaire à sa gauche : `-2**2 == -4`, mais `2**-1 == 0.5`), puis les unaires, puis
  `* / // %`, puis `+ -` (associatifs à gauche).
- division ou modulo par zéro → `ZeroDivisionError`, comme Python.

Interdits : `eval`, `exec`, `compile`, le module `ast`.

Erreurs de syntaxe → `CalcError` (à définir dans `calc.py`, sous-classe de `ValueError`)
avec un attribut `pos` :
- caractère invalide → son index ;
- élément inattendu → index de son premier caractère ;
- fin de texte inattendue → `len(expr)`.

Exemples : `"2 3"` → pos 2 ; `"(1+2"` → pos 4 ; `"1 + 2)"` → pos 5 ; `"1+*2"` → pos 2 ;
`""` → pos 0 ; `"3 $ 4"` → pos 2.
