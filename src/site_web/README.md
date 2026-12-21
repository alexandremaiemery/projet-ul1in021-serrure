# Site web (FastAPI)

Ce dossier contient le site de la serrure. Il tourne sur le Raspberry Pi,
mais on peut le lancer sur son propre PC pour travailler.

## Qui fait quoi

- Alex : squelette (`application.py`), service sur le Pi.
- Wojciech : pages HTML, CSS, JavaScript (F7, F8, F14, F15).
- Axel : connexion et ouvertures (F11, F13, F16, F21).

La répartition vient de l'analyse fonctionnelle (`analyse.md`) : elle peut
changer, on en parle sur Discord.

## Les fichiers

- `application.py` : l'application FastAPI. Chaque page du site a une
  fonction de route ici (voir « Ajouter une page »).
- `templates/` : les pages HTML. `base.html` est la page modèle (titre,
  lien vers le CSS) ; les autres pages commencent par
  `{% extends "base.html" %}`.
- `static/css/` : les feuilles de style. `static/js/` : le JavaScript.
  Dans une page, on écrit le lien avec
  `{{ url_for('static', path='css/style.css') }}`.

## Lancer le site sur son PC

Depuis la racine du dépôt, avec le `.venv` activé :

    pip install "fastapi[standard]" jinja2
    python -m src.site_web.application

Puis ouvrir http://127.0.0.1:8000 dans le navigateur. Ctrl + C arrête le
site. Ces commandes sont testées sur le Mac d'Alex ; sous Windows elles
sont à tester : dis sur Discord si quelque chose ne marche pas.

## Ajouter une page

1. Créer `templates/ma_page.html` (copier `accueil.html` et changer le
   contenu du bloc `contenu`).
2. Dans `application.py`, copier la fonction `afficher_accueil`, changer
   le chemin dans `@app.get(...)`, le nom de la fonction et
   `name="ma_page.html"`.
3. Relancer le site et ouvrir l'adresse de la page.

## Règles

- Le site ne doit jamais importer `RPi`, `smbus2`, `src.capteurs` ni
  `src.actionneurs` : il doit tourner sur Windows.
- Le site ne commande pas la serrure directement. Il passe par la base de
  données (voir `src/base_de_donnees/README.md`), dont les tables ne sont
  pas encore décidées. En attendant, utiliser des données fictives.
- Routes en `def` (pas `async def`).
- Une branche par tâche (`fonctionnalite/...`), des petits commits, un
  `git pull` avant de commencer. `application.py` est partagé : si Git
  signale un conflit, ne pas deviner, demander à Alex.
- Style du projet : noms en français, 79 caractères par ligne, docstrings
  (voir les fichiers de `src/capteurs/`), formatage avec Ruff.
