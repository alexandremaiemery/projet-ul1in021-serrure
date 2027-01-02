"""
Lecture et écriture du journal des événements dans la base (F6).

Le programme de la serrure et le site ajoutent des événements dans la table
journal ; le site les affiche.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Tony VAN HYFTE
"""

import sqlite3
from datetime import datetime

from src.configuration import CHEMIN_BASE


def ajouter_evenement(
    type_evenement: str,
    resultat: str,
    nom_rythme: str | None = None,
    chemin: str = CHEMIN_BASE,
) -> None:
    """
    Ajoute un événement au journal, avec la date et l'heure actuelles.

    Paramètres :
    - type_evenement : nature de l'événement ;
    - resultat : issue de l'événement ;
    - nom_rythme : nom du rythme reconnu, None sinon ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base) ;
    type_evenement vaut "tentative", "connexion", "ouverture_site" ou
    "fermeture" ; resultat vaut "accepte" ou "refuse" ; nom_rythme est donné
    seulement pour une tentative acceptée.
    Retourne : rien.
    """
    date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "INSERT INTO journal (date_heure, type_evenement, resultat,"
        " nom_rythme) VALUES (?, ?, ?, ?)",
        (date_heure, type_evenement, resultat, nom_rythme),
    )
    connexion.commit()
    connexion.close()


def lire_evenements(chemin: str = CHEMIN_BASE) -> list[dict]:
    """
    Lit tous les événements du journal, du plus récent au plus ancien.

    Paramètres :
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : la liste des événements (dictionnaires dont les clés sont les
    noms des colonnes), vide s'il n'y en a pas.
    """
    connexion = sqlite3.connect(chemin)
    lignes = connexion.execute(
        "SELECT id, date_heure, type_evenement, resultat, nom_rythme"
        " FROM journal ORDER BY id DESC"
    ).fetchall()
    connexion.close()
    return [
        {
            "id": ligne[0],
            "date_heure": ligne[1],
            "type_evenement": ligne[2],
            "resultat": ligne[3],
            "nom_rythme": ligne[4],
        }
        for ligne in lignes
    ]
