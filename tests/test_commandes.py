"""
Tests des fonctions de src/base_de_donnees/commandes.py.

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_commandes (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests des commandes passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

import os
import tempfile
from datetime import datetime

from src.base_de_donnees.commandes import (
    ajouter_commande,
    lire_commandes_en_attente,
    marquer_commande_faite,
)
from src.base_de_donnees.creation import preparer_base


def test_commandes() -> None:
    """
    Vérifie qu'une commande faite n'est plus dans celles en attente.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        assert lire_commandes_en_attente(chemin) == []

        ajouter_commande("ouvrir", chemin)
        ajouter_commande("ouvrir", chemin)
        premiere, seconde = lire_commandes_en_attente(chemin)
        assert premiere["id"] < seconde["id"]
        assert premiere["type"] == "ouvrir"
        assert premiere["statut"] == "en_attente"
        # strptime lève une erreur si la date n'a pas la forme attendue.
        datetime.strptime(premiere["date_heure"], "%Y-%m-%d %H:%M:%S")

        marquer_commande_faite(premiere["id"], chemin)
        assert lire_commandes_en_attente(chemin) == [seconde]


test_commandes()
print("Tous les tests des commandes passent.")
