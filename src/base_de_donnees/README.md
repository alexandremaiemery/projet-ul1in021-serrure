# Base de données (SQLite)

Ce dossier contient le code qui lit et écrit la base SQLite. Il est
utilisé par les deux programmes du projet : le site et le programme de la
serrure. Les deux passent par la base pour échanger.

## Qui fait quoi

- Tony : fonctions de la base (journal F6, refus d'un rythme trop proche
  F9, compte super-administrateur F10).
- Alex : décision sur la forme des tables (prochaine étape, avec Tony).

## Ce qu'il faut savoir

- Module Python utilisé : `sqlite3` (bibliothèque standard, vu en TME).
  Schéma d'une fonction : `connect`, `execute` avec des `?`, `commit`,
  `close`.
- Le chemin de la base est la constante `CHEMIN_BASE` de
  `src/configuration.py` (`data/serrure.db`). Le dossier `data/` est
  ignoré par Git : la base ne se commite jamais.
- Pas de code ici qui importe `RPi`, `smbus2` ou `src.capteurs` : le site
  doit pouvoir l'utiliser sous Windows.
- Les tables ne sont pas encore décidées. Ne pas les inventer : attendre
  la décision d'Alex (une table de commandes écrite par le site, un
  journal et des résultats écrits par la serrure).

## En attendant

- Relire la partie `sqlite3` du TME FastAPI.
- Écrire des fonctions de test avec une base en mémoire : `sqlite3`
  accepte `":memory:"` comme nom de base.
- Tests : fichiers `tests/test_*.py` avec `assert` (voir
  `tests/test_led_rgb.py` comme modèle).

## Règles

Mêmes règles de style que le reste du projet : noms en français,
annotations de type, docstrings, 79 caractères par ligne, Ruff. Une
branche par tâche, des petits commits.
