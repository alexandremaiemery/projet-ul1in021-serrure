"""
Tests des fonctions de src/base_de_donnees/etat.py.

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée. Ils se lancent sur n'importe quel
ordinateur, depuis la racine du dépôt, avec python -m tests.test_etat

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Alexandre MAI--EMERY
Lancement : python -m tests.test_etat
Résultat attendu : le message « Tous les tests de l'état passent. » ;
sinon, une erreur indique le test qui échoue.
"""

import os
import tempfile

from src.base_de_donnees.creation import preparer_base
from src.base_de_donnees.etat import changer_statut, lire_statut


def test_statut() -> None:
    """
    Vérifie la lecture sur une base neuve puis après chaque changement.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        assert lire_statut(chemin) == "verrouillee"
        changer_statut("ouverte", chemin)
        assert lire_statut(chemin) == "ouverte"
        changer_statut("verrouillee", chemin)
        assert lire_statut(chemin) == "verrouillee"


test_statut()
print("Tous les tests de l'état passent.")
