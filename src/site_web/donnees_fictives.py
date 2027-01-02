"""
Données affichées par les pages du site.

Description : lit dans la base les rythmes, le journal et le statut de la
boîte et le compte, et ajoute les valeurs calculées dont les pages ont
besoin. Les réglages sont encore inventés, en attendant leur table.
Branchement : aucun.
Documentation : https://docs.python.org/3/howto/sorting.html
Auteurs : Wojciech LYSZKOWSKI-ZACHAREK, Tony VAN HYFTE (lecture de la base)
"""

from src.base_de_donnees import comptes
from src.base_de_donnees.etat import lire_statut
from src.base_de_donnees.journal import lire_evenements
from src.base_de_donnees.rythmes import lire_rythme, lire_rythmes

PARAMETRES = {"tolerance_ms": 40, "bpm": 90}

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

    Hypothèses : la base est préparée ; tri est une clé de CRITERES_TRI ;
    ordre vaut "croissant" ou "decroissant".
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

    rythmes = [completer_rythme(rythme) for rythme in lire_rythmes()]
    return sorted(rythmes, key=lire_cle, reverse=ordre == "decroissant")


def trouver_rythme(id_rythme: int) -> dict | None:
    """
    Cherche un rythme par son identifiant.

    Hypothèses : la base est préparée.
    Retourne : le rythme complété, ou None s'il n'existe pas.
    """
    rythme = lire_rythme(id_rythme)
    if rythme is None:
        return None
    return completer_rythme(rythme)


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

    Hypothèses : la base est préparée.
    Retourne : la liste des événements.
    """
    return lire_evenements()


def lire_statut_boite() -> str:
    """
    Donne le statut actuel de la boîte.

    Hypothèses : la base est préparée.
    Retourne : "verrouillee" ou "ouverte".
    """
    return lire_statut()


def lire_compte() -> dict | None:
    """
    Donne le compte affiché dans le menu et dans les paramètres.

    Hypothèses : la base est préparée.
    Retourne : un dictionnaire avec « id », « nom » et « adresse_mail », ou
    None si aucun compte n'existe.
    """
    return comptes.lire_compte()


def lire_parametres() -> dict:
    """
    Donne les réglages par défaut des nouveaux rythmes.

    Hypothèses : aucune.
    Retourne : un dictionnaire avec « tolerance_ms » et « bpm ».
    """
    return PARAMETRES
