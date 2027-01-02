"""
Tests de la lecture des demandes du site (src/serrure/demandes.py).

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Alexandre MAI--EMERY
Lancement : python -m tests.test_demandes (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests des demandes passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

import os
import tempfile

from src.base_de_donnees.commandes import ajouter_commande
from src.base_de_donnees.creation import preparer_base
from src.serrure.demandes import ouverture_demandee


def test_ouverture_demandee() -> None:
    """
    Vérifie que deux demandes en attente ne font ouvrir qu'une seule fois.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        # Base neuve : aucune demande.
        assert not ouverture_demandee(chemin)

        # Deux clics sur le site avant que la serrure ne lise la base.
        ajouter_commande("ouvrir", chemin)
        ajouter_commande("ouvrir", chemin)
        assert ouverture_demandee(chemin)
        # Les deux demandes ont été lues : il n'en reste aucune.
        assert not ouverture_demandee(chemin)


test_ouverture_demandee()
print("Tous les tests des demandes passent.")
