# ex09 — Versions sémantiques

Fichier à compléter : `semver.py`

## Format d'une version (SemVer 2.0.0)

`MAJEUR.MINEUR.CORRECTIF[-PRERELEASE][+BUILD]`

- `MAJEUR`, `MINEUR`, `CORRECTIF` : entiers décimaux sans zéro initial (sauf `0` lui-même).
- `PRERELEASE` : identifiants non vides séparés par `.`, en `[0-9A-Za-z-]` ; un identifiant
  entièrement numérique n'a pas de zéro initial.
- `BUILD` : identifiants non vides séparés par `.`, en `[0-9A-Za-z-]` (zéros initiaux permis).
- Rien d'autre : pas de `v` initial, pas d'espaces. Sinon → `ValueError`.

## Fonctions

- `parse(s) -> tuple` : `(majeur, mineur, correctif, prerelease, build)` où `prerelease` est un
  tuple dont les identifiants numériques sont des `int` et les autres des `str`, et `build` un
  tuple de `str`. Ex. : `parse("1.2.3-rc.1+b.07") == (1, 2, 3, ("rc", 1), ("b", "07"))`.
- `compare(a, b) -> int` : `-1`, `0` ou `1` selon la précédence SemVer 2.0.0 :
  majeur, mineur, correctif numériquement ; une prerelease est inférieure à la version normale ;
  prereleases comparées identifiant par identifiant (numériques entre eux numériquement,
  alphanumériques en ordre ASCII, numérique < alphanumérique, et à préfixe égal la plus longue
  est la plus grande). `BUILD` est ignoré.
- `satisfies(version, rng) -> bool`

## Plages pour `satisfies`

- `||` sépare des ensembles (OU) ; dans un ensemble, les comparateurs sont séparés par des
  espaces (ET). Un ensemble vide (ou seulement des espaces) accepte tout.
- Comparateurs (pas d'espace entre l'opérateur et la version) :
  - `1.2.3` ou `=1.2.3` : même précédence ; `>1.2.3`, `>=1.2.3`, `<1.2.3`, `<=1.2.3`.
    Ces opérateurs exigent une version complète (prerelease permise), sinon `ValueError`.
  - jokers : `*`, `x`, `X` → tout ; `1`, `1.x`, `1.*` → `>=1.0.0 <2.0.0` ;
    `1.2`, `1.2.x`, `1.2.*` → `>=1.2.0 <1.3.0`.
  - `~1.2.3` → `>=1.2.3 <1.3.0` ; `~1.2` → `>=1.2.0 <1.3.0` ; `~1` → `>=1.0.0 <2.0.0`.
  - `^1.2.3` → `>=1.2.3 <2.0.0` ; `^0.2.3` → `>=0.2.3 <0.3.0` ; `^0.0.3` → `>=0.0.3 <0.0.4` ;
    `^1.2` → `>=1.2.0 <2.0.0` ; `^0.2` → `>=0.2.0 <0.3.0` ; `^0.0` → `>=0.0.0 <0.1.0` ;
    `^1` → `>=1.0.0 <2.0.0` ; `^0` → `>=0.0.0 <1.0.0`.
    `~` et `^` acceptent une prerelease sur une version complète (`^1.2.3-beta` → `>=1.2.3-beta <2.0.0`),
    mais pas de joker (`^1.x` → `ValueError`).
  - plage à tiret `A - B` (espaces autour du tiret, `A` et `B` complètes) → `>=A <=B`.
- Pas de règle spéciale pour les prereleases : seule la précédence compte
  (`2.0.0-alpha` satisfait `<2.0.0`, `1.3.0-rc.1` satisfait `^1.2.0`).
- Version ou plage invalide → `ValueError`.
