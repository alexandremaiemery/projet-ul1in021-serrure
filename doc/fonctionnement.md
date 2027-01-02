# Fonctionnement interne

À lire avant de modifier la base, le programme de la serrure ou le site.
L'installation et le lancement sont dans le [README](../README.md).

## Échange entre le site et la serrure

Les deux programmes passent par la base SQLite `data/serrure.db` (constante
`CHEMIN_BASE` de `src/configuration.py`). Le dossier `data/` n'est pas suivi
par Git. La base est créée au démarrage de chaque programme par
`preparer_base()` (`src/base_de_donnees/creation.py`).

La serrure lit les commandes en attente toutes les secondes environ
(`INTERVALLE_COMMANDES`) quand la boîte est verrouillée et que personne ne
frappe. Les demandes faites pendant qu'elle est arrêtée ou que la boîte est
déjà ouverte sont ignorées.

## Tables

| Table | Colonnes | Écrite par | Lue par |
|---|---|---|---|
| `rythmes` | id, nom, bpm, nombre_mesures, frappes, tolerance_ms | Site | Site, serrure |
| `journal` | id, date_heure, type_evenement, resultat, nom_rythme | Serrure, site | Site |
| `commandes` | id, type, date_heure, statut | Site | Serrure |
| `etat` | nom, valeur | Serrure | Site |

- `frappes` : positions des frappes en doubles-croches depuis le début,
  séparées par des virgules (`"0,4,8,12"`), 16 par mesure.
- `tolerance_ms` : écart accepté sur chaque intervalle, en millisecondes.
- `nom_rythme` : vide quand aucun rythme n'est reconnu.

En cours : aucun programme n'écrit encore dans `commandes` ni
l'événement `connexion`. Voir les limites connues dans le README.

## Valeurs communes

Le site et la serrure doivent écrire exactement les mêmes mots.

| Colonne | Valeurs |
|---|---|
| `journal.type_evenement` | `tentative`, `connexion`, `ouverture_site`, `fermeture` |
| `journal.resultat` | `accepte`, `refuse` |
| `commandes.type` | `ouvrir` |
| `commandes.statut` | `en_attente`, puis `faite` |
| `etat`, ligne `statut_boite` | `verrouillee`, `ouverte` |

`date_heure` est un texte de la forme `2027-01-02 18:05:42`.

## Règles du code

- `src/base_de_donnees/` et `src/site_web/` n'importent jamais `RPi`,
  `smbus2`, `src.capteurs` ni `src.actionneurs` : le site doit tourner sur
  Windows.
- Une fonction de la base ouvre la base, fait son travail, fait `commit` et
  la ferme tout de suite, car SQLite n'accepte qu'un seul écrivain à la fois
  (https://www.sqlite.org/lockingv3.html).
- Le chemin de la base est le dernier paramètre, avec `CHEMIN_BASE` par
  défaut. Les tests donnent un fichier dans un dossier temporaire.
- `src/serrure/raccords.py` relie le programme principal à la comparaison des
  rythmes et à la LED. `principal.py` appelle ses deux fonctions : garder
  leur nom et leurs paramètres.
- Les routes du site sont en `def`, pas en `async def`.
- Le site vérifie en Python chaque valeur reçue d'un formulaire, même si le
  navigateur l'a déjà fait : on peut contourner le navigateur.
- Noms en français, annotations de type, docstrings, 79 caractères par ligne,
  formatage avec Ruff.

## Pages du site

| Adresse | Page HTML | Contenu |
|---|---|---|
| `/` | `index.html` | Connexion |
| `/premier-lancement` | `premier_lancement.html` | Création du compte |
| `/rythmes` | `liste_rythmes.html` | Liste des rythmes et tri |
| `/rythmes/nouveau` | `rythme.html` | Création d'un rythme |
| `/rythmes/1/modifier` | `rythme.html` | Modification d'un rythme |
| `/journal` | `journal.html` | Journal des événements |
| `/boite` | `boite.html` | État de la boîte, bouton « Ouvrir » |
| `/parametres` | `parametres.html` | Profil, mot de passe, réglages |

Les routes sont dans `application.py`. `base.html` est la page modèle,
`menu.html` et `champs.html` sont inclus dans d'autres pages.
`donnees_fictives.py` lit la base pour les pages ; le compte et les réglages y
sont encore inventés. `verification.py` contrôle un rythme avant de
l'enregistrer.

Pour ajouter une page :

1. Dans `src/site_web/templates/`, copier `parametres.html` et changer le bloc `contenu`.
2. Dans `application.py`, copier la fonction `afficher_parametres`, puis
   changer l'adresse dans `@app.get(...)`, le nom de la fonction, `name` et
   `context`.
3. Ajouter le lien dans `menu.html`, si la page doit y figurer.

Les routes dont la docstring commence par « Provisoire » n'enregistrent rien.
Quand une route devient réelle, retirer `?info=demonstration` de son adresse
de retour, qui affiche le message « Cette action n'est pas encore
disponible : rien n'a été enregistré. ».
