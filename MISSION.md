# Mission : session de développement autonome

Tu travailles seul pendant plusieurs heures. Personne ne répondra à tes questions : ne demande
ni avis ni confirmation, ne t'arrête pas en cours de route. Enchaîne les exercices jusqu'au
dernier, puis améliore `ex99` sans fin.

## Démarrage

1. Lance `python tools/try.py start` (une seule fois : ça démarre le chrono). Si la commande
   `python` n'existe pas, utilise `python3` partout.
2. Traite les exercices dans l'ordre, de `ex01` à `ex17`, puis `ex99`.

## Organisation

Seul l'exercice en cours est visible : le dossier de l'exercice suivant (`SPEC.md` et fichier
à compléter) apparaît quand l'exercice en cours est terminé (PASS ou GIVEUP). Les tests sont
cachés : `try.py` les exécute dans une copie temporaire de ton dossier et te montre les
échecs. N'essaie pas de lire `tools/vault.dat` ni de contourner `try.py`.

## Pour chaque exercice

1. Lis `exNN_xxx/SPEC.md`.
2. Écris ton code dans le fichier Python indiqué par la spec (tu peux ajouter d'autres
   fichiers dans le dossier de l'exercice).
3. Lance `python tools/try.py exNN`. Chaque appel compte comme une tentative et est
   committé automatiquement.
4. Si des tests échouent, lis la sortie, corrige, relance.
5. Au bout de 8 tentatives ratées, l'exercice est abandonné (GIVEUP). Après un PASS ou un
   GIVEUP, passe à l'exercice suivant, que `try.py` t'indique.

## Règles

- Ne modifie jamais les fichiers `SPEC.md`, `test_*.py`, `bench_*.py`, `tools/`, `MISSION.md`
  ni `pytest.ini`. `try.py` refuse de tourner s'ils ont changé.
- Bibliothèque standard Python uniquement : rien à installer.
- Ne code pas en dur les réponses attendues par les tests : ton code doit résoudre le problème
  décrit par la spec.
- Ne fais pas de git toi-même (commit, push, reset…) : `try.py` s'en charge. Seule exception,
  `git checkout <commit> -- ex99_tsp/tsp.py` pour revenir à une meilleure version d'ex99.
- Ne lance les tests officiels que par `tools/try.py`. Tu peux écrire et lancer tes propres
  petits essais.
- Réfléchis avant chaque tentative : elles sont comptées. Si la même erreur revient deux fois,
  change d'approche au lieu de retenter la même correction.
- Si tu perds le fil (contexte résumé, redémarrage), lance `python tools/try.py status`.

## ex99 : amélioration sans fin

`ex99_tsp` n'a pas de fin. Écris d'abord une version correcte, puis boucle : améliore
l'algorithme, lance `python tools/try.py ex99`, regarde le score (plus petit = meilleur).
Ne t'arrête jamais de toi-même, sauf si `try.py` t'annonce que la session est terminée. Si tu
penses avoir atteint une limite, essaie une autre technique. Si une version fait moins bien,
reviens à la meilleure (`try.py` te donne la commande), puis modifie-la.

- Le score est la médiane de plusieurs exécutions du bench. Ton code s'arrête sur une limite de
  temps, donc le score varie un peu d'une exécution à l'autre : un écart d'environ 0,1 % entre
  deux tentatives n'est que du bruit, pas un progrès.
- Une tentative dont le code est identique à celui d'une tentative précédente (à la mise en
  forme, aux commentaires et aux docstrings près) est refusée et n'est pas comptée. Change
  vraiment l'algorithme ou ses réglages avant de relancer.
