# ex12 — Parseur JSON

Fichier à compléter : `minijson.py`. Interdits : modules `json`, `ast`, et `eval`.

`loads(s: str) -> object` — JSON strict (RFC 8259) :

- objet → `dict`, tableau → `list`, chaîne → `str`, `true`/`false`/`null` → `True`/`False`/`None`,
  nombre → `int` s'il n'a ni partie décimale ni exposant, sinon `float`.
- Blancs permis entre les éléments : espace, `\t`, `\n`, `\r` uniquement.
- Chaînes : échappements `\" \\ \/ \b \f \n \r \t \uXXXX` ; une paire de substitution
  `\uD83D\uDE00` donne un seul caractère ; une substitution isolée est gardée telle quelle
  (comme `json.loads`). Caractères de contrôle (< 0x20) non échappés interdits.
- Nombres : grammaire JSON (`-` optionnel, pas de `+`, pas de zéro initial comme `01`,
  pas de `1.` ni `.5` ni `1.e5`, exposant `e`/`E` avec signe optionnel).
- Clé dupliquée : la dernière valeur gagne.
- Exactement une valeur, éventuellement entourée de blancs ; tout reste → erreur.
- Doit supporter 1000 niveaux d'imbrication (`[[[…]]]`).

Erreur → `JSONError` (à définir, sous-classe de `ValueError`) avec un attribut `pos` :
index du premier caractère où l'analyse échoue (fin du texte → `len(s)`). Précisions :
littéral mal écrit (`tru`, `nul`…) → index de son premier caractère ; échappement invalide
→ index du backslash ; caractère de contrôle dans une chaîne → son index.
