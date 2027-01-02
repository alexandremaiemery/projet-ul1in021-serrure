"""
Tests des fonctions de src/base_de_donnees/journal.py.

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_journal (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests du journal passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

import os
import tempfile
from datetime import datetime

from src.base_de_donnees.creation import preparer_base
from src.base_de_donnees.journal import ajouter_evenement, lire_evenements


def test_journal() -> None:
    """
    Vérifie le contenu et l'ordre des événements du journal.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        assert lire_evenements(chemin) == []

        ajouter_evenement("tentative", "refuse", chemin=chemin)
        ajouter_evenement("tentative", "accepte", "Toc toc", chemin)

        recent, ancien = lire_evenements(chemin)
        assert recent["type_evenement"] == "tentative"
        assert recent["resultat"] == "accepte"
        assert recent["nom_rythme"] == "Toc toc"
        assert ancien["resultat"] == "refuse"
        assert ancien["nom_rythme"] is None
        # strptime lève une erreur si la date n'a pas la forme attendue.
        datetime.strptime(recent["date_heure"], "%Y-%m-%d %H:%M:%S")


test_journal()
print("Tous les tests du journal passent.")
