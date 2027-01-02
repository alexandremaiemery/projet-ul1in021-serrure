"""
Lecture et écriture de l'état de la boîte dans la base (F12).

Le programme de la serrure écrit le statut de la boîte dans la table etat ;
le site le lit.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Alexandre MAI--EMERY
"""

import sqlite3

from src.configuration import CHEMIN_BASE
from src.serrure.statut import STATUT_VERROUILLEE

# Nom de la ligne de la table etat qui garde le statut de la boîte.
NOM_STATUT: str = "statut_boite"


def lire_statut(chemin: str = CHEMIN_BASE) -> str:
    """
    Lit le statut de la boîte dans la base.

    Paramètres :
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : le statut enregistré, STATUT_VERROUILLEE s'il n'y en a pas.
    """
    connexion = sqlite3.connect(chemin)
    ligne = connexion.execute(
        "SELECT valeur FROM etat WHERE nom = ?", (NOM_STATUT,)
    ).fetchone()
    connexion.close()
    if ligne is None:
        return STATUT_VERROUILLEE
    return ligne[0]


def changer_statut(statut: str, chemin: str = CHEMIN_BASE) -> None:
    """
    Enregistre le nouveau statut de la boîte dans la base.

    Paramètres :
    - statut : nouveau statut de la boîte ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base) ; statut vaut
    STATUT_VERROUILLEE ou STATUT_OUVERTE.
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "INSERT OR REPLACE INTO etat (nom, valeur) VALUES (?, ?)",
        (NOM_STATUT, statut),
    )
    connexion.commit()
    connexion.close()
