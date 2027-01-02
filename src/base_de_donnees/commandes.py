"""
Lecture et écriture des commandes dans la base (F16).

Le site ajoute une commande dans la table commandes ; le programme de la
serrure lit celles en attente, les exécute et les marque comme faites.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Tony VAN HYFTE
"""

import sqlite3
from datetime import datetime

from src.configuration import CHEMIN_BASE


def ajouter_commande(type_commande: str, chemin: str = CHEMIN_BASE) -> None:
    """
    Ajoute une commande en attente, avec la date et l'heure actuelles.

    Paramètres :
    - type_commande : nature de la commande ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base) ; type_commande
    vaut "ouvrir".
    Retourne : rien.
    """
    date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "INSERT INTO commandes (type, date_heure, statut) VALUES (?, ?, ?)",
        (type_commande, date_heure, "en_attente"),
    )
    connexion.commit()
    connexion.close()


def lire_commandes_en_attente(chemin: str = CHEMIN_BASE) -> list[dict]:
    """
    Lit les commandes en attente, de la plus ancienne à la plus récente.

    Paramètres :
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : la liste des commandes (dictionnaires dont les clés sont les
    noms des colonnes), vide s'il n'y en a pas.
    """
    connexion = sqlite3.connect(chemin)
    lignes = connexion.execute(
        "SELECT id, type, date_heure, statut FROM commandes"
        " WHERE statut = ? ORDER BY id",
        ("en_attente",),
    ).fetchall()
    connexion.close()
    return [
        {
            "id": ligne[0],
            "type": ligne[1],
            "date_heure": ligne[2],
            "statut": ligne[3],
        }
        for ligne in lignes
    ]


def marquer_commande_faite(
    id_commande: int, chemin: str = CHEMIN_BASE
) -> None:
    """
    Passe une commande au statut "faite", pour ne pas l'exécuter deux fois.

    Paramètres :
    - id_commande : identifiant de la commande dans la table ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base) ; id_commande
    vient de lire_commandes_en_attente.
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "UPDATE commandes SET statut = ? WHERE id = ?",
        ("faite", id_commande),
    )
    connexion.commit()
    connexion.close()
