"""
Données fictives du site, en attendant la base de données.

Description : fournit aux pages des rythmes, un journal, un statut de la
boîte, un compte et des réglages inventés. Les rythmes et le journal ont les
mêmes noms de champs que les tables de src/base_de_donnees/creation.py.
Pour brancher la base, il suffit de remplacer le contenu des fonctions de ce
fichier par des requêtes SQL : les pages HTML n'ont pas à changer.
Branchement : aucun.
Documentation : https://docs.python.org/3/howto/sorting.html
Auteur : Wojciech LYSZKOWSKI-ZACHAREK
"""

RYTHMES = [
    {
        "id": 1,
        "nom": "Rythme de démonstration",
        "bpm": 90,
        "nombre_mesures": 3,
        "frappes": "0,4,6,8,16,19,24,28,32,36,42,44",
        "tolerance_ms": 40,
    },
    {
        "id": 2,
        "nom": "Porte du garage",
        "bpm": 120,
        "nombre_mesures": 2,
        "frappes": "0,4,8,10,12,16,24",
        "tolerance_ms": 60,
    },
    {
        "id": 3,
        "nom": "Marche lente",
        "bpm": 60,
        "nombre_mesures": 2,
        "frappes": "0,4,8,12,16,20,24",
        "tolerance_ms": 80,
    },
    {
        "id": 4,
        "nom": "Toc toc",
        "bpm": 100,
        "nombre_mesures": 1,
        "frappes": "0,4",
        "tolerance_ms": 40,
    },
]

COMPTE = {"nom": "Super-administrateur", "adresse_mail": "admin@exemple.fr"}

PARAMETRES = {"tolerance_ms": 40, "bpm": 90}

JOURNAL = [
    {
        "id": 1,
        "date_heure": "2026-12-28 18:02:10",
        "type_evenement": "connexion",
        "resultat": "accepte",
        "nom_rythme": None,
    },
    {
        "id": 2,
        "date_heure": "2026-12-28 18:05:42",
        "type_evenement": "tentative",
        "resultat": "refuse",
        "nom_rythme": None,
    },
    {
        "id": 3,
        "date_heure": "2026-12-28 18:06:03",
        "type_evenement": "tentative",
        "resultat": "accepte",
        "nom_rythme": "Toc toc",
    },
    {
        "id": 4,
        "date_heure": "2026-12-28 18:07:30",
        "type_evenement": "fermeture",
        "resultat": "accepte",
        "nom_rythme": None,
    },
    {
        "id": 5,
        "date_heure": "2026-12-28 18:10:15",
        "type_evenement": "ouverture_site",
        "resultat": "accepte",
        "nom_rythme": None,
    },
]

# Vaut "verrouillee" ou "ouverte", comme dans la table « etat ».
STATUT_BOITE = "verrouillee"

# Types d'événements du journal : valeur dans la base, texte affiché.
TYPES_EVENEMENT = {
    "tentative": "Tentative sur la boîte",
    "connexion": "Connexion au site",
    "ouverture_site": "Ouverture depuis le site",
    "fermeture": "Fermeture avec le bouton",
}

# Critères de tri de la page principale : champ du rythme, texte affiché.
CRITERES_TRI = {
    "nom": "Nom",
    "id": "Ordre d'ajout",
    "bpm": "Tempo",
    "nombre_mesures": "Nombre de mesures",
    "duree": "Durée",
    "nombre_frappes": "Nombre de frappes",
    "tolerance_ms": "Marge d'erreur",
}


def completer_rythme(rythme: dict) -> dict:
    """
    Ajoute à un rythme les valeurs calculées dont les pages ont besoin.

    Ajoute « positions » (liste des frappes en nombres entiers),
    « nombre_frappes » et « duree » (en secondes).

    Hypothèses : le rythme a les champs de la table « rythmes ».
    Retourne : un nouveau dictionnaire, l'original n'est pas modifié.
    """
    positions = [int(p) for p in rythme["frappes"].split(",") if p]
    return {
        **rythme,
        "positions": positions,
        "nombre_frappes": len(positions),
        "duree": rythme["nombre_mesures"] * 4 * 60 / rythme["bpm"],
    }


def lister_rythmes(tri: str, ordre: str) -> list[dict]:
    """
    Donne tous les rythmes, triés.

    Hypothèses : tri est une clé de CRITERES_TRI ; ordre vaut "croissant"
    ou "decroissant".
    Retourne : la liste des rythmes complétés.
    """

    def lire_cle(rythme: dict) -> str | int | float:
        """
        Donne la valeur d'un rythme qui sert à le classer.

        Les textes sont comparés sans tenir compte des majuscules.

        Hypothèses : le rythme est complété et tri est une de ses clés.
        Retourne : la valeur du champ de tri.
        """
        valeur = rythme[tri]
        return valeur.casefold() if isinstance(valeur, str) else valeur

    rythmes = [completer_rythme(rythme) for rythme in RYTHMES]
    return sorted(rythmes, key=lire_cle, reverse=ordre == "decroissant")


def trouver_rythme(id_rythme: int) -> dict | None:
    """
    Cherche un rythme par son identifiant.

    Hypothèses : aucune.
    Retourne : le rythme complété, ou None s'il n'existe pas.
    """
    for rythme in RYTHMES:
        if rythme["id"] == id_rythme:
            return completer_rythme(rythme)
    return None


def creer_rythme_vide() -> dict:
    """
    Prépare le rythme affiché à l'ouverture de la page « Nouveau rythme ».

    Hypothèses : aucune.
    Retourne : un rythme sans nom ni frappe, avec les réglages par défaut.
    """
    parametres = lire_parametres()
    return completer_rythme(
        {
            "id": None,
            "nom": "",
            "bpm": parametres["bpm"],
            "nombre_mesures": 1,
            "frappes": "",
            "tolerance_ms": parametres["tolerance_ms"],
        }
    )


def lire_journal() -> list[dict]:
    """
    Donne les événements du journal, du plus récent au plus ancien.

    Hypothèses : les événements de JOURNAL sont dans l'ordre d'ajout.
    Retourne : la liste des événements.
    """
    return JOURNAL[::-1]


def lire_statut_boite() -> str:
    """
    Donne le statut actuel de la boîte.

    Hypothèses : aucune.
    Retourne : "verrouillee" ou "ouverte".
    """
    return STATUT_BOITE


def lire_compte() -> dict:
    """
    Donne le compte affiché dans le menu et dans les paramètres.

    Hypothèses : aucune.
    Retourne : un dictionnaire avec « nom » et « adresse_mail ».
    """
    return COMPTE


def lire_parametres() -> dict:
    """
    Donne les réglages par défaut des nouveaux rythmes.

    Hypothèses : aucune.
    Retourne : un dictionnaire avec « tolerance_ms » et « bpm ».
    """
    return PARAMETRES
