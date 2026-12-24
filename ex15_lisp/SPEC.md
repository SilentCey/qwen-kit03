# ex15 — Interpréteur Lisp

Fichier à compléter : `lisp.py`

- `run(source: str)` : évalue toutes les expressions de `source` dans un environnement global
  **neuf** et renvoie la valeur de la dernière (`None` s'il n'y en a aucune).
- `to_str(value) -> str` : représentation d'une valeur.
- `LispError` (à définir, sous-classe d'`Exception`) pour toute erreur.

## Lecture

- Éléments : `(`, `)`, `'`, entiers (`42`, `-7`), booléens `#t` `#f`, symboles (tout autre
  mot sans blanc ni parenthèse : `x`, `null?`, `+`, `-`, `set!`). Commentaires : de `;` à la fin de la ligne.
- `'x` est équivalent à `(quote x)`.
- Parenthèse non fermée, `)` en trop, `'` sans expression → `LispError`.

## Valeurs

- Entiers : `int` Python ; booléens : `True` / `False`. Symboles, listes et procédures : représentation libre.
- `to_str` : `42`, `#t`, `#f`, nom du symbole (`foo`), listes `(1 (2 #t) foo)`, liste vide `()`,
  toute procédure (lambda ou primitive) `#<procedure>`.
- Seul `#f` est faux (`0` et `()` sont vrais).
- `()` non quoté (appel sans procédure) → `LispError`.

## Formes spéciales

- `(quote x)`
- `(if test alors)` ou `(if test alors sinon)` ; sans `sinon` et test faux → `()`.
- `(define nom expr)` et `(define (f a b …) corps…)` ; `define` renvoie `None`.
- `(set! nom expr)` : modifie la liaison existante la plus proche (non liée → `LispError`) ; renvoie `None`.
- `(lambda (a b …) corps…)` : paramètres fixes, un corps d'une ou plusieurs expressions dont la
  dernière donne la valeur. Les fermetures capturent leur environnement.
- `(let ((x e1) (y e2) …) corps…)` : les `e` sont évalués dans l'environnement extérieur.
- `(begin e1 e2 …)`
- `(cond (test e…) … (else e…))` : première clause dont le test est vrai ; aucune → `()`.
- `(and …)` / `(or …)` : court-circuit, renvoient la dernière valeur évaluée ; `(and)` → `#t`, `(or)` → `#f`.
- Forme spéciale mal formée → `LispError`.

## Primitives

- `+`, `*` (0 argument ou plus) ; `-` (1 ou plus ; `(- x)` = opposé) ; `quotient`, `remainder`
  (2 arguments, troncature vers zéro comme en Scheme : `(quotient -7 2)` → `-3`, `(remainder -7 2)` → `-1`).
- `=`, `<`, `>`, `<=`, `>=` : 2 arguments ou plus, comparaison en chaîne (`(< 1 2 3)`).
- Les primitives numériques n'acceptent que des entiers (un booléen n'est pas un entier).
- `not`, `list`, `cons` (le 2ᵉ argument doit être une liste), `car`, `cdr` (sur `()` → erreur),
  `null?`, `pair?` (liste non vide), `length`, `eq?` (entiers, booléens et symboles comparés par
  valeur, `#t` n'est pas `1` ; deux listes vides sont `eq?` ; sinon identité).
- Mauvais nombre d'arguments, mauvais type, division par zéro, appel de quelque chose qui n'est
  pas une procédure, symbole non lié → `LispError`.

## Pile

- Les appels en position terminale (dernière expression d'un corps, branches de `if`/`cond`,
  dernier argument de `and`/`or`, corps de `let`/`begin`) ne doivent pas consommer de pile :
  une boucle récursive terminale de 100 000 itérations doit fonctionner (en moins de 10 s).
- Une récursion non terminale de profondeur 2 000 doit fonctionner (augmenter
  `sys.setrecursionlimit` est permis).
