# Programme de la serrure

Ce dossier contient le programme qui tourne en permanence sur le
Raspberry Pi : il lit l'accéléromètre, détecte les frappes, compare le
rythme, allume la LED et commande le servomoteur. C'est un programme
séparé du site : les deux n'échangent que par la base de données.

## Qui fait quoi

- Alex : détection des frappes (F1), mesure du rythme (F2), statut de la
  boîte (F12), verrou (F4), programme principal.
- Tony : comparaison d'un rythme avec ceux enregistrés (F3), résultat sur
  la LED (F5), journal (F6, avec `src/base_de_donnees/`).
- Axel : ouverture depuis le site (F16). Le site écrit une ligne dans la
  table `commandes`, et ce programme la lit toutes les secondes
  (`INTERVALLE_COMMANDES` dans `src/configuration.py`). La lecture côté
  serrure est faite (`demandes.py`) ; il reste à écrire la commande côté
  site.

## Programme principal

`principal.py` relie toutes les parties. Lancement sur le Pi, depuis la
racine du dépôt (arrêt avec Ctrl + C) :

    .venv/bin/python -m src.serrure.principal

Le code de Tony pour F3 et F5 se branche dans `raccords.py`, et seulement
là : chaque bloc « À FAIRE » dit ce que la fonction reçoit et ce qu'elle
retourne. Ne pas changer le nom ni les paramètres de ces deux fonctions, car
`principal.py` les appelle.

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

## À faire (Tony)

1. Écrire dans un nouveau fichier de ce dossier une fonction qui compare deux
   rythmes (F3). Elle reçoit deux listes d'intervalles en millisecondes et
   la tolérance. Elle répond vrai si les deux listes ont la même longueur et
   si chaque écart est inférieur ou égal à la tolérance. Ce fichier ne doit
   importer ni `RPi`, ni `smbus2`, ni `src.capteurs` : le site l'utilise
   aussi, sous Windows, pour refuser un rythme trop proche (F9).
2. Écrire une fonction qui calcule les intervalles d'un rythme enregistré à
   partir de `bpm` et de `frappes`. Une double-croche dure
   `60000 / bpm / 4` millisecondes.
3. Tester les deux sur son PC, dans `tests/test_*.py`, avec des listes de
   nombres.
4. Compléter les deux fonctions de `raccords.py` : la comparaison (F3),
   puis la LED (F5), à essayer ensuite avec Alex sur le Pi. L'écriture dans
   le journal est déjà faite par `principal.py`.

## Règles

Mêmes règles de style que le reste du projet : noms en français,
annotations de type, docstrings, 79 caractères par ligne, Ruff. Une
branche par tâche, des petits commits.
