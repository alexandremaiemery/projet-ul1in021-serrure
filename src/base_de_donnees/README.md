# Base de données (SQLite)

Ce dossier contient le code qui lit et écrit la base SQLite. Il est
utilisé par les deux programmes du projet : le site et le programme de la
serrure. Les deux passent par la base pour échanger.

## Qui fait quoi

- Tony : fonctions de la base (journal F6, refus d'un rythme trop proche
  F9, compte super-administrateur F10).
- Alex : forme des tables (décidée le 21 décembre 2026, `creation.py`).

## Ce qu'il faut savoir

- Module Python utilisé : `sqlite3` (bibliothèque standard, vu en TME).
  Schéma d'une fonction : `connect`, `execute` avec des `?`, `commit`,
  `close`.
- Le chemin de la base est la constante `CHEMIN_BASE` de
  `src/configuration.py` (`data/serrure.db`). Le dossier `data/` est
  ignoré par Git : la base ne se commite jamais.
- Pas de code ici qui importe `RPi`, `smbus2` ou `src.capteurs` : le site
  doit pouvoir l'utiliser sous Windows.
- Les tables sont décidées et créées par `creation.py`
  (`preparer_base()`), testées par `tests/test_creation_base.py` :
  - `rythmes` : id, nom, bpm, nombre_mesures, frappes, tolerance_ms.
    `frappes` est un texte : les positions des frappes en doubles-croches
    depuis le début, séparées par des virgules (`"0,4,8,12"`), avec 16
    doubles-croches par mesure.
  - `journal` : id, date_heure, type_evenement, resultat, nom_rythme
    (vide si le rythme est refusé). Écrit par la serrure et par le site.
  - `commandes` : id, type, date_heure, statut (`en_attente` puis
    `faite`). Écrite par le site, lue par la serrure.
  - `etat` : nom, valeur (par exemple `statut_boite`). Écrit par la
    serrure, lu par le site.
- La table des comptes (F10, F11) n'existe pas encore. Les pages du site
  demandent pour un compte : un nom, une adresse mail (l'identifiant, donc
  unique) et un mot de passe, dont on ne garde que l'empreinte (hachage).
- Les réglages par défaut des nouveaux rythmes (tolérance et BPM, page
  `/parametres`) n'ont pas encore de place dans la base non plus.
- Proposer la forme de ces deux tables à Alex avant de les écrire dans
  `creation.py`.
- Toute fonction ouvre la base, fait son travail, fait `commit` et ferme la
  base tout de suite : SQLite n'accepte qu'un seul écrivain à la fois
  (https://www.sqlite.org/lockingv3.html), il ne faut pas garder une
  connexion ouverte.

## À faire (Tony)

- Relire la partie `sqlite3` du TME FastAPI et `creation.py`.
- Écrire dans un nouveau fichier de ce dossier les fonctions dont le site
  et la serrure ont besoin : ajouter, lire, modifier et supprimer un
  rythme, écrire et lire le journal, écrire une commande, lire les
  commandes en attente et les marquer comme faites, lire et écrire l'état.
- Ensuite, brancher les pages des rythmes sur ces fonctions : voir
  « À faire : brancher la base » dans `src/site_web/README.md`. Les
  rythmes de `src/site_web/donnees_fictives.py` ont déjà les mêmes champs
  que la table `rythmes`.
- Tester avec une base en mémoire : `sqlite3` accepte `":memory:"` comme
  nom de base (voir `tests/test_creation_base.py`).
- Tests : fichiers `tests/test_*.py` avec `assert` (voir
  `tests/test_led_rgb.py` comme modèle).

## Règles

Mêmes règles de style que le reste du projet : noms en français,
annotations de type, docstrings, 79 caractères par ligne, Ruff. Une
branche par tâche, des petits commits.
