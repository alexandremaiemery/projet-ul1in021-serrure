# Programme de la serrure

Ce dossier contient le programme qui tourne en permanence sur le
Raspberry Pi : il lit l'accéléromètre, détecte les frappes, compare le
rythme, allume la LED et commande le servomoteur. C'est un programme
séparé du site : les deux n'échangent que par la base de données.

## Qui fait quoi

- Alex : détection des frappes (F1), mesure du rythme (F2), statut de la
  boîte (F12), verrou (F4).
- Tony : comparaison d'un rythme avec ceux enregistrés (F3), résultat sur
  la LED (F5), journal (F6, avec `src/base_de_donnees/`).
- Axel : ouverture depuis le site (F16). Le site écrit une ligne dans la
  table `commandes`, et ce programme la lit toutes les secondes
  (`INTERVALLE_COMMANDES` dans `src/configuration.py`). La lecture côté
  serrure est à voir avec Alex.

## Ce qu'il faut savoir

- Le matériel est déjà programmé : `src/capteurs/` (accéléromètre,
  bouton) et `src/actionneurs/` (LED RGB, buzzer, servomoteur). On les
  utilise, on ne les modifie pas sans en parler à Alex.
- Ce code ne tourne que sur le Pi. Pour les parties qui n'ont pas besoin
  du matériel (par exemple comparer deux rythmes), écrire des fonctions
  qui prennent des listes de nombres, et les tester sur son PC avec un
  fichier `tests/test_*.py`.
- Pour tester avec le matériel : se connecter en SSH au Pi (Alex a le Pi).
- Le programme n'importe jamais le site (`src/site_web/`).

## Règles

Mêmes règles de style que le reste du projet : noms en français,
annotations de type, docstrings, 79 caractères par ligne, Ruff. Une
branche par tâche, des petits commits.
