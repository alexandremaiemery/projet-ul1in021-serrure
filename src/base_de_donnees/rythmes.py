"""
Lecture et écriture des rythmes dans la base (F7, F8).

Le site ajoute, modifie et supprime les rythmes dans la table rythmes ; le
programme de la serrure les lit pour les comparer aux frappes.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Tony VAN HYFTE
"""

# Un rythme a autant de valeurs que la table a de colonnes : pylint ne
# doit pas signaler le nombre de paramètres dans ce fichier.
# pylint: disable=too-many-arguments,too-many-positional-arguments
import sqlite3

from src.configuration import CHEMIN_BASE


def convertir_rythme(ligne: tuple) -> dict:
    """
    Transforme une ligne de la table rythmes en dictionnaire.

    Paramètres :
    - ligne : ligne lue dans la table rythmes.
    Hypothèses : ligne contient les six colonnes de la table, dans l'ordre id,
    nom, bpm, nombre_mesures, frappes, tolerance_ms.
    Retourne : un dictionnaire dont les clés sont les noms des colonnes.
    """
    return {
        "id": ligne[0],
        "nom": ligne[1],
        "bpm": ligne[2],
        "nombre_mesures": ligne[3],
        "frappes": ligne[4],
        "tolerance_ms": ligne[5],
    }


def ajouter_rythme(
    nom: str,
    bpm: int,
    nombre_mesures: int,
    frappes: str,
    tolerance_ms: int,
    chemin: str = CHEMIN_BASE,
) -> int:
    """
    Ajoute un rythme dans la base.

    Paramètres :
    - nom : nom du rythme ;
    - bpm : tempo, en battements par minute ;
    - nombre_mesures : nombre de mesures du rythme ;
    - frappes : positions des frappes en doubles-croches ;
    - tolerance_ms : écart accepté pour chaque intervalle, en millisecondes ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base) ; les valeurs
    sont déjà vérifiées ; frappes est un texte de positions séparées par des
    virgules ("0,4,8,12").
    Retourne : l'identifiant du nouveau rythme.
    """
    connexion = sqlite3.connect(chemin)
    curseur = connexion.execute(
        "INSERT INTO rythmes (nom, bpm, nombre_mesures, frappes, tolerance_ms)"
        " VALUES (?, ?, ?, ?, ?)",
        (nom, bpm, nombre_mesures, frappes, tolerance_ms),
    )
    id_rythme = curseur.lastrowid
    connexion.commit()
    connexion.close()
    return id_rythme


def lire_rythmes(chemin: str = CHEMIN_BASE) -> list[dict]:
    """
    Lit tous les rythmes de la base, dans l'ordre d'ajout.

    Paramètres :
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : la liste des rythmes, vide s'il n'y en a pas.
    """
    connexion = sqlite3.connect(chemin)
    lignes = connexion.execute(
        "SELECT id, nom, bpm, nombre_mesures, frappes, tolerance_ms"
        " FROM rythmes ORDER BY id"
    ).fetchall()
    connexion.close()
    return [convertir_rythme(ligne) for ligne in lignes]


def lire_rythme(id_rythme: int, chemin: str = CHEMIN_BASE) -> dict | None:
    """
    Lit un seul rythme, choisi par son identifiant.

    Paramètres :
    - id_rythme : identifiant du rythme dans la table ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : le rythme, ou None s'il n'existe pas.
    """
    connexion = sqlite3.connect(chemin)
    ligne = connexion.execute(
        "SELECT id, nom, bpm, nombre_mesures, frappes, tolerance_ms"
        " FROM rythmes WHERE id = ?",
        (id_rythme,),
    ).fetchone()
    connexion.close()
    if ligne is None:
        return None
    return convertir_rythme(ligne)


def modifier_rythme(
    id_rythme: int,
    nom: str,
    bpm: int,
    nombre_mesures: int,
    frappes: str,
    tolerance_ms: int,
    chemin: str = CHEMIN_BASE,
) -> None:
    """
    Remplace toutes les valeurs d'un rythme, sauf son identifiant.

    Si aucun rythme n'a cet identifiant, la base ne change pas.

    Paramètres :
    - id_rythme : identifiant du rythme à modifier ;
    - nom, bpm, nombre_mesures, frappes, tolerance_ms : nouvelles valeurs,
      comme pour ajouter_rythme ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : les mêmes que pour ajouter_rythme.
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "UPDATE rythmes SET nom = ?, bpm = ?, nombre_mesures = ?,"
        " frappes = ?, tolerance_ms = ? WHERE id = ?",
        (nom, bpm, nombre_mesures, frappes, tolerance_ms, id_rythme),
    )
    connexion.commit()
    connexion.close()


def supprimer_rythme(id_rythme: int, chemin: str = CHEMIN_BASE) -> None:
    """
    Supprime un rythme de la base.

    Si aucun rythme n'a cet identifiant, la base ne change pas. Le journal
    garde le nom des rythmes supprimés.

    Paramètres :
    - id_rythme : identifiant du rythme à supprimer ;
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute("DELETE FROM rythmes WHERE id = ?", (id_rythme,))
    connexion.commit()
    connexion.close()
