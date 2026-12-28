# Site web (FastAPI)

Ce dossier contient le site de la serrure. Il tourne sur le Raspberry Pi,
mais on peut le lancer sur son propre PC pour travailler.

## État actuel

- Fait : le squelette FastAPI (Alex), les pages HTML et le CSS (Wojciech).
- Les pages affichent des données inventées (`donnees_fictives.py`). Les
  boutons « Enregistrer » et « Supprimer » n'enregistrent rien et affichent
  un message.
- La connexion vérifie seulement la forme de l'adresse mail
  (`nom@exemple.fr`), dans le navigateur. Elle accepte ensuite tout le
  monde, et les pages ne sont pas protégées.
- Aucun JavaScript n'est écrit : dans la page d'un rythme, le bouton
  « Jouer » ne fait rien et le nombre de mesures affichées ne change pas.

## Qui fait quoi

- Alex : squelette (`application.py`), service sur le Pi.
- Wojciech : pages HTML et CSS (F7, F8, F14, F15).
- Axel : JavaScript des pages (F7, F14, F15), connexion (F11), journal
  (F13), ouverture depuis le site (F16), mot de passe (F21).
- Tony : lecture et écriture des rythmes dans la base (F7, F8, F9), avec
  les fonctions de `src/base_de_donnees/`.

## Les fichiers

- `application.py` : l'application FastAPI. Chaque page du site a une
  fonction de route ici (voir « Ajouter une page »).
- `donnees_fictives.py` : les rythmes, le compte et les réglages inventés.
  C'est le contenu de ces fonctions qu'on remplace pour lire la base de
  données : les pages HTML n'ont pas à changer.
- `templates/` : les pages HTML.
  - `base.html` est la page modèle (titre, menu, lien vers le CSS). Les
    autres pages commencent par `{% extends "base.html" %}`.
  - `menu.html` (barre de menu) et `champs.html` (curseur gradué) sont
    inclus dans les autres pages.
- `static/css/style.css` : le style du site. Les couleurs sont en haut.
- `static/images/` : le logo.
- `static/js/` : le JavaScript (vide pour l'instant).

## Les pages

| Adresse | Page HTML | Contenu |
|---|---|---|
| `/` | `index.html` | Connexion : adresse mail et mot de passe |
| `/rythmes` | `liste_rythmes.html` | Liste des rythmes, ajout et tri |
| `/rythmes/nouveau` | `rythme.html` | Création d'un rythme |
| `/rythmes/1/modifier` | `rythme.html` | Modification d'un rythme |
| `/parametres` | `parametres.html` | Profil, mot de passe, réglages |

L'adresse mail est l'identifiant du compte : elle est unique. C'est un choix
fait après l'analyse fonctionnelle, qui ne parlait que d'un mot de passe.

## Lancer le site sur son PC

Depuis la racine du dépôt, avec le `.venv` activé :

    pip install -r requirements.txt
    python -m src.site_web.application

Puis ouvrir http://127.0.0.1:8000 dans le navigateur. Ctrl + C arrête le
site. Si quelque chose ne marche pas, envoyer le message d'erreur sur
Discord.

## Ajouter une page

1. Créer `templates/ma_page.html` : copier `parametres.html` et changer le
   contenu du bloc `contenu`.
2. Dans `application.py`, copier la fonction `afficher_parametres`, changer
   le chemin dans `@app.get(...)`, le nom de la fonction, `name=` et
   `context=`.
3. Si la page doit être dans le menu, ajouter un lien dans `menu.html`.
4. Relancer le site et ouvrir l'adresse de la page.

## À faire : JavaScript (Axel)

Créer les fichiers dans `static/js/`, puis les charger dans la page avec le
bloc `scripts` (il est déjà à la fin de `rythme.html`, à compléter) :

    {% block scripts %}
    <script src="{{ url_for('static', path='js/rythme.js') }}" defer></script>
    {% endblock %}

Dans `rythme.html` (le code de `images/maquette_rythme.html` peut servir de
modèle) :

- `#bpm`, `#mesures`, `#tolerance` : cases envoyées avec le formulaire. Le
  curseur de chacune s'appelle `#bpm-curseur`, etc. : garder les deux à la
  même valeur (aussi dans `parametres.html`).
- Quand le BPM change : recalculer le maximum de mesures (`BPM / 24`,
  arrondi en dessous) et le mettre dans l'attribut `max` de `#mesures` et de
  `#mesures-curseur`. Ramener le nombre de mesures à ce maximum s'il le
  dépasse. Mettre à jour `#mesures-graduations`, `#mesures-aide` et
  `#duree`.
- Quand le nombre de mesures change : mettre à jour `#duree`. Les 5 mesures
  sont déjà dans la page (`.mesure[data-mesure]`) : enlever `hidden` et
  `disabled` sur celles à utiliser, les mettre sur les autres.
- `input[name="frappes"]` : une case à cocher par position. Le clic marche
  déjà ; il reste à mettre à jour `#nombre-frappes` et à refuser moins de
  2 frappes (message dans `#erreur-rythme`).
- `#tolerance-defaut` : remettre la valeur de `data-defaut`.
- `#jouer` : jouer le son et déplacer `#curseur-lecture` en changeant sa
  variable CSS `--position` (de `0%` à `100%`).

## À faire : connexion, journal et ouverture (Axel)

- Page du journal (F13) : tableau avec la date et l'heure, le type
  d'événement, le résultat et le nom du rythme. Données fictives en
  attendant les fonctions de Tony.
- Bouton « Ouvrir » (F16) : le site écrit une ligne dans la table
  `commandes`, il ne commande jamais la serrure directement.
- Connexion (F11) : la fonction `connecter` doit vérifier l'adresse et le mot
  de passe, puis les autres pages doivent être protégées. Le message de refus
  s'affiche avec la variable `erreur` de `index.html`. À faire quand la table
  des comptes existe.

## À faire : brancher la base (Tony)

- Remplacer le contenu des fonctions de `donnees_fictives.py` par des appels
  aux fonctions de `src/base_de_donnees/`.
- Compléter `changer_rythmes` dans `application.py`, qui reçoit la création,
  la modification et la suppression d'un rythme sans rien faire.
- Champs envoyés par `rythme.html` : `nom`, `bpm`, `nombre_mesures`,
  `tolerance_ms` et `frappes` (une valeur par case cochée, à réunir avec des
  virgules pour la table `rythmes`).
- Vérifier aussi les valeurs en Python avant d'enregistrer (au moins
  2 frappes, durée de 10 s au maximum) : le navigateur ne suffit pas.

Pour lire un formulaire avec `Form(...)`, il faut ajouter `python-multipart`
à `requirements.txt` s'il n'y est pas encore
(https://fastapi.tiangolo.com/tutorial/request-forms/).

## Règles

- Le site ne doit jamais importer `RPi`, `smbus2`, `src.capteurs` ni
  `src.actionneurs` : il doit tourner sur Windows.
- Le site ne commande pas la serrure directement. Il passe par la base de
  données (voir `src/base_de_donnees/README.md`).
- Routes en `def` (pas `async def`).
- Une branche par tâche (`fonctionnalite/...`), des petits commits, un
  `git pull` avant de commencer. `application.py` est partagé : si Git
  signale un conflit, ne pas deviner, demander à Alex.
- Style du projet : noms en français, 79 caractères par ligne, docstrings
  (voir les fichiers de `src/capteurs/`), formatage avec Ruff.
