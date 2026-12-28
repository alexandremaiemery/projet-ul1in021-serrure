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
- `templates/` : les pages HTML. `modele.html` est la page modèle (titre,
  menu, lien vers le CSS) ; les autres pages commencent par
  `{% extends "modele.html" %}`. `base.html` et `accueil.html` sont les
  fichiers de départ du squelette, gardés tels quels. On les voit aux
  adresses `/accueil` et `/base` (vide : ce n'est qu'un modèle).
- `donnees_fictives.py` : les rythmes, le compte et les réglages inventés
  que les pages affichent. C'est le seul fichier à changer pour lire la
  base de données à la place.
- `static/css/` : les feuilles de style. `static/js/` : le JavaScript.
  Dans une page, on écrit le lien avec
  `{{ url_for('static', path='css/style.css') }}`.

## Les pages

| Adresse | Page HTML | Contenu |
|---|---|---|
| `/` | `connexion.html` | Adresse mail et mot de passe |
| `/rythmes` | `liste_rythmes.html` | Liste des rythmes, ajout et tri |
| `/rythmes/nouveau` | `rythme.html` | Création d'un rythme |
| `/rythmes/1/modifier` | `rythme.html` | Modification d'un rythme |
| `/parametres` | `parametres.html` | Profil, mot de passe, réglages |

`menu.html` est la barre de menu et `champs.html` le curseur gradué ; ils
sont inclus dans les autres pages.

**Provisoire :** la connexion accepte tout le monde et les pages ne sont pas
protégées. Les boutons « Enregistrer » et « Supprimer » n'enregistrent rien
et affichent un message. Pour lire un formulaire avec `Form(...)`, il faudra
ajouter `python-multipart` à `requirements.txt`.

## Ajouter le JavaScript

Aucun JavaScript n'est écrit pour l'instant. Pour en ajouter à une page,
créer le fichier dans `static/js/`, puis mettre dans la page :

    {% block scripts %}
    <script src="{{ url_for('static', path='js/rythme.js') }}" defer></script>
    {% endblock %}

Ce qui reste à faire dans `rythme.html` (le code de
`images/maquette_rythme.html` peut servir de modèle) :

- `#bpm`, `#mesures`, `#tolerance` : cases envoyées avec le formulaire. Le
  curseur de chacune s'appelle `#bpm-curseur`, etc. : garder les deux à la
  même valeur (aussi dans `parametres.html`).
- Quand le BPM change : recalculer le maximum de mesures (`BPM / 24`,
  arrondi en dessous), `#mesures-graduations`, `#mesures-aide` et `#duree`.
- Quand le nombre de mesures change : les 5 mesures sont déjà dans la page
  (`.mesure[data-mesure]`). Enlever `hidden` et `disabled` sur celles à
  utiliser, les mettre sur les autres.
- `input[name="frappes"]` : une case à cocher par position. Le clic marche
  déjà ; il reste à mettre à jour `#nombre-frappes` et à refuser moins de
  2 frappes (message dans `#erreur-rythme`).
- `#tolerance-defaut` : remettre la valeur de `data-defaut`.
- `#jouer` : jouer le son et déplacer `#curseur-lecture` en changeant sa
  variable CSS `--position` (de `0%` à `100%`).

## Lancer le site sur son PC

Depuis la racine du dépôt, avec le `.venv` activé :

    pip install -r requirements.txt
    python -m src.site_web.application

Puis ouvrir http://127.0.0.1:8000 dans le navigateur. Ctrl + C arrête le
site. Ces commandes sont testées sur le Mac d'Alex ; sous Windows elles
sont à tester : dis sur Discord si quelque chose ne marche pas.

## Ajouter une page

1. Créer `templates/ma_page.html` (copier `parametres.html` et changer le
   contenu du bloc `contenu`).
2. Dans `application.py`, copier la fonction `afficher_connexion`, changer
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
