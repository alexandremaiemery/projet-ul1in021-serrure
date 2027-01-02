"""
Tests des fonctions de src/base_de_donnees/comptes.py.

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_comptes (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests des comptes passent. » ;
sinon, une erreur indique le test qui échoue.
"""

import os
import sqlite3
import tempfile

from src.base_de_donnees.comptes import (
    compte_existe,
    creer_compte,
    lire_compte,
    modifier_mot_de_passe,
    modifier_profil,
    verifier_compte,
)
from src.base_de_donnees.creation import preparer_base


def test_creer_et_verifier() -> None:
    """
    Vérifie la création d'un compte puis les connexions acceptées et refusées.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        assert not compte_existe(chemin)
        assert lire_compte(chemin) is None

        creer_compte("Alice", "alice@exemple.fr", "été 2027", chemin)
        assert compte_existe(chemin)
        assert lire_compte(chemin) == {
            "id": 1,
            "nom": "Alice",
            "adresse_mail": "alice@exemple.fr",
        }
        assert verifier_compte("alice@exemple.fr", "été 2027", chemin)
        assert not verifier_compte("alice@exemple.fr", "Été 2027", chemin)
        assert not verifier_compte("bob@exemple.fr", "été 2027", chemin)


def test_empreinte() -> None:
    """
    Vérifie que le mot de passe n'est pas dans la base et que le sel change.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        creer_compte("Alice", "alice@exemple.fr", "secret", chemin)
        creer_compte("Bob", "bob@exemple.fr", "secret", chemin)
        connexion = sqlite3.connect(chemin)
        alice, bob = connexion.execute("SELECT * FROM comptes").fetchall()
        connexion.close()
        assert "secret" not in alice
        # Même mot de passe, mais ni la même empreinte ni le même sel.
        assert alice[3] != bob[3]
        assert alice[4] != bob[4]


def test_modifier() -> None:
    """
    Vérifie le changement du profil puis celui du mot de passe.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        creer_compte("Alice", "alice@exemple.fr", "ancien", chemin)

        modifier_profil(1, "Alicia", "alicia@exemple.fr", chemin)
        assert lire_compte(chemin) == {
            "id": 1,
            "nom": "Alicia",
            "adresse_mail": "alicia@exemple.fr",
        }
        assert verifier_compte("alicia@exemple.fr", "ancien", chemin)

        modifier_mot_de_passe(1, "nouveau", chemin)
        assert verifier_compte("alicia@exemple.fr", "nouveau", chemin)
        assert not verifier_compte("alicia@exemple.fr", "ancien", chemin)


test_creer_et_verifier()
test_empreinte()
test_modifier()
print("Tous les tests des comptes passent.")
