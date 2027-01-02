"""
Lecture et écriture des comptes dans la base (F10, F11, F21).

Le mot de passe n'est jamais enregistré : la base garde seulement son
empreinte, calculée avec un sel tiré au hasard. L'empreinte ne permet pas de
retrouver le mot de passe.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/hashlib.html
Auteur : Tony VAN HYFTE
"""

import hashlib
import hmac
import os
import sqlite3

from src.configuration import CHEMIN_BASE

TAILLE_SEL: int = 16  # en octets
# Le calcul est volontairement lent, pour ralentir quelqu'un qui essaierait
# beaucoup de mots de passe. Changer ce nombre rend inutilisables les comptes
# déjà créés.
NOMBRE_TOURS: int = 600_000


def calculer_empreinte(mot_de_passe: str, sel: str) -> str:
    """
    Calcule l'empreinte d'un mot de passe.

    Hypothèses : sel est un texte en hexadécimal.
    Retourne : l'empreinte, en hexadécimal.
    """
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode(), bytes.fromhex(sel), NOMBRE_TOURS
    )
    return empreinte.hex()


def creer_compte(
    nom: str, adresse_mail: str, mot_de_passe: str, chemin: str = CHEMIN_BASE
) -> None:
    """
    Crée un compte, avec l'empreinte de son mot de passe.

    Hypothèses : la base et ses tables existent (preparer_base) ; les valeurs
    sont déjà vérifiées ; aucun compte n'a cette adresse mail.
    Retourne : rien.
    """
    sel = os.urandom(TAILLE_SEL).hex()
    empreinte = calculer_empreinte(mot_de_passe, sel)
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "INSERT INTO comptes (nom, adresse_mail, empreinte, sel)"
        " VALUES (?, ?, ?, ?)",
        (nom, adresse_mail, empreinte, sel),
    )
    connexion.commit()
    connexion.close()


def lire_compte(chemin: str = CHEMIN_BASE) -> dict | None:
    """
    Lit le compte du super-administrateur, le premier créé.

    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : un dictionnaire avec « id », « nom » et « adresse_mail », ou
    None si aucun compte n'existe.
    """
    connexion = sqlite3.connect(chemin)
    ligne = connexion.execute(
        "SELECT id, nom, adresse_mail FROM comptes ORDER BY id"
    ).fetchone()
    connexion.close()
    if ligne is None:
        return None
    return {"id": ligne[0], "nom": ligne[1], "adresse_mail": ligne[2]}


def compte_existe(chemin: str = CHEMIN_BASE) -> bool:
    """
    Indique si un compte a déjà été créé.

    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : True s'il y a au moins un compte, False sinon.
    """
    return lire_compte(chemin) is not None


def verifier_compte(
    adresse_mail: str, mot_de_passe: str, chemin: str = CHEMIN_BASE
) -> bool:
    """
    Vérifie une adresse mail et un mot de passe, pour la connexion.

    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : True si un compte a cette adresse et ce mot de passe, False
    sinon.
    """
    connexion = sqlite3.connect(chemin)
    ligne = connexion.execute(
        "SELECT empreinte, sel FROM comptes WHERE adresse_mail = ?",
        (adresse_mail,),
    ).fetchone()
    connexion.close()
    if ligne is None:
        return False
    empreinte = calculer_empreinte(mot_de_passe, ligne[1])
    # compare_digest dure le même temps que les textes se ressemblent ou non.
    return hmac.compare_digest(empreinte, ligne[0])


def modifier_profil(
    id_compte: int, nom: str, adresse_mail: str, chemin: str = CHEMIN_BASE
) -> None:
    """
    Change le nom et l'adresse mail d'un compte.

    Hypothèses : les valeurs sont déjà vérifiées ; aucun autre compte n'a
    cette adresse mail.
    Retourne : rien.
    """
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "UPDATE comptes SET nom = ?, adresse_mail = ? WHERE id = ?",
        (nom, adresse_mail, id_compte),
    )
    connexion.commit()
    connexion.close()


def modifier_mot_de_passe(
    id_compte: int, mot_de_passe: str, chemin: str = CHEMIN_BASE
) -> None:
    """
    Change le mot de passe d'un compte, avec un nouveau sel.

    Hypothèses : l'ancien mot de passe a déjà été vérifié (verifier_compte).
    Retourne : rien.
    """
    sel = os.urandom(TAILLE_SEL).hex()
    empreinte = calculer_empreinte(mot_de_passe, sel)
    connexion = sqlite3.connect(chemin)
    connexion.execute(
        "UPDATE comptes SET empreinte = ?, sel = ? WHERE id = ?",
        (empreinte, sel, id_compte),
    )
    connexion.commit()
    connexion.close()
