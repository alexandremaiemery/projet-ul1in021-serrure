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


def lire_statut(chemin: str = CHEMIN_BASE) -> str:
    """
    Lit le statut de la boîte dans la base.

    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : le statut enregistré, ou "verrouillee" s'il n'y en a pas.
    """
    connexion = sqlite3.connect(chemin)
    ligne = connexion.execute(
        "SELECT valeur FROM etat WHERE nom = ?", ("statut_boite",)
    ).fetchone()
    connexion.close()
    if ligne is None:
        return "verrouillee"
    return ligne[0]


def changer_statut(statut: str, chemin: str = CHEMIN_BASE) -> None:
    """
    Enregistre le nouveau statut de la boîte dans la base.

    Hypothèses : la base et ses tables existent (preparer_base) ; statut
    vaut "verrouillee" ou "ouverte".
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "INSERT OR REPLACE INTO etat (nom, valeur) VALUES (?, ?)",
        ("statut_boite", statut),
    )
    connexion.commit()
    connexion.close()
