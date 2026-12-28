# Pages du site

Complément de `README.md` : les pages HTML, leur style et la place laissée
au JavaScript.

## Les fichiers

- `templates/modele.html` : la page modèle (titre, menu, lien vers le CSS).
  Pour ajouter une page, copier `parametres.html`, qui commence par
  `{% extends "modele.html" %}`, et changer le bloc `contenu`.
- `static/css/site.css` : le style de ces pages. Les couleurs sont en haut.
- `donnees_fictives.py` : les rythmes, le compte et les réglages inventés
  que les pages affichent. C'est le seul fichier à changer pour lire la
  base de données à la place.
- `templates/base.html`, `templates/accueil.html` et `static/css/style.css`
  sont les fichiers de départ, non modifiés. On les voit aux adresses
  `/accueil` et `/base` (vide : ce n'est qu'un modèle).

## Les pages

| Adresse | Page HTML | Contenu |
|---|---|---|
| `/` | `index.html` | Adresse mail et mot de passe |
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
