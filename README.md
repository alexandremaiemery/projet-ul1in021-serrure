# Serrure à frappes

Projet UL1IN021 (éléments de programmation), Sorbonne Université, 2026-2027.
Groupe MI7 - A.

Une boîte dont le couvercle s'ouvre quand on frappe le bon rythme. Un
accéléromètre détecte les frappes, un servomoteur tient le verrou, et un site
web sert à gérer les rythmes et à consulter le journal des événements.

L'analyse fonctionnelle rendue en novembre est dans
[analyse.md](analyse.md). Le projet a évolué depuis : ce README décrit le
code tel qu'il est.

## Matériel et branchements

Raspberry Pi 4 Model B avec un Grove Base HAT. Débrancher le Pi avant de
brancher ou débrancher un module.

| Élément | Rôle | Branchement |
|---|---|---|
| Accéléromètre Grove ADXL345 (±16 g) | Détecte les frappes | Port I2C (0x53) |
| Grove Chainable RGB LED v2.0 | Signale le résultat | Port D26, côté IN |
| Grove Button | Referme la boîte | Port D24 |
| Grove Buzzer | Sonne quand un rythme est refusé | Port D22 |
| Servomoteur FEETECH FS90 | Verrou | Broches 4, 6 et 8 |

Le servomoteur ne se branche pas sur un port Grove. Fil rouge sur la broche
physique 4 (5 V), fil marron sur la broche 6 (masse), fil orange sur la
broche 8 (GPIO 14). Les fils ont été remis dans cet ordre dans le connecteur
d'origine : vérifier les couleurs avant d'alimenter. Le GPIO 14 doit rester
libre (liaison série désactivée).

## Fonctionnement

Deux programmes séparés tournent sur le Pi. Ils ne s'appellent jamais : ils
échangent uniquement par la base SQLite `data/serrure.db`.

| Programme | Rôle |
|---|---|
| Serrure (`src/serrure/`) | Frappes, verrou, LED, buzzer, bouton |
| Site (`src/site_web/`) | Rythmes, journal, état de la boîte |

Boîte verrouillée, la serrure mesure le repos, puis attend des frappes ou une
demande d'ouverture du site. Les intervalles entre les frappes sont comparés
aux rythmes enregistrés. Boîte ouverte, elle attend l'appui sur le bouton.

La comparaison n'est pas encore reliée au programme principal : voir
[Limites connues](#limites-connues).

Les tables de la base, les valeurs communes et les pages du site sont
décrites dans [doc/fonctionnement.md](doc/fonctionnement.md).

## Organisation des dossiers

| Dossier ou fichier | Contenu |
|---|---|
| `src/capteurs/` | Accéléromètre et bouton |
| `src/actionneurs/` | LED, buzzer et servomoteur |
| `src/serrure/` | Programme de la serrure |
| `src/base_de_donnees/` | Lecture et écriture de la base |
| `src/site_web/` | Site FastAPI, pages HTML et CSS |
| `src/configuration.py` | Réglages communs (adresse, port, chemins) |
| `tests/` | Tests automatiques et essais du matériel |
| `doc/` | Fonctionnement interne, pour modifier le code |
| `deploiement/` | Service systemd du site |
| `scripts/` | Mise à jour du Pi |
| `images/` | Figures de l'analyse fonctionnelle |

## Installation

Il faut Git et Python 3.11. Toutes les commandes du projet se lancent depuis
la racine du dépôt.

### Raspberry Pi (Raspberry Pi OS Bookworm)

Activer le bus I2C : `sudo raspi-config`, puis « Interface Options », « I2C »,
« Yes ».

    git clone https://github.com/alexandremaiemery/projet-ul1in021-serrure.git
    cd projet-ul1in021-serrure
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

### Mac

Le site et une partie des tests fonctionnent, pas la serrure.

    git clone https://github.com/alexandremaiemery/projet-ul1in021-serrure.git
    cd projet-ul1in021-serrure
    python3.11 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

### Windows (PowerShell)

    git clone https://github.com/alexandremaiemery/projet-ul1in021-serrure.git
    cd projet-ul1in021-serrure
    py -3.11 -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

Si PowerShell refuse d'activer l'environnement, lancer une fois
`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.

## Lancement

### Le site

Avec l'environnement activé :

    python -m src.site_web.application

Ouvrir ensuite http://127.0.0.1:8000. Depuis un autre appareil du même réseau
que le Pi : http://raspberrypi.local:8000. Ctrl + C arrête le site.

Sur le Pi, le site peut démarrer tout seul avec le service systemd. Le
fichier suppose l'utilisateur `raspi` et le dépôt dans `/home/raspi/`.

    sudo cp deploiement/serrure.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now serrure.service

Quand le service tourne, ne pas lancer le site à la main : le port 8000 est
déjà pris.

### La serrure

Sur le Pi uniquement, tout le matériel branché :

    .venv/bin/python -m src.serrure.principal

Ctrl + C arrête le programme. Il n'a pas encore de service systemd.

### Mettre à jour le Pi

    ./scripts/maj.sh

Le script s'utilise sur la branche `main`. Il récupère le code, installe les
dépendances et redémarre le service du site.

## Tests

Les fichiers `tests/test_*.py` sont des tests automatiques avec `assert`,
sans matériel. Pour en lancer un :

    python -m tests.test_statut

Pour tous les lancer, sur le Pi ou sur Mac :

    for f in tests/test_*.py; do python -m tests.$(basename "$f" .py); done

Hors du Pi, `test_led_rgb` et `test_servomoteur` échouent, car `RPi.GPIO`
n'y existe pas. Sous Windows, `test_accelerometre` et `test_detection`
échouent aussi, car `smbus2` a besoin de Linux ou de macOS.

Les fichiers `tests/essai_*.py` sont des essais du matériel, à lancer sur le
Pi et à vérifier à l'œil et à l'oreille, par exemple
`python -m tests.essai_led`.

| Essai | Ce qu'il vérifie |
|---|---|
| `essai_accelerometre` | Lecture de l'accéléromètre |
| `essai_frappes` | Détection des frappes |
| `essai_led` | Couleurs de la LED |
| `essai_bouton` | Appuis sur le bouton |
| `essai_buzzer` | Bips du buzzer |
| `essai_servomoteur` | Mouvements du servomoteur |
| `essai_boite` | Verrou et bouton ensemble |

## Limites connues

En cours, pas encore dans le code :

- **Reconnaissance du rythme** : la comparaison existe et elle est testée,
  mais `src/serrure/raccords.py` ne l'appelle pas encore. Tout rythme frappé
  est refusé et la LED ne s'allume pas.
- **Ouverture depuis le site** : le bouton « Ouvrir la boîte » affiche
  seulement un message.
- **Comptes et connexion** : la page de connexion laisse passer tout le monde
  et les pages ne sont pas protégées.
- **Réglages** : les formulaires de la page des paramètres n'enregistrent
  rien.
- **JavaScript** : le nombre maximal de mesures et la durée ne suivent pas le
  BPM choisi, et la lecture sonore d'un rythme est inactive.
- **Rythmes trop proches** : le site accepte deux rythmes identiques.

Pas encore vérifié sur le matériel :

- le programme principal de la serrure ;
- la détection avec de vraies frappes dans la boîte définitive ;
- les angles du verrou, à régler avec la boîte (`src/serrure/boite.py`).

Sécurité : le site est ouvert à toute personne du même réseau, qui peut créer
ou supprimer un rythme.

Commandes du site : la serrure ne traite que les commandes `ouvrir`. Une
commande d'un autre type resterait « en_attente » dans la table `commandes`.

## Contributeurs

- Alexandre MAI--EMERY, 21608357, MI7-A (@alexandremaiemery)
- Tony VAN HYFTE, 21608043, MI7-A (@aotawl)
- Wojciech LYSZKOWSKI-ZACHAREK, 21614751, MI7-A (@Shidar0)
- Axel GOURBILLEAU, 21614143, MI7-A (@zor1hol1-commits)
