# Base de données (SQLite)

Ce dossier contient le code qui lit et écrit la base SQLite. Il est
utilisé par les deux programmes du projet : le site et le programme de la
serrure. Les deux passent par la base pour échanger.

## Qui fait quoi

- Tony : fonctions de la base (rythmes, journal F6, refus d'un rythme trop
  proche F9, compte super-administrateur F10, réglages).
- Alex : forme des tables (`creation.py`).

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
  - `comptes` : id, nom, adresse_mail, empreinte, sel. Écrit et lu par le
    site. Le mot de passe n'y est jamais.
- Toute fonction ouvre la base, fait son travail, fait `commit` et ferme la
  base tout de suite : SQLite n'accepte qu'un seul écrivain à la fois
  (https://www.sqlite.org/lockingv3.html), il ne faut pas garder une
  connexion ouverte.
- Chaque fonction reçoit le chemin de la base en dernier paramètre, avec
  `CHEMIN_BASE` par défaut, comme `preparer_base` : le site et la serrure
  n'ont rien à préciser, et les tests utilisent un autre fichier.

## Valeurs à utiliser

Le site, la serrure et la base doivent écrire exactement les mêmes mots :

| Table et colonne | Valeurs possibles |
|---|---|
| `journal.type_evenement` | `tentative`, `connexion` |
| | `ouverture_site`, `fermeture` |
| `journal.resultat` | `accepte`, `refuse` |
| `commandes.type` | `ouvrir` |
| `commandes.statut` | `en_attente`, `faite` |
| `etat` (`statut_boite`) | `verrouillee`, `ouverte` |

`date_heure` est un texte de la forme `2026-12-28 18:05:42`.

## À faire (Tony)

Dans cet ordre, car Axel et Alex ont besoin des premières fonctions :

1. Relire la partie `sqlite3` du TME FastAPI et `creation.py`.
2. Écrire dans un nouveau fichier de ce dossier les fonctions :
   - des rythmes : ajouter, lire tous, lire un seul, modifier, supprimer ;
   - du journal : ajouter un événement, lire tous les événements ;
   - des commandes : ajouter, lire celles en attente, marquer comme faite ;
   - de l'état : lire et changer le statut de la boîte.
3. Brancher les pages du site sur ces fonctions : voir « À faire : brancher
   la base » dans `src/site_web/README.md`.
4. Ajouter dans `creation.py` les deux tables qui manquent (ci-dessous),
   mettre à jour `tests/test_creation_base.py`, puis écrire leurs fonctions.
5. Refuser un rythme trop proche d'un autre (F9), avec la même fonction de
   comparaison que la serrure (F3, voir `src/serrure/README.md`).

Tests : fichiers `tests/test_*.py` avec `assert`, comme
`tests/test_creation_base.py`. Ne pas utiliser la base `":memory:"` pour ces
fonctions : elle disparaît à chaque `close`, donc la fonction suivante ne
trouverait plus les tables. Utiliser un fichier dans un dossier temporaire :

    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)

puis donner `chemin` à chaque fonction testée.

### Table `reglages`

Dans la page `/parametres` du site, la partie « Nouveaux rythmes » permet de
choisir une tolérance et un BPM. Ces deux valeurs remplissent d'avance la
page « Nouveau rythme ». Elles ne changent pas les rythmes déjà enregistrés.

Il faut donc les garder dans la base. Forme proposée, comme la table `etat` :
une colonne `nom` (clé primaire) et une colonne `valeur`, avec deux lignes :
`tolerance_ms` (40 au départ) et `bpm` (90 au départ). Il faut une fonction
pour lire les deux valeurs et une pour les changer.

### Table `comptes`

Une ligne par compte (un seul compte dans la première version) :

- `id` : clé primaire ;
- `nom` : nom affiché dans le menu ;
- `adresse_mail` : l'identifiant de connexion, donc `UNIQUE` ;
- `empreinte` : le mot de passe haché, jamais le mot de passe lui-même ;
- `sel` : texte tiré au hasard pour chaque compte, utilisé pour le hachage.

Pour hacher : `hashlib.pbkdf2_hmac`, avec un sel de 16 octets donné par
`os.urandom(16)` (https://docs.python.org/3/library/hashlib.html). Un simple
`sha256` ne convient pas pour un mot de passe. Il faut une fonction pour créer
le compte, une pour savoir s'il en existe un, une pour vérifier une adresse
et un mot de passe (utilisée par Axel) et une pour changer le nom, l'adresse
ou le mot de passe.

## Règles

Mêmes règles de style que le reste du projet : noms en français,
annotations de type, docstrings, 79 caractères par ligne, Ruff. Une
branche par tâche, des petits commits.
