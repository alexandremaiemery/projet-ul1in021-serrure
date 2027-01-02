# Site web (FastAPI)

Ce dossier contient le site de la serrure. Il tourne sur le Raspberry Pi,
mais on peut le lancer sur son propre PC pour travailler.

## État actuel

- Fait : le squelette FastAPI, les pages HTML et le CSS. Toutes les pages
  prévues existent et s'affichent.
- Fait : les rythmes, le journal, le statut de la boîte et le compte viennent
  de la base. On peut créer, modifier et supprimer un rythme, et créer le
  compte au premier lancement.
- Reste à faire : le JavaScript, la vraie connexion et les réglages dans la
  base.
- Les réglages sont encore inventés (`donnees_fictives.py`). Les
  boutons des paramètres et « Ouvrir la boîte » ne font rien et affichent un
  message.
- La connexion vérifie seulement la forme de l'adresse mail
  (`nom@exemple.fr`), dans le navigateur. Elle accepte ensuite tout le
  monde, et les pages ne sont pas protégées.

## Qui fait quoi

- Wojciech : pages HTML et CSS (fait).
- Axel : JavaScript des pages (F7, F14, F15), connexion (F11), journal
  (F13), ouverture depuis le site (F16), profil et mot de passe (F21).
- Tony : base de données et son branchement aux pages (F7, F8, F9, F10).
- Alex : squelette, service sur le Pi, derniers ajustements entre le site,
  le JavaScript et la base.

## Les fichiers

- `application.py` : l'application FastAPI. Chaque page du site a une
  fonction de route ici (voir « Ajouter une page »).
- `donnees_fictives.py` : lit les rythmes, le journal, le statut et le compte
  dans la base ; les réglages y sont encore inventés.
- `verification.py` : vérifie un rythme, un profil ou un mot de passe avant de
  l'enregistrer.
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
| `/premier-lancement` | `premier_lancement.html` | Création du compte |
| `/rythmes` | `liste_rythmes.html` | Liste des rythmes, ajout et tri |
| `/rythmes/nouveau` | `rythme.html` | Création d'un rythme |
| `/rythmes/1/modifier` | `rythme.html` | Modification d'un rythme |
| `/journal` | `journal.html` | Journal des événements |
| `/boite` | `boite.html` | Statut de la boîte, bouton « Ouvrir » |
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

Les pages HTML sont prêtes : il ne manque que le code. Créer les
fichiers dans `static/js/`, puis les charger dans la page avec le bloc
`scripts` (il est déjà à la fin de `rythme.html`, à compléter) :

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

## À faire : fonctions provisoires de `application.py`

Ces fonctions reçoivent les formulaires et ne font rien pour l'instant. Leur
docstring commence par « Provisoire ». Chacun complète les siennes :

| Fonction | Qui | Ce qu'elle doit faire |
|---|---|---|
| `connecter` | Axel | Vérifier l'adresse et le mot de passe (F11) |
| `deconnecter` | Axel | Fermer la session (F11) |
| `ouvrir_boite` | Axel | Écrire la commande « ouvrir » (F16) |
| `changer_parametres` | Axel | Profil et mot de passe (F21) |
| `changer_parametres` | Tony | Réglages des nouveaux rythmes |

- `changer_parametres` reçoit trois formulaires : faire une fonction par
  adresse au moment de la compléter.
- Pour lire un formulaire, FastAPI utilise `Form(...)`
  (https://fastapi.tiangolo.com/tutorial/request-forms/). Le nom du
  paramètre est le `name` du champ dans la page HTML.
- Pour afficher un refus, renvoyer la même page avec la variable `erreur`
  dans `context` : `index.html`, `premier_lancement.html`, `rythme.html` et
  `parametres.html` ont déjà la place du message.
- Quand une fonction marche vraiment, enlever `?info=demonstration` de son
  adresse de retour : c'est ce qui affiche « Site en démonstration ».
- Vérifier les valeurs en Python avant d'enregistrer (2 frappes au minimum,
  durée de 10 s au maximum, forme de l'adresse mail) : on peut contourner
  les vérifications du navigateur.

## À faire : connexion (Axel)

- Les fonctions des comptes sont prêtes dans `src/base_de_donnees/comptes.py` :
  `verifier_compte` pour la connexion, `modifier_profil` et
  `modifier_mot_de_passe` pour la page des paramètres (F21).
- Garder la personne connectée : `SessionMiddleware` de Starlette, avec
  `request.session` (https://starlette.dev/middleware/). La clé secrète ne
  doit jamais être écrite dans le dépôt : la créer au démarrage du site avec
  `secrets.token_hex(32)`. Il faut alors se reconnecter après un
  redémarrage du site.
- Toutes les pages sauf `/` et `/premier-lancement` doivent renvoyer vers `/`
  si personne n'est connecté.
- La connexion par combinaison frappée (scénario 5 de `analyse.md`) est
  prévue plus tard, avec un bouton d'écoute sur la page de connexion : ne
  pas la commencer pour l'instant.

## À faire : brancher la base (Tony)

- Remplacer le contenu des fonctions de `donnees_fictives.py` par des appels
  aux fonctions de `src/base_de_donnees/`, une par une : `lister_rythmes`,
  `trouver_rythme`, `lire_journal`, `lire_statut_boite`, `lire_parametres`,
  `lire_compte`. Garder les mêmes noms de champs : les pages HTML n'ont alors
  pas à changer.
- Garder `completer_rythme` et l'appliquer à chaque rythme lu dans la base :
  elle ajoute la durée, le nombre de frappes et les positions, dont les
  pages ont besoin. Garder aussi le tri de `lister_rythmes`.
- Appeler `preparer_base()` au début de `lancer_site`, pour créer la base si
  elle n'existe pas.
- Champs envoyés par `rythme.html` : `nom`, `bpm`, `nombre_mesures`,
  `tolerance_ms` et `frappes` (une valeur par case cochée, à réunir avec des
  virgules pour la table `rythmes`).
- La page `/premier-lancement` ne doit s'ouvrir que si aucun compte
  n'existe. Dans ce cas, `/` doit renvoyer vers elle.
- À la fin, renommer `donnees_fictives.py`, qui ne contiendra plus rien
  d'inventé.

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
